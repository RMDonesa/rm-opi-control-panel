"""Tests for solar_available: real readings from Dec 2026 where output just before throttling is known."""
import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import solar_available as sa  # noqa: E402

NOON = datetime(2026, 12, 25, 12, 20)
SUNNY = {"temp": [30.0] * 96, "gti": [900.0] * 96}


def est(**over):
    args = dict(t=NOON, pv_w=1683, soc=100, batt_w=-20, grid_w=15, volts=301.16, amps=5.59, weather=SUNNY)
    return sa.estimate(**{**args, **over})


class TestSolarAvailable(unittest.TestCase):
    def test_throttled_noon_is_near_the_output_before_the_battery_filled(self):
        out = est()                                  # 25 Dec: about 6,060 W minutes earlier
        self.assertEqual(out["basis"], "both")
        self.assertAlmostEqual(out["w"], 6060, delta=6060 * 0.2)
        self.assertLess(out["low"], out["w"])
        self.assertGreater(out["high"], out["w"])

    def test_no_estimate_when_the_panels_are_not_held_back(self):
        self.assertIsNone(est(soc=70, batt_w=3000))
        self.assertIsNone(est(batt_w=-900))          # battery helping: already at the limit
        self.assertIsNone(est(grid_w=800))
        self.assertIsNone(est(t=datetime(2026, 12, 25, 19, 0), pv_w=0))

    def test_higher_voltage_at_the_same_current_means_more_sun(self):
        self.assertGreater(sa.curve_peak_w(300, 6, 30), sa.curve_peak_w(290, 6, 30))

    def test_a_reading_at_the_best_point_returns_about_itself(self):
        self.assertAlmostEqual(sa.curve_peak_w(262, 24, 30), 262 * 24, delta=262 * 24 * 0.1)

    def test_never_below_output_or_above_a_cloudless_sky(self):
        clear = sa.expected_w(sa.clear_sky_poa(NOON), 30.0)
        wild = est(volts=330, amps=5.1)
        self.assertLessEqual(wild["high"], min(sa.INVERTER_W, 1.05 * clear) + 1)
        self.assertGreaterEqual(est(weather={"temp": [30.0] * 96, "gti": [10.0] * 96})["low"], 1683)

    def test_mismatched_or_missing_voltage_falls_back_to_weather(self):
        self.assertEqual(est(amps=2.8)["basis"], "weather")
        self.assertEqual(est(volts=None, amps=None)["basis"], "weather")
        self.assertIsNone(est(volts=None, amps=None, weather=None))
        self.assertEqual(est(weather=None)["basis"], "curve")

    def test_live_payload_reports_spare_watts_and_survives_a_broken_store(self):
        class Broken:
            def weather(self, _):
                raise OSError("locked")
        live = {"pv": 1683, "soc": 100, "battery_w": -20, "grid": 15, "load": 1650, "pv1_v": 301.16, "pv1_c": 5.59}
        out = sa.for_live(live, Broken(), NOON)
        self.assertEqual(out["spare"], out["w"] - 1650)
        self.assertLessEqual(out["spare_low"], out["spare"])
        self.assertIsNone(sa.for_live({}, None, NOON))


if __name__ == "__main__":
    unittest.main()
