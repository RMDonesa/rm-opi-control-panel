"""Solar scoring and advice: the situations that must not be mistaken for dirty panels."""
import os
import sys
import unittest
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from solar_advisor import build_health, cleaning_effects  # noqa: E402
from solar_daily import summarise_day  # noqa: E402
from solar_model import clear_sky_poa, expected_w, is_throttled  # noqa: E402

TODAY = "2026-12-12"


def day_samples(factor=1.0, soc=60, batt=3000, cloud=lambda i: 1.0, m1=0.6):
    out, t = [], datetime(2026, 12, 12, 6)
    for i in range(144):
        pv = expected_w(clear_sky_poa(t), 31) * factor * cloud(i)
        out.append({"t": t, "pv_w": pv, "soc": soc, "batt_w": batt, "m1_w": pv * m1, "m2_w": pv * (1 - m1),
                    "e_day": None, "vac": 230, "freq": 60.0, "errors": 0})
        t += timedelta(minutes=5)
    return out


def rows(n, index=0.95, **over):
    base = {"clear_index": index, "m1_share": 0.6, "s1_share": None, "errors": 0, "inv_temp_max": 50,
            "bms_temp_max": 35, "soh": 100, "grid_bad_min": 0, "rain_mm": 0}
    end = date.fromisoformat(TODAY)
    return [{**base, **over, "date": (end - timedelta(days=n - 1 - i)).isoformat()} for i in range(n)]


class TestModel(unittest.TestCase):
    def test_noon_sun_is_plausible_and_night_is_dark(self):
        self.assertTrue(780 < clear_sky_poa(datetime(2026, 12, 12, 11, 30)) < 900)   # low southern sun
        self.assertEqual(clear_sky_poa(datetime(2026, 12, 12, 22)), 0)

    def test_throttling(self):
        self.assertFalse(is_throttled(97, 3520))      # seen live: still charging hard
        self.assertTrue(is_throttled(97, 300))
        self.assertTrue(is_throttled(100, 0))
        self.assertFalse(is_throttled(None, None))


class TestDaily(unittest.TestCase):
    def test_clear_day_scores_the_true_factor(self):
        row = summarise_day(TODAY, day_samples(0.9))
        self.assertAlmostEqual(row["clear_index"], 0.9, places=2)
        self.assertAlmostEqual(row["m1_share"], 0.6, places=3)

    def test_full_battery_day_is_not_scored(self):
        row = summarise_day(TODAY, day_samples(0.3, soc=100, batt=0))
        self.assertIsNone(row["clear_index"])
        self.assertIsNone(row["m1_share"])
        self.assertGreater(row["throttled_min"], 400)

    def test_passing_clouds_are_not_scored(self):
        self.assertIsNone(summarise_day(TODAY, day_samples(cloud=lambda i: 0.3 if i % 3 else 1))["clear_index"])

    def test_kwh_uses_the_inverter_counter_then_the_curve(self):
        s = day_samples()
        curve = summarise_day(TODAY, s)["kwh"]
        self.assertGreater(curve, 40)
        s[0]["e_day"], s[-1]["e_day"] = 99.0, 35.3     # yesterday's total lingers after midnight
        self.assertEqual(summarise_day(TODAY, s)["kwh"], 35.3)


class TestAdvice(unittest.TestCase):
    def health(self, daily, cleanings=()):
        return build_health(daily, list(cleanings), TODAY)

    def test_steady_output_is_optimal(self):
        self.assertEqual(self.health(rows(60))["badge"], "Optimal")

    def test_sustained_drop_suggests_cleaning(self):
        h = self.health(rows(60)[:46] + rows(14, 0.83))
        self.assertEqual((h["badge"], h["cleanliness_pct"]), ("Cleaning Suggested", 87.4))

    def test_small_drop_is_still_optimal(self):
        self.assertEqual(self.health(rows(60)[:46] + rows(14, 0.89))["badge"], "Optimal")

    def test_cloudy_fortnight(self):
        self.assertEqual(self.health(rows(60)[:46] + rows(14, None))["badge"], "Insufficient Clear Data")

    def test_dead_mppt_is_hardware_not_dirt(self):
        h = self.health(rows(60)[:46] + rows(14, 0.6)[:11] + rows(3, 0.6, m1_share=0.99))
        self.assertEqual(h["badge"], "Check String / Hardware")

    def test_uneven_strings_are_fine_when_normal(self):
        self.assertEqual(self.health(rows(60, m1_share=0.7))["badge"], "Optimal")

    def test_inverter_fault(self):
        h = self.health(rows(59) + rows(1, errors=1 << 18))
        self.assertEqual(h["badge"], "Check String / Hardware")
        self.assertIn("Isolation Failure", h["advice"])

    def test_no_data_at_all(self):
        self.assertEqual(self.health([])["badge"], "Insufficient Clear Data")

    def test_cleaning_resets_and_reports_gain(self):
        clean = {"id": 1, "date": rows(6)[0]["date"], "notes": ""}
        daily = rows(60, 0.85)[:55] + rows(5, 0.95)
        h = self.health(daily, [clean])
        self.assertEqual((h["baseline"]["kind"], h["badge"]), ("measured", "Optimal"))
        self.assertEqual(cleaning_effects(daily, [clean])[0]["gain_pct"], 11.8)

    def test_recalibrating_right_after_cleaning(self):
        h = self.health(rows(60), [{"id": 1, "date": rows(3)[0]["date"], "notes": ""}])
        self.assertEqual(h["baseline"]["progress"], 2)
        self.assertEqual(h["badge"], "Insufficient Clear Data")


if __name__ == "__main__":
    unittest.main()
