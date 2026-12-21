"""James Watt auto-charge decision logic.

Pure functions only (no GPIO, no file I/O) so the rules can be tested off the Pi.
app.py reads the relay, calls decide(), then switches the relay.

Rules, checked in this order:
  1. Relay ON  -> stop when BMS data is stale or missing (can't see SOC = don't charge),
                  stop at max voltage (locks auto-charge for today),
                  stop at target SOC,
                  stop when the auto window ends (auto charges, and manual charges
                  started inside the window).
  2. Relay OFF -> start only when auto-charge is on, now is inside the window,
                  today is not locked, and SOC <= trigger SOC.
                  There is no "resume after restart": a restart turns the relay OFF
                  and the same strict trigger decides again.
"""
from datetime import datetime, time as dtime

TELEMETRY_MAX_AGE = 300  # seconds; older BMS data is never used to switch the relay

STOP_VOLTAGE = "stop_voltage"
STOP_SOC = "stop_soc"
STOP_WINDOW = "stop_window"
STOP_STALE = "stop_stale"
START = "start"
STOP_ACTIONS = (STOP_STALE, STOP_VOLTAGE, STOP_SOC, STOP_WINDOW)
START_ACTIONS = (START,)


def parse_hhmm(value, default):
    """'09:00' -> time(9, 0). Bad or empty values fall back to default."""
    for v in (value, default):
        try:
            return datetime.strptime(str(v).strip(), "%H:%M").time()
        except (ValueError, TypeError):
            continue
    return dtime(0, 0)


def in_window(now_t, start_t, end_t):
    """Inclusive window check. Supports windows that cross midnight (22:00-05:00)."""
    if start_t <= end_t:
        return start_t <= now_t <= end_t
    return now_t >= start_t or now_t <= end_t


def _num(state, key, default):
    try:
        return float(state.get(key, default))
    except (ValueError, TypeError):
        return float(default)


def is_locked_today(state, today_str):
    """Auto-charge is paused for today after a max-voltage cutoff, a finished
    timer, or a manual stop."""
    return today_str in (state.get("voltage_cutoff_date"), state.get("auto_hold_date"))


def window_open(state, now):
    """True when now is inside the auto-charge window."""
    return in_window(
        now.time(),
        parse_hhmm(state.get("auto_charge_start"), "09:00"),
        parse_hhmm(state.get("auto_charge_end"), "15:00"),
    )


def decide(state, v, soc, relay_on, now, fresh=True):
    """Return (action, reason). action is one of the constants above or None.
    fresh: BMS telemetry is recent (see TELEMETRY_MAX_AGE)."""
    today = now.strftime("%Y-%m-%d")
    target_soc = _num(state, "target_soc", 85)
    target_v = _num(state, "target_v", 28.5)
    trigger_soc = _num(state, "auto_charge_soc", 50)
    auto_on = bool(state.get("auto_charge_enabled"))
    window_ok = window_open(state, now)

    if relay_on:
        if not fresh or v <= 0 or soc <= 0:
            return STOP_STALE, f"no fresh BMS data (last {v}V / {soc}%), charging blind is not allowed"
        if v >= target_v:
            return STOP_VOLTAGE, f"max voltage {v}V >= {target_v}V at {soc}% SOC"
        if soc >= target_soc:
            return STOP_SOC, f"target SOC {soc}% >= {target_soc:g}% at {v}V"
        window_charge = state.get("auto_started") or state.get("started_in_window")
        if auto_on and window_charge and not window_ok:
            return STOP_WINDOW, f"auto window ended ({state.get('auto_charge_end')})"
        return None, ""

    if not fresh or not auto_on or not window_ok or soc <= 0:
        return None, ""
    if is_locked_today(state, today):
        return None, ""
    if soc <= trigger_soc:
        return START, f"SOC {soc}% <= trigger {trigger_soc:g}%"
    return None, ""
