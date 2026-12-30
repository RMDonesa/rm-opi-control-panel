"""Solar savings ledger (zero-export self-consumption, SOCOTECO II rate carry-forward) and brownout log."""
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date, datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from solar_daily import day_graph_rows, energy_flows, summarise_day  # noqa: E402
from solar_ledger import (  # noqa: E402
    backfill_flows,
    build_brownouts,
    build_ledger,
    build_savings,
    rate_for_month,
    validate_month,
    validate_rate,
)
from solar_recorder import Recorder  # noqa: E402
from solar_store import SAMPLE_COLS, STAMP, SolarStore  # noqa: E402


def make_samples(start, count, step_min=5, load_w=1000.0, grid_w=0.0, soc=80.0, pv_w=1200.0):
    return [{
        "t": start + timedelta(minutes=i * step_min),
        "pv_w": pv_w, "soc": soc, "batt_w": 0.0, "grid_w": grid_w, "load_w": load_w,
        "vac": 230.0, "freq": 60.0, "errors": 0, "e_day": None,
    } for i in range(count)]


class TestEnergyFlows(unittest.TestCase):
    def test_zero_export_self_consumption_and_grid_import(self):
        t0 = datetime(2026, 12, 10, 8, 0)
        # 13 samples at 5-min spacing = 12 intervals = 1.0 hour
        self_kwh, grid_kwh = energy_flows(make_samples(t0, 13, load_w=1000.0, grid_w=250.0))
        self.assertEqual((self_kwh, grid_kwh), (0.75, 0.25))

    def test_negative_grid_export_does_not_inflate_self_consumption(self):
        t0 = datetime(2026, 12, 10, 11, 0)
        self_kwh, grid_kwh = energy_flows(make_samples(t0, 13, load_w=1000.0, grid_w=-150.0))
        self.assertEqual((self_kwh, grid_kwh), (1.0, 0.0))

    def test_grid_charging_battery_clamps_self_consumption_to_zero(self):
        t0 = datetime(2026, 12, 10, 2, 0)
        self_kwh, grid_kwh = energy_flows(make_samples(t0, 13, load_w=400.0, grid_w=1500.0))
        self.assertEqual((self_kwh, grid_kwh), (0.0, 1.5))

    def test_cloud_only_samples_return_none_and_single_cloud_point_bridges(self):
        t0 = datetime(2026, 12, 10, 9, 0)
        cloud_only = [{"t": t0 + timedelta(minutes=5 * i), "pv_w": 2000.0, "load_w": None, "grid_w": None} for i in range(5)]
        self.assertEqual(energy_flows(cloud_only), (None, None))
        # 09:00 local, 09:05 cloud-only (None), 09:10 local -> 10 min <= 15 min bridges; 09:30 -> 20 min gap skipped
        mixed = [
            {"t": t0, "load_w": 1200.0, "grid_w": 0.0},
            {"t": t0 + timedelta(minutes=5), "load_w": None, "grid_w": None},
            {"t": t0 + timedelta(minutes=10), "load_w": 1200.0, "grid_w": 0.0},
            {"t": t0 + timedelta(minutes=30), "load_w": 1200.0, "grid_w": 0.0},
        ]
        self.assertEqual(energy_flows(mixed), (0.2, 0.0))

    def test_summarise_day_populates_self_and_grid_import(self):
        row = summarise_day("2026-12-10", make_samples(datetime(2026, 12, 10, 6, 0), 25, load_w=1000.0, grid_w=200.0))
        self.assertEqual((row["self_kwh"], row["grid_import_kwh"]), (1.6, 0.4))

    def test_day_graph_rows_integrates_cumulative_kwh_and_skips_midnight_e_day_linger(self):
        t0 = datetime(2026, 6, 8, 0, 0)
        samples = [
            {"t": t0, "pv_w": 0.0, "soc": 80.0, "batt_w": -600.0, "grid_w": 0.0, "load_w": 600.0,
             "e_day": 35.0, "inv_temp": 42.0, "bms_temp": 31.0},  # lingering yesterday e_day at 00:00
            {"t": t0 + timedelta(minutes=5), "pv_w": 0.0, "soc": 79.5, "batt_w": -600.0, "grid_w": 240.0, "load_w": 720.0,
             "e_day": 0.0, "inv_temp": 41.5, "bms_temp": 0.0},
            {"t": datetime(2026, 6, 8, 12, 0), "pv_w": 3000.0, "soc": 90.0, "batt_w": 1800.0, "grid_w": -50.0, "load_w": 1200.0,
             "e_day": 14.2, "inv_temp": 52.3, "bms_temp": 34.1},
        ]
        pts = day_graph_rows(samples)
        self.assertEqual(len(pts), 3)
        self.assertEqual((pts[0]["Daily Gen (kWh)"], pts[0]["Inv Temp (C)"], pts[0]["BMS Temp (C)"]), (0.0, 42.0, 31.0))
        self.assertEqual((pts[1]["Daily Import (kWh)"], pts[1]["Daily Consumed (kWh)"], pts[1]["BMS Temp (C)"]), (0.01, 0.06, None))
        self.assertEqual((pts[2]["Daily Gen (kWh)"], pts[2]["Grid Power (W)"]), (14.2, -50.0))


class TestDayGraphAvailable(unittest.TestCase):
    def test_available_only_on_throttled_samples(self):
        sample = {"t": datetime(2026, 12, 25, 12, 20), "pv_w": 1683.0, "soc": 100.0, "batt_w": -20.0,
                  "grid_w": 15.0, "load_w": 1650.0, "m1_v": 301.16, "m1_a": 5.59, "e_day": None}
        weather = {"temp": [30.0] * 96, "gti": [900.0] * 96}
        free = dict(sample, soc=60.0, batt_w=1500.0)
        self.assertIsNone(day_graph_rows([free], weather)[0]["Available (W)"])
        self.assertGreater(day_graph_rows([sample], weather)[0]["Available (W)"], 1683)


class TestMigrationAndBackfill(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.dir.name, "solar_metrics.db")

    def tearDown(self):
        self.dir.cleanup()

    def test_old_schema_migrates_backfills_and_survives_400_day_prune(self):
        old_daily_cols = ("kwh", "peak_w", "peak_at", "expected_kwh", "clear_index", "clear_samples", "m1_share",
                          "s1_share", "throttled_min", "rain_mm", "cloud_pct", "inv_temp_max", "bms_temp_max",
                          "vac_min", "vac_max", "grid_bad_min", "errors", "soh", "samples")
        with closing(sqlite3.connect(self.db_path)) as db:
            db.execute(f"CREATE TABLE samples (t TEXT PRIMARY KEY, {', '.join(SAMPLE_COLS)}) WITHOUT ROWID")
            db.execute(f"CREATE TABLE daily (date TEXT PRIMARY KEY, {', '.join(old_daily_cols)}) WITHOUT ROWID")
            db.execute("CREATE TABLE weather (date TEXT PRIMARY KEY, payload TEXT) WITHOUT ROWID")
            db.execute("CREATE TABLE cleaning_events (id INTEGER PRIMARY KEY, date TEXT, notes TEXT)")
            db.execute("CREATE TABLE status_log (t TEXT, badge TEXT, advice TEXT)")
            db.execute("CREATE TABLE alarms (id INTEGER PRIMARY KEY, code TEXT, title TEXT, started TEXT, ended TEXT)")
            db.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
            db.execute(
                "INSERT INTO daily (date, kwh, clear_index, rain_mm, samples) VALUES (?, ?, ?, ?, ?)",
                ("2025-08-01", 28.5, 0.94, 2.0, 288),
            )
            for i in range(25):
                ts = (datetime(2025, 8, 1, 8, 0) + timedelta(minutes=5 * i)).strftime(STAMP)
                db.execute("INSERT INTO samples (t, pv_w, load_w, grid_w) VALUES (?, ?, ?, ?)", (ts, 2000.0, 1500.0, 500.0))
            for i in range(13):
                ts = (datetime(2026, 12, 20, 10, 0) + timedelta(minutes=5 * i)).strftime(STAMP)
                db.execute("INSERT INTO samples (t, pv_w, load_w, grid_w) VALUES (?, ?, ?, ?)", (ts, 1800.0, 1000.0, 0.0))
            db.commit()

        store = SolarStore(self.db_path)
        count = backfill_flows(store)
        self.assertEqual(count, 2)
        self.assertIsNotNone(store.meta("flows_backfilled"))

        # Prune samples > 400 days old: 2025-08-01 samples vanish, daily self_kwh survives!
        store.prune(datetime(2026, 12, 27, 12, 0))
        self.assertEqual(store.day_samples("2025-08-01"), [])
        by_date = {r["date"]: r for r in store.daily()}
        self.assertEqual((by_date["2025-08-01"]["self_kwh"], by_date["2025-08-01"]["grid_import_kwh"]), (2.0, 1.0))
        self.assertEqual((by_date["2025-08-01"]["kwh"], by_date["2025-08-01"]["clear_index"]), (28.5, 0.94))
        self.assertEqual((by_date["2026-12-20"]["self_kwh"], by_date["2026-12-20"]["grid_import_kwh"]), (1.0, 0.0))


class TestRatesAndSavings(unittest.TestCase):
    def test_validation(self):
        self.assertEqual(validate_month("2026-12"), "2026-12")
        for bad in ("", "2026-13", "2026-00", "2019-12", "2026-1", "bad"):
            self.assertIsNone(validate_month(bad), bad)
        self.assertEqual(validate_rate("11.45678"), 11.4568)
        for bad in ("", None, 0, -2, 250, "nan", float("inf")):
            self.assertIsNone(validate_rate(bad), bad)

    def test_rate_carry_forward_and_monthly_lifetime_totals(self):
        rates = [
            {"month": "2026-12", "php_per_kwh": 12.0, "note": "Dec bill"},
            {"month": "2026-10", "php_per_kwh": 10.5, "note": "Oct bill"},
        ]
        self.assertEqual(rate_for_month("2026-09", rates), (None, None))
        self.assertEqual(rate_for_month("2026-10", rates), (10.5, "2026-10"))
        self.assertEqual(rate_for_month("2026-11", rates), (10.5, "2026-10"))
        self.assertEqual(rate_for_month("2026-12", rates), (12.0, "2026-12"))
        self.assertEqual(rate_for_month("2027-02", rates), (12.0, "2026-12"))

        daily = [
            {"date": "2026-09-15", "self_kwh": 10.0, "grid_import_kwh": 5.0},
            {"date": "2026-10-01", "self_kwh": 20.0, "grid_import_kwh": 10.0},
            {"date": "2026-11-10", "self_kwh": 30.0, "grid_import_kwh": 0.0},
            {"date": "2026-12-01", "self_kwh": 40.0, "grid_import_kwh": 10.0},
            {"date": "2026-12-02", "self_kwh": None, "grid_import_kwh": None},  # cloud-only day ignored
        ]
        sav = build_savings(daily, rates, date(2026, 12, 27))
        self.assertEqual(sav["current_month"]["month"], "2026-12")
        self.assertEqual(sav["current_month"]["self_kwh"], 40.0)
        self.assertEqual(sav["current_month"]["saved_php"], 480.0)
        self.assertEqual(sav["current_month"]["self_pct"], 80.0)
        self.assertFalse(sav["current_month"]["carried"])

        by_m = {m["month"]: m for m in sav["months"]}
        self.assertEqual(list(by_m.keys()), ["2026-12", "2026-11", "2026-10", "2026-09"])
        self.assertTrue(by_m["2026-11"]["carried"])
        self.assertEqual(by_m["2026-11"]["saved_php"], 315.0)
        self.assertIsNone(by_m["2026-09"]["saved_php"])

        life = sav["lifetime"]
        self.assertEqual(life["self_kwh"], 100.0)
        self.assertEqual(life["grid_import_kwh"], 25.0)
        self.assertEqual(life["saved_php"], round(210.0 + 315.0 + 480.0, 2))
        self.assertEqual((life["rated_months"], life["total_months"]), (3, 4))
        self.assertEqual(life["unrated_first_month"], "2026-09")


class TestBrownoutsAndGlitches(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.store = SolarStore(os.path.join(self.dir.name, "m.db"))

    def tearDown(self):
        self.dir.cleanup()

    def test_brownout_sample_join_short_multi_and_glitch_separation(self):
        # 2-min brownout inside single 09:00 bucket (09:02..09:04) -> 1200 W * 2 min = 0.04 kWh
        self.store.add_samples([
            {"t": datetime(2026, 12, 20, 9, 0), "pv_w": 0, "soc": 82.0, "load_w": 1200.0, "grid_w": 0.0},
        ])
        # 35-min brownout (14:02..14:37) across 8 buckets: 14:00 (3m) + 6x5m (30m) + 14:35 (2m) = 35m
        socs = [88.0, 84.0, 79.0, 75.0, 71.0, 72.0, 74.0, 76.0]
        loads = [900.0, 1200.0, 2150.0, 1500.0, 1000.0, 1000.0, 1000.0, 1000.0]
        self.store.add_samples([
            {"t": datetime(2026, 12, 25, 14, 0) + timedelta(minutes=5 * i), "pv_w": 200.0,
             "soc": socs[i], "load_w": loads[i], "grid_w": 0.0}
            for i in range(8)
        ])
        alarms = [
            {"id": 1, "code": "inv:9", "title": "Grid power lost", "started": "2026-12-10 08:00", "ended": "2026-12-10 08:00"},  # <1m ignored
            {"id": 2, "code": "inv:9", "title": "Grid power lost", "started": "2026-12-20 09:02", "ended": "2026-12-20 09:04"},
            {"id": 3, "code": "inv:9", "title": "Grid power lost", "started": "2026-12-25 14:02", "ended": "2026-12-25 14:37"},
            # Companion glitches during the 14:02 brownout -> should NOT clutter glitch counter
            {"id": 4, "code": "inv:14", "title": "Grid phase fault", "started": "2026-12-25 14:02", "ended": "2026-12-25 14:05"},
            {"id": 5, "code": "inv:17", "title": "Grid voltage out of range", "started": "2026-12-25 14:01", "ended": "2026-12-25 14:04"},
            {"id": 6, "code": "inv:29", "title": "Grid frequency out of range", "started": "2026-12-25 14:02", "ended": "2026-12-25 14:03"},
            # Standalone glitches outside any brownout
            {"id": 7, "code": "inv:17", "title": "Grid voltage out of range", "started": "2026-11-15 19:00", "ended": "2026-11-15 19:01"},
            {"id": 8, "code": "inv:29", "title": "Grid frequency out of range", "started": "2026-12-26 11:10", "ended": "2026-12-26 11:11"},
            {"id": 9, "code": "inv:14", "title": "Grid phase fault", "started": "2026-12-26 16:40", "ended": "2026-12-26 16:41"},
            # Unrelated hardware alarm
            {"id": 10, "code": "inv:18", "title": "Insulation failure", "started": "2026-12-26 12:00", "ended": "2026-12-26 12:10"},
        ]
        res = build_brownouts(alarms, self.store.samples_between, datetime(2026, 12, 27, 10, 0))
        self.assertEqual(len(res["events"]), 2)
        # Newest first: Dec 25 then Dec 20
        e1, e2 = res["events"]
        self.assertEqual((e1["duration_min"], e1["start_soc"], e1["min_soc"], e1["peak_load_w"]), (35, 88.0, 71.0, 2150))
        expected_kwh = round((900 * 3 + (1200 + 2150 + 1500 + 1000 + 1000 + 1000) * 5 + 1000 * 2) / 60000.0, 2)
        self.assertEqual(e1["backup_kwh"], expected_kwh)
        self.assertEqual((e2["duration_min"], e2["start_soc"], e2["min_soc"], e2["peak_load_w"], e2["backup_kwh"]),
                         (2, 82.0, 82.0, 1200, 0.04))

        self.assertEqual(res["summary"]["total_count"], 2)
        self.assertEqual(res["summary"]["this_month_count"], 2)
        self.assertFalse(res["summary"]["active"])

        # Only the 3 standalone glitches count (2 this month)
        g = res["glitches"]
        self.assertEqual((g["total"], g["this_month"], g["last_at"]), (3, 2, "2026-12-26 16:40"))
        self.assertEqual({c["code"]: c["count"] for c in g["by_code"]}, {"inv:14": 1, "inv:17": 1, "inv:29": 1})

    def test_live_pending_samples_feed_today_savings_and_ongoing_brownout(self):
        now = [datetime(2026, 12, 27, 10, 0, 10)]
        rec = Recorder(self.store, now=lambda: now[0])
        for i in range(4):
            rec.add({"pv_w": 1500.0, "soc": 90.0 - i * 3, "load_w": 1200.0, "grid_w": 0.0, "batt_w": 300.0, "errors": 0})
            now[0] += timedelta(minutes=5)
        self.store.save_rate("2026-12", 12.0, "Dec")
        self.store.open_alarm("inv:9", "Grid power lost", datetime(2026, 12, 27, 10, 2))

        ledger = build_ledger(self.store, recorder=rec, now=datetime(2026, 12, 27, 10, 17, 30))
        # Today's live samples (10:00, 10:05, 10:10, 10:15 = 15 min @ 1200W = 0.30 kWh) appear even before hourly flush!
        self.assertEqual(ledger["savings"]["current_month"]["self_kwh"], 0.3)
        self.assertEqual(ledger["savings"]["current_month"]["saved_php"], 3.6)

        bo = ledger["brownouts"]
        self.assertTrue(bo["summary"]["active"])
        self.assertEqual(len(bo["events"]), 1)
        ev = bo["events"][0]
        self.assertTrue(ev["ongoing"])
        self.assertEqual((ev["start_soc"], ev["min_soc"], ev["peak_load_w"]), (90.0, 81.0, 1200))
        self.assertGreater(ev["backup_kwh"], 0.25)

    def test_dense_1min_csv_samples_do_not_double_count_backup_kwh(self):
        # 10 one-minute samples at 1200 W over a 10-min brownout = 0.20 kWh (not 5x = 1.00 kWh!)
        self.store.add_samples([
            {"t": datetime(2026, 6, 8, 6, m), "pv_w": 0.0, "soc": 80.0 - m * 0.2, "load_w": 1200.0, "grid_w": 0.0}
            for m in range(10)
        ])
        alarms = [{"id": 1, "code": "inv:9", "title": "Grid power lost",
                   "started": "2026-06-08 06:00", "ended": "2026-06-08 06:10"}]
        ev, = build_brownouts(alarms, self.store.samples_between, datetime(2026, 12, 27, 12, 0))["events"]
        self.assertEqual((ev["duration_min"], ev["backup_kwh"]), (10, 0.2))


if __name__ == "__main__":
    unittest.main()
