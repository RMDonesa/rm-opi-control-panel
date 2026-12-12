"""Local-first solar source, and the cloud client's failure handling."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sems_client  # noqa: E402
from solar_source import SolarSource, from_station  # noqa: E402

READING = {"pv_w": 2494, "m1_v": 247.7, "m1_a": 5.5, "s1_a": 5.5, "s2_a": 0.0, "m1_w": 1368, "m2_v": 254.4,
           "m2_a": 4.3, "m2_w": 1126, "vac": 236.1, "iac": 9.9, "freq": 59.98, "grid_w": 23, "load_w": 1247,
           "backup_w": 1257, "inv_temp": 52.5, "batt_v": 53.3, "batt_a": 26.4, "batt_w": -1341, "mode": 1,
           "errors": 0, "status": "Normal", "e_total": 8153.4, "e_day": 35.3, "e_load_day": 26.1,
           "bms_temp": 34.6, "charge_limit": 0, "discharge_limit": 225, "soc": 99, "soh": 100}


class Clock:
    now = 1000.0

    def __call__(self):
        return self.now


class TestSource(unittest.TestCase):
    def setUp(self):
        self.local, self.cloud, self.clock, self.seen = mock.Mock(), mock.Mock(), Clock(), []
        self.local.read.return_value = dict(READING)
        self.src = SolarSource(self.local, self.cloud, self.seen.append, clock=self.clock)

    def test_local_reading_is_used_and_cloud_left_alone(self):
        self.assertTrue(self.src.poll_local())
        data = self.src.get_station_data()
        d, pf = data["inverter"][0]["d"], data["powerflow"]
        self.assertEqual((d["eDay"], d["euseDay"], d["fac1"], d["warning"]), (35.3, 26.1, 59.98, "Normal"))
        self.assertEqual((pf["pv"], pf["betteryStatus"], pf["soc"]), ("2494(W)", -1, "99"))
        self.cloud.get_station_data.assert_not_called()
        self.assertEqual(self.src.status(), {"source": "local", "age_s": 0})
        self.assertEqual(len(self.seen), 1)

    def test_stale_local_falls_back_to_cloud_and_is_recorded(self):
        self.src.poll_local()
        self.local.read.side_effect = RuntimeError("timeout")
        self.clock.now += 400
        self.assertFalse(self.src.poll_local())
        self.cloud.get_station_data.return_value = self.src._station(READING)
        self.assertIsNotNone(self.src.get_station_data())
        self.assertEqual(self.src.status()["source"], "cloud")
        self.assertEqual(self.seen[-1]["pv_w"], 2494)

    def test_both_down_gives_none_and_records_nothing(self):
        self.local.read.side_effect = RuntimeError("timeout")
        self.cloud.get_station_data.return_value = None
        self.src.poll_local()
        self.assertIsNone(self.src.get_station_data())
        self.assertEqual(self.seen, [])

    def test_cloud_missing_values_become_gaps(self):
        st = self.src._station(READING)
        st["inverter"][0]["d"].update(vac1=0.0, fac1=0.0)
        r = from_station(st)
        self.assertIsNone(r["vac"])
        self.assertIsNone(r["freq"])
        self.assertEqual(r["batt_w"], -1341)


class TestCloudClient(unittest.TestCase):
    def client(self):
        c = sems_client.DirectSEMS("station", "acct", "pw")
        c.token_data, c.token_time = {"uid": "u", "token": "t"}, 9e12
        return c

    def test_failed_power_call_returns_none_not_zero(self):
        with mock.patch.object(sems_client.requests, "post", side_effect=OSError("down")):
            self.assertIsNone(self.client().get_station_data())

    def test_expired_token_is_retried_once_only(self):
        c = self.client()
        resp = mock.Mock(json=lambda: {"code": "C0602"})

        def login():
            c.token_data, c.token_time = {"uid": "u", "token": "t"}, 9e12
            return True
        with mock.patch.object(sems_client.requests, "post", return_value=resp) as post, \
                mock.patch.object(c, "login", side_effect=login):
            self.assertIsNone(c.get_station_data())
            self.assertEqual(post.call_count, 2)

    def test_energy_from_one_minute_curve(self):
        pts = [(f"2026-12-12 10:{m:02d}:00", 6.0) for m in range(0, 31)]
        self.assertAlmostEqual(sems_client.energy_kwh(pts), 3.0)


if __name__ == "__main__":
    unittest.main()
