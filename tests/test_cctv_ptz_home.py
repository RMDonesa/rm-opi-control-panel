"""cctv_ptz_home: admin gate, save/go/clear, persistence, and the idle auto-return."""
import json
import os
import sys
import tempfile
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask  # noqa: E402

import cctv_ptz  # noqa: E402
import cctv_ptz_home as home  # noqa: E402

CAMS = {"cam_49": {"ip": "192.0.2.49", "type": "icsee"}, "cam_91": {"ip": "192.0.2.91", "type": "tapo"}}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, "data", "homes.json")
        self.app = Flask(__name__)
        self.app.secret_key = "test"
        cctv_ptz._state["get_cameras"] = lambda: CAMS
        self.app.register_blueprint(cctv_ptz.bp)
        home._last.clear()
        home.setup(self.app, lambda: CAMS, self.path, start_loop=False)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(cctv_ptz._state.update,
                        {"on_move": lambda c: None, "homes": lambda: []})

    def client(self, role):
        c = self.app.test_client()
        if role:
            with c.session_transaction() as s:
                s["user_role"] = role
        return c

    def post(self, role, action, cam="cam_49"):
        return self.client(role).post(f"/api/cctv_ptz/{cam}/home", json={"action": action})


class TestRoute(Base):
    def test_non_admin_refused(self):
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(self.post("member", "save").status_code, 403)
            self.assertEqual(self.post(None, "go").status_code, 403)
            rp.assert_not_called()

    def test_bad_action_and_unknown_cam(self):
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(self.post("admin", "spin").status_code, 400)
            self.assertEqual(self.post("admin", "save", cam="cam_1").status_code, 404)
            rp.assert_not_called()

    def test_go_without_saved_home_is_409(self):
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(self.post("admin", "go").status_code, 409)
            rp.assert_not_called()

    def test_save_persists_then_go_and_clear(self):
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(self.post("admin", "save").status_code, 200)
            rp.assert_called_with("cam_49", CAMS["cam_49"], "SetPreset")
            with open(self.path) as fh:
                self.assertIn("cam_49", json.load(fh))
            self.assertEqual(self.post("admin", "go").status_code, 200)
            rp.assert_called_with("cam_49", CAMS["cam_49"], "GotoPreset")
            self.assertEqual(self.post("admin", "clear").status_code, 200)
            self.assertEqual(home.home_ids(), [])

    def test_cams_list_reports_homes(self):
        with mock.patch.object(home, "run_preset"):
            self.post("admin", "save")
        with mock.patch.object(cctv_ptz, "has_ptz", return_value=True):
            data = self.client("admin").get("/api/cctv_ptz/cams").get_json()
        self.assertEqual(data["homes"], ["cam_49"])

    def test_camera_error_is_502_and_not_saved(self):
        with mock.patch.object(home, "run_preset", side_effect=cctv_ptz.PtzError("Camera refused (Ret=500)")):
            r = self.post("admin", "save")
        self.assertEqual(r.status_code, 502)
        self.assertEqual(home.home_ids(), [])

    def test_tapo_refused_by_run_preset(self):
        with self.assertRaises(cctv_ptz.PtzError):
            home.run_preset("cam_91", CAMS["cam_91"], "GotoPreset")

    def test_reload_from_file(self):
        with mock.patch.object(home, "run_preset"):
            self.post("admin", "save")
        home._homes.clear()
        home.setup(Flask(__name__), lambda: CAMS, self.path, start_loop=False)
        self.assertEqual(home.home_ids(), ["cam_49"])


class TestTick(Base):
    def setUp(self):
        super().setUp()
        home._homes["cam_49"] = time.time()

    def test_waits_for_idle_then_returns_and_waits_again(self):
        now = 1_000_000.0
        home._last["cam_49"] = now
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(home.tick(now + home.IDLE_SECS - 1), [])
            self.assertEqual(home.tick(now + home.IDLE_SECS), ["cam_49"])
            rp.assert_called_once_with("cam_49", CAMS["cam_49"], "GotoPreset")
            self.assertEqual(home.tick(now + home.IDLE_SECS + 10), [])

    def test_joystick_move_restarts_timer(self):
        cctv_ptz._state["on_move"]("cam_49")
        with mock.patch.object(home, "run_preset") as rp:
            home.tick(time.time() + 1)
            rp.assert_not_called()

    def test_skips_camera_in_use(self):
        lock = cctv_ptz._cam_lock("cam_49")
        lock.acquire()
        try:
            with mock.patch.object(home, "run_preset") as rp:
                self.assertEqual(home.tick(time.time() + home.IDLE_SECS * 2), [])
                rp.assert_not_called()
        finally:
            lock.release()

    def test_camera_error_does_not_stop_loop(self):
        with mock.patch.object(home, "run_preset", side_effect=OSError("down")):
            self.assertEqual(home.tick(time.time() + home.IDLE_SECS * 2), [])


if __name__ == "__main__":
    unittest.main()
