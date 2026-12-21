"""James Watt charge rules: strict trigger, no resume, stale-data stop, window stop."""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import jw_charge as jc  # noqa: E402

BASE = {
    "auto_charge_enabled": True, "auto_charge_soc": 70, "target_soc": 75, "target_v": 28.5,
    "auto_charge_start": "08:00", "auto_charge_end": "16:00",
}
NOON = datetime(2026, 12, 21, 12, 0)
EVENING = datetime(2026, 12, 21, 17, 0)


def st(**kw):
    return {**BASE, **kw}


def test_starts_only_at_or_below_trigger():
    assert jc.decide(st(), 26.4, 70, False, NOON)[0] == jc.START
    assert jc.decide(st(), 26.4, 71, False, NOON)[0] is None


def test_no_resume_after_restart_above_trigger():
    # Was charging before a restart, SOC 72% (between trigger 70 and target 75): stay OFF.
    s = st(_resume_pending=True, auto_started=False, is_charging=False)
    assert jc.decide(s, 26.6, 72, False, NOON)[0] is None


def test_never_starts_outside_window_or_with_stale_data():
    assert jc.decide(st(), 26.4, 50, False, EVENING)[0] is None
    assert jc.decide(st(), 26.4, 50, False, NOON, fresh=False)[0] is None


def test_stops_at_target_soc_and_voltage():
    assert jc.decide(st(auto_started=True), 27.0, 75, True, NOON)[0] == jc.STOP_SOC
    assert jc.decide(st(auto_started=True), 28.5, 74, True, NOON)[0] == jc.STOP_VOLTAGE


def test_stale_or_zero_telemetry_stops_running_charge():
    assert jc.decide(st(auto_started=True), 27.0, 60, True, NOON, fresh=False)[0] == jc.STOP_STALE
    assert jc.decide(st(), 0, 0, True, NOON)[0] == jc.STOP_STALE
    assert jc.decide(st(), 27.0, 0, True, NOON)[0] == jc.STOP_STALE


def test_window_end_stops_auto_and_in_window_manual_charges():
    assert jc.decide(st(auto_started=True), 27.0, 60, True, EVENING)[0] == jc.STOP_WINDOW
    assert jc.decide(st(started_in_window=True), 27.0, 60, True, EVENING)[0] == jc.STOP_WINDOW
    # Manual charge started after hours keeps going until SOC/voltage/stale stop.
    assert jc.decide(st(started_in_window=False), 27.0, 60, True, EVENING)[0] is None


def test_locked_day_blocks_auto_start():
    s = st(auto_hold_date="2026-12-21")
    assert jc.decide(s, 26.4, 50, False, NOON)[0] is None
