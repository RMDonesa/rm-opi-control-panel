"""How much the panels could give right now while a full battery holds them back.

The inverter throttles by pushing panel voltage above its best point, so one voltage and current
reading places us on the panel's I-V curve and the curve gives its peak. Close to the peak that is
accurate; far from it, it depends on cell temperature, so weather gets more weight there.
Method, calibration and measured error: docs/superpowers/specs/2026-12-30-solar-available-design.md
"""
import math

from solar_model import DEFAULT_AIR_C, clear_sky_poa, expected_w, is_throttled

PANELS_IN_SERIES, STRINGS = 7, 2
CELLS, ISC, VOC = 66, 16.12, 49.30          # TWMNH-66HD625
VOC_TEMP = -0.0025                          # per deg C
# Fitted on 13-30 Dec 2026, on the minutes after a clear-sky reading when throttling began.
CELL_RISE, IDEALITY, RS, VOC_SHIFT = 25.0, 1.2, 0.1, -1.0
INVERTER_W = 8000
CEILING = 1.05                              # share of a cloudless sky's output never exceeded
MIN_SUN_W = 800                             # clear-sky output below this: too low to estimate
DRAWING_W = 300                             # battery or grid helping this much = panels already at their limit


def _curve(photo_a, air_c):
    cell = air_c + CELL_RISE * photo_a / ISC
    vt = CELLS * IDEALITY * 8.617e-5 * (cell + 273.15)
    voc = (VOC + VOC_SHIFT) * (1 + VOC_TEMP * (cell - 25))
    return vt, ISC / (math.exp(voc / vt) - 1)


def _volts(amps, photo_a, curve):
    vt, leak = curve
    return vt * math.log(max(1e-9, (photo_a - amps) / leak + 1)) - amps * RS


def curve_peak_w(volts, amps, air_c):
    """Array watts at the best point of the I-V curve through this (string volts, total amps) reading."""
    v, i = volts / PANELS_IN_SERIES, amps / STRINGS
    lo, hi = i, 25.0
    for _ in range(30):                     # more sunlight = more volts at the same amps
        mid = (lo + hi) / 2
        if _volts(i, mid, _curve(mid, air_c)) < v:
            lo = mid
        else:
            hi = mid
    photo, curve = hi, _curve(hi, air_c)
    lo, hi = photo * 0.7, photo
    for _ in range(28):
        a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if a * _volts(a, photo, curve) < b * _volts(b, photo, curve):
            lo = a
        else:
            hi = b
    return lo * _volts(lo, photo, curve) * PANELS_IN_SERIES * STRINGS


def _at(values, t):
    i = t.hour * 4 + t.minute // 15
    return values[i] if values and i < len(values) else None


def estimate(t, pv_w, soc, batt_w, grid_w=0, volts=None, amps=None, weather=None):
    """{'w', 'low', 'high', 'basis'} while throttled, else None (then the output shown is the limit)."""
    if pv_w is None or not is_throttled(soc, batt_w):
        return None
    if (batt_w or 0) < -DRAWING_W or (grid_w or 0) > DRAWING_W:
        return None
    weather = weather or {}
    air = _at(weather.get("temp"), t)
    air = DEFAULT_AIR_C if air is None else air
    clear = expected_w(clear_sky_poa(t), air)
    if clear < MIN_SUN_W:
        return None
    ceiling = max(pv_w, min(CEILING * clear, INVERTER_W))
    gti = _at(weather.get("gti"), t)
    by_weather = None if gti is None else min(ceiling, expected_w(gti, air))

    by_curve = None
    # Cloud data can report one string only; then volts x amps does not match the power.
    if volts and amps and amps > 0.5 and abs(volts * amps - pv_w) <= 0.15 * max(pv_w, 200):
        by_curve = max(pv_w, min(ceiling, curve_peak_w(volts, amps, air)))

    if by_curve is None and by_weather is None:
        return None
    if by_curve is None:
        w, trust, basis = by_weather, 0.0, "weather"
    else:
        trust = min(1.0, max(0.25, (pv_w / by_curve - 0.2) / 0.6))
        w = by_curve if by_weather is None else trust * by_curve + (1 - trust) * by_weather
        basis = "curve" if by_weather is None else "both"
    w = max(pv_w, w)
    doubt = 1 - trust
    return {"w": round(w), "low": round(max(pv_w, w * (0.94 - 0.14 * doubt))),
            "high": round(max(pv_w, min(ceiling, w * (1.06 + 0.24 * doubt)))), "basis": basis}


def for_live(live, store, now):
    """Estimate for the /solar/live payload, with the watts still free above the house load."""
    try:
        weather = store.weather(now.date().isoformat()) if store else None
    except Exception:
        weather = None
    out = estimate(now, live.get("pv"), live.get("soc"), live.get("battery_w"), live.get("grid"),
                   live.get("pv1_v"), live.get("pv1_c"), weather)
    if out:
        used = live.get("load") or 0
        out["spare"], out["spare_low"] = (round(max(0, out[k] - used)) for k in ("w", "low"))
    return out


def for_sample(sample, weather):
    """Watts for one stored 5-minute sample, or None."""
    out = estimate(sample["t"], sample.get("pv_w"), sample.get("soc"), sample.get("batt_w"), sample.get("grid_w"),
                   sample.get("m1_v"), sample.get("m1_a"), weather)
    return out and out["w"]
