"""Maintenance advice from the daily rows. Pure functions; every threshold is a constant here."""
from datetime import date, timedelta
from statistics import median

from goodwe_local import status_text
from solar_alarms import GRID_BITS

RECENT_DAYS, MIN_CLEAR_DAYS = 14, 4
CLEANING_DROP = 0.10
BASELINE_DAYS = 5            # clear days after a cleaning that set the new baseline
STRING_SHIFT, STRING_DAYS = 0.10, 3
INV_WARN_C, BMS_WARN_C, SOH_MIN = 55, 45, 90
GRID_BAD_MIN, GRID_BAD_DAYS = 30, 3
AGEING_PER_YEAR = 0.01       # rated 0.4 %/year; beyond 1 % stands out from the noise


def percentile(values, p):
    values = sorted(values)
    return values[int(p * (len(values) - 1))]


def _clear(daily, start, end):
    """Clear-day indexes with start <= date < end."""
    return [r["clear_index"] for r in daily if r["clear_index"] and start <= r["date"] < end]


def _shift(day, days):
    return (date.fromisoformat(day) + timedelta(days=days)).isoformat()


def after_cleaning(daily, day, until="9999"):
    return _clear(daily, _shift(day, 1), until)[:BASELINE_DAYS]


def baseline(daily, cleanings):
    """Clean reference: {'value', 'kind', 'progress'}; kind is measured, provisional or none."""
    events = sorted(c["date"] for c in cleanings)
    progress = len(after_cleaning(daily, events[-1])) if events else None
    for i in range(len(events) - 1, -1, -1):
        post = after_cleaning(daily, events[i], events[i + 1] if i + 1 < len(events) else "9999")
        if len(post) == BASELINE_DAYS:
            return {"value": percentile(post, 0.75), "kind": "measured", "progress": progress}
    clear = _clear(daily, "", "9999")
    if len(clear) < BASELINE_DAYS:
        return {"value": None, "kind": "none", "progress": progress}
    return {"value": percentile(clear, 0.9), "kind": "provisional", "progress": progress}


def cleaning_effects(daily, cleanings):
    """Each cleaning with its before/after gain in percent (None until 5 clear days have passed)."""
    out = []
    for c in sorted(cleanings, key=lambda c: c["date"]):
        before = _clear(daily, _shift(c["date"], -RECENT_DAYS), c["date"])
        after = after_cleaning(daily, c["date"])
        gain = None
        if len(before) >= MIN_CLEAR_DAYS and len(after) == BASELINE_DAYS:
            gain = round((percentile(after, 0.75) / percentile(before, 0.75) - 1) * 100, 1)
        out.append({**c, "gain_pct": gain, "clear_days_after": len(after)})
    return out


def _cat(key, title, status, detail):
    return {"key": key, "title": title, "status": status, "detail": detail}


def string_check(daily):
    """Compare each MPPT's share of power with its own usual share, never with 50/50."""
    for key, name in (("m1_share", "MPPT1 and MPPT2"), ("s1_share", "the two MPPT1 strings")):
        rows = [r[key] for r in daily if r[key] is not None][-60:]
        if len(rows) < STRING_DAYS + 5:
            if key == "m1_share":
                return _cat("strings", "Strings and DC wiring", "learning",
                            f"Learning the normal balance ({len(rows)} of {STRING_DAYS + 5} days).")
            continue
        normal, recent = median(rows[:-STRING_DAYS]), rows[-STRING_DAYS:]
        smaller = min(normal, 1 - normal)
        if smaller > 0.05 and all(abs(x - normal) >= STRING_SHIFT * smaller for x in recent):
            return _cat("strings", "Strings and DC wiring", "act",
                        f"Balance between {name} moved from {normal:.0%} to {recent[-1]:.0%} for {STRING_DAYS} days. "
                        "Check connectors, fuses, shading and panels on the weaker side.")
    return _cat("strings", "Strings and DC wiring", "ok", "Balance is normal for your system.")


def _hardware(daily):
    last, week = daily[-2:], daily[-7:]
    faults = 0
    for r in last:
        faults |= r["errors"] or 0
    grid_faults = faults & sum(1 << b for b in GRID_BITS)      # a brownout is not broken hardware
    faults &= ~grid_faults
    hot = max((r["inv_temp_max"] or 0 for r in last), default=0)
    grid_seen = any(r.get("vac_min") is not None for r in week)
    bms = max((r["bms_temp_max"] or 0 for r in last), default=0)
    soh = next((r["soh"] for r in reversed(daily) if r["soh"] is not None), None)
    bad_grid = sum((r["grid_bad_min"] or 0) >= GRID_BAD_MIN for r in week)
    if faults:
        inverter = _cat("inverter", "Inverter and insulation", "act", f"Reported: {status_text(1, faults)}.")
    elif hot >= INV_WARN_C:
        inverter = _cat("inverter", "Inverter and insulation", "watch",
                        f"Reached {hot:.0f}°C. Check the fan, airflow and dust on the heatsink.")
    elif not hot:
        inverter = _cat("inverter", "Inverter and insulation", "learning", "No readings yet.")
    else:
        inverter = _cat("inverter", "Inverter and insulation", "ok", f"No faults. Highest {hot:.0f}°C.")
    grid = (_cat("grid", "Grid supply", "watch", f"Voltage or frequency out of range on {bad_grid} of 7 days.")
            if bad_grid >= GRID_BAD_DAYS else _cat("grid", "Grid supply", "watch",
                                                   f"Since yesterday: {status_text(1, grid_faults)}.")
            if grid_faults else _cat("grid", "Grid supply", "learning", "No readings yet.")
            if not grid_seen else _cat("grid", "Grid supply", "ok", "Voltage and frequency in range."))
    if soh is None and not bms:
        battery = _cat("battery", "Battery", "learning", "No readings yet.")
    elif bms >= BMS_WARN_C or (soh is not None and soh < SOH_MIN):
        battery = _cat("battery", "Battery", "watch", f"Health {soh if soh is not None else '?'}%, highest {bms:.0f}°C.")
    else:
        battery = _cat("battery", "Battery", "ok", f"Health {soh if soh is not None else '?'}%, highest {bms:.0f}°C.")
    return [inverter, grid, battery]


def ageing_check(daily, today):
    now = _clear(daily, _shift(today, -30), _shift(today, 1))
    old = _clear(daily, _shift(today, -395), _shift(today, -365))
    if len(now) < BASELINE_DAYS or len(old) < BASELINE_DAYS:
        return _cat("ageing", "Long-term ageing", "learning", "Needs 12 months of history.")
    loss = 1 - median(now) / median(old)
    status = "watch" if loss > AGEING_PER_YEAR + 0.03 else "ok"   # 3 % = measured noise
    return _cat("ageing", "Long-term ageing", status, f"Clear-sky output changed {-loss:+.1%} against a year ago.")


def build_health(daily, cleanings, today):
    """daily: rows oldest first. Returns the JSON shown on the Solar tab."""
    base = baseline(daily, cleanings)
    start = max([_shift(today, 1 - RECENT_DAYS)] + [_shift(c["date"], 1) for c in cleanings])
    recent = _clear(daily, start, _shift(today, 1))
    strings = string_check(daily)
    clean_pct, drop = None, 0
    if base["value"] and len(recent) >= MIN_CLEAR_DAYS:
        clean_pct = round(min(1.0, percentile(recent, 0.75) / base["value"]) * 100, 1)
        drop = 100 - clean_pct
    dry = next((i for i, r in enumerate(reversed(daily)) if (r["rain_mm"] or 0) >= 5), None)
    if clean_pct is None:
        cleaning = _cat("cleaning", "Panel cleaning", "learning",
                        f"{len(recent)} of {MIN_CLEAR_DAYS} clear days so far. Other days were cloudy or the battery was full.")
    elif drop >= CLEANING_DROP * 100 and strings["status"] != "act":
        rain = f" No washing rain for {dry} days." if dry else ""
        cleaning = _cat("cleaning", "Panel cleaning", "act",
                        f"Clear-sky output is {drop:.0f}% below clean panels.{rain} Clean them early morning or late afternoon.")
    else:
        cleaning = _cat("cleaning", "Panel cleaning", "ok", f"Clear-sky output is {clean_pct:.0f}% of clean panels.")
    hardware = _hardware(daily)
    categories = [cleaning, strings, *hardware, ageing_check(daily, today)]
    if strings["status"] == "act" or hardware[0]["status"] == "act":
        badge, advice = "Check String / Hardware", next(c["detail"] for c in categories[1:3] if c["status"] == "act")
    elif cleaning["status"] == "act":
        badge, advice = "Cleaning Suggested", cleaning["detail"]
    elif clean_pct is None:
        badge, advice = "Insufficient Clear Data", cleaning["detail"]
    else:
        badge, advice = "Optimal", "Panels are performing normally. No cleaning needed."
    return {"badge": badge, "advice": advice, "cleanliness_pct": clean_pct, "clear_days": len(recent),
            "baseline": base, "categories": categories}
