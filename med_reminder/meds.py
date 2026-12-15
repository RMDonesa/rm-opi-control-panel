"""Medication form parsing, validation and storage."""
from datetime import date

from . import db
from .schedule import ALL_DAYS, MEAL_RULES, PRESETS, preset_schedules

FORMS = ["tablet", "capsule", "syrup", "drops", "inhaler", "injection", "cream", "patch", "other"]
UNITS = ["tablet", "capsule", "mL", "drop", "puff", "unit", "sachet", "patch", "application"]
ROUTES = ["by mouth", "under the tongue", "inhale", "on the skin", "eye", "ear", "nose",
          "injection", "other"]
DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

TEXT_FIELDS = ["generic_name", "brand_name", "nickname", "strength", "form", "dose_unit",
               "route", "instructions_verbatim", "prescriber", "rx_date", "start_date",
               "end_date", "frequency", "meal_rule", "notes"]
MED_COLUMNS = TEXT_FIELDS + ["dose_qty", "meal_offset_min", "missed_cutoff_min", "is_prn",
                             "prn_min_interval_h", "prn_max_per_day", "stock_qty",
                             "refill_alert_days"]


def _num(form, key, errors, kind=float, required=False, minimum=0):
    raw = (form.get(key) or "").strip()
    if not raw:
        if required:
            errors[key] = "Required."
        return None
    try:
        val = kind(raw)
    except ValueError:
        errors[key] = "Enter a number."
        return None
    if val < minimum:
        errors[key] = f"Must be {minimum} or more."
    return val


def _iso(raw, key, errors, required=False):
    raw = (raw or "").strip()
    if not raw:
        if required:
            errors[key] = "Required."
        return None
    try:
        return date.fromisoformat(raw).isoformat()
    except ValueError:
        errors[key] = "Use YYYY-MM-DD."
        return None


def parse_form(form, anchor_keys):
    """Return (med dict, schedule rows, errors). `form` is a MultiDict (request.form)."""
    errors = {}
    med = {k: (form.get(k) or "").strip() or None for k in TEXT_FIELDS}
    if not med["generic_name"]:
        errors["generic_name"] = "Required."
    if med["frequency"] not in PRESETS:
        errors["frequency"] = "Pick how often."
    if med["meal_rule"] not in MEAL_RULES:
        med["meal_rule"] = "none"
    med["dose_unit"] = med["dose_unit"] or "tablet"
    med["start_date"] = _iso(med["start_date"], "start_date", errors, required=True)
    med["end_date"] = _iso(med["end_date"], "end_date", errors)
    med["rx_date"] = _iso(med["rx_date"], "rx_date", errors)
    if med["start_date"] and med["end_date"] and med["end_date"] < med["start_date"]:
        errors["end_date"] = "Ends before it starts."
    med["dose_qty"] = _num(form, "dose_qty", errors, required=True, minimum=0.01)
    med["meal_offset_min"] = _num(form, "meal_offset_min", errors, int) or 0
    if med["meal_rule"] in ("before", "after") and not form.get("meal_offset_min"):
        med["meal_offset_min"] = 30
    med["missed_cutoff_min"] = _num(form, "missed_cutoff_min", errors, int, minimum=5)
    med["is_prn"] = 1 if med["frequency"] == "PRN" else 0
    med["prn_min_interval_h"] = _num(form, "prn_min_interval_h", errors)
    med["prn_max_per_day"] = _num(form, "prn_max_per_day", errors, int, minimum=1)
    med["stock_qty"] = _num(form, "stock_qty", errors)
    med["refill_alert_days"] = _num(form, "refill_alert_days", errors, int)

    days = [int(d) for d in form.getlist("days") if d.isdigit() and int(d) < 7]
    mask = sum(1 << d for d in set(days)) if days else ALL_DAYS
    anchors = [a for a in form.getlist("anchors") if a in anchor_keys]
    clocks = [t.strip() for t in (form.get("clock_times") or "").split(",") if t.strip()]
    schedules = []
    if "frequency" not in errors:
        try:
            schedules = preset_schedules(med["frequency"], form.get("first_time") or "06:00",
                                         anchors, clocks, mask)
        except ValueError as exc:
            errors["schedule"] = str(exc).capitalize() + "."
    return med, schedules, errors


def save(conn, patient_id, med, schedules, med_id=None):
    """Insert or update one medication and replace its schedule rows. Returns its id."""
    cols = MED_COLUMNS
    vals = [med.get(c) for c in cols]
    if med_id:
        conn.execute(f"UPDATE medication SET {', '.join(c + '=?' for c in cols)} "
                     "WHERE id=? AND patient_id=?", vals + [med_id, patient_id])
        conn.execute("DELETE FROM schedule WHERE medication_id=?", (med_id,))
        kind = "med_updated"
    else:
        med_id = conn.execute(
            f"INSERT INTO medication (patient_id, {', '.join(cols)}) "
            f"VALUES (?, {', '.join('?' * len(cols))})", [patient_id] + vals).lastrowid
        kind = "med_added"
    for row in schedules:
        conn.execute("INSERT INTO schedule (medication_id, kind, anchor_key, clock_time, "
                     "every_h, first_time, days_mask) VALUES (?,?,?,?,?,?,?)",
                     (med_id, row["kind"], row.get("anchor_key"), row.get("clock_time"),
                      row.get("every_h"), row.get("first_time"), row["days_mask"]))
    db.log_event(conn, kind, display_name(med), medication_id=med_id)
    return med_id


def set_active(conn, med_id, active):
    conn.execute("UPDATE medication SET active=? WHERE id=?", (1 if active else 0, med_id))
    db.log_event(conn, "med_resumed" if active else "med_stopped", medication_id=med_id)


def load_all(conn, patient_id):
    meds = conn.execute("SELECT * FROM medication WHERE patient_id=? "
                        "ORDER BY active DESC, generic_name", (patient_id,)).fetchall()
    sch = {}
    for r in conn.execute("SELECT s.* FROM schedule s JOIN medication m ON m.id=s.medication_id "
                          "WHERE m.patient_id=? ORDER BY s.id", (patient_id,)):
        sch.setdefault(r["medication_id"], []).append(r)
    return meds, sch


def display_name(med):
    med = dict(med)
    name = " ".join(x for x in (med.get("generic_name"), med.get("strength")) if x)
    nick = med.get("nickname")
    return f"{name} “{nick}”" if nick else name


def form_values(med_row, schedule_rows):
    """Turn a stored medication back into form values for editing."""
    vals = {k: ("" if med_row[k] is None else med_row[k]) for k in MED_COLUMNS}
    for k in ("dose_qty", "stock_qty", "prn_min_interval_h"):
        if isinstance(vals[k], float) and vals[k].is_integer():
            vals[k] = int(vals[k])
    vals["anchors"] = [r["anchor_key"] for r in schedule_rows if r["kind"] == "anchor"]
    vals["clock_times"] = ", ".join(r["clock_time"] for r in schedule_rows if r["kind"] == "clock")
    vals["first_time"] = next((r["first_time"] for r in schedule_rows
                               if r["kind"] == "interval"), "06:00")
    mask = schedule_rows[0]["days_mask"] if schedule_rows else ALL_DAYS
    vals["days"] = [d for d in range(7) if (mask >> d) & 1]
    return vals
