"""Turn medications + schedules into the reminder slots of one day (pure functions, no DB).

Frequency presets (SPEC §3) become schedule rows; doses tied to an anchor (meal or
bedtime) follow anchor edits automatically. Meal rules (before/after a meal) are a
separate field on the medication, not a frequency.
"""
from dataclasses import dataclass
from datetime import date, datetime, timedelta

# preset -> (label, anchor keys or None, interval hours or None)
PRESETS = {
    "QD": ("Once a day (QD)", ["breakfast"], None),
    "BID": ("Twice a day (BID)", ["breakfast", "dinner"], None),
    "TID": ("3 times a day (TID)", ["breakfast", "lunch", "dinner"], None),
    "QID": ("4 times a day (QID)", ["breakfast", "lunch", "dinner", "bedtime"], None),
    "HS": ("At bedtime (HS)", ["bedtime"], None),
    "Q6H": ("Every 6 hours (q6h)", None, 6),
    "Q8H": ("Every 8 hours (q8h)", None, 8),
    "Q12H": ("Every 12 hours (q12h)", None, 12),
    "CUSTOM": ("Custom times", None, None),
    "PRN": ("As needed (PRN)", None, None),
}
MEAL_RULES = {
    "none": "No meal rule",
    "after": "After a meal (PC)",
    "before": "Before a meal (AC)",
    "with": "With a meal",
    "empty_stomach": "Empty stomach",
}
ALL_DAYS = 127  # bit 0 = Monday … bit 6 = Sunday
GROUP_WINDOW_MIN = 15


@dataclass
class Slot:
    medication_id: int
    due_at: datetime       # the anchor or clock time the doctor meant
    remind_at: datetime    # when the first notification goes out
    slot_key: str          # anchor key, or "HH:MM" for clock/interval doses
    meal_rule: str


def parse_hhmm(text):
    hh, mm = text.strip().split(":")
    hh, mm = int(hh), int(mm)
    if not (0 <= hh < 24 and 0 <= mm < 60):
        raise ValueError(f"bad time {text!r}")
    return hh, mm


def at(day, hhmm):
    hh, mm = parse_hhmm(hhmm)
    return datetime(day.year, day.month, day.day, hh, mm)


def preset_schedules(preset, first_time="06:00", anchors=None, clock_times=None, days_mask=ALL_DAYS):
    """Schedule rows (dicts) for a preset. CUSTOM uses the given anchors and clock times."""
    if preset not in PRESETS:
        raise ValueError(f"unknown frequency {preset!r}")
    _, keys, every_h = PRESETS[preset]
    if preset == "PRN":
        return []
    if every_h:
        parse_hhmm(first_time)
        return [{"kind": "interval", "every_h": every_h, "first_time": first_time,
                 "days_mask": days_mask}]
    if preset == "CUSTOM":
        keys = list(anchors or [])
        rows = [{"kind": "clock", "clock_time": t, "days_mask": days_mask}
                for t in (clock_times or [])]
        for t in clock_times or []:
            parse_hhmm(t)
    else:
        rows = []
    rows = [{"kind": "anchor", "anchor_key": k, "days_mask": days_mask} for k in keys] + rows
    if not rows:
        raise ValueError("pick at least one time")
    return rows


def _active_on(med, day):
    if not med["active"] or med["is_prn"]:
        return False
    start = date.fromisoformat(med["start_date"])
    end = date.fromisoformat(med["end_date"]) if med["end_date"] else None
    return start <= day and (end is None or day <= end)


def expand_day(meds, schedules, anchors, day):
    """All slots on `day`. meds: rows/dicts; schedules: {med_id: [rows]}; anchors: {key: "HH:MM"}."""
    slots = []
    for med in meds:
        if not _active_on(med, day):
            continue
        for sch in schedules.get(med["id"], []):
            if not (sch["days_mask"] >> day.weekday()) & 1:
                continue
            for due, key in _times(sch, anchors, day):
                remind = due
                if med["meal_rule"] == "before":
                    remind = due - timedelta(minutes=med["meal_offset_min"] or 0)
                slots.append(Slot(med["id"], due, remind, key, med["meal_rule"]))
    slots.sort(key=lambda s: (s.remind_at, s.medication_id))
    return slots


def _times(sch, anchors, day):
    if sch["kind"] == "anchor":
        if sch["anchor_key"] in anchors:
            yield at(day, anchors[sch["anchor_key"]]), sch["anchor_key"]
    elif sch["kind"] == "clock":
        yield at(day, sch["clock_time"]), sch["clock_time"]
    elif sch["kind"] == "interval":
        t = at(day, sch["first_time"])
        step = timedelta(hours=float(sch["every_h"]))
        end = at(day, "00:00") + timedelta(days=1)
        while t < end:
            yield t, t.strftime("%H:%M")
            t += step


def group_slots(slots, window_min=GROUP_WINDOW_MIN):
    """Join slots with the same meal rule whose reminders fall within `window_min` of the
    group's first reminder (SPEC §5.5). Returns a list of lists, in time order."""
    groups = []
    for s in sorted(slots, key=lambda s: s.remind_at):
        for g in groups:
            if g[0].meal_rule == s.meal_rule and \
                    s.remind_at - g[0].remind_at <= timedelta(minutes=window_min):
                g.append(s)
                break
        else:
            groups.append([s])
    return groups


def doses_per_day(schedules):
    n = 0
    for sch in schedules:
        n += round(24 / float(sch["every_h"])) if sch["kind"] == "interval" else 1
    return n


def default_cutoff_min(schedules):
    """Default missed-dose cutoff: half the dosing interval (SPEC §6.1). None for PRN."""
    n = doses_per_day(schedules)
    return int(24 * 60 / n / 2) if n else None
