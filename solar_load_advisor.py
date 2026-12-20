"""Plain-English solar & battery load advisor for the Home tab (daytime solar + nighttime 6 AM budget)."""
import math, threading, time
from datetime import datetime, timedelta
from statistics import median, pstdev
from solar_advisor import baseline as health_baseline, percentile
from solar_model import clear_sky_poa, expected_w, is_throttled

BATTERY_CAPACITY_WH, RESERVE_SOC, EVENING_TARGET_SOC = 30720.0, 21.0, 92.0  # 2x15.36 kWh, 21% floor
CHARGE_EFF, MAX_CHARGE_W, HISTORY_DAYS, CACHE_TTL_S, DEFAULT_FACTOR = 0.94, 5000.0, 30, 1800, 0.85

DAY_APPLIANCES = (
    {"id": "laundry", "label": "Laundry", "watts": 500, "range": "~400–600 W", "hours": 1.5, "note": "Washer cycle"},
    {"id": "ac_small", "label": "1 HP AC", "watts": 450, "range": "~350–550 W", "hours": 2.0, "note": "Inverter steady"},
    {"id": "ac_living", "label": "Living AC", "watts": 600, "range": "~450–700 W", "hours": 2.0, "note": "2.5 HP @ 40% eco (higher startup)"},
    {"id": "both_acs", "label": "Both ACs", "watts": 1150, "range": "~0.8–1.5 kW", "hours": 2.0, "note": "2.5 HP + 1 HP together"},
)
NIGHT_APPLIANCES = (
    {"id": "ac_1hp", "label": "1 HP AC", "watts": 450, "range": "~350–550 W", "note": "1× 1 HP inverter (weekday night)"},
    {"id": "ac_2x1hp", "label": "2× 1 HP ACs", "watts": 900, "range": "~700–1.1 kW", "note": "Both 1 HP ACs (from ~9 PM)"},
    {"id": "ac_075hp", "label": "0.75 HP AC", "watts": 650, "range": "~550–750 W", "note": "Non-inverter (~1 AM–6 AM)"},
    {"id": "ac_living", "label": "Living AC", "watts": 600, "range": "~450–700 W", "note": "2.5 HP @ 40% eco (if 1 AM AC is off)"},
)
APPLIANCES = DAY_APPLIANCES
_cache_lock, _profile_cache = threading.Lock(), {}


def _num(val, default=0.0):
    try: return float(val) if val is not None else default
    except (TypeError, ValueError): return default

def _fmt_dur(hours):
    if hours is None or hours >= 48: return "> 48h"
    h, m = divmod(max(1, int(round(hours * 60))), 60)
    return f"~{h}h {m:02d}m" if h else f"~{m}m"

def _fmt_watts(w):
    v = abs(round(w / 10.0) * 10)
    return f"{v / 1000:.1f} kW" if v >= 1000 else f"{int(v)} W"

def _hours_to_6am(now):
    target = now.replace(hour=6, minute=0, second=0, microsecond=0) + timedelta(days=int(now.hour >= 6))
    return max(0.25, (target - now).total_seconds() / 3600.0)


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
    if not (6 <= now.hour < 18 or pv_now >= 100.0) or start_idx >= end_idx:
        return [], 0.0, 0.0, False
    bins, weather, factor = profile["bins"], profile["weather"], profile["factor"]
    gti_list, temp_list = (weather or {}).get("gti") or [], (weather or {}).get("temp") or []
    raw = []
    for idx in range(start_idx, end_idx):
        slot_dt = now.replace(hour=idx // 4, minute=(idx % 4) * 15, second=0, microsecond=0) + timedelta(minutes=7)
        has_w = idx < len(gti_list) and gti_list[idx] is not None
        model_w = max(0.0, expected_w(gti_list[idx], temp_list[idx] if idx < len(temp_list) else None) * factor
                      if has_w else expected_w(clear_sky_poa(slot_dt), None) * 0.78)
        h = bins.get(idx // 2)
        if h and has_w:
            exp_w, low_w = 0.55 * h["med"] + 0.45 * model_w, 0.60 * h["p25"] + 0.40 * model_w * 0.75
        elif h:
            exp_w, low_w = h["med"], h["p25"]
        else:
            exp_w, low_w = model_w, model_w * 0.65
        raw.append((0.25 * ((15 - now.minute % 15) / 15.0 if idx == start_idx else 1.0), exp_w, min(exp_w, low_w)))

    base_now = raw[0][1] if raw else 0.0
    ratio = max(0.35, min(1.20, pv_now / base_now)) if (not throttled and base_now >= 400.0) else 1.0
    slots, exp_wh, low_wh, elapsed, n2_wh, n2_h = [], 0.0, 0.0, 0.0, 0.0, 0.0
    for dt_h, exp_w, low_w in raw:
        scale = 1.0 + (ratio - 1.0) * math.exp(-elapsed / 1.5)
        ew, lw = max(0.0, exp_w * scale), max(0.0, min(exp_w, low_w) * scale)
        slots.append((dt_h, ew, lw))
        exp_wh, low_wh = exp_wh + ew * dt_h, low_wh + lw * dt_h
        if elapsed < 2.0: n2_wh, n2_h = n2_wh + ew * dt_h, n2_h + dt_h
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
    if usable_wh <= 0: return 0.0, "At 21% reserve", None
    if drain_w <= 30: return 99.0, "> 48h", None
    hrs = usable_wh / drain_w
    until = (now + timedelta(hours=hrs)).strftime("%I:%M %p").lstrip("0") if hrs < 48 else None
    return hrs, _fmt_dur(hrs), until


def _rate_day_loads(soc, base_load_w, slots, base_sim, use_low):
    items = []
    for app in DAY_APPLIANCES:
        sim = _simulate(soc, base_load_w, slots, use_low=use_low, extra_w=app["watts"], extra_hours=app["hours"])
        drop, early_dip, end_pct = base_sim["sunset_soc"] - sim["sunset_soc"], (soc < 65 and sim["batt_draw_kwh"] >= 0.4), round(sim["sunset_soc"])
        if sim["sunset_soc"] >= EVENING_TARGET_SOC and sim["min_soc"] >= 35 and drop <= 5 and not early_dip:
            status, impact = "good", f"Fits solar (~{end_pct}% by dusk)"
        elif sim["sunset_soc"] >= 65 and sim["min_soc"] >= 30:
            status = "caution"
            if early_dip:
                impact = f"Draws ~{sim['batt_draw_kwh']:.1f} kWh now, refills to ~{end_pct}%"
            elif soc < EVENING_TARGET_SOC and drop > 3:
                impact = f"Slows charge (~{end_pct}% vs {round(base_sim['sunset_soc'])}% by dusk)"
            else:
                impact = (f"Uses ~{sim['batt_draw_kwh']:.1f} kWh battery (~{end_pct}% by dusk)"
                          if sim["batt_draw_kwh"] >= 0.3 else f"Est. ~{end_pct}% battery by dusk")
        else:
            status, impact = "avoid", f"Drains battery (~{end_pct}% by dusk)"
        items.append({**app, "status": status, "impact": impact})
    return items

def _rate_night_loads(off_grid, soc, base_load_w, excess_w, hrs_6am, now):
    items = []
    for app in NIGHT_APPLIANCES:
        w = app["watts"]
        est_h, dur_txt, until = _runtime_from_soc(soc, base_load_w + w, now)
        if soc <= RESERVE_SOC + 2:
            status, impact = ("avoid", "Battery near 21% reserve") if off_grid else ("caution", "Battery at reserve (draws from grid)")
        elif excess_w >= w and (not off_grid or (soc >= 80 and est_h >= 6)):
            status, impact = "good", f"Fits till 6 AM ({dur_txt} total)"
        elif est_h >= hrs_6am * 0.75:
            status, impact = "caution", (f"{dur_txt} left (until ~{until}, short of 6 AM)" if until else f"{dur_txt} left")
        else:
            status, impact = "avoid", (f"{dur_txt} left (until ~{until})" if until else f"{dur_txt} left")
        items.append({**app, "status": status, "impact": impact})
    return items

def build_load_advice(live, store=None, now=None):
    """Build a compact plain-English solar/battery forecast & load estimate dict."""
    if not live or live.get("soc") is None:
        return {"ready": False, "level": "loading", "headline": "Waiting for solar reading…", "detail": "", "loads": []}
    now = now or datetime.now()
    pv, load, batt_w = max(0.0, _num(live.get("pv"))), max(0.0, _num(live.get("load"))), _num(live.get("battery_w"))
    soc, grid_v = max(0.0, min(100.0, _num(live.get("soc")))), live.get("grid_v")
    off_grid = grid_v is not None and _num(grid_v, 230.0) < 150.0 and (pv + load > 50 or abs(batt_w) > 20)
    profile, fluctuating = _load_profile(store, now), _detect_fluctuation(store, now)
    slots, rem_kwh, rem_low_kwh, fading = _remaining_curve(now, pv, is_throttled(soc, batt_w), profile)
    daytime = rem_kwh >= 0.4
    use_low = fluctuating or (daytime and fading and soc < 85)
    base_sim = _simulate(soc, load, slots, use_low=use_low) if daytime else {"sunset_soc": soc, "min_soc": soc}
    hrs_6am = None if daytime else _hours_to_6am(now)
    excess_w = None if daytime else round(max(0.0, (soc - RESERVE_SOC) / 100.0 * BATTERY_CAPACITY_WH) / hrs_6am - load)
    loads = (_rate_day_loads(soc, load, slots, base_sim, use_low) if (daytime and not off_grid)
             else _rate_night_loads(off_grid, soc, load, excess_w if excess_w is not None else -load, hrs_6am or 6.0, now))
    good = [x["label"] for x in loads if x["status"] == "good"]

    if off_grid:
        _, dur, until = _runtime_from_soc(soc, max(load - pv, 0.0) if daytime else load, now)
        level, headline = ("caution" if soc >= 55 else "low"), f"Off-grid / brownout — battery {round(soc)}%"
        detail = (f"Est. {dur} at current {load/1000:.1f} kW load (until ~{until}). Pace ACs and heavy loads." if until
                  else f"Running on solar + battery ({load/1000:.1f} kW). Pace heavy loads until grid returns.")
    elif daytime:
        need, fade_t, end_p = max(0, round(100 - soc)), (" (tapers 3–5 PM)" if now.hour < 17 else ""), round(base_sim["sunset_soc"])
        cloud_t = " Clouds are shifting — conservative estimate." if fluctuating else ""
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
        until_t = f", until ~{until}" if until else ""
        if soc <= RESERVE_SOC + 2:
            level, headline, detail = "low", "Battery at 21% reserve — on grid", f"No battery headroom until morning sun. Extra loads draw from the grid (~{load/1000:.1f} kW now)."
        elif excess_w >= 350:
            fit_t = f" Can add {', '.join(good[:3])}." if good else ""
            level, headline = "good", f"~{_fmt_watts(excess_w)} spare until 6 AM (est.)"
            detail = f"Battery {round(soc)}% ({dur} at current {load/1000:.1f} kW{until_t}). ~{_fmt_watts(excess_w)} excess before 21% at 6 AM.{fit_t}"
        elif excess_w >= 0:
            level, headline = "caution", f"~{_fmt_watts(excess_w)} spare until 6 AM — tight budget"
            detail = f"Current {load/1000:.1f} kW load makes 6 AM ({dur}{until_t}), with little room for another AC."
        else:
            level, headline = ("caution" if est_h >= hrs_6am * 0.65 else "low"), f"~{_fmt_watts(excess_w)} over 6 AM budget — pace loads"
            detail = (f"At current {load/1000:.1f} kW, battery hits 21% around ~{until} ({dur} left). Trim ~{_fmt_watts(excess_w)} to last until 6 AM." if until
                      else f"Battery is low ({round(soc)}%). Avoid adding another AC until morning sun.")
    return {"ready": True, "level": level, "headline": headline, "detail": detail.strip(),
            "daytime": daytime, "off_grid": off_grid, "fading": fading, "fluctuating": fluctuating,
            "remaining_kwh": round(rem_kwh, 1), "remaining_low_kwh": round(rem_low_kwh, 1),
            "sunset_soc_est": round(base_sim["sunset_soc"]), "night_excess_w": excess_w,
            "hours_to_6am": None if hrs_6am is None else round(hrs_6am, 1),
            "history_days": profile["history_days"], "loads": loads}
