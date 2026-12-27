"""Dual Solar ROI & payback tests (vs current usage and vs seasonal pre-solar kWh)."""
import json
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
    def test_seasonal_multiplier(self):
        # Dec-Feb: 1.0, Mar-May: 1 + boost, Jun-Nov: 1 + boost/3
        for ym in ("2026-12", "2026-01", "2026-02"):
            self.assertAlmostEqual(solar_roi.seasonal_multiplier(ym, 15.0), 1.0)
        for ym in ("2026-03", "2026-04", "2026-05"):
            self.assertAlmostEqual(solar_roi.seasonal_multiplier(ym, 15.0), 1.15)
        for ym in ("2026-06", "2026-08", "2026-11"):
            self.assertAlmostEqual(solar_roi.seasonal_multiplier(ym, 15.0), 1.05)
        # 0% boost -> flat 1.0 all year
        for m in range(1, 13):
            self.assertAlmostEqual(solar_roi.seasonal_multiplier(f"2026-{m:02d}", 0.0), 1.0)

    def test_validate_roi_config(self):
        cfg, err = solar_roi.validate_roi_config({
            "initial_capex_php": 395000, "extra_capex_php": 124000,
            "baseline_kwh_month": 634, "summer_boost_pct": 15,
        })
        self.assertIsNone(err)
        self.assertEqual(cfg, {
            "initial_capex_php": 395000.0, "extra_capex_php": 124000.0,
            "baseline_kwh_month": 634.0, "summer_boost_pct": 15.0,
        })

        for blank in (0, "", None):
            cfg, err = solar_roi.validate_roi_config({
                "initial_capex_php": 395000, "extra_capex_php": blank,
                "baseline_kwh_month": 600, "summer_boost_pct": blank,
            })
            self.assertIsNone(err)
            self.assertEqual((cfg["extra_capex_php"], cfg["summer_boost_pct"]), (0.0, 0.0))

        bad_payloads = [
            {},
            {"initial_capex_php": 0, "baseline_kwh_month": 634},
            {"initial_capex_php": -100, "baseline_kwh_month": 634},
            {"initial_capex_php": float("nan"), "baseline_kwh_month": 634},
            {"initial_capex_php": float("inf"), "baseline_kwh_month": 634},
            {"initial_capex_php": 395000, "extra_capex_php": -1, "baseline_kwh_month": 634},
            {"initial_capex_php": 395000, "baseline_kwh_month": 0},
            {"initial_capex_php": 395000, "baseline_kwh_month": 100_000},
            {"initial_capex_php": 395000, "baseline_kwh_month": 634, "summer_boost_pct": -5},
            {"initial_capex_php": 395000, "baseline_kwh_month": 634, "summer_boost_pct": 150},
        ]
        for payload in bad_payloads:
            cfg, err = solar_roi.validate_roi_config(payload)
            self.assertIsNone(cfg)
            self.assertIsNotNone(err)

    def test_load_save_legacy_migration_and_corrupt_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            store = SolarStore(os.path.join(d, "m.db"))
            default = solar_roi.load_roi_config(store)
            self.assertEqual(default["initial_capex_php"], 395000.0)
            self.assertEqual(default["extra_capex_php"], 124000.0)
            self.assertEqual(default["total_capex_php"], 519000.0)
            self.assertEqual(default["baseline_kwh_month"], 634.0)
            self.assertEqual(default["summer_boost_pct"], 15.0)

            # Legacy PHP-only saved config preserves custom CAPEX and upgrades to kWh defaults
            store.meta("roi_config", json.dumps({
                "initial_capex_php": 410000.0, "extra_capex_php": 90000.0, "baseline_monthly_php": 6500.0,
            }))
            migrated = solar_roi.load_roi_config(store)
            self.assertEqual(migrated["total_capex_php"], 500000.0)
            self.assertEqual(migrated["baseline_kwh_month"], 634.0)
            self.assertEqual(migrated["summer_boost_pct"], 15.0)

            saved = solar_roi.save_roi_config(store, {
                "initial_capex_php": 400000.0, "extra_capex_php": 100000.0,
                "baseline_kwh_month": 700.0, "summer_boost_pct": 20.0,
            })
            self.assertEqual(solar_roi.load_roi_config(store), saved)

            store.meta("roi_config", "{not-json")
            self.assertEqual(solar_roi.load_roi_config(store)["total_capex_php"], 519000.0)


class TestSolarRoiMath(unittest.TestCase):
    def test_dual_tracks_seasonal_kwh_monthly_rates_and_comfort_bonus(self):
        # Dec (cool 1.0x, rate 12.0), Jul (warm 1.05x, rate 10.0), Apr (summer 1.15x, rate 11.0)
        savings = {
            "months": [
                {"month": "2026-12", "days": 27, "rate": 12.0, "saved_php": 9500.0, "grid_cost_php": 800.0},
                {"month": "2026-07", "days": 31, "rate": 10.0, "saved_php": 9000.0, "grid_cost_php": 600.0},
                {"month": "2026-04", "days": 14, "rate": 11.0, "saved_php": 5200.0, "grid_cost_php": 300.0},
                {"month": "2026-03", "days": 10, "rate": None, "saved_php": None, "grid_cost_php": None},
            ],
        }
        cfg = {
            "initial_capex_php": 395000.0, "extra_capex_php": 124000.0,
            "baseline_kwh_month": 634.0, "summer_boost_pct": 15.0,
        }
        res = solar_roi.build_roi(savings, cfg, date(2026, 12, 27))

        f_dec, f_jul, f_apr = 27 / 31, 1.0, 14 / 30
        expected_eff = f_dec + f_jul + f_apr
        self.assertAlmostEqual(res["eff_months"], round(expected_eff, 2), places=2)

        kwh_dec = 634.0 * 1.00 * f_dec
        kwh_jul = 634.0 * 1.05 * f_jul
        kwh_apr = 634.0 * 1.15 * f_apr
        expected_base_kwh = kwh_dec + kwh_jul + kwh_apr
        expected_base_php = kwh_dec * 12.0 + kwh_jul * 10.0 + kwh_apr * 11.0
        expected_cash = expected_base_php - 1700.0

        act = res["actual_usage"]
        self.assertEqual(act["saved_php"], 23700.0)
        self.assertEqual(act["remaining_php"], 495300.0)
        self.assertFalse(act["paid_back"])
        self.assertRegex(act["breakeven_month"], r"^\d{4}-\d{2}$")

        old = res["vs_old_bill"]
        self.assertAlmostEqual(old["baseline_total_kwh"], round(expected_base_kwh, 1), places=1)
        self.assertAlmostEqual(old["baseline_total_php"], round(expected_base_php, 2), places=2)
        self.assertAlmostEqual(old["avg_baseline_monthly_php"], round(expected_base_php / expected_eff, 2), places=2)
        self.assertEqual(old["grid_paid_php"], 1700.0)
        self.assertAlmostEqual(old["saved_php"], round(expected_cash, 2), places=2)
        self.assertGreater(old["payback_years"], act["payback_years"])
        self.assertAlmostEqual(
            res["lifestyle_bonus_monthly_php"],
            round(act["avg_monthly_php"] - old["avg_monthly_php"], 2),
            places=2,
        )
        self.assertGreater(res["lifestyle_bonus_monthly_php"], 0.0)

    def test_edge_cases_short_history_paid_back_negative_and_tiny(self):
        cfg = {"initial_capex_php": 100000.0, "extra_capex_php": 0.0, "baseline_kwh_month": 634.0, "summer_boost_pct": 0.0}

        short = solar_roi.build_roi(
            {"months": [{"month": "2026-12", "days": 2, "rate": 11.0, "saved_php": 600.0, "grid_cost_php": 50.0}]},
            cfg, "2026-12-02",
        )
        self.assertIsNone(short["actual_usage"]["payback_years"])
        self.assertIsNone(short["vs_old_bill"]["avg_baseline_monthly_php"])
        self.assertIsNone(short["lifestyle_bonus_monthly_php"])

        paid = solar_roi.build_roi({"months": [
            {"month": "2026-11", "days": 30, "rate": 11.0, "saved_php": 60000.0, "grid_cost_php": 0.0},
            {"month": "2026-12", "days": 31, "rate": 11.0, "saved_php": 55000.0, "grid_cost_php": 0.0},
        ]}, cfg, date(2026, 12, 31))
        self.assertTrue(paid["actual_usage"]["paid_back"])
        self.assertEqual(paid["actual_usage"]["remaining_php"], 0.0)
        self.assertEqual(paid["actual_usage"]["pct"], 115.0)
        self.assertEqual(paid["actual_usage"]["breakeven_month"], "2026-12")

        neg = solar_roi.build_roi(
            {"months": [{"month": "2026-12", "days": 31, "rate": 10.0, "saved_php": 500.0, "grid_cost_php": 8000.0}]},
            cfg, date(2026, 12, 31),
        )
        self.assertEqual(neg["vs_old_bill"]["saved_php"], -1660.0)
        self.assertEqual(neg["vs_old_bill"]["pct"], 0.0)
        self.assertIsNone(neg["vs_old_bill"]["payback_years"])

        tiny = solar_roi.build_roi(
            {"months": [{"month": "2026-12", "days": 31, "rate": 10.0, "saved_php": 1.0, "grid_cost_php": 6339.0}]},
            cfg, date(2026, 12, 31),
        )
        self.assertIsNone(tiny["actual_usage"]["breakeven_month"])
        self.assertIsNone(tiny["vs_old_bill"]["breakeven_month"])

    def test_build_ledger_includes_seasonal_kwh_roi(self):
        with tempfile.TemporaryDirectory() as d:
            store = SolarStore(os.path.join(d, "m.db"))
            for day in range(1, 16):
                store.save_daily({
                    "date": f"2026-04-{day:02d}", "kwh": 28.0, "samples": 288,
                    "self_kwh": 25.0, "grid_import_kwh": 2.0,
                })
            store.save_rate("2026-04", 12.0, "Apr bill")
            solar_roi.save_roi_config(store, {
                "initial_capex_php": 395000.0, "extra_capex_php": 124000.0,
                "baseline_kwh_month": 634.0, "summer_boost_pct": 15.0,
            })
            led = solar_ledger.build_ledger(store, now=datetime(2026, 4, 15, 20, 0))
            self.assertEqual(led["roi"]["config"]["baseline_kwh_month"], 634.0)
            self.assertEqual(led["roi"]["actual_usage"]["saved_php"], 4500.0)
            # 15/30 of Apr (summer 1.15x): 634 * 1.15 * 0.5 = 364.55 kWh * 12 = 4374.60
            self.assertAlmostEqual(led["roi"]["vs_old_bill"]["baseline_total_php"], 4374.6, places=1)
            self.assertEqual(led["roi"]["vs_old_bill"]["grid_paid_php"], 360.0)

    def test_redact_for_member_strips_all_amounts(self):
        cfg = {
            "initial_capex_php": 395000.0, "extra_capex_php": 124000.0,
            "baseline_kwh_month": 634.0, "summer_boost_pct": 15.0,
        }
        full = solar_roi.build_roi({"months": [
            {"month": "2026-12", "days": 31, "rate": 11.5, "saved_php": 9500.0, "grid_cost_php": 400.0},
        ]}, cfg, date(2026, 12, 31))
        red = solar_roi.redact_for_member(full)
        self.assertTrue(red["amounts_hidden"])
        self.assertEqual(set(red["config"].keys()), {"baseline_kwh_month", "summer_boost_pct"})
        for key in ("actual_usage", "vs_old_bill"):
            self.assertEqual(red[key]["pct"], full[key]["pct"])
            self.assertEqual(red[key]["payback_years"], full[key]["payback_years"])
            self.assertEqual(red[key]["breakeven_month"], full[key]["breakeven_month"])
            self.assertFalse(any(k.endswith("_php") for k in red[key]))
        self.assertIsNone(red["lifestyle_bonus_monthly_php"])

        neg = solar_roi.build_roi({"months": [
            {"month": "2026-12", "days": 31, "rate": 10.0, "saved_php": 500.0, "grid_cost_php": 8000.0},
        ]}, cfg, date(2026, 12, 31))
        red_neg = solar_roi.redact_for_member(neg)
        self.assertTrue(red_neg["vs_old_bill"]["below_baseline"])
        self.assertIsNone(red_neg["vs_old_bill"]["payback_years"])


if __name__ == "__main__":
    unittest.main()
