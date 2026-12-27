"""Dual Solar ROI & payback tests (vs current usage and vs pre-solar old bill)."""
import os
import sys
import tempfile
import unittest
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import solar_ledger  # noqa: E402
import solar_roi  # noqa: E402
from solar_store import SolarStore  # noqa: E402


class TestSolarRoiConfig(unittest.TestCase):
    def test_validate_roi_config(self):
        cfg, err = solar_roi.validate_roi_config({
            "initial_capex_php": 395000, "extra_capex_php": 124000, "baseline_monthly_php": 6500,
        })
        self.assertIsNone(err)
        self.assertEqual(cfg, {"initial_capex_php": 395000.0, "extra_capex_php": 124000.0, "baseline_monthly_php": 6500.0})

        for blank_extra in (0, "", None):
            cfg, err = solar_roi.validate_roi_config({
                "initial_capex_php": 395000, "extra_capex_php": blank_extra, "baseline_monthly_php": 5800,
            })
            self.assertIsNone(err)
            self.assertEqual(cfg["extra_capex_php"], 0.0)

        bad_payloads = [
            {},
            {"initial_capex_php": 0, "extra_capex_php": 0, "baseline_monthly_php": 6500},
            {"initial_capex_php": -100, "extra_capex_php": 0, "baseline_monthly_php": 6500},
            {"initial_capex_php": float("nan"), "extra_capex_php": 0, "baseline_monthly_php": 6500},
            {"initial_capex_php": float("inf"), "extra_capex_php": 0, "baseline_monthly_php": 6500},
            {"initial_capex_php": 395000, "extra_capex_php": -1, "baseline_monthly_php": 6500},
            {"initial_capex_php": 395000, "extra_capex_php": "abc", "baseline_monthly_php": 6500},
            {"initial_capex_php": 395000, "extra_capex_php": 0, "baseline_monthly_php": 0},
            {"initial_capex_php": 395000, "extra_capex_php": 0, "baseline_monthly_php": 2_000_000},
        ]
        for payload in bad_payloads:
            cfg, err = solar_roi.validate_roi_config(payload)
            self.assertIsNone(cfg)
            self.assertIsNotNone(err)

    def test_load_save_and_corrupt_meta_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            store = SolarStore(os.path.join(d, "m.db"))
            default = solar_roi.load_roi_config(store)
            self.assertEqual(default["initial_capex_php"], 395000.0)
            self.assertEqual(default["extra_capex_php"], 124000.0)
            self.assertEqual(default["total_capex_php"], 519000.0)
            self.assertEqual(default["baseline_monthly_php"], 6500.0)

            saved = solar_roi.save_roi_config(store, {
                "initial_capex_php": 400000.0, "extra_capex_php": 100000.0, "baseline_monthly_php": 6000.0,
            })
            self.assertEqual(saved["total_capex_php"], 500000.0)
            self.assertEqual(solar_roi.load_roi_config(store), saved)

            store.meta("roi_config", "{not-json")
            self.assertEqual(solar_roi.load_roi_config(store)["total_capex_php"], 519000.0)


class TestSolarRoiMath(unittest.TestCase):
    def test_dual_tracks_prorated_partial_months_and_comfort_bonus(self):
        savings = {
            "months": [
                {"month": "2026-12", "days": 27, "saved_php": 9500.0, "grid_cost_php": 800.0},
                {"month": "2026-05", "days": 31, "saved_php": 11000.0, "grid_cost_php": 600.0},
                {"month": "2026-04", "days": 14, "saved_php": 4500.0, "grid_cost_php": 300.0},
                {"month": "2026-03", "days": 10, "saved_php": None, "grid_cost_php": None},
            ],
        }
        cfg = {"initial_capex_php": 395000.0, "extra_capex_php": 124000.0, "baseline_monthly_php": 6500.0}
        res = solar_roi.build_roi(savings, cfg, date(2026, 12, 27))

        expected_eff = 27 / 31 + 1.0 + 14 / 30
        self.assertAlmostEqual(res["eff_months"], round(expected_eff, 2), places=2)
        self.assertEqual(res["config"]["total_capex_php"], 519000.0)

        act = res["actual_usage"]
        self.assertEqual(act["saved_php"], 25000.0)
        self.assertEqual(act["remaining_php"], 494000.0)
        self.assertEqual(act["pct"], round(25000.0 / 519000.0 * 100.0, 1))
        self.assertFalse(act["paid_back"])
        self.assertAlmostEqual(act["avg_monthly_php"], round(25000.0 / expected_eff, 2), places=2)
        self.assertGreater(act["payback_years"], 3.0)
        self.assertRegex(act["breakeven_month"], r"^\d{4}-\d{2}$")

        old = res["vs_old_bill"]
        expected_base = 6500.0 * expected_eff
        expected_cash = expected_base - 1700.0
        self.assertAlmostEqual(old["baseline_total_php"], round(expected_base, 2), places=2)
        self.assertEqual(old["grid_paid_php"], 1700.0)
        self.assertAlmostEqual(old["saved_php"], round(expected_cash, 2), places=2)
        self.assertGreater(old["payback_years"], act["payback_years"])

        # Added AC/usage comfort bonus = actual avg/mo - cash-flow avg/mo
        self.assertAlmostEqual(
            res["lifestyle_bonus_monthly_php"],
            round(act["avg_monthly_php"] - old["avg_monthly_php"], 2),
            places=2,
        )
        self.assertGreater(res["lifestyle_bonus_monthly_php"], 4000.0)

    def test_edge_cases_short_history_paid_back_negative_and_tiny(self):
        cfg = {"initial_capex_php": 100000.0, "extra_capex_php": 0.0, "baseline_monthly_php": 6500.0}

        # < 3 days (~0.1 mo): no payback extrapolation
        short = solar_roi.build_roi({"months": [{"month": "2026-12", "days": 2, "saved_php": 600.0, "grid_cost_php": 50.0}]}, cfg, "2026-12-02")
        self.assertIsNone(short["actual_usage"]["payback_years"])
        self.assertIsNone(short["actual_usage"]["avg_monthly_php"])
        self.assertIsNone(short["lifestyle_bonus_monthly_php"])

        # Paid back (>= 100%)
        paid = solar_roi.build_roi({"months": [
            {"month": "2026-11", "days": 30, "saved_php": 60000.0, "grid_cost_php": 0.0},
            {"month": "2026-12", "days": 31, "saved_php": 55000.0, "grid_cost_php": 0.0},
        ]}, cfg, date(2026, 12, 31))
        self.assertTrue(paid["actual_usage"]["paid_back"])
        self.assertEqual(paid["actual_usage"]["remaining_php"], 0.0)
        self.assertEqual(paid["actual_usage"]["pct"], 115.0)
        self.assertEqual(paid["actual_usage"]["breakeven_month"], "2026-12")

        # Negative cash savings (grid bill higher than old baseline)
        neg = solar_roi.build_roi({"months": [{"month": "2026-12", "days": 31, "saved_php": 500.0, "grid_cost_php": 8000.0}]}, cfg, date(2026, 12, 31))
        self.assertEqual(neg["vs_old_bill"]["saved_php"], -1500.0)
        self.assertEqual(neg["vs_old_bill"]["pct"], 0.0)
        self.assertIsNone(neg["vs_old_bill"]["payback_years"])
        self.assertIsNone(neg["vs_old_bill"]["breakeven_month"])

        # Tiny positive savings: no OverflowError on breakeven date
        tiny = solar_roi.build_roi({"months": [{"month": "2026-12", "days": 31, "saved_php": 1.0, "grid_cost_php": 6499.0}]}, cfg, date(2026, 12, 31))
        self.assertIsNone(tiny["actual_usage"]["breakeven_month"])
        self.assertIsNone(tiny["vs_old_bill"]["breakeven_month"])

    def test_build_ledger_includes_roi(self):
        with tempfile.TemporaryDirectory() as d:
            store = SolarStore(os.path.join(d, "m.db"))
            for day in range(1, 16):
                store.save_daily({
                    "date": f"2026-12-{day:02d}", "kwh": 22.0, "samples": 288,
                    "self_kwh": 20.0, "grid_import_kwh": 2.0,
                })
            store.save_rate("2026-12", 12.0, "Dec bill")
            solar_roi.save_roi_config(store, {
                "initial_capex_php": 395000.0, "extra_capex_php": 124000.0, "baseline_monthly_php": 6000.0,
            })
            led = solar_ledger.build_ledger(store, now=datetime(2026, 12, 15, 20, 0))
            self.assertIn("roi", led)
            self.assertEqual(led["roi"]["config"]["baseline_monthly_php"], 6000.0)
            self.assertEqual(led["roi"]["actual_usage"]["saved_php"], 3600.0)
            self.assertEqual(led["roi"]["vs_old_bill"]["grid_paid_php"], 360.0)


if __name__ == "__main__":
    unittest.main()
