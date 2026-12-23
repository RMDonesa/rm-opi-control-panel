"""Open-Meteo weather for General Santos (free, no key). Results are cached in the solar database."""
from datetime import datetime, timedelta
from statistics import mean

import requests

from solar_model import ARRAY_TILT_DEG, LAT, LON, clear_sky_poa, expected_w

FORECAST = "https://api.open-meteo.com/v1/forecast"
HISTORY = "https://historical-forecast-api.open-meteo.com/v1/forecast"  # same models as the forecast
PARAMS = {
    "latitude": LAT, "longitude": LON, "timezone": "Asia/Manila", "tilt": ARRAY_TILT_DEG, "azimuth": 180,
    "minutely_15": "global_tilted_irradiance_instant,temperature_2m",
    "hourly": "cloud_cover,precipitation", "daily": "precipitation_sum",
}
STALE_AFTER = timedelta(hours=6)     # normally refreshed every hour
SUNNY, PARTLY = 0.80, 0.55           # share of a cloudless sky's sunlight
RAIN_MM = 1.0


def parse_weather(data):
    """{date: {'temp': [96], 'gti': [96], 'rain': mm, 'cloud': midday %, 'rain_h': [24] mm}}"""
    quarter, hourly, daily = data["minutely_15"], data["hourly"], data["daily"]
    days = {d: {"temp": [], "gti": [], "rain": r, "cloud": None, "rain_h": []}
            for d, r in zip(daily["time"], daily["precipitation_sum"])}
    for t, temp, gti in zip(quarter["time"], quarter["temperature_2m"], quarter["global_tilted_irradiance_instant"]):
        days[t[:10]]["temp"].append(temp)
        days[t[:10]]["gti"].append(gti)
    for t, rain in zip(hourly["time"], hourly.get("precipitation") or []):
        days[t[:10]]["rain_h"].append(rain)
    midday = {}
    for t, cloud in zip(hourly["time"], hourly["cloud_cover"]):
        if 10 <= int(t[11:13]) <= 13 and cloud is not None:
            midday.setdefault(t[:10], []).append(cloud)
    for d, values in midday.items():
        days[d]["cloud"] = round(mean(values))
    return {d: w for d, w in days.items() if any(v is not None for v in w["temp"])}


def fetch_recent():
    """Two days back to tomorrow."""
    days = _get(FORECAST, {"past_days": 2, "forecast_days": 2})
    fetched = datetime.now().isoformat(timespec="minutes")
    return {d: {**w, "fetched": fetched} for d, w in days.items()}


def fetch_history(start, end):
    return _get(HISTORY, {"start_date": start, "end_date": end})


def _get(url, extra):
    r = requests.get(url, params={**PARAMS, **extra}, timeout=60)
    r.raise_for_status()
    return parse_weather(r.json())


def _sky(weather, day, start_h, end_h):
    """'sunny' / 'partly cloudy' / 'cloudy' between two hours, or None without data."""
    gti, got, clear = weather.get("gti") or [], 0.0, 0.0
    for idx in range(int(start_h * 4), min(int(end_h * 4), len(gti))):
        if gti[idx] is not None:
            got += gti[idx]
            clear += clear_sky_poa(day.replace(hour=idx // 4, minute=idx % 4 * 15, second=0, microsecond=0))
    if clear <= 0:
        return None
    share = got / clear
    return "sunny" if share >= SUNNY else "partly cloudy" if share >= PARTLY else "cloudy"


def _rain(weather, start_h, end_h):
    # Each hourly value is the rain that fell in the hour before it.
    hours = (weather.get("rain_h") or [])[int(start_h) + 1:end_h + 1]
    return ", rain possible" if sum(r or 0 for r in hours) >= RAIN_MM else ""


def _kwh_left(low, high):
    if high < 1:
        return "Less than 1 kWh of sun left today"
    low, high = round(low), round(high)
    amount = f"{low}–{high}" if 0 < low < high else f"{high}"
    return f"About {amount} kWh of sun left today"


def forecast_note(store, now, daytime, low_kwh=0.0, high_kwh=0.0, factor=1.0):
    """One plain line for the solar note: the rest of today, or the next sunny day once the sun is down."""
    day = now if daytime or now.hour < 12 else now + timedelta(days=1)
    try:
        weather = store.weather(day.date().isoformat()) if store else None
    except Exception:
        weather = None
    left = _kwh_left(low_kwh, high_kwh) if daytime else ""
    now_h = now.hour + now.minute / 60
    if not weather:
        sky = None
    elif not daytime:
        sky = _sky(weather, day, 6, 18)
    elif now_h < 11:
        am, pm = _sky(weather, day, now_h, 12), _sky(weather, day, 12, 18)
        sky = (f"{am} for the rest of today" if am == pm else f"{am} this morning, {pm} this afternoon") if am and pm else None
    else:
        sky = _sky(weather, day, now_h, 18)
        sky = sky and f"{sky} this afternoon"
    if not sky:
        text = "Not available right now" + (f". {left}, going by recent days" if left else "")
        return {"state": "missing", "text": text}

    if daytime:
        text = f"{sky.capitalize()}{_rain(weather, now_h, 18)}. {left}"
    else:
        total = sum(expected_w(g, t) / 4000 for g, t in zip(weather["gti"], weather["temp"]) if g is not None)
        name = "Today" if day is now else "Tomorrow"
        text = f"{name} looks {sky}{_rain(weather, 6, 18)}. About {round(total * factor)} kWh of sun expected"
    fetched = weather.get("fetched")
    if not fetched or now - datetime.fromisoformat(fetched) > STALE_AFTER:
        return {"state": "stale", "text": text + " (older forecast)"}
    return {"state": "live", "text": text}
