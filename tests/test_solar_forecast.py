"""Tests for the forecast line in the solar note (solar_weather.forecast_note)."""
import os
import sys
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import solar_load_advisor as sla  # noqa: E402
import solar_weather as sw  # noqa: E402
from solar_model import clear_sky_poa  # noqa: E402

NOON = datetime(2026, 12, 21, 12, 30)


class FakeStore:
    def __init__(self, days):
        self.days = days

    def weather(self, day):
        return self.days.get(day)


def weather(day, am=1.0, pm=1.0, rain=None, fetched=NOON):
    midnight = datetime(day.year, day.month, day.day)
    slots = [midnight + timedelta(minutes=15 * i) for i in range(96)]
    return {"temp": [30.0] * 96, "gti": [clear_sky_poa(t) * (am if t.hour < 12 else pm) for t in slots],
            "rain_h": [(rain or {}).get(h, 0) for h in range(24)],
            "fetched": fetched.isoformat(timespec="minutes") if fetched else None}


def note(now, daytime, *args, **days):
    return sw.forecast_note(FakeStore({f"2026-12-{k[1:]}": v for k, v in days.items()}), now, daytime, *args)


class TestForecastNote(unittest.TestCase):
    def test_afternoon_sky_levels_and_range(self):
        for pm, word in ((1.0, "Sunny"), (0.65, "Partly cloudy"), (0.3, "Cloudy")):
            res = note(NOON, True, 6.2, 8.9, d21=weather(NOON, pm=pm))
            self.assertEqual(res, {"state": "live", "text": f"{word} this afternoon. About 6–9 kWh of sun left today"})

    def test_morning_splits_the_day_when_it_changes(self):
        now = NOON.replace(hour=8)
        self.assertTrue(note(now, True, 9, 20, d21=weather(NOON, pm=0.3))["text"]
                        .startswith("Sunny this morning, cloudy this afternoon."))
        self.assertTrue(note(now, True, 9, 20, d21=weather(NOON))["text"].startswith("Sunny for the rest of today."))

    def test_only_rain_still_to_come_in_daylight_counts(self):
        self.assertIn("rain possible", note(NOON, True, 6, 9, d21=weather(NOON, rain={15: 3}))["text"])
        for hour in (9, 12, 21):
            self.assertNotIn("rain", note(NOON, True, 6, 9, d21=weather(NOON, rain={hour: 5}))["text"])

    def test_evening_shows_tomorrow_and_before_dawn_shows_today(self):
        evening = NOON.replace(hour=20)
        res = note(evening, False, d22=weather(evening + timedelta(days=1), fetched=evening))
        self.assertRegex(res["text"], r"^Tomorrow looks sunny\. About \d+ kWh of sun expected$")
        dawn = NOON.replace(hour=4)
        self.assertTrue(note(dawn, False, d21=weather(dawn, fetched=dawn))["text"].startswith("Today looks sunny"))

    def test_old_or_undated_forecast_is_marked(self):
        for fetched in (NOON - timedelta(hours=7), None):
            res = note(NOON, True, 6, 9, d21=weather(NOON, fetched=fetched))
            self.assertEqual(res["state"], "stale")
            self.assertTrue(res["text"].endswith("(older forecast)"))

    def test_missing_forecast_says_so(self):
        self.assertEqual(note(NOON, True, 6, 9), {
            "state": "missing", "text": "Not available right now. About 6–9 kWh of sun left today, going by recent days"})
        self.assertEqual(sw.forecast_note(None, NOON.replace(hour=20), False)["text"], "Not available right now")

    def test_small_amounts(self):
        self.assertIn("Less than 1 kWh", sw._kwh_left(0.2, 0.7))
        self.assertIn("About 1 kWh", sw._kwh_left(0.3, 1.2))

    def test_advice_carries_the_forecast(self):
        res = sla.build_load_advice({"pv": 3000, "load": 800, "battery_w": 2000, "soc": 70}, None, now=NOON)
        self.assertEqual(res["forecast"]["state"], "missing")

    def test_parse_keeps_hourly_rain(self):
        hours = [f"2026-12-21T{h:02d}:00" for h in range(24)]
        data = {"minutely_15": {"time": hours, "temperature_2m": [30] * 24, "global_tilted_irradiance_instant": [0] * 24},
                "hourly": {"time": hours, "cloud_cover": [40] * 24, "precipitation": list(range(24))},
                "daily": {"time": ["2026-12-21"], "precipitation_sum": [5]}}
        day = sw.parse_weather(data)["2026-12-21"]
        self.assertEqual((day["rain_h"], day["cloud"]), (list(range(24)), 40))


if __name__ == "__main__":
    unittest.main()
