"""Tests for solar_load_advisor: 3-5 PM decline, battery charging priority, clouds, night & brownout."""
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import solar_load_advisor as sla  # noqa: E402
from solar_store import SolarStore  # noqa: E402


def _seed_history(store, today, days=10):
    """Seed realistic daytime curves with a sharp 3-5 PM decline and occasional afternoon clouds."""
    profile_w = {
        7: 800, 8: 1800, 9: 3100, 10: 4200, 11: 5000, 12: 5200,
        13: 4800, 14: 3800, 15: 2200, 16: 950, 17: 250, 18: 0,
    }
    samples = []
    for back in range(1, days + 1):
        d = today - timedelta(days=back)
        cloud_mul = 0.65 if back % 3 == 0 else 1.0
        for hr, base_w in profile_w.items():
            for minute in (0, 15, 30, 45):
                samples.append({
                    "t": datetime(d.year, d.month, d.day, hr, minute),
                    "pv_w": round(base_w * cloud_mul, 1),
                    "soc": 70.0,
                    "batt_w": 1500.0,
                    "load_w": 850.0,
                })
    store.add_samples(samples)


class TestSolarLoadAdvisor(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.store = SolarStore(os.path.join(self.dir.name, "solar.db"))
        sla._profile_cache.clear()
        self.today = datetime(2026, 12, 21).date()

    def tearDown(self):
        sla._profile_cache.clear()
        self.dir.cleanup()

    def test_missing_live_returns_loading(self):
        res = sla.build_load_advice({}, self.store)
        self.assertFalse(res["ready"])
        self.assertEqual(res["level"], "loading")
        self.assertEqual(res["loads"], [])

    def test_midday_full_battery_recommends_loads(self):
        _seed_history(self.store, self.today)
        now = datetime(2026, 12, 21, 11, 30)
        live = {"pv": 4600, "load": 800, "battery_w": 1200, "soc": 97, "grid_v": 230}
        res = sla.build_load_advice(live, self.store, now=now)
        self.assertTrue(res["ready"])
        self.assertTrue(res["daytime"])
        self.assertEqual(res["level"], "good")
        self.assertEqual(res["history_days"], 10)
        by_id = {x["id"]: x for x in res["loads"]}
        self.assertEqual(by_id["laundry"]["status"], "good")
        self.assertEqual(by_id["ac_living"]["status"], "good")
        self.assertEqual(by_id["both_acs"]["status"], "good")

    def test_afternoon_decline_and_low_battery_prioritises_charging(self):
        """At 2:30 PM with 55% SOC, even strong current PV must NOT treat battery charge as free."""
        _seed_history(self.store, self.today)
        now = datetime(2026, 12, 21, 14, 30)
        live = {"pv": 3600, "load": 900, "battery_w": 2700, "soc": 55, "grid_v": 230}
        res = sla.build_load_advice(live, self.store, now=now)
        self.assertTrue(res["fading"])
        self.assertIn(res["level"], ("caution", "low"))
        self.assertLess(res["sunset_soc_est"], 80)
        by_id = {x["id"]: x for x in res["loads"]}
        self.assertNotEqual(by_id["both_acs"]["status"], "good")
        self.assertIn("hold off", res["detail"].lower())

    def test_throttled_history_samples_are_ignored(self):
        """Zero-export throttled days (soc=100, low PV) must not pull down empirical capacity."""
        d = self.today - timedelta(days=1)
        rows = []
        for back in range(1, 6):
            day = self.today - timedelta(days=back)
            for minute in (0, 15, 30, 45):
                # Unthrottled 4500 W at 12:00
                rows.append({"t": datetime(day.year, day.month, day.day, 12, minute),
                             "pv_w": 4500.0, "soc": 65.0, "batt_w": 2000.0, "load_w": 800.0})
                # Throttled 700 W at 13:00 (battery full -> should be skipped)
                rows.append({"t": datetime(day.year, day.month, day.day, 13, minute),
                             "pv_w": 700.0, "soc": 100.0, "batt_w": 0.0, "load_w": 700.0})
        self.store.add_samples(rows)
        prof = sla._load_profile(self.store, datetime(2026, 12, 21, 11, 0))
        self.assertIn(24, prof["bins"])       # 12:00 kept
        self.assertNotIn(26, prof["bins"])    # 13:00 throttled excluded

    def test_cloud_fluctuations_detected_and_conservative(self):
        _seed_history(self.store, self.today)
        now = datetime(2026, 12, 21, 13, 0)
        # Seed volatile last 60 minutes today
        swings = [4200, 1100, 3900, 900, 4100, 1200]
        self.store.add_samples([
            {"t": now - timedelta(minutes=10 * (len(swings) - i)), "pv_w": w, "soc": 72, "batt_w": 500, "load_w": 800}
            for i, w in enumerate(swings)
        ])
        live = {"pv": 2500, "load": 1000, "battery_w": 1500, "soc": 72, "grid_v": 230}
        res = sla.build_load_advice(live, self.store, now=now)
        self.assertTrue(res["fluctuating"])
        self.assertIn("Clouds are passing through", res["detail"])

    def test_post_midnight_is_nighttime_not_daytime_charging(self):
        """Regression: 2:15 AM with 0 W PV must NOT treat upcoming sunrise as daytime charging."""
        _seed_history(self.store, self.today)
        now = datetime(2026, 12, 21, 2, 15)
        live = {"pv": 0, "load": 900, "battery_w": -900, "soc": 55, "grid_v": 230}
        res = sla.build_load_advice(live, self.store, now=now)
        self.assertFalse(res["daytime"])
        self.assertNotIn("charging", res["headline"].lower())
        self.assertIn("6 AM", res["detail"])
        self.assertGreater(res["night_excess_w"], 1500)
        by_id = {x["id"]: x for x in res["loads"]}
        self.assertIn("ac_075hp", by_id)
        self.assertIn("ac_2x1hp", by_id)
        self.assertEqual(by_id["ac_075hp"]["status"], "good")
        self.assertEqual(by_id["ac_living"]["status"], "good")

    def test_night_estimates_6am_budget_and_over_budget_warning(self):
        # Evening 9:30 PM with 88% SOC and 1 kW load -> plenty of headroom till 6 AM
        now = datetime(2026, 12, 21, 21, 30)
        live = {"pv": 0, "load": 1000, "battery_w": -1000, "soc": 88, "grid_v": 230}
        res = sla.build_load_advice(live, self.store, now=now)
        self.assertFalse(res["daytime"])
        self.assertEqual(res["level"], "good")
        self.assertGreater(res["night_excess_w"], 1200)
        by_id = {x["id"]: x for x in res["loads"]}
        self.assertEqual(by_id["ac_1hp"]["status"], "good")
        self.assertEqual(by_id["ac_2x1hp"]["status"], "good")

        # 1:30 AM with 36% SOC and 1.3 kW load -> over 6 AM budget
        now_low = datetime(2026, 12, 21, 1, 30)
        live_low = {"pv": 0, "load": 1300, "battery_w": -1300, "soc": 36, "grid_v": 230}
        res_low = sla.build_load_advice(live_low, self.store, now=now_low)
        self.assertLess(res_low["night_excess_w"], 0)
        self.assertIn("before 6 AM", res_low["headline"])
        self.assertIn("Turning off", res_low["detail"])

    def test_night_reserve_mentions_grid(self):
        now = datetime(2026, 12, 21, 22, 0)
        live = {"pv": 0, "load": 900, "battery_w": 0, "soc": 21, "grid_v": 230}
        res = sla.build_load_advice(live, self.store, now=now)
        self.assertEqual(res["level"], "low")
        self.assertIn("grid", res["headline"].lower())

    def test_brownout_off_grid_warning(self):
        now = datetime(2026, 12, 21, 19, 30)
        live = {"pv": 0, "load": 1200, "battery_w": -1200, "soc": 50, "grid_v": 0}
        res = sla.build_load_advice(live, self.store, now=now)
        self.assertTrue(res["off_grid"])
        self.assertEqual(res["level"], "low")
        self.assertIn("brownout", res["headline"].lower())
        by_id = {x["id"]: x for x in res["loads"]}
        self.assertEqual(by_id["ac_2x1hp"]["status"], "avoid")

    def test_works_without_store_using_clear_sky_fallback(self):
        now = datetime(2026, 12, 21, 11, 0)
        live = {"pv": 4500, "load": 700, "battery_w": 3800, "soc": 85, "grid_v": 230}
        res = sla.build_load_advice(live, store=None, now=now)
        self.assertTrue(res["ready"])
        self.assertEqual(res["history_days"], 0)
        self.assertGreater(res["remaining_kwh"], 10.0)


if __name__ == "__main__":
    unittest.main()
