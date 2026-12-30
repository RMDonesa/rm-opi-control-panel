"""Plain-English solar & battery load advisor for the Home tab (daytime solar + nighttime 6 AM budget)."""
import math, threading, time
from datetime import datetime, timedelta
from statistics import median, pstdev
from solar_advisor import baseline as health_baseline, percentile
from solar_model import clear_sky_poa, expected_w, is_throttled
from solar_weather import forecast_note

BATTERY_CAPACITY_WH, RESERVE_SOC, EVENING_TARGET_SOC, FULL_SOC = 30720.0, 21.0, 92.0, 96.0  # 2x15.36 kWh; 96-100% float band
CHARGE_EFF, MAX_CHARGE_W, HISTORY_DAYS, CACHE_TTL_S, DEFAULT_FACTOR = 0.94, 5000.0, 30, 1800, 0.85

DAY_APPLIANCES = (
    {"id": "laundry", "label": "Laundry", "watts": 500, "range": "~400–600 W", "hours": 1.5, "note": "Washing machine"},
    {"id": "ac_small", "label": "1 HP AC", "watts": 450, "range": "~350–550 W", "hours": 2.0, "note": "Bedroom AC"},
    {"id": "ac_living", "label": "Living AC", "watts": 600, "range": "~450–700 W", "hours": 2.0, "note": "Living room AC (starts high, then settles)"},
    {"id": "both_acs", "label": "Both ACs", "watts": 1150, "range": "~0.8–1.5 kW", "hours": 2.0, "note": "Living room + bedroom AC together"},
)
NIGHT_APPLIANCES = (
    {"id": "ac_1hp", "label": "1 HP AC", "watts": 450, "range": "~350–550 W", "note": "Bedroom AC (1 unit)"},
    {"id": "ac_2x1hp", "label": "2× 1 HP ACs", "watts": 900, "range": "~700–1.1 kW", "note": "Both bedroom ACs (from ~9 PM)"},
    {"id": "ac_075hp", "label": "0.75 HP AC", "watts": 650, "range": "~550–750 W", "note": "Small bedroom AC (usually 1 AM–6 AM)"},
    {"id": "ac_living", "label": "Living AC", "watts": 600, "range": "~450–700 W", "note": "Living room AC (on low / eco mode)"},
)
APPLIANCES = DAY_APPLIANCES
_cache_lock, _profile_cache, _signals_cache = threading.Lock(), {}, {}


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
        due = hit and now_mono - hit[0] >= CACHE_TTL_S
        if due:  # hand out the old one; only this caller starts the rebuild (~0.8 s on the Pi)
            _profile_cache[key] = (now_mono, hit[1])
    if due:
        threading.Thread(target=_build_profile, args=(store, now, key), daemon=True).start()
    return hit[1] if hit else _build_profile(store, now, key) or empty

def _build_profile(store, now, key):
    """Read 30 days and save the profile under `key`; None when the store cannot be read."""
    day_iso = key[1]
    try:
        rows = store.recent_samples((now.date() - timedelta(days=HISTORY_DAYS)).isoformat(), day_iso)
        weather = store.weather(day_iso)
        base = health_baseline(store.daily(), store.cleanings()).get("value") or DEFAULT_FACTOR
    except Exception:
        return None
    grouped, total_by_bin, seen_days = {}, {}, set()
    for r in rows:
        pv = r.get("pv_w")
        if pv is None or pv < 0:
            continue
        b = r["t"].hour * 2 + (r["t"].minute >= 30)
        total_by_bin[b] = total_by_bin.get(b, 0) + 1
        if not is_throttled(r.get("soc"), r.get("batt_w")):
            seen_days.add(r["t"].date())
            grouped.setdefault(b, []).append(float(pv))
    bins = {b: {"med": median(v), "p25": percentile(v, 0.25), "unthr": len(v) / max(1, total_by_bin[b])}
            for b, v in grouped.items() if len(v) >= 4}
    prof = {"bins": bins, "weather": weather, "factor": max(0.45, min(1.05, float(base))), "history_days": len(seen_days)}
    with _cache_lock:
        _profile_cache.clear()
        _profile_cache[key] = (time.monotonic(), prof)
    return prof

def _slot_model_w(slot_dt, weather, factor):
    idx = slot_dt.hour * 4 + slot_dt.minute // 15
    gti_list, temp_list = (weather or {}).get("gti") or [], (weather or {}).get("temp") or []
    has_w = idx < len(gti_list) and gti_list[idx] is not None
    w = (expected_w(gti_list[idx], temp_list[idx] if idx < len(temp_list) else None) * factor
         if has_w else expected_w(clear_sky_poa(slot_dt), None) * 0.78)
    return max(0.0, w), has_w

def _today_signals(store, now, profile):
    """Return (fluctuating, throttled_cap) from today's unthrottled daytime samples."""
    key = (id(store), getattr(store, "sample_writes", 0), now.strftime("%Y-%m-%d %H:%M"))  # samples come every 5 min, pages ask every 4 s
    hit = _signals_cache.get("last")
    if hit and hit[0] == key and hit[1] is profile:
        return hit[2]
    try:
        rows = store.day_samples(now.date().isoformat()) if store else []
    except Exception:
        return False, 1.0
    cutoff_f, cutoff_r = now - timedelta(minutes=90), now - timedelta(hours=4)
    recent, ratios = [], []
    for r in rows:
        pv, t = r.get("pv_w"), r["t"]
        if pv is None or t > now or is_throttled(r.get("soc"), r.get("batt_w")):
            continue
        if t >= cutoff_f:
            recent.append(float(pv))
        if t >= cutoff_r and pv >= 200:
            mw, _ = _slot_model_w(t, profile["weather"], profile["factor"])
            if mw >= 800:
                ratios.append(float(pv) / mw)
    fluctuating = False
    if len(recent) >= 4 and max(recent) >= 600:
        hi, lo, avg = max(recent), min(recent), sum(recent) / len(recent)
        fluctuating = ((hi - lo) / hi >= 0.35 and (hi - lo) >= 500) or (pstdev(recent) / max(avg, 1.0) >= 0.25)
    throttled_cap = max(0.45, min(1.0, median(ratios))) if len(ratios) >= 2 else 1.0
    _signals_cache["last"] = (key, profile, (fluctuating, throttled_cap))
    return fluctuating, throttled_cap


def _remaining_curve(now, pv_now, throttled, profile, throttled_cap=1.0):
    """Return sunlit 15-min slots [(dt_h, exp_w, low_w)] until sunset, plus kWh totals and fade flag."""
    start_idx, end_idx = now.hour * 4 + now.minute // 15, 19 * 4
    if not (6 <= now.hour < 18 or pv_now >= 100.0) or start_idx >= end_idx:
        return [], 0.0, 0.0, False
    bins, weather, factor = profile["bins"], profile["weather"], profile["factor"]
    raw = []
    for idx in range(start_idx, end_idx):
        slot_dt = now.replace(hour=idx // 4, minute=(idx % 4) * 15, second=0, microsecond=0) + timedelta(minutes=7)
        model_w, has_w = _slot_model_w(slot_dt, weather, factor)
        h = bins.get(idx // 2)
        if h and has_w:
            w_h = 0.55 * h.get("unthr", 1.0)
            exp_w = w_h * h["med"] + (1.0 - w_h) * model_w
            low_w = min(exp_w * 0.75, w_h * h["p25"] + (1.0 - w_h) * model_w * 0.70)
        elif h:
            unthr = h.get("unthr", 1.0)
            if unthr >= 0.5:
                exp_w, low_w = h["med"], h["p25"]
            else:
                exp_w = unthr * h["med"] + (1.0 - unthr) * model_w
                low_w = min(exp_w * 0.75, unthr * h["p25"] + (1.0 - unthr) * model_w * 0.65)
        else:
            exp_w, low_w = model_w, model_w * 0.65
        raw.append((0.25 * ((15 - now.minute % 15) / 15.0 if idx == start_idx else 1.0), exp_w, min(exp_w, low_w)))

    base_now = raw[0][1] if raw else 0.0
    ratio = throttled_cap if throttled else (max(0.35, min(1.20, pv_now / base_now)) if base_now >= 400.0 else 1.0)
    slots, exp_wh, low_wh, elapsed, n2_wh, n2_h = [], 0.0, 0.0, 0.0, 0.0, 0.0
    for dt_h, exp_w, low_w in raw:
        scale = 1.0 + (ratio - 1.0) * math.exp(-elapsed / 1.5)
        ew, lw = max(0.0, exp_w * scale), max(0.0, min(exp_w, low_w) * scale)
        slots.append((dt_h, ew, lw))
        exp_wh, low_wh = exp_wh + ew * dt_h, low_wh + lw * dt_h
        if elapsed < 2.0: n2_wh, n2_h = n2_wh + ew * dt_h, n2_h + dt_h
        elapsed += dt_h
    while slots and slots[-1][1] < 50.0:
        slots.pop()
    fading = (14 <= now.hour < 18) or (pv_now >= 600 and n2_h > 0 and (n2_wh / n2_h) < pv_now * 0.65)
    return slots, exp_wh / 1000.0, low_wh / 1000.0, fading

def _safe_spare_w(slots, load_w, fluctuating):
    """Conservative spare solar estimate (W, floored to 100 W) over the next ~1h when throttled."""
    safe_wh, hrs = 0.0, 0.0
    for dt_h, ew, lw in slots:
        take = min(dt_h, 1.0 - hrs)
        if take <= 0:
            break
        safe_wh, hrs = safe_wh + min(lw, ew * 0.75) * take, hrs + take
    if hrs <= 0:
        return 0
    margin = 0.80 if fluctuating else 0.95
    return int(max(0.0, (safe_wh / hrs) * margin - load_w) // 100) * 100

def _spare_from_estimate(low_w, slots, load_w, fluctuating):
    """Same, from the measured estimate's low end (solar_available.py), less the sun's usual drop over the next hour."""
    hour = slots[:5]
    drop = min(1.0, sum(ew for _, ew, _ in hour) / len(hour) / max(1.0, hour[0][1])) if hour else 1.0
    return int(max(0.0, low_w * drop * (0.80 if fluctuating else 1.0) - load_w) // 100) * 100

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


def _rate_day_loads(soc, base_load_w, slots, base_sim, use_low, throttled=False, safe_spare_w=None):
    items = []
    for app in DAY_APPLIANCES:
        sim = _simulate(soc, base_load_w, slots, use_low=use_low, extra_w=app["watts"], extra_hours=app["hours"])
        drop, early_dip, end_pct = base_sim["sunset_soc"] - sim["sunset_soc"], (soc < 65 and sim["batt_draw_kwh"] >= 0.4), round(sim["sunset_soc"])
        fits_spare = (not throttled) or (safe_spare_w is None) or (app["watts"] <= safe_spare_w)
        if sim["sunset_soc"] >= EVENING_TARGET_SOC and sim["min_soc"] >= 35 and drop <= 5 and not early_dip and fits_spare:
            status, impact = "good", f"Good to run (battery ~{end_pct}% by sunset)"
        elif sim["sunset_soc"] >= 65 and sim["min_soc"] >= 30:
            status = "caution"
            if early_dip:
                impact = f"Uses a bit of battery now, refills later (~{end_pct}%)"
            elif soc < EVENING_TARGET_SOC and drop > 3:
                impact = f"Slows battery charging (~{end_pct}% by sunset)"
            elif throttled and not fits_spare:
                impact = f"May dip into battery (~{end_pct}% by sunset)"
            else:
                impact = f"Uses some battery (~{end_pct}% by sunset)"
        else:
            status, impact = "avoid", f"Drains tonight's battery (~{end_pct}% by sunset)"
        items.append({**app, "status": status, "impact": impact})
    return items

def _rate_night_loads(off_grid, soc, base_load_w, excess_w, hrs_6am, now):
    items = []
    for app in NIGHT_APPLIANCES:
        w = app["watts"]
        est_h, dur_txt, until = _runtime_from_soc(soc, base_load_w + w, now)
        if soc <= RESERVE_SOC + 2:
            status, impact = ("avoid", "Save backup battery") if off_grid else ("caution", "Uses electric grid")
        elif excess_w >= w and (not off_grid or (soc >= 80 and est_h >= 6)):
            status, impact = "good", f"Good till morning ({dur_txt} left)"
        elif est_h >= hrs_6am * 0.75:
            status, impact = "caution", (f"May run low around ~{until}" if until else f"{dur_txt} left")
        else:
            status, impact = "avoid", (f"Too heavy — low around ~{until}" if until else f"{dur_txt} left")
        items.append({**app, "status": status, "impact": impact})
    return items

def build_load_advice(live, store=None, now=None):
    """Build a compact plain-English solar/battery forecast & load estimate dict."""
    if not live or live.get("soc") is None:
        return {"ready": False, "level": "loading", "headline": "Checking solar & battery…", "detail": "", "loads": []}
    now = now or datetime.now()
    pv, load, batt_w = max(0.0, _num(live.get("pv"))), max(0.0, _num(live.get("load"))), _num(live.get("battery_w"))
    soc, grid_v = max(0.0, min(100.0, _num(live.get("soc")))), live.get("grid_v")
    off_grid = grid_v is not None and _num(grid_v, 230.0) < 150.0 and (pv + load > 50 or abs(batt_w) > 20)
    profile = _load_profile(store, now)
    fluctuating, throttled_cap = _today_signals(store, now, profile)
    throttled, battery_full = is_throttled(soc, batt_w), soc >= FULL_SOC
    slots, rem_kwh, rem_low_kwh, fading = _remaining_curve(now, pv, throttled, profile, throttled_cap)
    daytime = rem_kwh >= 0.4
    use_low = fluctuating or (daytime and fading and soc < 85)
    base_sim = _simulate(soc, load, slots, use_low=use_low) if daytime else {"sunset_soc": soc, "min_soc": soc}
    safe_spare_w = _safe_spare_w(slots, load, fluctuating) if (daytime and throttled and not off_grid) else None
    if safe_spare_w is not None and live.get("available"):
        safe_spare_w = _spare_from_estimate(live["available"]["low"], slots, load, fluctuating)
    hrs_6am = None if daytime else _hours_to_6am(now)
    excess_w = None if daytime else round(max(0.0, (soc - RESERVE_SOC) / 100.0 * BATTERY_CAPACITY_WH) / hrs_6am - load)
    loads = (_rate_day_loads(soc, load, slots, base_sim, use_low, throttled=throttled, safe_spare_w=safe_spare_w)
             if (daytime and not off_grid)
             else _rate_night_loads(off_grid, soc, load, excess_w if excess_w is not None else -load, hrs_6am or 6.0, now))
    good = [x["label"] for x in loads if x["status"] == "good"]

    if off_grid:
        _, dur, until = _runtime_from_soc(soc, max(load - pv, 0.0) if daytime else load, now)
        level, headline = ("caution" if soc >= 55 else "low"), f"Brownout — on backup battery ({round(soc)}%)"
        detail = (f"Roughly {dur} left (until ~{until}) at current use. Go easy on ACs and heavy appliances until power returns." if until
                  else "Running on solar and backup battery. Go easy on heavy appliances until power returns.")
    elif daytime:
        end_p = round(base_sim["sunset_soc"])
        fade_t = " Solar slows down from 3–5 PM." if now.hour < 17 else ""
        cloud_t = " Clouds are passing through, so this can change." if fluctuating else ""
        spare_txt = _fmt_watts(safe_spare_w) if (safe_spare_w is not None and safe_spare_w >= 300) else ""
        if battery_full:
            if len(good) >= 2:
                level, headline = "good", ("Battery is full — sun fades soon" if fading else "Great time for laundry or AC")
                if spare_txt:
                    detail = (f"Battery is full and solar is throttled to match your house — roughly {spare_txt} safe spare left for another appliance now, though sun fades from 3–5 PM.{cloud_t}" if fading
                              else f"Battery is full and solar is throttled to match your house — roughly {spare_txt} safe spare left for other appliances. Great window for laundry or AC.{cloud_t}")
                else:
                    detail = (f"Battery is full, though solar slows down from 3–5 PM. Fine for laundry or an AC now.{cloud_t}" if fading
                              else f"Battery is full and solar is strong — great window for laundry or AC before late afternoon.{cloud_t}")
            elif good or spare_txt:
                level = "good" if good else "caution"
                headline = f"Battery is full — room for {good[0]}" if good else "Battery is full — limited sun left"
                detail = (f"Battery is full and solar is throttled to current use — roughly {spare_txt} safe spare left for another appliance now (~{end_p}% by sunset).{fade_t}{cloud_t}" if spare_txt
                          else f"Battery is full right now (~{end_p}% by sunset at current use).{fade_t}{cloud_t}")
            else:
                level = "caution"
                headline = "Battery is full — sun is fading" if fading else "Battery is full — little spare solar"
                detail = f"Battery is already full, with little safe spare solar left above current use (~{end_p}% by sunset). Extra appliances now will draw from tonight's battery.{fade_t}{cloud_t}"
        elif base_sim["sunset_soc"] >= EVENING_TARGET_SOC and good:
            level, headline = "good", f"Okay to run {' or '.join(good[:2])}"
            detail = f"Battery is still topping up, and today's sun should cover it (around ~{end_p}% by sunset).{fade_t}{cloud_t}"
        elif base_sim["sunset_soc"] >= 75:
            level, headline = "caution", ("Sun is fading — let battery finish charging" if fading else "Best to wait — battery still charging")
            detail = f"Battery still needs to fill up before evening (around ~{end_p}% at current use). Heavy appliances now slow charging or use tonight's battery.{fade_t}{cloud_t}"
        else:
            level, headline = "low", "Save power — battery needs the sun"
            detail = f"Not much sun left today and battery is at {round(soc)}% (around ~{end_p}% by sunset). Better to hold off on laundry or extra ACs.{cloud_t}"
    else:
        est_h, dur, until = _runtime_from_soc(soc, load, now)
        if soc <= RESERVE_SOC + 2:
            level, headline = "low", "Using electric grid until sunrise"
            detail = "Battery is saving its backup power for now, so anything turned on will use the electric grid until morning sun."
        elif excess_w >= 350:
            fit_t = f" Safe to turn on {' or '.join(good[:2])}." if good else ""
            level, headline = "good", ("Safe to turn on another AC tonight" if good else "Plenty of battery for tonight")
            detail = f"Battery should easily last past 6 AM (about {_fmt_watts(excess_w)} of extra room).{fit_t}"
        elif excess_w >= 0:
            level, headline = "caution", "Just enough battery until morning"
            detail = "What's on right now should last until 6 AM, so try not to add another AC tonight."
        else:
            level, headline = ("caution" if est_h >= hrs_6am * 0.65 else "low"), "Battery may run low before 6 AM"
            detail = (f"At this pace, battery will get low around ~{until} ({dur} left). Turning off one AC or heavy appliance helps it last till morning." if until
                      else "Battery is getting low. Best not to add another AC until morning sun.")
    return {"ready": True, "level": level, "headline": headline, "detail": detail.strip(),
            "daytime": daytime, "off_grid": off_grid, "fading": fading, "fluctuating": fluctuating,
            "battery_full": battery_full, "throttled": throttled, "safe_spare_w": safe_spare_w,
            "remaining_kwh": round(rem_kwh, 1), "remaining_low_kwh": round(rem_low_kwh, 1),
            "sunset_soc_est": round(base_sim["sunset_soc"]), "night_excess_w": excess_w,
            "hours_to_6am": None if hrs_6am is None else round(hrs_6am, 1),
            "history_days": profile["history_days"], "loads": loads,
            "forecast": forecast_note(store, now, daytime, rem_low_kwh, rem_kwh, profile["factor"])}
