"""Backfill and archive GoodWe SEMS+ historical alarms and daily energy stats into solar_metrics.db."""
from datetime import date, datetime, timedelta

from solar_store import STAMP

STAT_MAP = {
    "proSystemTotalStats": "pv_kwh",
    "proConsumStats": "load_kwh",
    "proSelfConsumStats": "self_kwh",
    "proPurchaseStats": "grid_import_kwh",
    "proGridStats": "grid_export_kwh",
    "proCharStats": "batt_charge_kwh",
    "proDischarStats": "batt_discharge_kwh",
}
ALARM_CHUNK_DAYS = 89
INCREMENTAL_DAYS = 14
DEFAULT_SINCE = "2026-04-01"


class CloudHistoryError(Exception):
    """Could not fetch historical alarms or daily stats from GoodWe SEMS+."""


def map_cloud_alarm(raw_code, name):
    """Map GoodWe SEMS+ warning_code / warningNameEn to local (code, title)."""
    code = str(raw_code or "").strip()
    title = str(name or code or "Cloud alarm").strip()
    low = title.lower()
    if code == "E-G3-0-0" or "power outage" in low or "utility loss" in low:
        return "inv:9", "Grid power lost"
    if code.startswith("E-G3-0-12") or ("grid" in low and ("waveform" in low or "phase" in low)):
        return "inv:14", "Grid phase fault"
    if any(code.startswith(p) for p in ("E-G3-0-1", "E-G3-0-2", "E-G3-0-3", "E-G3-0-4")) or (
        "grid" in low and ("voltage" in low or " uv " in f" {low} " or " ov " in f" {low} ")
    ):
        return "inv:17", "Grid voltage out of range"
    if code.startswith(("E-G3-0-5", "E-G3-0-6")) or (
        "grid" in low and ("frequency" in low or " uf " in f" {low} " or " of " in f" {low} ")
    ):
        return "inv:29", "Grid frequency out of range"
    return f"cloud:{code or 'unknown'}", title


def _epoch_to_stamp(raw_ms, tz=None):
    if raw_ms in (None, "", 0, "0"):
        return None
    try:
        ms = int(float(raw_ms))
    except (TypeError, ValueError):
        return None
    if ms <= 0:
        return None
    return datetime.fromtimestamp(ms / 1000.0, tz=tz).strftime(STAMP)


def parse_cloud_alarms(raw_rows, tz=None):
    """Convert raw SEMS+ alarm/page rows into normalized dicts ready for SolarStore.import_cloud_alarms."""
    out, seen = [], set()
    for row in raw_rows or ():
        if not isinstance(row, dict):
            continue
        ext_id = str(row.get("warningid") or "").strip()
        if ext_id and ext_id in seen:
            continue
        started = _epoch_to_stamp(row.get("happentime"), tz=tz)
        if not started:
            continue
        ended = _epoch_to_stamp(row.get("recoverytime"), tz=tz)
        if str(row.get("status")) == "0":
            ended = None
        code, title = map_cloud_alarm(row.get("warning_code"), row.get("warningNameEn") or row.get("warningname"))
        if ext_id:
            seen.add(ext_id)
        out.append({"external_id": ext_id or None, "code": code, "title": title, "started": started, "ended": ended})
    out.sort(key=lambda r: (r["started"], r["external_id"] or ""))
    return out


def parse_daily_stats(data_list):
    """Convert SEMS+ stations/statistics dataList into per-day dicts with all 7 kWh metrics."""
    by_day = {}
    for entry in data_list or ():
        if not isinstance(entry, dict):
            continue
        col = STAT_MAP.get(entry.get("item"))
        if not col:
            continue
        for pt in entry.get("statisticsList") or ():
            day = pt.get("date")
            val = pt.get("val")
            if not isinstance(day, str) or len(day) != 10 or val is None:
                continue
            try:
                num = round(float(val), 2)
            except (TypeError, ValueError):
                continue
            by_day.setdefault(day, {"date": day})[col] = num
    out = []
    for day in sorted(by_day):
        row = by_day[day]
        if any((row.get(c) or 0) > 0 for c in STAT_MAP.values()):
            out.append(row)
    return out


def _alarm_chunks(start, end):
    cur = start
    while cur <= end:
        nxt = min(end, cur + timedelta(days=ALARM_CHUNK_DAYS))
        yield cur.isoformat(), nxt.isoformat()
        cur = nxt + timedelta(days=1)


def _year_chunks(start, end):
    for yr in range(start.year, end.year + 1):
        yield max(start, date(yr, 1, 1)).isoformat(), min(end, date(yr, 12, 31)).isoformat()


def _install_date(store, cloud, today):
    saved = store.meta("station_created")
    if not saved:
        try:
            info = cloud.get_station_info() or {}
            created = str(info.get("createTime") or "")[:10]
            date.fromisoformat(created)
            saved = store.meta("station_created", created)
        except Exception:
            pass
    try:
        d = date.fromisoformat(saved or DEFAULT_SINCE)
        return min(d, today)
    except ValueError:
        return date.fromisoformat(DEFAULT_SINCE)


def sync_cloud_history(store, cloud, full=False, now=None, tz=None):
    """Sync SEMS+ historical alarms and daily energy archive into solar_metrics.db."""
    if cloud is None:
        raise CloudHistoryError("GoodWe SEMS+ cloud client is not configured")
    now = now or datetime.now()
    today = now.date()
    since = _install_date(store, cloud, today)
    need_full = full or not store.meta("cloud_history_synced")
    alarm_start = since if need_full else max(since, today - timedelta(days=INCREMENTAL_DAYS))
    stat_start = since if need_full else max(since, date(today.year, 1, 1))

    raw_alarms, stat_rows = [], []
    try:
        for a, b in _alarm_chunks(alarm_start, today):
            raw_alarms.extend(cloud.get_alarms(a, b))
        for a, b in _year_chunks(stat_start, today):
            stat_rows.extend(parse_daily_stats(cloud.get_daily_stats(a, b)))
    except Exception as exc:
        raise CloudHistoryError(f"GoodWe SEMS+ request failed: {exc}") from exc

    alarms_added, alarms_updated = store.import_cloud_alarms(parse_cloud_alarms(raw_alarms, tz=tz))
    if stat_rows:
        store.save_cloud_daily(stat_rows)
    daily_filled = store.fill_daily_from_cloud(stat_rows, today.isoformat())
    stamp = now.isoformat(timespec="minutes")
    store.meta("cloud_history_synced", stamp)
    return {
        "since": since.isoformat(),
        "alarms_fetched": len(raw_alarms),
        "alarms_added": alarms_added,
        "alarms_updated": alarms_updated,
        "cloud_days": len(stat_rows),
        "daily_filled": daily_filled,
        "synced_at": stamp,
    }
