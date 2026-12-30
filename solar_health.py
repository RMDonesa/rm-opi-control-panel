"""Solar health: background threads and the /api/solar/* routes. app.py calls setup() once."""
import logging
import os
import threading
import time
from datetime import date, datetime, timedelta

from flask import Blueprint, jsonify, request, session

import goodwe_local
import sems_history
import socoteco_rates
import solar_alarms
import solar_ledger
import solar_roi
import solar_weather
from solar_advisor import build_health, cleaning_effects
from solar_daily import day_graph_rows
from solar_model import expected_w
from solar_recorder import Recorder
from solar_source import SolarSource
from solar_store import SolarStore

logger = logging.getLogger(__name__)
bp = Blueprint("solar_health", __name__)
RANGES = {"30d": 30, "90d": 90, "1y": 365}
POLL_SECS, REDISCOVER_AFTER, NOTES_MAX = 60, 10, 300
MIN_DAY_SAMPLES = 200        # of 288
_state = {"store": None, "recorder": None, "source": None, "importing": False}
_backfill_lock = threading.Lock()


def _ensure_backfilled(store):
    if store.meta("flows_backfilled"):
        return
    with _backfill_lock:
        if not store.meta("flows_backfilled"):
            n = solar_ledger.backfill_flows(store)
            logger.info("[SOLAR METRICS] Backfilled self-consumption flows for %d days", n)


def _try_sync_rates(store):
    try:
        res = socoteco_rates.sync_rates(store)
        logger.info("[SOLAR RATES] Synced %d SOCOTECO II rates (%d saved, %d manual kept)",
                    res["fetched"], res["saved"], res["skipped_manual"])
    except Exception as exc:
        logger.warning("[SOLAR RATES] Auto-sync skipped: %s", exc)


def _try_sync_cloud_history(store, cloud):
    try:
        res = sems_history.sync_cloud_history(store, cloud)
        logger.info("[SOLAR CLOUD] Synced %d alarms (+%d new), %d cloud days (+%d daily filled)",
                    res["alarms_fetched"], res["alarms_added"], res["cloud_days"], res["daily_filled"])
    except Exception as exc:
        logger.warning("[SOLAR CLOUD] History sync skipped: %s", exc)


def setup(app, solar_dir, cloud, active=lambda: True, channels=lambda *_: {}):
    """Create the store and source, register routes, start threads. Returns the SolarSource."""
    store = SolarStore(os.path.join(solar_dir, "solar_metrics.db"))
    recorder = Recorder(store)
    tracker = solar_alarms.AlarmTracker(store, solar_alarms.background_alert(channels))

    def record(reading):
        tracker.process(reading)
        recorder.add(reading)
    source = SolarSource(None, cloud, record)
    _state.update(store=store, recorder=recorder, source=source, cloud=cloud, channels=channels)
    app.register_blueprint(bp)
    threading.Thread(target=_poll_loop, args=(source, active), daemon=True).start()
    threading.Thread(target=_upkeep_loop, args=(store, recorder, cloud, solar_dir), daemon=True).start()
    return source


def flush():
    """Save buffered samples; called from app.py's shutdown paths."""
    if _state["recorder"]:
        _state["recorder"].flush(closing=True)


def get_store():
    """Return the shared SolarStore once setup() has run, else None."""
    return _state["store"]


def day_graph(day):
    """Return (/solar/graph_data rows for 'YYYY-MM-DD', oldest sample date or None)."""
    store = _state["store"]
    if store is None:
        return [], None
    rows = store.day_samples(day)
    if day == date.today().isoformat() and _state["recorder"]:
        by_t = {r["t"]: r for r in rows}
        for r in _state["recorder"].pending_samples():
            if r["t"].strftime("%Y-%m-%d") == day and r["t"] not in by_t:
                by_t[r["t"]] = r
        rows = [by_t[t] for t in sorted(by_t)]
    return day_graph_rows(rows, store.weather(day)), store.sample_date_bounds()[0]


def _poll_loop(source, active):
    failures = REDISCOVER_AFTER
    while True:
        started = time.time()
        if active():
            if failures and failures % REDISCOVER_AFTER == 0:
                host = os.environ.get("GOODWE_LOCAL_IP") or goodwe_local.discover()
                source.local = goodwe_local.GoodweLocal(host) if host else None
            failures = 0 if source.poll_local() else failures + 1
            if source.local:
                source.local.close()     # the dongle takes one client; leave it free for the SolarGo app
        time.sleep(max(5, POLL_SECS - (time.time() - started)))


def _upkeep_loop(store, recorder, cloud, solar_dir):
    last_day = None
    time.sleep(45)     # let the dashboard and alarms start first
    while True:
        try:
            today = date.today()
            if not store.meta("history_imported"):
                _state["importing"] = True
                csv_path = os.path.join(solar_dir, "solar_data.csv")
                count = recorder.import_history(csv_path) if os.path.exists(csv_path) else 0
                filled = recorder.fill_gaps(cloud, 50)
                store.meta("history_imported", datetime.now().isoformat(timespec="minutes"))
                logger.info("[SOLAR METRICS] Imported %d days, filled %d from GoodWe", count, len(filled))
            _ensure_backfilled(store)
            store.save_weather(solar_weather.fetch_recent())
            recorder.flush()
            if today != last_day:
                recorder.fill_gaps(cloud, 5)
                store.prune(datetime.now())
                _try_sync_rates(store)
                _try_sync_cloud_history(store, cloud)
                store.backup()
                last_day = today
            recorder.rollup([(today - timedelta(days=1)).isoformat(), today.isoformat()])
            health = build_health(store.daily(), store.cleanings(), today.isoformat())
            store.log_status(datetime.now(), health["badge"], health["advice"])
        except Exception as exc:
            logger.error("[SOLAR METRICS] Upkeep failed, retrying in an hour: %s", exc)
        finally:
            _state["importing"] = False
        time.sleep(3600)


def _signed_in():
    return session.get("user_role") is not None


def _forecast_kwh(store, day, factor):
    w = store.weather(day)
    if not w:
        return None
    return round(factor * sum(expected_w(g, t) / 4000 for g, t in zip(w["gti"], w["temp"]) if g is not None), 1)


@bp.route("/api/solar/health")
def solar_health():
    if not _signed_in():
        return jsonify({"status": "error", "message": "Sign in first"}), 401
    store, today = _state["store"], date.today()
    daily = store.daily()
    health = build_health(daily, store.cleanings(), today.isoformat())
    shares = [r for r in daily[-7:] if r["m1_share"] is not None]
    usual = sorted(r["m1_share"] for r in daily if r["m1_share"] is not None)
    health.update(
        source=_state["source"].status(), importing=_state["importing"],
        today=daily[-1] if daily and daily[-1]["date"] == today.isoformat() else None,
        mppt1_share=shares[-1]["m1_share"] if shares else None,
        mppt1_usual=usual[len(usual) // 2] if usual else None,
        tomorrow_kwh=_forecast_kwh(store, (today + timedelta(days=1)).isoformat(), health["baseline"]["value"] or 1),
        can_log=session.get("user_role") == "admin",
    )
    return jsonify(health)


@bp.route("/api/solar/alarms")
def solar_alarm_list():
    if not _signed_in():
        return jsonify({"status": "error", "message": "Sign in first"}), 401
    live = _state["source"].status()
    return jsonify({
        "available": live["source"] == "local" and live["age_s"] <= 900,     # the cloud sends no fault codes
        "can_test": session.get("user_role") == "admin",
        "alarms": [solar_alarms.describe(a) for a in _state["store"].alarms()],
    })


@bp.route("/api/solar/alarms/test", methods=["POST"])
def solar_alarm_test():
    """Send one test alert on every channel and report which ones worked."""
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin only"}), 403
    senders = _state["channels"]("Solar alarm test", "This is only a test. Nothing is wrong.",
                                 "This is only a test. " + solar_alarms.VOICE["outage"], False)
    results = {}
    for name, send in senders.items():
        try:
            ok, info = send()
        except Exception as exc:
            ok, info = False, type(exc).__name__
        results[name] = "Sent" if ok else info
    return jsonify({"status": "success", "results": results})


@bp.route("/api/solar/trend")
def solar_trend():
    if not _signed_in():
        return jsonify({"status": "error", "message": "Sign in first"}), 401
    days = RANGES.get(request.args.get("range", "30d"))
    if not days:
        return jsonify({"status": "error", "message": "range must be 30d, 90d or 1y"}), 400
    store = _state["store"]
    daily, cleanings = store.daily(), store.cleanings()
    base = build_health(daily, cleanings, date.today().isoformat())["baseline"]["value"]
    today = date.today()
    first = max(today - timedelta(days=days), date.fromisoformat(daily[0]["date"])) if daily else today
    by_date, out = {r["date"]: r for r in daily}, []
    for i in range((today - first).days):       # today is left out: it is not finished yet
        day = (first + timedelta(days=i)).isoformat()
        out.append(_trend_row(day, by_date.get(day), base))
    return jsonify({"cleanings": [c["date"] for c in cleanings if c["date"] >= first.isoformat()], "days": out})


def _trend_row(day, r, base):
    """One chart day; partial local days stay gaps, while full cloud-archived days (samples==0) keep kwh."""
    full_local = r and (r["samples"] or 0) >= MIN_DAY_SAMPLES
    cloud_full = r and r["samples"] == 0 and r.get("kwh") is not None
    r = r if (full_local or cloud_full) else {}
    return {
        "date": day, "kwh": r.get("kwh"),
        "expected_kwh": round(r["expected_kwh"] * (base or 1), 1) if r.get("expected_kwh") else None,
        "index_pct": round(r["clear_index"] / base * 100, 1) if r.get("clear_index") and base else None,
        "throttled_min": r.get("throttled_min") or 0, "rain_mm": r.get("rain_mm"),
        "peak_w": r.get("peak_w"), "peak_at": r.get("peak_at"),
    }


@bp.route("/api/solar/cleanings", methods=["GET", "POST"])
def solar_cleanings():
    store = _state["store"]
    if request.method == "GET":
        if not _signed_in():
            return jsonify({"status": "error", "message": "Sign in first"}), 401
        return jsonify(cleaning_effects(store.daily(), store.cleanings()))
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin only"}), 403
    body = request.get_json(silent=True) or {}
    try:
        day = date.fromisoformat(str(body.get("date", "")))
    except ValueError:
        return jsonify({"status": "error", "message": "Enter a valid date"}), 400
    if day > date.today():
        return jsonify({"status": "error", "message": "The date cannot be in the future"}), 400
    event_id = store.add_cleaning(day.isoformat(), str(body.get("notes") or "").strip()[:NOTES_MAX])
    return jsonify({"status": "success", "id": event_id})


@bp.route("/api/solar/cleanings/<int:event_id>", methods=["DELETE"])
def delete_solar_cleaning(event_id):
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin only"}), 403
    if not _state["store"].delete_cleaning(event_id):
        return jsonify({"status": "error", "message": "Not found"}), 404
    return jsonify({"status": "success"})


@bp.route("/api/solar/ledger")
def solar_ledger_view():
    if not _signed_in():
        return jsonify({"status": "error", "message": "Sign in first"}), 401
    store = _state["store"]
    if not _state["importing"]:
        _ensure_backfilled(store)
    is_admin = session.get("user_role") == "admin"
    data = solar_ledger.build_ledger(store, _state["recorder"])
    if not is_admin and data.get("roi"):
        data["roi"] = solar_roi.redact_for_member(data["roi"])
    data["can_edit"] = is_admin
    data["importing"] = _state["importing"]
    return jsonify(data)


@bp.route("/api/solar/rates", methods=["GET", "POST"])
def solar_rates():
    store = _state["store"]
    if request.method == "GET":
        if not _signed_in():
            return jsonify({"status": "error", "message": "Sign in first"}), 401
        return jsonify({"rates": store.rates()})
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin only"}), 403
    body = request.get_json(silent=True) or {}
    month = solar_ledger.validate_month(body.get("month"))
    if not month:
        return jsonify({"status": "error", "message": "Enter a valid month (YYYY-MM)"}), 400
    rate = solar_ledger.validate_rate(body.get("php_per_kwh"))
    if rate is None:
        return jsonify({"status": "error", "message": "Enter a rate between 0.01 and 200 PHP/kWh"}), 400
    note = str(body.get("note") or "").strip()[:solar_ledger.RATE_NOTE_MAX]
    store.save_rate(month, rate, note)
    return jsonify({"status": "success", "rate": {"month": month, "php_per_kwh": rate, "note": note}})


@bp.route("/api/solar/rates/<month>", methods=["DELETE"])
def delete_solar_rate(month):
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin only"}), 403
    clean = solar_ledger.validate_month(month)
    if not clean:
        return jsonify({"status": "error", "message": "Invalid month"}), 400
    if not _state["store"].delete_rate(clean):
        return jsonify({"status": "error", "message": "Not found"}), 404
    return jsonify({"status": "success"})


@bp.route("/api/solar/rates/sync", methods=["POST"])
def sync_solar_rates():
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin only"}), 403
    try:
        res = socoteco_rates.sync_rates(_state["store"])
    except socoteco_rates.SocotecoFetchError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 502
    return jsonify({"status": "success", **res})


@bp.route("/api/solar/cloud/sync", methods=["POST"])
def sync_solar_cloud():
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin only"}), 403
    try:
        res = sems_history.sync_cloud_history(_state["store"], _state.get("cloud"), full=True)
    except sems_history.CloudHistoryError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 502
    return jsonify({"status": "success", **res})


@bp.route("/api/solar/roi", methods=["GET", "POST"])
def solar_roi_settings():
    if not _signed_in():
        return jsonify({"status": "error", "message": "Sign in first"}), 401
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin only"}), 403
    store = _state["store"]
    if request.method == "GET":
        return jsonify({"config": solar_roi.load_roi_config(store)})
    clean, err = solar_roi.validate_roi_config(request.get_json(silent=True) or {})
    if err:
        return jsonify({"status": "error", "message": err}), 400
    saved = solar_roi.save_roi_config(store, clean)
    return jsonify({"status": "success", "config": saved})
