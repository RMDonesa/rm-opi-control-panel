"""Open-Meteo weather for General Santos (free, no key). Results are cached in the solar database."""
from statistics import mean

import requests

from solar_model import ARRAY_TILT_DEG, LAT, LON

FORECAST = "https://api.open-meteo.com/v1/forecast"
HISTORY = "https://historical-forecast-api.open-meteo.com/v1/forecast"  # same models as the forecast
PARAMS = {
    "latitude": LAT, "longitude": LON, "timezone": "Asia/Manila", "tilt": ARRAY_TILT_DEG, "azimuth": 180,
    "minutely_15": "global_tilted_irradiance_instant,temperature_2m",
    "hourly": "cloud_cover", "daily": "precipitation_sum",
}


def parse_weather(data):
    """{date: {'temp': [96], 'gti': [96], 'rain': mm, 'cloud': midday %}}"""
    quarter, hourly, daily = data["minutely_15"], data["hourly"], data["daily"]
    days = {d: {"temp": [], "gti": [], "rain": r, "cloud": None}
            for d, r in zip(daily["time"], daily["precipitation_sum"])}
    for t, temp, gti in zip(quarter["time"], quarter["temperature_2m"], quarter["global_tilted_irradiance_instant"]):
        days[t[:10]]["temp"].append(temp)
        days[t[:10]]["gti"].append(gti)
    midday = {}
    for t, cloud in zip(hourly["time"], hourly["cloud_cover"]):
        if 10 <= int(t[11:13]) <= 13 and cloud is not None:
            midday.setdefault(t[:10], []).append(cloud)
    for d, values in midday.items():
        days[d]["cloud"] = round(mean(values))
    return {d: w for d, w in days.items() if any(v is not None for v in w["temp"])}


def fetch_recent():
    """Two days back to tomorrow."""
    return _get(FORECAST, {"past_days": 2, "forecast_days": 2})


def fetch_history(start, end):
    return _get(HISTORY, {"start_date": start, "end_date": end})


def _get(url, extra):
    r = requests.get(url, params={**PARAMS, **extra}, timeout=60)
    r.raise_for_status()
    return parse_weather(r.json())
