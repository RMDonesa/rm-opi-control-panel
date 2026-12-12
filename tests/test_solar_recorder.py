"""Storage, buffering and history import."""
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import solar_recorder  # noqa: E402
from solar_store import SolarStore  # noqa: E402


class TestRecorder(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.store = SolarStore(os.path.join(self.dir.name, "solar_metrics.db"))
        self.now = datetime(2026, 12, 12, 10, 0, 5)
        self.rec = solar_recorder.Recorder(self.store, now=lambda: self.now)

    def tearDown(self):
        self.dir.cleanup()

    def test_readings_average_into_five_minute_rows(self):
        for pv in (1000, 2000, 3000):
            self.rec.add({"pv_w": pv, "e_day": pv / 1000, "errors": 1 if pv == 2000 else 0, "soc": None})
            self.now += timedelta(minutes=1)
        self.rec.flush(closing=True)
        row, = self.store.day_samples("2026-12-12")
        self.assertEqual((row["pv_w"], row["e_day"], row["errors"], row["soc"]), (2000, 3.0, 1, None))
        self.assertEqual(row["t"], datetime(2026, 12, 12, 10, 0))

    def test_failed_save_keeps_rows(self):
        self.rec.add({"pv_w": 5})
        with mock.patch.object(self.store, "add_samples", side_effect=OSError("disk")):
            self.rec.flush(closing=True)
        self.rec.flush()
        self.assertEqual(len(self.store.day_samples("2026-12-12")), 1)

    def test_csv_import_skips_header_and_failed_reads(self):
        lines = ["Time,PV Power (W),Battery SOC (%)", "2026-12-12 09:46,5968.0,61,4167,10,1800,0,0,0,50.7,34.1",
                 "2026-12-12 09:51,0.0,62,0.0,0.0,0.0,0,0,0,50.7,34.1", "2026-12-12 20:00,0.0,88,-1051,8,1059", "bad\x00"]
        got = list(solar_recorder.parse_csv(lines))
        self.assertEqual([r["t"].strftime("%H:%M") for r in got], ["09:46", "20:00"])
        self.assertEqual((got[0]["inv_temp"], got[1]["inv_temp"]), (50.7, None))

    def test_cloud_curve_flips_battery_sign(self):
        s, = solar_recorder.curve_samples({"pSystem": [{"tp": "2026-12-12 11:30:00", "power": 1.3}, {"tp": "2026-12-12 11:31:00", "power": 1}],
                                           "pBat": [{"tp": "2026-12-12 11:30:00", "power": 0.6}], "soc": []})
        self.assertEqual((s["pv_w"], s["batt_w"], s["soc"]), (1300, -600, None))

    def test_import_never_overwrites_live_rows(self):
        t = datetime(2026, 12, 12, 10)
        self.store.add_samples([{"t": t, "pv_w": 1}])
        self.store.add_samples([{"t": t, "pv_w": 2}])
        self.assertEqual(self.store.day_samples("2026-12-12")[0]["pv_w"], 1)

    def test_backup_copy_is_readable(self):
        self.store.add_cleaning("2026-12-01", "hose")
        self.assertEqual(SolarStore(self.store.backup()).cleanings()[0]["notes"], "hose")


if __name__ == "__main__":
    unittest.main()
