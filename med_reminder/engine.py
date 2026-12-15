"""Reminder engine (SPEC §5, §8). All state lives in SQLite, so a restart resumes.

Group phases:
  scheduled → waiting_meal (after-meal: "have you eaten?") → waiting_offset → waiting_take
  scheduled → waiting_take (other rules) → done
  before-meal: waiting_take → eat_notice ("you can eat now") → done
Phase 2 repeats an unanswered reminder every REPEAT_MIN, up to MAX_REPEATS.
Escalation, caregiver alerts and missed doses come in phase 3.
"""
import logging
from datetime import datetime, timedelta

from . import db, notify
from .schedule import expand_day, group_slots

log = logging.getLogger("med_reminder.engine")
REPEAT_MIN = 15
MAX_REPEATS = 8
SNOOZE_MIN = {"waiting_meal": 15, "waiting_take": 10}
OPEN = ("scheduled", "waiting_meal", "waiting_offset", "waiting_take", "eat_notice")
WAITING = ("waiting_meal", "waiting_take")


def iso(dt):
    return db.now_iso(dt)


def plan_day(conn, patient, day, now):
    """(Re)create the day's groups that have not started yet. Started groups are kept."""
    pid = patient["id"]
    stale = [r["id"] for r in conn.execute(
        "SELECT id FROM dose_group WHERE patient_id=? AND phase='scheduled' "
        "AND substr(due_at,1,10)=?", (pid, day.isoformat()))]
    for gid in stale:
        conn.execute("DELETE FROM dose WHERE group_id=?", (gid,))
        conn.execute("DELETE FROM dose_group WHERE id=?", (gid,))
    started = {(r["slot_key"], r["remind_at"][:10]) for r in conn.execute(
        "SELECT slot_key, remind_at FROM dose_group WHERE patient_id=? "
        "AND substr(due_at,1,10)=?", (pid, day.isoformat()))}
    anchors = {a["key"]: a for a in conn.execute("SELECT * FROM anchor WHERE patient_id=?", (pid,))}
    meds = conn.execute("SELECT * FROM medication WHERE patient_id=?", (pid,)).fetchall()
    sch = {}
    for r in conn.execute("SELECT * FROM schedule"):
        sch.setdefault(r["medication_id"], []).append(r)
    slots = expand_day(meds, sch, {k: a["time"] for k, a in anchors.items()}, day)
    made = 0
    for g in group_slots(slots):
        first = g[0]
        key = f"{first.slot_key}|{first.meal_rule}"
        if first.remind_at < now or (key, first.remind_at.date().isoformat()) in started:
            continue
        label = anchors[first.slot_key]["label"] if first.slot_key in anchors else f"{first.slot_key} dose"
        gid = conn.execute(
            "INSERT INTO dose_group (patient_id, slot_key, meal_rule, label, due_at, remind_at, "
            "phase, next_action_at) VALUES (?,?,?,?,?,?, 'scheduled', ?)",
            (pid, key, first.meal_rule, label, iso(first.due_at), iso(first.remind_at),
             iso(first.remind_at))).lastrowid
        conn.execute("UPDATE dose_group SET seq_id=? WHERE id=?", (f"med-g{gid}", gid))
        for s in g:
            conn.execute("INSERT INTO dose (group_id, medication_id, due_at) VALUES (?,?,?)",
                         (gid, s.medication_id, iso(s.due_at)))
        made += 1
    return made


def tick(conn, notifier, now, now_link=""):
    """Run one engine step. Call every ~30 s."""
    now = now.replace(microsecond=0, tzinfo=None)
    patient = conn.execute("SELECT * FROM patient ORDER BY id LIMIT 1").fetchone()
    day = now.date().isoformat()
    if not conn.execute("SELECT 1 FROM event WHERE kind='day_planned' AND detail=?", (day,)).fetchone():
        plan_day(conn, patient, now.date(), now)
        db.log_event(conn, "day_planned", day)
    due = conn.execute(
        f"SELECT * FROM dose_group WHERE patient_id=? AND phase IN ({','.join('?' * len(OPEN))}) "
        "AND next_action_at IS NOT NULL AND next_action_at <= ? ORDER BY next_action_at",
        (patient["id"], *OPEN, iso(now))).fetchall()
    for g in due:
        _advance(conn, notifier, patient, g, now, now_link)


def _advance(conn, notifier, patient, g, now, now_link):
    phase = g["phase"]
    if phase == "scheduled":
        nxt = "waiting_meal" if g["meal_rule"] == "after" else "waiting_take"
        _send(conn, notifier, patient, g, now, now_link, nxt, repeat=0)
    elif phase in WAITING:
        repeat = g["nag_count"] + 1
        if repeat > MAX_REPEATS:
            conn.execute("UPDATE dose_group SET next_action_at=NULL WHERE id=?", (g["id"],))
            db.log_event(conn, "repeats_stopped", group_id=g["id"])
            return
        _send(conn, notifier, patient, g, now, now_link, phase, repeat)
    elif phase == "waiting_offset":
        _send(conn, notifier, patient, g, now, now_link, "waiting_take", repeat=0)
    elif phase == "eat_notice":
        _send(conn, notifier, patient, g, now, now_link, "done", repeat=0)


def _send(conn, notifier, patient, g, now, now_link, new_phase, repeat):
    kind = {"waiting_meal": "ask_meal", "waiting_take": "take", "done": "eat_now"}[new_phase]
    meds = group_meds(conn, g["id"], only_open=kind != "eat_now")
    ok = True
    if patient["ntfy_topic"]:
        tokens = {}
        if kind == "ask_meal":
            tokens = {a: notify.new_token(conn, g["id"], a, now) for a in ("ate", "snooze")}
        elif kind == "take":
            tokens = {a: notify.new_token(conn, g["id"], a, now) for a in ("took", "snooze")}
        msg = notify.build_message(notifier, patient["ntfy_topic"], now_link, g, meds, kind,
                                   tokens, repeat)
        ok = notifier.publish(msg)
    if not ok:  # retry the same step in a minute; the phase does not move
        conn.execute("UPDATE dose_group SET next_action_at=? WHERE id=?",
                     (iso(now + timedelta(minutes=1)), g["id"]))
        db.log_event(conn, "send_failed", kind, group_id=g["id"])
        return
    nxt = None if new_phase == "done" else iso(now + timedelta(minutes=REPEAT_MIN))
    conn.execute("UPDATE dose_group SET phase=?, nag_count=?, next_action_at=?, closed_at=? "
                 "WHERE id=?", (new_phase, repeat, nxt, iso(now) if new_phase == "done" else None,
                                g["id"]))
    if new_phase in WAITING and repeat == 0:
        conn.execute("UPDATE dose SET state='due' WHERE group_id=? AND state='scheduled'", (g["id"],))
    db.log_event(conn, f"sent_{kind}", f"repeat {repeat}", group_id=g["id"])


def group_meds(conn, gid, only_open=True):
    extra = " AND d.state IN ('scheduled','due')" if only_open else ""
    return conn.execute("SELECT m.*, d.id AS dose_id, d.state AS dose_state FROM dose d "
                        "JOIN medication m ON m.id=d.medication_id WHERE d.group_id=?" + extra +
                        " ORDER BY m.generic_name", (gid,)).fetchall()


def _clear(conn, notifier, g):
    topic = conn.execute("SELECT ntfy_topic FROM patient WHERE id=?", (g["patient_id"],)).fetchone()[0]
    if topic and g["seq_id"]:
        notifier.delete(topic, g["seq_id"])


def act(conn, notifier, gid, action, now, device=None):
    """Apply a button press (ate | snooze | took). Safe to call twice: returns a message."""
    now = now.replace(microsecond=0, tzinfo=None)
    g = conn.execute("SELECT * FROM dose_group WHERE id=?", (gid,)).fetchone()
    if not g or g["phase"] not in OPEN:
        return "Already done."
    if action == "ate" and g["phase"] == "waiting_meal":
        offset = max([m["meal_offset_min"] or 0 for m in group_meds(conn, gid)] or [0])
        conn.execute("UPDATE dose_group SET phase='waiting_offset', ate_at=?, nag_count=0, "
                     "next_action_at=? WHERE id=?",
                     (iso(now), iso(now + timedelta(minutes=offset)), gid))
        msg = f"OK. I'll remind you at {(now + timedelta(minutes=offset)):%H:%M}."
    elif action == "snooze" and g["phase"] in WAITING:
        mins = SNOOZE_MIN[g["phase"]]
        conn.execute("UPDATE dose_group SET next_action_at=? WHERE id=?",
                     (iso(now + timedelta(minutes=mins)), gid))
        msg = f"Snoozed {mins} minutes."
    elif action == "took" and g["phase"] in ("waiting_take", "waiting_offset", "waiting_meal"):
        for d in group_meds(conn, gid):
            mark_dose(conn, d["dose_id"], "taken", now, device)
        msg = "Marked as taken. 👍"
        close_if_done(conn, gid, now)
    else:
        return "Nothing to do right now."
    db.log_event(conn, f"act_{action}", device or "", group_id=gid)
    _clear(conn, notifier, g)
    return msg


def act_dose(conn, notifier, dose_id, state, now, device=None):
    """Taken/skipped for one medicine (Now page). Clears the phones once the group is done."""
    now = now.replace(microsecond=0, tzinfo=None)
    if not mark_dose(conn, dose_id, state, now, device):
        return False
    gid = conn.execute("SELECT group_id FROM dose WHERE id=?", (dose_id,)).fetchone()[0]
    if close_if_done(conn, gid, now):
        _clear(conn, notifier, conn.execute("SELECT * FROM dose_group WHERE id=?", (gid,)).fetchone())
    return True


def mark_dose(conn, dose_id, state, now, device=None):
    d = conn.execute("SELECT * FROM dose WHERE id=?", (dose_id,)).fetchone()
    if not d or d["state"] not in ("scheduled", "due"):
        return False
    conn.execute("UPDATE dose SET state=?, acted_at=?, acted_by_device=? WHERE id=?",
                 (state, iso(now), device, dose_id))
    if state == "taken":
        conn.execute("UPDATE medication SET stock_qty = MAX(stock_qty - dose_qty, 0) "
                     "WHERE id=? AND stock_qty IS NOT NULL", (d["medication_id"],))
    db.log_event(conn, f"dose_{state}", device or "", dose_id=dose_id, group_id=d["group_id"])
    return True


def close_if_done(conn, gid, now):
    """Close a group once no dose is open. Before-meal groups get the 'eat now' notice."""
    if group_meds(conn, gid):
        return False
    g = conn.execute("SELECT * FROM dose_group WHERE id=?", (gid,)).fetchone()
    if g["meal_rule"] == "before":
        offset = max((m["meal_offset_min"] or 0) for m in group_meds(conn, gid, only_open=False))
        conn.execute("UPDATE dose_group SET phase='eat_notice', next_action_at=? WHERE id=?",
                     (iso(now + timedelta(minutes=offset)), gid))
    else:
        conn.execute("UPDATE dose_group SET phase='done', next_action_at=NULL, closed_at=? "
                     "WHERE id=?", (iso(now), gid))
    return True


def local_now(tz):
    return datetime.now(tz).replace(tzinfo=None)
