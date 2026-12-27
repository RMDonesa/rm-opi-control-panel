"""GoodWe SEMS+ historical alarm backfill, deduplication, and 7-metric cloud_daily archive."""
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sems_history as sh  # noqa: E402
from solar_ledger import build_ledger  # noqa: E402
from solar_store import SolarStore  # noqa: E402

PHT = timezone(timedelta(hours=8))


def ms(y, mo, d, h, mi):
    return str(int(datetime(y, mo, d, h, mi, tzinfo=PHT).timestamp() * 1000))


class FakeCloud:
    def __init__(self, created="2026-04-17T14:39:19", alarms=None, stats=None):
        self.created = created
        self.alarms = alarms or []
        self.stats = stats or []
        self.alarm_ranges = []
        self.stat_ranges = []

    def get_station_info(self):
        return {"createTime": self.created}

    def get_alarms(self, start, end):
        self.alarm_ranges.append((start, end))
        return [a for a in self.alarms if start <= a["_day"] <= end]

    def get_daily_stats(self, start, end):
        self.stat_ranges.append((start, end))
        return self.stats


class TestSemsHistory(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.dir.name, "m.db")

    def tearDown(self):
        self.dir.cleanup()

    def test_alarm_code_mapping(self):
        self.assertEqual(sh.map_cloud_alarm("E-G3-0-0", "Grid Power Outage")[0], "inv:9")
        self.assertEqual(sh.map_cloud_alarm("E-G3-0-2-0302", "Grid Line UV Level2")[0], "inv:17")
        self.assertEqual(sh.map_cloud_alarm("E-G3-0-6-0102", "Grid UF Level2")[0], "inv:29")
        self.assertEqual(sh.map_cloud_alarm("E-G3-0-5-0002", "Grid OF Level2")[0], "inv:29")
        self.assertEqual(sh.map_cloud_alarm("E-G3-0-12", "Grid Waveform Abnormal")[0], "inv:14")
        self.assertEqual(sh.map_cloud_alarm("E-B1-0-1", "Battery Low")[0], "cloud:E-B1-0-1")

    def test_full_backfill_chunks_dedupes_local_and_archives_7_metrics(self):
        # Start from an old alarms table without source/external_id to verify migration
        with closing(sqlite3.connect(self.db_path)) as db:
            db.execute("CREATE TABLE alarms (id INTEGER PRIMARY KEY, code TEXT, title TEXT, started TEXT, ended TEXT)")
            db.execute("INSERT INTO alarms (code, title, started, ended) VALUES ('inv:9', 'Grid power lost', '2026-12-14 10:06', '2026-12-14 14:27')")
            db.commit()
        store = SolarStore(self.db_path)
        # Seed a local daily row (must NOT be overwritten) and a cloud-only gap day (self_kwh=None, SHOULD be filled)
        store.save_daily({"date": "2026-05-09", "kwh": 37.0, "self_kwh": 33.9, "grid_import_kwh": 0.9, "samples": 288})
        store.save_daily({"date": "2026-05-08", "kwh": 35.0, "self_kwh": None, "grid_import_kwh": None, "samples": 50})

        raw_alarms = [
            # >24h brownout on June 8..9 (28h 30m)
            {"_day": "2026-06-08", "warningid": "w-jun8", "warning_code": "E-G3-0-0", "warningNameEn": "Grid Power Outage",
             "happentime": ms(2026, 6, 8, 6, 0), "recoverytime": ms(2026, 6, 9, 10, 30), "status": 1},
            # Standalone glitch on Nov 23
            {"_day": "2026-11-23", "warningid": "w-nov23", "warning_code": "E-G3-0-2", "warningNameEn": "Grid Undervoltage Protection",
             "happentime": ms(2026, 11, 23, 15, 10), "recoverytime": ms(2026, 11, 23, 15, 11), "status": 1},
            # Duplicate of local Dec 14 10:06 alarm (1 min off) -> MUST NOT duplicate
            {"_day": "2026-12-14", "warningid": "w-dec14", "warning_code": "E-G3-0-0", "warningNameEn": "Grid Power Outage",
             "happentime": ms(2026, 12, 14, 10, 7), "recoverytime": ms(2026, 12, 14, 14, 28), "status": 1},
        ]
        stats = [
            {"item": "proSystemTotalStats", "statisticsList": [{"date": "2026-04-17", "val": 5.0}, {"date": "2026-05-08", "val": 35.2}, {"date": "2026-05-09", "val": 37.4}]},
            {"item": "proConsumStats", "statisticsList": [{"date": "2026-04-17", "val": 7.9}, {"date": "2026-05-08", "val": 31.0}, {"date": "2026-05-09", "val": 34.4}]},
            {"item": "proSelfConsumStats", "statisticsList": [{"date": "2026-04-17", "val": 7.9}, {"date": "2026-05-08", "val": 30.0}, {"date": "2026-05-09", "val": 33.6}]},
            {"item": "proPurchaseStats", "statisticsList": [{"date": "2026-04-17", "val": 0.0}, {"date": "2026-05-08", "val": 1.0}, {"date": "2026-05-09", "val": 0.8}]},
            {"item": "proGridStats", "statisticsList": [{"date": "2026-04-17", "val": 0.0}]},
            {"item": "proCharStats", "statisticsList": [{"date": "2026-04-17", "val": 2.0}]},
            {"item": "proDischarStats", "statisticsList": [{"date": "2026-04-17", "val": 5.4}]},
        ]
        cloud = FakeCloud(alarms=raw_alarms, stats=stats)
        now = datetime(2026, 12, 27, 14, 0)
        res = sh.sync_cloud_history(store, cloud, full=True, now=now, tz=PHT)

        # 90-day chunking across Apr 17..Dec 27 = 3 chunks
        self.assertEqual(len(cloud.alarm_ranges), 3)
        self.assertEqual((res["alarms_added"], res["cloud_days"], res["daily_filled"]), (2, 3, 2))

        # Re-syncing is 100% idempotent
        res2 = sh.sync_cloud_history(store, cloud, full=True, now=now, tz=PHT)
        self.assertEqual((res2["alarms_added"], res2["daily_filled"]), (0, 0))

        # Verify cloud_daily holds all 7 metrics permanently
        cd = {r["date"]: r for r in store.cloud_daily()}
        self.assertEqual((cd["2026-04-17"]["batt_charge_kwh"], cd["2026-04-17"]["batt_discharge_kwh"]), (2.0, 5.4))

        # Verify daily filled Apr 17 and May 08 without touching local May 09
        daily = {r["date"]: r for r in store.daily()}
        self.assertEqual((daily["2026-04-17"]["self_kwh"], daily["2026-04-17"]["samples"]), (7.9, 0))
        self.assertEqual(daily["2026-05-08"]["self_kwh"], 30.0)
        self.assertEqual(daily["2026-05-09"]["self_kwh"], 33.9)

        # Verify ledger sees both June 8 (1710 min = 28.5h) and Dec 14 (no duplicate!) + 1 glitch
        led = build_ledger(store, now=now)
        self.assertEqual(led["brownouts"]["tracking_since"], "2026-04-17")
        self.assertEqual([(e["started"], e["duration_min"]) for e in led["brownouts"]["events"]],
                         [("2026-12-14 10:06", 261), ("2026-06-08 06:00", 1710)])
        self.assertEqual(led["brownouts"]["glitches"]["total"], 1)


if __name__ == "__main__":
    unittest.main()
