"""Patient-facing routes: ntfy button callbacks and the "Now" page (SPEC §6.3, §7).

/api/act/<token> is called by the ntfy app (no cookie, no CSRF): the single-use token is
the only key. /now opens from a notification with ?k=<patient now_key>, which also
remembers this phone so its Taken/Skip buttons work.
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from flask import Blueprint, abort, current_app, redirect, render_template, request, session, url_for

from . import db, engine, notify

bp = Blueprint("now", __name__)


def _conn():
    return db.connect(current_app.config["MED_DB"])


def _notifier():
    return current_app.extensions["med_notifier"]


def _now(c):
    tz = c.execute("SELECT tz FROM patient ORDER BY id LIMIT 1").fetchone()[0]
    return datetime.now(ZoneInfo(tz)).replace(tzinfo=None, microsecond=0)


def _patient_or_403(c):
    p = c.execute("SELECT * FROM patient ORDER BY id LIMIT 1").fetchone()
    key = request.args.get("k")
    if key and p["now_key"] and key == p["now_key"]:
        session.permanent = True
        session["patient"] = p["id"]
    if session.get("patient") != p["id"] and not session.get("admin"):
        abort(403, "Open this page from a reminder notification.")
    return p


@bp.route("/api/act/<token>", methods=["POST"])
def api_act(token):
    with _conn() as c:
        now = _now(c)
        hit = notify.use_token(c, token, now)
        if not hit:
            return "This button has expired or was already used.", 200
        gid, action = hit
        device = request.headers.get("User-Agent", "")[:60]
        return engine.act(c, _notifier(), gid, action, now, device), 200


@bp.route("/now")
def page():
    with _conn() as c:
        p = _patient_or_403(c)
        now = _now(c)
        today = now.date().isoformat()
        groups = c.execute(
            "SELECT * FROM dose_group WHERE patient_id=? AND (substr(due_at,1,10)=? "
            "OR phase IN ('waiting_meal','waiting_offset','waiting_take')) "
            "AND slot_key != 'prn' ORDER BY remind_at", (p["id"], today)).fetchall()
        cards = [{"g": g, "meds": engine.group_meds(c, g["id"], only_open=False)} for g in groups]
        prn = c.execute("SELECT * FROM medication WHERE patient_id=? AND active=1 AND is_prn=1 "
                        "ORDER BY generic_name", (p["id"],)).fetchall()
        prn_info = {m["id"]: _prn_status(c, m, now) for m in prn}
    due = [x for x in cards if x["g"]["phase"] in ("waiting_meal", "waiting_take", "waiting_offset")]
    nxt = [x for x in cards if x["g"]["phase"] == "scheduled"]
    done = [x for x in cards if x["g"]["phase"] in ("done", "eat_notice")]
    return render_template("now.html", patient=p, due=due, nxt=nxt, done=done, prn=prn,
                           prn_info=prn_info, now=now, line=notify.dose_line)


@bp.route("/now/group/<int:gid>/<any(ate, took, snooze):action>", methods=["POST"])
def group_action(gid, action):
    with _conn() as c:
        _patient_or_403(c)
        engine.act(c, _notifier(), gid, action, _now(c), "now-page")
    return redirect(url_for("now.page"))


@bp.route("/now/dose/<int:dose_id>/<any(taken, skipped):state>", methods=["POST"])
def dose_action(dose_id, state):
    with _conn() as c:
        _patient_or_403(c)
        engine.act_dose(c, _notifier(), dose_id, state, _now(c), "now-page")
    return redirect(url_for("now.page"))


def _prn_status(c, med, now):
    since = (now - timedelta(hours=24)).isoformat()
    taken = [r["acted_at"] for r in c.execute(
        "SELECT acted_at FROM dose WHERE medication_id=? AND state='taken' AND acted_at>=? "
        "ORDER BY acted_at", (med["id"], since))]
    nxt = None
    if taken and med["prn_min_interval_h"]:
        nxt = datetime.fromisoformat(taken[-1]) + timedelta(hours=med["prn_min_interval_h"])
    if med["prn_max_per_day"] and len(taken) >= med["prn_max_per_day"]:
        first = datetime.fromisoformat(taken[-med["prn_max_per_day"]]) + timedelta(hours=24)
        nxt = max(nxt, first) if nxt else first
    return {"count": len(taken), "last": taken[-1][11:16] if taken else None,
            "next_ok": nxt if nxt and nxt > now else None}


@bp.route("/now/prn/<int:med_id>", methods=["POST"])
def prn_log(med_id):
    with _conn() as c:
        p = _patient_or_403(c)
        now = _now(c)
        med = c.execute("SELECT * FROM medication WHERE id=? AND patient_id=? AND is_prn=1",
                        (med_id, p["id"])).fetchone()
        if not med or _prn_status(c, med, now)["next_ok"]:
            abort(409, "Too soon for another dose.")
        gid = c.execute("INSERT INTO dose_group (patient_id, slot_key, label, due_at, remind_at, "
                        "phase, closed_at) VALUES (?, 'prn', 'As needed', ?, ?, 'done', ?)",
                        (p["id"], now.isoformat(), now.isoformat(), now.isoformat())).lastrowid
        did = c.execute("INSERT INTO dose (group_id, medication_id, due_at) VALUES (?,?,?)",
                        (gid, med_id, now.isoformat())).lastrowid
        engine.mark_dose(c, did, "taken", now, "now-page")
    return redirect(url_for("now.page"))
