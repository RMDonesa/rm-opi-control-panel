"""Turn one day of 5-minute samples into the permanent daily row."""
from datetime import time as clock
from statistics import median, pstdev

from solar_model import clear_sky_poa, expected_w, is_throttled

WINDOW = (clock(9, 30), clock(13, 30))
STEADY = 0.05            # neighbours within 5 % = no cloud passing
MIN_CLEAR_SAMPLES = 6
MAX_SPREAD = 0.05
MIN_RATIO_W = 1500       # below this, MPPT shares are too noisy to compare
GRID_V, GRID_HZ = (207, 253), (59.4, 60.6)


def _present(samples, key):
    return [s[key] for s in samples if s.get(key) is not None]


def energy_kwh(samples):
    total = 0.0
    for a, b in zip(samples, samples[1:]):
        secs = (b["t"] - a["t"]).total_seconds()
        if 0 < secs <= 900:
            total += (a["pv_w"] + b["pv_w"]) / 2 * secs / 3.6e6
    return total


def energy_flows(samples):
    """Zero-export self-consumed and grid-imported kWh from 5-min samples (load_w - max(0, grid_w)).
    Returns (None, None) when no samples have both load_w and grid_w."""
    pts = [s for s in samples if s.get("load_w") is not None and s.get("grid_w") is not None]
    if not pts:
        return None, None
    self_kwh, grid_kwh = 0.0, 0.0
    for a, b in zip(pts, pts[1:]):
        secs = (b["t"] - a["t"]).total_seconds()
        if 0 < secs <= 900:
            imp_a, imp_b = max(0.0, float(a["grid_w"])), max(0.0, float(b["grid_w"]))
            self_a, self_b = max(0.0, float(a["load_w"]) - imp_a), max(0.0, float(b["load_w"]) - imp_b)
            self_kwh += (self_a + self_b) / 2 * secs / 3.6e6
            grid_kwh += (imp_a + imp_b) / 2 * secs / 3.6e6
    return round(self_kwh, 2), round(grid_kwh, 2)


def clear_index(samples, air):
    """(index, sample count) for steady, unthrottled sun; index is None on a cloudy day."""
    scores = []
    for prev, s, nxt in zip(samples, samples[1:], samples[2:]):
        pv = s["pv_w"]
        if not WINDOW[0] <= s["t"].time() <= WINDOW[1] or pv <= 0 or is_throttled(s["soc"], s["batt_w"]):
            continue
        if max((nxt["t"] - s["t"]).total_seconds(), (s["t"] - prev["t"]).total_seconds()) > 900:
            continue
        if max(abs(prev["pv_w"] - pv), abs(nxt["pv_w"] - pv)) > STEADY * pv:
            continue
        score = pv / expected_w(clear_sky_poa(s["t"]), air(s["t"]))
        if 0.5 < score < 1.3:    # lower is heavy overcast (or a fault, caught by the string check)
            scores.append(score)
    if len(scores) < MIN_CLEAR_SAMPLES or pstdev(scores) > MAX_SPREAD * median(scores):
        return None, len(scores)
    return round(median(scores), 4), len(scores)


def _shares(samples, a, b, floor):
    rows = [(s[a], s[b]) for s in samples if s.get(a) is not None and s.get(b) is not None
            and s["pv_w"] >= MIN_RATIO_W and not is_throttled(s["soc"], s["batt_w"])]
    rows = [x / (x + y) for x, y in rows if x + y > floor]
    return round(median(rows), 4) if len(rows) >= MIN_CLEAR_SAMPLES else None


def _outside(values, limits):
    return sum(not limits[0] <= v <= limits[1] for v in values)


def summarise_day(date, samples, weather=None):
    """samples: dicts with datetime `t`, oldest first. weather: {'temp': [96], 'gti': [96], 'rain', 'cloud'}."""
    weather = weather or {}
    temps, gti = weather.get("temp") or [], weather.get("gti") or []

    def air(t):
        i = t.hour * 4 + t.minute // 15
        return temps[i] if i < len(temps) else None

    index, count = clear_index(samples, air)
    peak = max(samples, key=lambda s: s["pv_w"])
    counter = _present(samples[-1:], "e_day")
    kwh = counter[0] if counter and counter[0] > 0 else energy_kwh(samples)
    expected = [expected_w(g, t) / 4000 for g, t in zip(gti, temps) if g is not None]
    errors = 0
    for bits in _present(samples, "errors"):
        errors |= bits
    self_kwh, grid_import_kwh = energy_flows(samples)
    daytime = [s for s in samples if 8 <= s["t"].hour < 16]
    return {
        "date": date, "kwh": round(kwh, 2), "peak_w": round(peak["pv_w"]), "peak_at": peak["t"].strftime("%H:%M"),
        "expected_kwh": round(sum(expected), 2) if len(expected) >= 90 else None,
        "clear_index": index, "clear_samples": count,
        "m1_share": _shares(samples, "m1_w", "m2_w", 500), "s1_share": _shares(samples, "s1_a", "s2_a", 2),
        "throttled_min": 5 * sum(is_throttled(s["soc"], s["batt_w"]) for s in daytime),
        "rain_mm": weather.get("rain"), "cloud_pct": weather.get("cloud"),
        "inv_temp_max": max(_present(samples, "inv_temp"), default=None),
        "bms_temp_max": max(_present(samples, "bms_temp"), default=None),
        "vac_min": min(_present(samples, "vac"), default=None), "vac_max": max(_present(samples, "vac"), default=None),
        "grid_bad_min": 5 * (_outside(_present(samples, "vac"), GRID_V) + _outside(_present(samples, "freq"), GRID_HZ)),
        "errors": errors, "soh": min(_present(samples, "soh"), default=None), "samples": len(samples),
        "self_kwh": self_kwh, "grid_import_kwh": grid_import_kwh,
    }
