"""The Tapo switch: CCTV or 3D printer, never both. No network, no camera."""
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

URL = "/api/cctv_cameras/tapo"


class Saved(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.path = os.path.join(tmp.name, "cams.json")
        cc.setup(self.path)
        self.addCleanup(cc.setup, os.path.join(tmp.name, "none.json"))

    def test_starts_as_cctv_and_survives_restart_and_other_changes(self):
        self.assertEqual(cc.tapo_use(), "cctv")
        self.assertTrue(cc.in_use("cam_91"))
        cc.set_tapo_use("printer")
        cc.set_order(cc.ids()[::-1])
        cc.add("cam_60", "Shed", "10.0.100.60", "icsee", "viewer", "dummy-pw")
        cc.setup(self.path)
        self.assertEqual(cc.tapo_use(), "printer")
        self.assertFalse(cc.in_use("cam_91"))
        self.assertTrue(cc.in_use("cam_49"))
        self.assertIn("cam_91", cc.ids())  # still known: order and settings are kept

    def test_bad_values(self):
        for bad in ("", None, "both", ["cctv"]):
            with self.assertRaises(ValueError):
                cc.set_tapo_use(bad)
        with open(self.path, "w") as fh:
            fh.write('{"tapo_use": ["x"]}')
        cc.setup(self.path)
        self.assertEqual(cc.tapo_use(), "cctv")

    def test_alarm_stops_and_keeps_its_settings(self):
        said = []
        mgr = cctv_alarm.CctvAlarmManager(os.path.join(self.dir, "a.json"), say_fn=lambda *a, **k: said.append(a))
        rows = [{"camera": "cam_91", "start": "00:00", "end": "23:59", "methods": ["tts"]}]
        mgr.update_config({"mode": "armed", "schedules": rows, "cameras": {"cam_91": {"name": "Sala"}}})
        self.addCleanup(mgr.stop)
        with mock.patch.object(threading.Thread, "start", lambda self: None):
            mgr.start()
            self.assertIn("cam_91", mgr._workers)
            stop_event = mgr._workers["cam_91"][0]
            cc.set_tapo_use("printer")
            mgr.reload_cameras()
            self.assertTrue(stop_event.is_set())
            self.assertNotIn("cam_91", mgr._workers)
            self.assertEqual(mgr.handle_camera_event("cam_91", "human", "x"), "disabled")
            self.assertEqual(said, [])
            st = mgr.get_status()
            cam = st["cameras"]["cam_91"]
            self.assertTrue(cam["away"] and cam["enabled"])  # enabled is what the settings page saves back
            self.assertFalse(cam["armed_now"])
            self.assertNotIn("cam_91", st["armed_cameras"])
            self.assertFalse(cctv_alarm.status_for_role(st, False)["cameras"]["cam_91"]["enabled"])
            cc.set_tapo_use("cctv")
            mgr.reload_cameras()
            self.assertIn("cam_91", mgr._workers)
        st = mgr.get_status()
        self.assertEqual((st["cameras"]["cam_91"]["name"], st["schedules"][0]["camera"]), ("Sala", "cam_91"))


class Routes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod, cls.app = app_harness.load()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        cc.setup(os.path.join(tmp.name, "cams.json"))
        active = mock.patch.object(self.mod.auth_sessions, "is_active", return_value=True)
        active.start()
        self.addCleanup(active.stop)
        self.addCleanup(self.mod._cctv_cameras_changed)
        self.addCleanup(cc.setup, os.path.join(tmp.name, "none.json"))

    def client(self, role):
        c = self.app.test_client()
        c.environ_base["HTTP_SEC_FETCH_SITE"] = "same-origin"
        with c.session_transaction() as s:
            s.update(user_role=role, user_email=role + "@example.com", sid="x")
        return c

    def test_only_admin_can_switch(self):
        self.assertEqual(self.client("member").post(URL, json={"use": "printer"}).status_code, 403)
        self.assertEqual(self.client("admin").post(URL, json={"use": "both"}).status_code, 400)
        self.assertEqual(self.client("admin").post(URL, json=["printer"]).status_code, 400)
        self.assertEqual(cc.tapo_use(), "cctv")

    def test_printer_mode_leaves_cctv(self):
        admin = self.client("admin")
        data = admin.post(URL, json={"use": "printer"}).get_json()
        self.assertEqual(data["tapo_use"], "printer")
        self.assertNotIn("cam_91", [c["id"] for c in data["cams"]])
        self.assertIn("cam_91", [c["id"] for c in data["all"]])
        member = self.client("member").get("/api/cctv_cameras").get_json()
        self.assertNotIn("cam_91", [c["id"] for c in member["cams"]])
        self.assertNotIn("all", member)
        self.assertNotIn("cam_91", self.mod.CCTV_EMERGENCY.cams)
        self.assertNotIn("cam_91", self.mod._cctv_live_cameras())
        self.assertEqual(admin.get("/api/cctv_frame/cam_91").status_code, 409)
        admin.post(URL, json={"use": "cctv"})
        self.assertIn("cam_91", self.mod.CCTV_EMERGENCY.cams)
        self.assertIn("cam_91", self.mod._cctv_live_cameras())

    def test_emergency_list_from_env_also_drops_it(self):
        with mock.patch.dict(os.environ, CCTV_EMERGENCY_CAMS="cam_49 cam_91"):
            self.client("admin").post(URL, json={"use": "printer"})
            self.assertEqual(self.mod.CCTV_EMERGENCY.cams, ["cam_49"])
            self.client("admin").post(URL, json={"use": "cctv"})
            self.assertEqual(self.mod.CCTV_EMERGENCY.cams, ["cam_49", "cam_91"])

    def test_cctv_mode_leaves_the_printer(self):
        admin = self.client("admin")
        for url in ("/api/camera/stream", "/api/camera/snapshot", "/api/printers/camera/elegoo_cc2?source=tapo"):
            self.assertEqual(admin.get(url).status_code, 409, url)
        with mock.patch.object(self.mod.CAM3D_TIMELAPSE, "start") as start:
            r = admin.post("/api/camera/timelapse", json={"action": "start", "duration": 60})
            self.assertEqual(r.status_code, 409)
            start.assert_not_called()
        self.assertEqual(admin.get("/api/camera/timelapse_status").get_json()["tapo_use"], "cctv")

    def test_open_printer_stream_ends_when_switched(self):
        cc.set_tapo_use("printer")
        cap = mock.MagicMock()
        cap.read.return_value = (True, "frame")
        jpg = mock.MagicMock()
        jpg.tobytes.return_value = b"jpg"
        with mock.patch.object(self.mod.cv2, "VideoCapture", return_value=cap), \
                mock.patch.object(self.mod.cv2, "imencode", return_value=(True, jpg)):
            stream = self.mod.gen_tapo_stream()
            next(stream)
            cc.set_tapo_use("cctv")
            self.assertEqual(list(stream), [])
        cap.release.assert_called_once()

    def test_no_switch_during_a_timelapse(self):
        cc.set_tapo_use("printer")
        for state in ("recording", "rendering"):
            with mock.patch.object(self.mod.CAM3D_TIMELAPSE, "_state", state):
                r = self.client("admin").post(URL, json={"use": "cctv"})
                self.assertEqual(r.status_code, 409)
                self.assertIn("timelapse", r.get_json()["message"])
        self.assertEqual(cc.tapo_use(), "printer")


if __name__ == "__main__":
    unittest.main()
