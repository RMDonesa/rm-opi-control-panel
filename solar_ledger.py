"""Solar savings ledger (zero-export self-consumption + SOCOTECO II rates) and automatic brownout log."""
import re
from collections import defaultdict
from datetime import date, datetime, timedelta

import solar_roi
from solar_daily import energy_flows, summarise_day
from solar_store import STAMP

BROWNOUT_CODE = "inv:9"
GLITCH_CODES = ("inv:14", "inv:17", "inv:29")
GLITCH_LABELS = {"inv:14": "Phase fault", "inv:17": "Voltage out of range", "inv:29": "Frequency out of range"}
GRID_LEDGER_CODES = (BROWNOUT_CODE, *GLITCH_CODES)
BUCKET_MIN, MIN_BROWNOUT_SECS = 5, 60
GLITCH_OVERLAP_PAD = timedelta(minutes=5)
MONTH_RE = re.compile(r"^(\d{4})-(0[1-9]|1[0-2])$")
MIN_YEAR, MAX_YEAR, MAX_RATE_PHP, RATE_NOTE_MAX = 2020, 2099, 200.0, 120


def validate_month(value):
    """Return canonical 'YYYY-MM' if valid calendar month in [2020, 2099], else None."""
    text = str(value or "").strip()
    m = MONTH_RE.match(text)
    return text if m and MIN_YEAR <= int(m.group(1)) <= MAX_YEAR else None


def validate_rate(value):
    """Return positive PHP/kWh rate rounded to 4 decimals (<= 200), else None."""
    try:
        rate = float(value)
    except (TypeError, ValueError):
        return None
    return round(rate, 4) if 0.0 < rate <= MAX_RATE_PHP else None


def _parse_stamp(stamp):
    try:
        return datetime.strptime(stamp, STAMP) if stamp else None
    except (TypeError, ValueError):
        return None


def _floor_bucket(dt):
    return dt.replace(minute=dt.minute - dt.minute % BUCKET_MIN, second=0, microsecond=0)


def backfill_flows(store):
    """Backfill daily.self_kwh and daily.grid_import_kwh across all existing samples before pruning."""
    daily_by_date = {r["date"]: r for r in store.daily()}
    by_day = defaultdict(list)
    for sample in store.flow_samples():
        by_day[sample["t"].strftime("%Y-%m-%d")].append(sample)

    updates, created = [], 0
    for day in sorted(by_day):
        row = daily_by_date.get(day)
        if row is not None:
            if row.get("self_kwh") is None or row.get("grid_import_kwh") is None:
                self_kwh, grid_kwh = energy_flows(by_day[day])
                if self_kwh is not None:
                    updates.append((self_kwh, grid_kwh, day))
        else:
            full = store.day_samples(day)
            if full:
                store.save_daily(summarise_day(day, full, store.weather(day)))
                created += 1

    if updates:
        store.update_daily_flows(updates)
    store.meta("flows_backfilled", datetime.now().isoformat(timespec="minutes"))
    return len(updates) + created


def rate_for_month(month, rates):
    """Carry the latest SOCOTECO II rate (<= month) forward. Returns (php_per_kwh, rate_month) or (None, None)."""
    hit = None
    for r in sorted(rates, key=lambda item: item["month"]):
        if r["month"] <= month:
            hit = r
        else:
            break
    return (round(float(hit["php_per_kwh"]), 4), hit["month"]) if hit else (None, None)


def _merge_today(daily, today_iso, today_samples):
    rows = [dict(r) for r in daily]
    if not today_samples:
        return rows
    self_kwh, grid_kwh = energy_flows(today_samples)
    if self_kwh is None:
        return rows
    for row in rows:
        if row["date"] == today_iso:
            if row.get("self_kwh") is None or len(today_samples) >= 2:
                row["self_kwh"], row["grid_import_kwh"] = self_kwh, grid_kwh
            return rows
    rows.append({"date": today_iso, "self_kwh": self_kwh, "grid_import_kwh": grid_kwh, "samples": len(today_samples)})
    return rows


def _month_row(month, self_kwh, grid_kwh, days, rates):
    self_kwh, grid_kwh = round(self_kwh, 2), round(grid_kwh, 2)
    total = self_kwh + grid_kwh
    rate, rate_month = rate_for_month(month, rates)
    return {
        "month": month, "self_kwh": self_kwh, "grid_import_kwh": grid_kwh,
        "self_pct": round(self_kwh / total * 100.0, 1) if total > 0 else None,
        "days": days, "rate": rate, "rate_month": rate_month,
        "carried": rate_month is not None and rate_month != month,
        "saved_php": round(self_kwh * rate, 2) if rate is not None else None,
        "grid_cost_php": round(grid_kwh * rate, 2) if rate is not None else None,
    }


def build_savings(daily, rates, today, today_samples=None):
    """Build This Month Saved, Monthly History, and Lifetime Total Saved from daily rows + rate history."""
    today_iso = today.isoformat() if isinstance(today, (date, datetime)) else str(today)
    current_month = today_iso[:7]
    grouped = {}
    for r in _merge_today(daily, today_iso, today_samples):
        if r.get("self_kwh") is None:
            continue
        acc = grouped.setdefault(r["date"][:7], [0.0, 0.0, 0])
        acc[0] += float(r["self_kwh"])
        acc[1] += float(r.get("grid_import_kwh") or 0.0)
        acc[2] += 1

    months = [_month_row(m, *grouped[m], rates) for m in sorted(grouped, reverse=True)]
    cur = next((m for m in months if m["month"] == current_month), None) or _month_row(current_month, 0.0, 0.0, 0, rates)
    life_self = round(sum(m["self_kwh"] for m in months), 2)
    life_grid = round(sum(m["grid_import_kwh"] for m in months), 2)
    life_total = life_self + life_grid
    rated = [m for m in months if m["saved_php"] is not None]
    unrated = [m["month"] for m in months if m["saved_php"] is None and m["self_kwh"] > 0]
    sorted_rates = sorted(rates, key=lambda r: r["month"], reverse=True)
    return {
        "current_month": cur,
        "lifetime": {
            "self_kwh": life_self, "grid_import_kwh": life_grid,
            "self_pct": round(life_self / life_total * 100.0, 1) if life_total > 0 else None,
            "saved_php": round(sum(m["saved_php"] for m in rated), 2) if rated else None,
            "grid_cost_php": round(sum(m["grid_cost_php"] for m in rated), 2) if rated else None,
            "rated_months": len(rated), "total_months": len(months),
            "first_month": months[-1]["month"] if months else None,
            "unrated_first_month": min(unrated) if unrated else None,
        },
        "months": months,
        "rates": [{"month": r["month"], "php_per_kwh": round(float(r["php_per_kwh"]), 4),
                   "note": r.get("note") or "", "source": r.get("source") or "manual"} for r in sorted_rates],
    }


def _merge_window(db_rows, pending_rows, start_dt, end_dt):
    by_t = {r["t"]: r for r in db_rows}
    for r in pending_rows or ():
        t = r.get("t")
        if t is not None and start_dt <= t < end_dt and t not in by_t:
            by_t[t] = r
    return [by_t[t] for t in sorted(by_t)]


def build_brownouts(alarms, fetch_samples, now, pending_samples=None):
    """Join inv:9 outages (>= 1 min) with 5-min samples, and count standalone voltage/frequency glitches."""
    current_month = now.strftime("%Y-%m")
    events, windows = [], []
    for a in alarms:
        if a.get("code") != BROWNOUT_CODE:
            continue
        start = _parse_stamp(a.get("started"))
        ongoing = not a.get("ended")
        end = now if ongoing else _parse_stamp(a.get("ended"))
        if not start or not end or (end - start).total_seconds() < MIN_BROWNOUT_SECS:
            continue
        dur_secs = (end - start).total_seconds()
        win_start = _floor_bucket(start)
        query_end = (end + timedelta(minutes=1)) if (end.second or end.microsecond) else end
        rows = _merge_window(fetch_samples(win_start.strftime(STAMP), query_end.strftime(STAMP)),
                             pending_samples, win_start, query_end)
        socs = [float(r["soc"]) for r in rows if r.get("soc") is not None]
        loads = [max(0.0, float(r["load_w"])) for r in rows if r.get("load_w") is not None]
        backup_wh, load_buckets = 0.0, 0
        for idx, r in enumerate(rows):
            if r.get("load_w") is None:
                continue
            cap = r["t"] + timedelta(minutes=BUCKET_MIN)
            b_end = min(cap, rows[idx + 1]["t"]) if idx + 1 < len(rows) else cap
            secs = (min(b_end, end) - max(r["t"], start)).total_seconds()
            if secs > 0:
                backup_wh, load_buckets = backup_wh + max(0.0, float(r["load_w"])) * secs / 3600.0, load_buckets + 1
        events.append({
            "id": a.get("id"), "started": a["started"], "ended": a.get("ended"), "ongoing": ongoing,
            "duration_min": max(1, int(round(dur_secs / 60.0))),
            "start_soc": round(socs[0], 1) if socs else None, "min_soc": round(min(socs), 1) if socs else None,
            "peak_load_w": round(max(loads)) if loads else None,
            "backup_kwh": round(backup_wh / 1000.0, 2) if load_buckets else None,
        })
        windows.append((start - GLITCH_OVERLAP_PAD, end + GLITCH_OVERLAP_PAD))

    events.sort(key=lambda e: (e["started"], e["id"] or 0), reverse=True)
    by_code, glitches_month, last_glitch = {c: 0 for c in GLITCH_CODES}, 0, None
    for a in alarms:
        code = a.get("code")
        gs = _parse_stamp(a.get("started")) if code in by_code else None
        if not gs:
            continue
        ge = max(gs, _parse_stamp(a.get("ended")) or now)
        if any(gs <= w_end and ge >= w_start for w_start, w_end in windows):
            continue
        by_code[code] += 1
        if a["started"][:7] == current_month:
            glitches_month += 1
        if last_glitch is None or a["started"] > last_glitch:
            last_glitch = a["started"]

    kwh_vals = [e["backup_kwh"] for e in events if e["backup_kwh"] is not None]
    return {
        "summary": {
            "total_count": len(events),
            "this_month_count": sum(1 for e in events if e["started"][:7] == current_month),
            "total_hours": round(sum(e["duration_min"] for e in events) / 60.0, 1),
            "total_backup_kwh": round(sum(kwh_vals), 2) if kwh_vals else 0.0,
            "active": any(e["ongoing"] for e in events),
        },
        "events": events,
        "glitches": {
            "total": sum(by_code.values()), "this_month": glitches_month, "last_at": last_glitch,
            "by_code": [{"code": c, "label": GLITCH_LABELS[c], "count": by_code[c]} for c in GLITCH_CODES],
        },
    }


def build_ledger(store, recorder=None, now=None):
    """Build the full Solar Savings & Brownout Ledger payload for /api/solar/ledger."""
    now = now or datetime.now()
    today_iso = now.date().isoformat()
    pending = recorder.pending_samples() if recorder else []
    flow_pending = [r for r in pending if r.get("load_w") is not None and r.get("grid_w") is not None]
    day_start = datetime.combine(now.date(), datetime.min.time())
    today_merged = _merge_window(store.flow_samples(today_iso, today_iso + "~"), flow_pending, day_start, day_start + timedelta(days=1))
    savings = build_savings(store.daily(), store.rates(), now.date(), today_samples=today_merged)
    savings["rates_synced_at"] = store.meta("socoteco_rates_synced")
    roi = solar_roi.build_roi(savings, solar_roi.load_roi_config(store), now.date())
    brownouts = build_brownouts(store.alarms_by_codes(GRID_LEDGER_CODES), store.samples_between, now, pending_samples=pending)
    brownouts["tracking_since"] = store.meta("station_created") or (brownouts["events"][-1]["started"][:10] if brownouts["events"] else None)
    brownouts["cloud_synced_at"] = store.meta("cloud_history_synced")
    return {"savings": savings, "roi": roi, "brownouts": brownouts}
