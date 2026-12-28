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
        home._homes.clear()
        home._auto_off.clear()
        home.setup(self.app, lambda: CAMS, self.path, start_loop=False)
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(cctv_ptz._state.update,
                        {"on_move": lambda c: None, "homes": lambda: [], "positions": lambda: {},
                         "auto_off": lambda: []})
        self.addCleanup(home._auto_off.clear)

    def client(self, role):
        c = self.app.test_client()
        if role:
            with c.session_transaction() as s:
                s["user_role"] = role
        return c

    def post(self, role, action, cam="cam_49"):
        return self.client(role).post(f"/api/cctv_ptz/{cam}/home", json={"action": action})


class TestRoute(Base):
    def test_member_cannot_save_or_clear_and_guest_refused(self):
        home._homes["cam_49"] = time.time()
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(self.post("member", "save").status_code, 403)
            self.assertEqual(self.post("member", "clear").status_code, 403)
            self.assertEqual(self.post(None, "go").status_code, 403)
            rp.assert_not_called()
        self.assertEqual(home.home_ids(), ["cam_49"])

    def test_member_can_go_home(self):
        home._homes["cam_49"] = time.time()
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(self.post("member", "go").status_code, 200)
            rp.assert_called_once_with("cam_49", CAMS["cam_49"], "GotoPreset", home.HOME_PRESET)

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
            rp.assert_called_with("cam_49", CAMS["cam_49"], "SetPreset", home.HOME_PRESET)
            with open(self.path) as fh:
                self.assertIn("cam_49", json.load(fh))
            self.assertEqual(self.post("admin", "go").status_code, 200)
            rp.assert_called_with("cam_49", CAMS["cam_49"], "GotoPreset", home.HOME_PRESET)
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


class TestPositions(Base):
    def pos(self, role, action, slot):
        return self.client(role).post("/api/cctv_ptz/cam_49/home", json={"action": action, "slot": slot})

    def test_save_go_and_reload(self):
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(self.pos("admin", "go", 2).status_code, 409)
            self.assertEqual(self.pos("admin", "save", 2).get_json()["positions"], [2])
            rp.assert_called_once_with("cam_49", CAMS["cam_49"], "SetPreset", 12)
            self.assertEqual(self.pos("member", "go", 2).status_code, 200)
            rp.assert_called_with("cam_49", CAMS["cam_49"], "GotoPreset", 12)
            self.pos("admin", "save", 1)
        self.assertEqual(home.home_ids(), [])  # a position never turns on auto-return
        home._positions.clear()
        home.setup(Flask(__name__), lambda: CAMS, self.path, start_loop=False)
        self.assertEqual(home.positions(), {"cam_49": [1, 2]})
        data = self.client("member").get("/api/cctv_ptz/cams").get_json()
        self.assertEqual(data["positions"], {"cam_49": [1, 2]})
        self.assertEqual(self.pos("admin", "clear", 1).get_json()["positions"], [2])

    def test_member_cannot_save_and_bad_slots_refused(self):
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(self.pos("member", "save", 1).status_code, 403)
            for bad in (0, 5, "1", True, 1.0, [1]):
                self.assertEqual(self.pos("admin", "save", bad).status_code, 400, bad)
            rp.assert_not_called()

    def test_going_to_a_position_restarts_the_return_timer(self):
        home._homes["cam_49"] = 1.0
        home._last["cam_49"] = 0
        home._positions["cam_49"] = [3]
        with mock.patch.object(home, "run_preset"):
            self.pos("member", "go", 3)
            self.assertEqual(home.tick(time.time() + home.idle_secs() - 5), [])
            self.assertEqual(home.tick(time.time() + home.idle_secs() + 5), ["cam_49"])

    def test_failed_save_is_not_remembered(self):
        with mock.patch.object(home, "run_preset", side_effect=OSError):
            self.assertEqual(self.pos("admin", "save", 1).status_code, 502)
        self.assertEqual(home.positions(), {})


class TestSettings(Base):
    URL = "/api/cctv_ptz/settings"

    def test_admin_only(self):
        for role in ("member", None):
            self.assertEqual(self.client(role).get(self.URL).status_code, 403)
            self.assertEqual(self.client(role).post(self.URL, json={"idle_minutes": 9}).status_code, 403)
        self.assertEqual(home.idle_minutes(), 5)

    def test_save_applies_and_survives_restart(self):
        c = self.client("admin")
        self.assertEqual(c.get(self.URL).get_json()["idle_minutes"], 5)
        self.assertEqual(c.post(self.URL, json={"idle_minutes": 12}).status_code, 200)
        self.assertEqual(home.idle_secs(), 720)
        self.assertEqual(c.get("/api/cctv_ptz/cams").get_json()["idle_minutes"], 12)
        home._state["idle_min"] = 5
        home.setup(Flask(__name__), lambda: CAMS, self.path, start_loop=False)
        self.assertEqual(home.idle_minutes(), 12)

    def test_bad_values_refused(self):
        c = self.client("admin")
        for bad in (0, 121, -1, 2.5, "7", None, True):
            self.assertEqual(c.post(self.URL, json={"idle_minutes": bad}).status_code, 400, bad)
        self.assertEqual(c.post(self.URL, json=[1]).status_code, 400)
        self.assertEqual(home.idle_minutes(), 5)

    def test_tick_uses_saved_minutes(self):
        self.client("admin").post(self.URL, json={"idle_minutes": 10})
        home._homes["cam_49"] = 1.0
        home._last["cam_49"] = 1_000_000.0
        with mock.patch.object(home, "run_preset"):
            self.assertEqual(home.tick(1_000_000.0 + 599), [])
            self.assertEqual(home.tick(1_000_000.0 + 600), ["cam_49"])


class TestAutoOff(Base):
    URL = "/api/cctv_ptz/settings"
    TWO = {"cam_49": CAMS["cam_49"], "cam_54": {"ip": "192.0.2.54", "type": "icsee", "name": "Gate"}}

    def setUp(self):
        super().setUp()
        home._state["get_cameras"] = lambda: self.TWO
        home._homes.update({"cam_49": 1.0, "cam_54": 1.0})
        home._last.update({"cam_49": 0, "cam_54": 0})
        self.admin = self.client("admin")

    def switch(self, **cams):
        return self.admin.post(self.URL, json={"auto_home": cams})

    def test_get_lists_cameras_with_a_home_in_camera_order(self):
        home._homes["cam_gone"] = 1.0
        self.assertEqual(self.admin.get(self.URL).get_json()["cameras"],
                         [{"id": "cam_49", "name": "cam_49", "auto_home": True},
                          {"id": "cam_54", "name": "Gate", "auto_home": True}])

    def test_tick_skips_off_camera_only(self):
        r = self.switch(cam_54=False)
        self.assertEqual([c["auto_home"] for c in r.get_json()["cameras"]], [True, False])
        with mock.patch.object(home, "run_preset"):
            self.assertEqual(home.tick(1_000_000.0), ["cam_49"])
            self.assertEqual(home.tick(2_000_000.0), ["cam_49"])

    def test_go_home_still_works_when_off(self):
        self.switch(cam_49=False)
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(self.post("member", "go").status_code, 200)
            rp.assert_called_once_with("cam_49", CAMS["cam_49"], "GotoPreset", home.HOME_PRESET)

    def test_survives_setup_again(self):
        self.switch(cam_54=False)
        home._auto_off.clear()
        home.setup(Flask(__name__), lambda: self.TWO, self.path, start_loop=False)
        self.assertEqual(home._auto_off, {"cam_54"})

    def test_old_or_bad_settings_file(self):
        cases = [({"idle_minutes": 9}, 9, set()),
                 ({"idle_minutes": 9, "auto_off": "cam_49"}, 9, set()),
                 ({"idle_minutes": "x", "auto_off": ["cam_49", 3, None]}, 5, {"cam_49"})]
        for data, minutes, off in cases:
            home._write_json(home._settings_path(), data)
            home.setup(Flask(__name__), lambda: self.TWO, self.path, start_loop=False)
            self.assertEqual((home.idle_minutes(), home._auto_off), (minutes, off), data)

    def test_partial_posts_keep_the_other_value(self):
        self.switch(cam_54=False)
        self.admin.post(self.URL, json={"idle_minutes": 12})
        self.assertEqual(home._auto_off, {"cam_54"})
        self.switch(cam_49=False)
        self.assertEqual((home.idle_minutes(), home._auto_off), (12, {"cam_49", "cam_54"}))
        with open(home._settings_path()) as fh:
            self.assertEqual(json.load(fh), {"idle_minutes": 12, "auto_off": ["cam_49", "cam_54"]})

    def test_bad_posts_change_nothing(self):
        bad = [{}, [1], {"auto_home": {"cam_1": False}}, {"auto_home": {"cam_49": 0}},
               {"auto_home": {"cam_49": "false"}}, {"auto_home": ["cam_49"]}, {"auto_home": None},
               {"idle_minutes": 9, "auto_home": {"cam_1": False}},
               {"idle_minutes": 0, "auto_home": {"cam_49": False}}]
        for body in bad:
            self.assertEqual(self.admin.post(self.URL, json=body).status_code, 400, body)
        self.assertEqual((home.idle_minutes(), home._auto_off), (5, set()))
        self.assertFalse(os.path.exists(home._settings_path()))

    def test_member_refused(self):
        r = self.client("member").post(self.URL, json={"auto_home": {"cam_49": False}})
        self.assertEqual(r.status_code, 403)
        self.assertEqual(home._auto_off, set())

    def test_switching_on_waits_a_full_period(self):
        self.switch(cam_49=False, cam_54=False)
        before = time.time()
        self.switch(cam_49=True)
        with mock.patch.object(home, "run_preset"):
            self.assertEqual(home.tick(before + home.idle_secs() - 1), [])
            self.assertEqual(home.tick(time.time() + home.idle_secs()), ["cam_49"])

    def test_cams_list_reports_auto_off(self):
        self.switch(cam_49=False, cam_54=False)
        with mock.patch.object(cctv_ptz, "has_ptz", return_value=True):
            data = self.admin.get("/api/cctv_ptz/cams").get_json()
        self.assertEqual(data["auto_off"], ["cam_49"])


class TestTick(Base):
    def setUp(self):
        super().setUp()
        home._homes["cam_49"] = time.time()

    def test_waits_for_idle_then_returns_and_waits_again(self):
        now = 1_000_000.0
        home._last["cam_49"] = now
        with mock.patch.object(home, "run_preset") as rp:
            self.assertEqual(home.tick(now + home.idle_secs() - 1), [])
            self.assertEqual(home.tick(now + home.idle_secs()), ["cam_49"])
            rp.assert_called_once_with("cam_49", CAMS["cam_49"], "GotoPreset")
            self.assertEqual(home.tick(now + home.idle_secs() + 10), [])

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
                self.assertEqual(home.tick(time.time() + home.idle_secs() * 2), [])
                rp.assert_not_called()
        finally:
            lock.release()

    def test_camera_error_does_not_stop_loop(self):
        with mock.patch.object(home, "run_preset", side_effect=OSError("down")):
            self.assertEqual(home.tick(time.time() + home.idle_secs() * 2), [])


if __name__ == "__main__":
    unittest.main()
