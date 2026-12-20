"""Plain-English solar & battery load advisor for the Home tab.

Uses 30-day unthrottled solar history (capturing 3-5 PM decline and cloud dips),
today's Open-Meteo irradiance forecast (when cached), and live inverter telemetry to
estimate whether extra household loads fit without starving battery charging.
"""
import math
import threading
import time
from datetime import datetime, timedelta
from statistics import median, pstdev

from solar_advisor import baseline as health_baseline, percentile
from solar_model import clear_sky_poa, expected_w, is_throttled

BATTERY_CAPACITY_WH, RESERVE_SOC, EVENING_TARGET_SOC = 30720.0, 21.0, 92.0  # 2x15.36 kWh, 21% floor
CHARGE_EFF, MAX_CHARGE_W, HISTORY_DAYS, CACHE_TTL_S, DEFAULT_FACTOR = 0.94, 5000.0, 30, 1800, 0.85

# Typical extra household loads (+W on top of current house load)
APPLIANCES = (
    {"id": "laundry", "label": "Laundry", "watts": 500, "range": "~400–600 W", "hours": 1.5, "note": "Washer cycle"},
    {"id": "ac_small", "label": "1 HP AC", "watts": 450, "range": "~350–550 W", "hours": 2.0, "note": "Inverter steady"},
    {"id": "ac_living", "label": "Living AC", "watts": 600, "range": "~450–700 W", "hours": 2.0, "note": "2.5 HP @ 40% eco (higher startup)"},
    {"id": "both_acs", "label": "Both ACs", "watts": 1150, "range": "~0.8–1.5 kW", "hours": 2.0, "note": "2.5 HP + 1 HP together"},
)

_cache_lock = threading.Lock()
_profile_cache = {}  # (store_id, day_iso) -> (ts, profile_dict)


def _num(val, default=0.0):
    try:
        return float(val) if val is not None else default
    except (TypeError, ValueError):
        return default


def _fmt_dur(hours):
    if hours is None or hours >= 48:
        return "> 48h"
    h, m = divmod(max(1, int(round(hours * 60))), 60)
    return f"~{h}h {m:02d}m" if h else f"~{m}m"


def _load_profile(store, now):
    """30-day empirical 30-min PV bins (unthrottled), today's weather, and clean baseline."""
    empty = {"bins": {}, "weather": None, "factor": DEFAULT_FACTOR, "history_days": 0}
    if store is None:
        return empty
    day_iso, now_mono = now.date().isoformat(), time.monotonic()
    key = (id(store), day_iso)
    with _cache_lock:
        hit = _profile_cache.get(key)
        if hit and now_mono - hit[0] < CACHE_TTL_S:
            return hit[1]
    try:
        rows = store.recent_samples((now.date() - timedelta(days=HISTORY_DAYS)).isoformat(), day_iso)
        weather = store.weather(day_iso)
        base = health_baseline(store.daily(), store.cleanings()).get("value") or DEFAULT_FACTOR
    except Exception:
        return empty
    grouped, seen_days = {}, set()
    for r in rows:
        pv = r.get("pv_w")
        if pv is not None and pv >= 0 and not is_throttled(r.get("soc"), r.get("batt_w")):
            seen_days.add(r["t"].date())
            grouped.setdefault(r["t"].hour * 2 + (r["t"].minute >= 30), []).append(float(pv))
    bins = {b: {"med": median(v), "p25": percentile(v, 0.25)} for b, v in grouped.items() if len(v) >= 4}
    prof = {"bins": bins, "weather": weather, "factor": max(0.45, min(1.05, float(base))), "history_days": len(seen_days)}
    with _cache_lock:
        _profile_cache.clear()
        _profile_cache[key] = (now_mono, prof)
    return prof


def _detect_fluctuation(store, now):
    """True when today's last ~90 minutes of unthrottled daytime PV show cloud swings."""
    try:
        rows = store.day_samples(now.date().isoformat()) if store else []
    except Exception:
        return False
    cutoff = now - timedelta(minutes=90)
    recent = [float(r["pv_w"]) for r in rows
              if cutoff <= r["t"] <= now and r.get("pv_w") is not None and not is_throttled(r.get("soc"), r.get("batt_w"))]
    if len(recent) < 4 or max(recent) < 600:
        return False
    hi, lo, avg = max(recent), min(recent), sum(recent) / len(recent)
    return ((hi - lo) / hi >= 0.35 and (hi - lo) >= 500) or (pstdev(recent) / max(avg, 1.0) >= 0.25)


def _remaining_curve(now, pv_now, throttled, profile):
    """Return 15-min slots [(dt_h, exp_w, low_w)] from now to 19:00, plus kWh totals and fade flag."""
    start_idx, end_idx = now.hour * 4 + now.minute // 15, 19 * 4
    if start_idx >= end_idx:
        return [], 0.0, 0.0, False
    bins, weather, factor = profile["bins"], profile["weather"], profile["factor"]
    gti_list, temp_list = (weather or {}).get("gti") or [], (weather or {}).get("temp") or []
    raw = []
    for idx in range(start_idx, end_idx):
        slot_dt = now.replace(hour=idx // 4, minute=(idx % 4) * 15, second=0, microsecond=0) + timedelta(minutes=7)
        has_w = idx < len(gti_list) and gti_list[idx] is not None
        if has_w:
            t_air = temp_list[idx] if idx < len(temp_list) else None
            model_w = max(0.0, expected_w(gti_list[idx], t_air) * factor)
        else:
            model_w = max(0.0, expected_w(clear_sky_poa(slot_dt), None) * 0.78)
        h = bins.get(idx // 2)
        if h and has_w:
            exp_w = 0.55 * h["med"] + 0.45 * model_w
            low_w = min(exp_w, 0.60 * h["p25"] + 0.40 * model_w * 0.75)
        elif h:
            exp_w, low_w = h["med"], min(h["med"], h["p25"])
        else:
            exp_w, low_w = model_w, model_w * 0.65
        raw.append((0.25 * ((15 - now.minute % 15) / 15.0 if idx == start_idx else 1.0), exp_w, low_w))

    base_now = raw[0][1] if raw else 0.0
    ratio = max(0.35, min(1.20, pv_now / base_now)) if (not throttled and base_now >= 400.0) else 1.0
    slots, exp_wh, low_wh, elapsed, n2_wh, n2_h = [], 0.0, 0.0, 0.0, 0.0, 0.0
    for dt_h, exp_w, low_w in raw:
        scale = 1.0 + (ratio - 1.0) * math.exp(-elapsed / 1.5)
        ew, lw = max(0.0, exp_w * scale), max(0.0, min(exp_w, low_w) * scale)
        slots.append((dt_h, ew, lw))
        exp_wh, low_wh = exp_wh + ew * dt_h, low_wh + lw * dt_h
        if elapsed < 2.0:
            n2_wh, n2_h = n2_wh + ew * dt_h, n2_h + dt_h
        elapsed += dt_h
    fading = (14 <= now.hour < 18) or (pv_now >= 600 and n2_h > 0 and (n2_wh / n2_h) < pv_now * 0.65)
    return slots, exp_wh / 1000.0, low_wh / 1000.0, fading


def _simulate(soc, base_load_w, slots, use_low=False, extra_w=0.0, extra_hours=0.0):
    """Simulate battery SOC across remaining solar slots with an optional extra load."""
    wh = max(0.0, min(BATTERY_CAPACITY_WH, (soc / 100.0) * BATTERY_CAPACITY_WH))
    min_wh, min_seen, elapsed, draw_wh = (RESERVE_SOC / 100.0) * BATTERY_CAPACITY_WH, wh, 0.0, 0.0
    for dt_h, exp_w, low_w in slots:
        active = extra_w if elapsed < extra_hours else 0.0
        net = (low_w if use_low else exp_w) - (base_load_w + active)
        if net >= 0:
            wh = min(BATTERY_CAPACITY_WH, wh + min(net, MAX_CHARGE_W) * CHARGE_EFF * dt_h)
        else:
            delta = min(max(0.0, wh - min_wh), abs(net) * dt_h)
            wh, draw_wh = wh - delta, draw_wh + (delta if active > 0 else 0.0)
        min_seen, elapsed = min(min_seen, wh), elapsed + dt_h
    return {"sunset_soc": round(wh / BATTERY_CAPACITY_WH * 100.0, 1),
            "min_soc": round(min_seen / BATTERY_CAPACITY_WH * 100.0, 1),
            "batt_draw_kwh": round(draw_wh / 1000.0, 2)}


def _runtime_from_soc(soc, drain_w, now):
    usable_wh = max(0.0, (soc - RESERVE_SOC) / 100.0 * BATTERY_CAPACITY_WH)
    if usable_wh <= 0:
        return 0.0, "At 21% reserve", None
    if drain_w <= 30:
        return 99.0, "> 48h", None
    hrs = usable_wh / drain_w
    until = (now + timedelta(hours=hrs)).strftime("%I:%M %p").lstrip("0") if hrs < 48 else None
    return hrs, _fmt_dur(hrs), until


def _rate_appliances(daytime, off_grid, soc, base_load_w, slots, base_sim, use_low, now):
    items = []
    for app in APPLIANCES:
        w, hrs = app["watts"], app["hours"]
        if daytime and not off_grid:
            sim = _simulate(soc, base_load_w, slots, use_low=use_low, extra_w=w, extra_hours=hrs)
            drop, early_dip = base_sim["sunset_soc"] - sim["sunset_soc"], (soc < 65 and sim["batt_draw_kwh"] >= 0.4)
            end_pct = round(sim["sunset_soc"])
            if sim["sunset_soc"] >= EVENING_TARGET_SOC and sim["min_soc"] >= 35 and drop <= 5 and not early_dip:
                status, impact = "good", f"Fits solar (~{end_pct}% by dusk)"
            elif sim["sunset_soc"] >= 65 and sim["min_soc"] >= 30:
                status = "caution"
                if early_dip:
                    impact = f"Draws ~{sim['batt_draw_kwh']:.1f} kWh now, refills to ~{end_pct}%"
                elif soc < EVENING_TARGET_SOC and drop > 3:
                    impact = f"Slows charge (~{end_pct}% vs {round(base_sim['sunset_soc'])}% by dusk)"
                elif sim["batt_draw_kwh"] >= 0.3:
                    impact = f"Uses ~{sim['batt_draw_kwh']:.1f} kWh battery (~{end_pct}% by dusk)"
                else:
                    impact = f"Est. ~{end_pct}% battery by dusk"
            else:
                status, impact = "avoid", f"Drains battery (~{end_pct}% by dusk)"
        else:
            est_h, dur_txt, until = _runtime_from_soc(soc, base_load_w + w, now)
            if soc <= RESERVE_SOC + 2:
                status = "avoid" if off_grid else "caution"
                impact = "Battery near 21% reserve" if off_grid else "Battery at reserve (draws from grid)"
            else:
                good_cond = (soc >= 80 and est_h >= 8) if off_grid else (soc >= 75 and est_h >= 6)
                caut_cond = (est_h >= 4) if off_grid else (soc >= 45 and est_h >= 3)
                status = "good" if good_cond else ("caution" if caut_cond else "avoid")
                impact = f"{dur_txt} left (until ~{until})" if until else f"{dur_txt} left"
        items.append({**app, "status": status, "impact": impact})
    return items


def build_load_advice(live, store=None, now=None):
    """Build a compact plain-English solar/battery forecast & load estimate dict."""
    if not live or live.get("soc") is None:
        return {"ready": False, "level": "loading", "headline": "Waiting for solar reading…", "detail": "", "loads": []}
    now = now or datetime.now()
    pv, load, batt_w = max(0.0, _num(live.get("pv"))), max(0.0, _num(live.get("load"))), _num(live.get("battery_w"))
    soc = max(0.0, min(100.0, _num(live.get("soc"))))
    grid_v = live.get("grid_v")
    off_grid = grid_v is not None and _num(grid_v, 230.0) < 150.0 and (pv + load > 50 or abs(batt_w) > 20)
    profile, fluctuating = _load_profile(store, now), _detect_fluctuation(store, now)
    slots, rem_kwh, rem_low_kwh, fading = _remaining_curve(now, pv, is_throttled(soc, batt_w), profile)
    daytime = rem_kwh >= 0.4
    use_low = fluctuating or (daytime and fading and soc < 85)
    base_sim = _simulate(soc, load, slots, use_low=use_low) if daytime else {"sunset_soc": soc, "min_soc": soc}
    loads = _rate_appliances(daytime, off_grid, soc, load, slots, base_sim, use_low, now)
    good = [x["label"] for x in loads if x["status"] == "good"]

    if off_grid:
        _, dur, until = _runtime_from_soc(soc, max(load - pv, 0.0) if daytime else load, now)
        level, headline = ("caution" if soc >= 55 else "low"), f"Off-grid / brownout — battery {round(soc)}%"
        detail = (f"Est. {dur} at current {load/1000:.1f} kW load (until ~{until}). Pace ACs and heavy loads." if until
                  else f"Running on solar + battery ({load/1000:.1f} kW). Pace heavy loads until grid returns.")
    elif daytime:
        need, fade_t = max(0, round(100 - soc)), (" (tapers 3–5 PM)" if now.hour < 17 else "")
        cloud_t = " Clouds are shifting — conservative estimate." if fluctuating else ""
        end_p = round(base_sim["sunset_soc"])
        if soc >= 96 and len(good) >= 2:
            level, headline = "good", ("Battery full — solar tapering soon" if fading else "Plenty of solar — battery full")
            detail = f"~{rem_kwh:.1f} kWh solar left today{fade_t}. Good window for laundry or AC before dusk.{cloud_t}"
        elif base_sim["sunset_soc"] >= EVENING_TARGET_SOC and good:
            level, headline = "good", f"Good time for {', '.join(good[:2])}"
            detail = f"~{rem_kwh:.1f} kWh solar left{fade_t}; battery still charging (+{need}% to full, est. ~{end_p}% by dusk).{cloud_t}"
        elif base_sim["sunset_soc"] >= 75:
            level, headline = "caution", ("Solar fading (3–5 PM) — watch battery charge" if fading else "Let battery charge first")
            detail = f"Battery still needs +{need}% with ~{rem_kwh:.1f} kWh solar left{fade_t} (est. ~{end_p}% at current load). Extra loads slow charging or use battery.{cloud_t}"
        else:
            level, headline = "low", "Save solar for battery charging"
            detail = f"Only ~{rem_kwh:.1f} kWh solar left{fade_t} and battery is {round(soc)}% (est. ~{end_p}% by dusk). Heavy loads drain battery early.{cloud_t}"
    else:
        est_h, dur, until = _runtime_from_soc(soc, load, now)
        if soc <= RESERVE_SOC + 2:
            level, headline, detail = "low", "Battery at 21% reserve — on grid", f"Extra loads draw from the grid until morning sun (~{load/1000:.1f} kW current load)."
        elif est_h >= 6 and soc >= 65:
            level, headline = "good", f"On battery — {dur} est. at current load"
            detail = f"Est. until ~{until} (21% reserve) at ~{load/1000:.1f} kW. Shifts as ACs or loads cycle." if until else "Minimal battery drain right now."
        else:
            level, headline = ("caution" if est_h >= 3 else "low"), f"Pace heavy loads — {dur} est. left"
            detail = f"Est. until ~{until} (21% reserve) at ~{load/1000:.1f} kW. Adding both ACs shortens runtime." if until else "Battery is getting low."
    return {"ready": True, "level": level, "headline": headline, "detail": detail.strip(),
            "daytime": daytime, "off_grid": off_grid, "fading": fading, "fluctuating": fluctuating,
            "remaining_kwh": round(rem_kwh, 1), "remaining_low_kwh": round(rem_low_kwh, 1),
            "sunset_soc_est": round(base_sim["sunset_soc"]), "history_days": profile["history_days"], "loads": loads}
