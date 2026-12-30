"""A camera at another place (Redtop): watch and move it like the others, but never in the alarm. No network."""
import os
import sys
import tempfile
import threading
import unittest
from unittest import mock

try:
    import flask  # noqa: F401
except ImportError:
    raise unittest.SkipTest("flask not installed")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app_harness  # noqa: E402
import cctv_alarm  # noqa: E402
import cctv_cameras as cc  # noqa: E402
import cctv_cameras_admin as admin  # noqa: E402
import cctv_probe  # noqa: E402
import cctv_ptz_home as home  # noqa: E402

REDTOP = ("cam_200", "Redtop Main", "10.0.10.200", "icsee", "viewer", "dummy-pw")
FORM = {"name": "Redtop Main", "ip": "10.0.10.200", "type": "icsee", "user": "viewer", "password": "dummy-pw"}


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.path = os.path.join(tmp.name, "cams.json")
        cc.setup(self.path)
        self.addCleanup(cc.setup, os.path.join(tmp.name, "none.json"))


class Saved(Base):
    def test_survives_a_restart(self):
        cc.add(*REDTOP, remote=True)
        cc.add("cam_60", "Shed", "10.0.100.60", "icsee", "viewer", "dummy-pw")
        cc.setup(self.path)
        self.assertTrue(cc.is_remote("cam_200"))
        self.assertFalse(cc.is_remote("cam_60") or cc.is_remote("cam_49"))
        self.assertEqual(list(cc.remote_cameras()), ["cam_200"])
        self.assertNotIn("cam_200", cc.home_cameras())
        self.assertIn("cam_200", cc.ids())

    def test_the_alarm_never_gets_it(self):
        cc.add(*REDTOP, remote=True)
        said = []
        mgr = cctv_alarm.CctvAlarmManager(os.path.join(self.dir, "a.json"), say_fn=lambda *a, **k: said.append(a))
        rows = [{"camera": "cam_200", "start": "00:00", "end": "23:59", "methods": ["tts"]}]
        mgr.update_config({"mode": "armed", "schedules": rows, "cameras": {"cam_200": {"enabled": True}}})
        self.addCleanup(mgr.stop)
        with mock.patch.object(threading.Thread, "start", lambda self: None):
            mgr.start()
        self.assertNotIn("cam_200", mgr._workers)
        self.assertEqual(mgr.handle_camera_event("cam_200", "human", "x"), "disabled")
        st = mgr.get_status()
        self.assertNotIn("cam_200", st["cameras"])
        self.assertEqual((st["schedules"], said), ([], []))

    def test_goes_home_once_after_a_move_from_here(self):
        cc.add(*REDTOP, remote=True)
        cams, now = cc.cameras(), 1_000_000
        self.addCleanup(home._moved.clear)
        home._moved.clear()
        with mock.patch.dict(home._homes, {"cam_200": 1.0, "cam_49": 1.0}, clear=True), \
                mock.patch.dict(home._last, {}, clear=True), mock.patch.object(home, "_auto_off", set()), \
                mock.patch.dict(home._state, {"get_cameras": lambda: cams}), \
                mock.patch.object(home, "run_preset") as go:
            self.assertEqual(home.tick(now), ["cam_49"])  # nobody moved Redtop's camera from here
            home.note_move("cam_200")
            home._last["cam_200"] = now
            self.assertEqual(home.tick(now + 60), [])
            go.side_effect = OSError
            self.assertEqual(home.tick(now + 400), [])    # link down: tried again later
            go.side_effect = None
            self.assertEqual(home.tick(now + 800), ["cam_200", "cam_49"])
            self.assertEqual(home.tick(now + 1200), ["cam_49"])


class Sources(unittest.TestCase):
    def test_smaller_hd_only_when_remote(self):
        plain = ["high rtsp://a", "low rtsp://b"]
        with mock.patch.object(cctv_probe, "_icsee", side_effect=lambda *_a: list(plain)):
            self.assertEqual(cctv_probe.sources(*REDTOP[:1], "icsee", *REDTOP[2:3], "u", "p"), plain)
            lines = cctv_probe.sources("cam_200", "icsee", "10.0.10.200", "u", "p", True)
        self.assertEqual(lines, ["high rtsp://a", "high ffmpeg:cam_200_high#video=h264#hardware=vaapi#width=1280",
                                 "low rtsp://b"])


class Routes(Base):
    @classmethod
    def setUpClass(cls):
        cls.mod, cls.app = app_harness.load()

    def setUp(self):
        super().setUp()
        self.calls = []
        for p in (mock.patch.object(self.mod.auth_sessions, "is_active", return_value=True),
                  mock.patch.object(admin, "_nas", side_effect=lambda *a: self.calls.append(a)),
                  mock.patch.object(cctv_probe, "sources", return_value=["high rtsp://x", "low rtsp://y"])):
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self.mod._cctv_cameras_changed)
        self.addCleanup(cc.setup, os.path.join(self.dir, "none.json"))

    def client(self, role):
        c = self.app.test_client()
        c.environ_base["HTTP_SEC_FETCH_SITE"] = "same-origin"
        with c.session_transaction() as s:
            s.update(user_role=role, user_email=role + "@example.com", sid="x")
        return c

    def test_an_address_elsewhere_needs_the_tick(self):
        for remote in ({}, {"remote": False}, {"remote": "on"}):
            res = self.client("admin").post("/api/cctv_cameras", json={**FORM, **remote})
            self.assertEqual(res.status_code, 400)
            self.assertIn("another place", res.get_json()["message"])
        self.assertEqual(self.calls, [])

    def test_added_everywhere_except_alarm_and_emergency(self):
        res = self.client("admin").post("/api/cctv_cameras", json={**FORM, "remote": True})
        self.assertEqual(res.status_code, 200, res.get_json())
        self.assertEqual(self.calls[0][:2], ("add-remote", "cam_200"))
        row = [c for c in self.client("member").get("/api/cctv_cameras").get_json()["cams"] if c["id"] == "cam_200"]
        self.assertEqual(row, [{"id": "cam_200", "name": "Redtop Main", "remote": True}])
        self.assertEqual(self.mod._cctv_live_cameras()["cam_200"]["ip"], "10.0.10.200")  # move, sound, record
        self.assertNotIn("cam_200", self.mod.CCTV_EMERGENCY.cams)
        self.assertNotIn("cam_200", self.mod.get_cctv_alarm_manager().get_status()["cameras"])
        with mock.patch.dict(os.environ, {"CCTV_EMERGENCY_CAMS": "cam_49,cam_200"}):
            self.mod._sync_emergency_cams()
            self.assertEqual(self.mod.CCTV_EMERGENCY.cams, ["cam_49"])
        self.assertEqual(self.client("admin").delete("/api/cctv_cameras/cam_200").status_code, 200)
        self.assertNotIn("cam_200", self.mod._cctv_live_cameras())


if __name__ == "__main__":
    unittest.main()
