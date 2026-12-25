"""Router numbers for the MikroTik tab: parsing, missing parts, and read-only commands."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mikrotik_overview as mo  # noqa: E402

REPLIES = {
    "/system/resource/print": [{"uptime": "1w5d3h", "cpu-load": 7, "free-memory": 600, "total-memory": 1000,
                                "free-hdd-space": 90, "total-hdd-space": 128, "version": "7.16.1 (stable)",
                                "board-name": "hAP ax^2"}],
    "/user/active/print": [{}, {}],
    "/system/health/print": [{"name": "voltage", "value": 24}, {"name": "cpu-temperature", "value": 52}],
    "/ip/hotspot/active/print": [{}] * 14,
    "/ip/dhcp-server/lease/print": [{"status": "bound"}, {"status": "waiting"}, {"status": "bound"}],
    "/interface/print": [
        {"name": "ether1", "type": "ether", "running": True, "disabled": False, "comment": "PLDT"},
        {"name": "ether2", "type": "ether", "running": False, "disabled": False},
        {"name": "ether3", "type": "ether", "running": False, "disabled": True},
        {"name": "bridge", "type": "bridge", "running": True, "disabled": False}],
    "/interface/monitor-traffic": [{"name": "ether1", "rx-bits-per-second": 5000, "tx-bits-per-second": 0}],
}


class FakeApi:
    def __init__(self, fail=(), **replace):
        self.fail, self.replies, self.calls = fail, {**REPLIES, **replace}, []

    def __call__(self, cmd, **params):
        self.calls.append(cmd)
        if cmd in self.fail:
            raise self.fail[cmd]
        yield from self.replies[cmd]

    def close(self):
        pass


class Overview(unittest.TestCase):
    def test_all_values(self):
        d = mo.overview(FakeApi())
        self.assertEqual((d["cpu_load"], d["temperature"], d["hotspot_active"], d["dhcp_bound"], d["users"]),
                         (7, 52, 14, 2, 2))
        self.assertEqual(d["memory"], {"free": 600, "total": 1000, "percent": 40})
        self.assertEqual((d["model"], d["version"], d["storage"]["percent"]), ("hAP ax^2", "7.16.1 (stable)", 30))

    def test_ports_skip_disabled_and_virtual(self):
        ports = mo.overview(FakeApi())["ports"]
        self.assertEqual(ports, [
            {"name": "ether1", "comment": "PLDT", "up": True, "rx": 5000, "tx": 0},
            {"name": "ether2", "comment": "", "up": False, "rx": None, "tx": None}])

    def test_parts_a_router_does_not_have_are_none_not_zero(self):
        optional = [c for c in REPLIES if c != "/system/resource/print"]
        d = mo.overview(FakeApi(fail={c: ValueError("no such command") for c in optional}))
        self.assertEqual(d["cpu_load"], 7)
        for key in ("temperature", "hotspot_active", "dhcp_bound", "users", "ports"):
            self.assertIsNone(d[key], key)

    def test_lost_connection_stops_at_once(self):
        api = FakeApi(fail={"/user/active/print": TimeoutError()})
        with self.assertRaises(OSError):
            mo.overview(api)
        self.assertEqual(len(api.calls), 2)

    def test_old_routeros_health(self):
        d = mo.overview(FakeApi(**{"/system/health/print": [{"voltage": "24", "temperature": "41"}]}))
        self.assertEqual(d["temperature"], 41)

    def test_only_reads(self):
        api = FakeApi()
        mo.overview(api)
        for cmd in api.calls:
            self.assertTrue(cmd.endswith("/print") or cmd == "/interface/monitor-traffic", cmd)


class Route(unittest.TestCase):
    def setUp(self):
        try:
            import app_harness
            self.opi, app = app_harness.load()
        except ImportError as e:
            self.skipTest(f"needs flask and friends: {e}")
        self.app = app
        self.opi._TTL_CACHE.clear()

    def get(self, target="home"):
        with self.app.test_request_context(f"/mikrotik_info?target={target}"):
            return self.opi.mikrotik_info().get_json()

    def test_ok(self):
        with mock.patch.object(self.opi, "get_api", return_value=FakeApi()):
            d = self.get("redtop")
        self.assertEqual((d["status"], d["cpu_load"]), ("success", 7))

    def test_offline_is_an_error_without_numbers_and_is_not_cached(self):
        with mock.patch.object(self.opi, "get_api", side_effect=OSError("timed out")) as api:
            d = self.get()
            self.get()
        self.assertEqual(d["status"], "error")
        self.assertNotIn("cpu_load", d)
        self.assertEqual(api.call_count, 2)


if __name__ == "__main__":
    unittest.main()
