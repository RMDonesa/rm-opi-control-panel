"""Camera list, the add / remove / reorder routes, and the camera check. No network."""
import json
import os
import stat
import sys
import tempfile
import types
import unittest
from unittest import mock

try:
    import flask
except ImportError:
    raise unittest.SkipTest("flask not installed")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cctv_alarm  # noqa: E402
import cctv_cameras as cc  # noqa: E402
import cctv_cameras_admin as admin  # noqa: E402
import cctv_clients  # noqa: E402
import cctv_probe  # noqa: E402

BUILTIN = ["cam_49", "cam_54", "cam_79", "cam_93", "cam_91"]
NEW = {"name": "Shed", "ip": "10.0.100.60", "type": "icsee", "user": "viewer", "password": "dummy-pw"}


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.path = os.path.join(tmp.name, "config", "cctv_cameras.json")
        cc.setup(self.path)
        self.addCleanup(cc.setup, os.path.join(tmp.name, "none.json"))


class Registry(Base):
    def test_default_order_has_tapo_last(self):
        self.assertEqual(cc.ids(), BUILTIN)

    def test_add_keeps_tapo_last_and_survives_a_restart(self):
        cc.add("cam_60", "Shed", "10.0.100.60", "icsee", "viewer", "dummy-pw")
        self.assertEqual(cc.ids(), BUILTIN[:-1] + ["cam_60", "cam_91"])
        self.assertEqual(stat.S_IMODE(os.stat(self.path).st_mode), 0o600)
        cc.setup(self.path)
        self.assertEqual(cc.ids()[-2], "cam_60")
        self.assertNotIn("dummy-pw", json.dumps(cc.cameras()))
        self.assertEqual(cctv_clients.resolve_camera_creds("cam_60", "icsee"), ("viewer", "dummy-pw", False))

    def test_order(self):
        cc.set_order(BUILTIN[::-1])
        cc.setup(self.path)
        self.assertEqual(cc.ids(), BUILTIN[::-1])
        for bad in (None, BUILTIN[:-1], BUILTIN + ["cam_1"], [["cam_49"]] * 5):
            with self.assertRaises(ValueError):
                cc.set_order(bad)

    def test_built_in_cannot_be_removed(self):
        with self.assertRaises(ValueError):
            cc.remove("cam_49")

    def test_broken_file_gives_the_built_in_list(self):
        os.makedirs(os.path.dirname(self.path))
        for text in ("{", "[]", '{"order": 5, "added": {"cam_60": {"name": "x"}, "bad": {}}}'):
            with open(self.path, "w") as fh:
                fh.write(text)
            cc.setup(self.path)
            self.assertEqual(cc.ids(), BUILTIN)


class Alarm(Base):
    def test_manager_follows_the_list_and_keeps_settings(self):
        mgr = cctv_alarm.CctvAlarmManager(os.path.join(self.dir, "alarm.json"), say_fn=lambda *a, **k: None)
        mgr.update_config({"cameras": {"cam_49": {"name": "Gate", "enabled": False}}})
        cc.add("cam_60", "Shed", "10.0.100.60", "icsee", "viewer", "dummy-pw")
        cc.set_order(["cam_60"] + BUILTIN)
        mgr.reload_cameras()
        st = mgr.get_status()
        self.assertEqual(st["camera_order"], ["cam_60"] + BUILTIN)
        self.assertEqual((st["cameras"]["cam_49"]["name"], st["cameras"]["cam_49"]["enabled"]), ("Gate", False))
        self.assertEqual(cctv_alarm.status_for_role(st, False)["camera_order"], st["camera_order"])
        stop = mock.Mock()
        mgr._workers["cam_60"] = (stop, None)
        cc.remove("cam_60")
        mgr.reload_cameras()
        stop.set.assert_called_once()
        self.assertNotIn("cam_60", mgr.get_status()["cameras"])


class Routes(Base):
    def setUp(self):
        super().setUp()
        self.calls, self.rc, self.changed = [], 0, 0
        app = flask.Flask(__name__)
        app.secret_key = "test-only"
        app.register_blueprint(admin.bp)

        def runner(argv, input="", **_kw):
            self.calls.append((argv[-1], input))
            return types.SimpleNamespace(returncode=self.rc, stdout="go2rtc refused cam_60_high", stderr="")

        def changed():
            self.changed += 1
        saved = dict(admin._state)
        admin._state.update(get_cameras=lambda: {"cam_49": {"name": "Gate"}}, on_change=changed, runner=runner)
        self.addCleanup(admin._state.update, saved)
        p = mock.patch.object(cctv_probe, "sources", return_value=["high rtsp://x", "low rtsp://y"])
        self.sources = p.start()
        self.addCleanup(p.stop)
        self.web = app.test_client()
        self.role("admin")

    def role(self, name):
        with self.web.session_transaction() as s:
            s["user_role"] = name

    def test_member_sees_names_only_and_cannot_change(self):
        self.role("member")
        cams = self.web.get("/api/cctv_cameras").get_json()["cams"]
        self.assertEqual(cams[0], {"id": "cam_49", "name": "Gate"})
        self.assertEqual([self.web.post("/api/cctv_cameras", json=NEW).status_code,
                          self.web.post("/api/cctv_cameras/order", json={"order": BUILTIN}).status_code,
                          self.web.delete("/api/cctv_cameras/cam_60").status_code], [403, 403, 403])
        self.role("")
        self.assertEqual(self.web.get("/api/cctv_cameras").status_code, 401)

    def test_add_then_remove(self):
        res = self.web.post("/api/cctv_cameras", json=NEW)
        self.assertEqual(res.status_code, 200)
        self.assertNotIn("dummy-pw", res.get_data(as_text=True))
        self.assertTrue(self.calls[0][0].endswith("cctv_camera.sh add cam_60"))
        self.assertEqual(self.calls[0][1], "high rtsp://x\nlow rtsp://y\n")
        self.assertEqual(self.web.post("/api/cctv_cameras", json=NEW).status_code, 409)
        self.assertEqual(self.web.delete("/api/cctv_cameras/cam_60").status_code, 200)
        self.assertEqual((cc.ids(), self.changed), (BUILTIN, 2))
        self.assertEqual(self.web.delete("/api/cctv_cameras/cam_49").status_code, 404)

    def test_nothing_is_saved_when_the_check_or_the_nas_fails(self):
        self.rc = 4
        self.assertEqual(self.web.post("/api/cctv_cameras", json=NEW).status_code, 502)
        self.sources.side_effect = cctv_probe.ProbeError("wrong password")
        res = self.web.post("/api/cctv_cameras", json=NEW)
        self.assertEqual((res.status_code, res.get_json()["message"]), (502, "wrong password"))
        self.assertEqual((len(self.calls), cc.ids(), self.changed), (1, BUILTIN, 0))

    def test_nas_is_undone_when_the_pi_cannot_save(self):
        with mock.patch.object(cc, "add", side_effect=OSError):
            self.assertEqual(self.web.post("/api/cctv_cameras", json=NEW).status_code, 500)
        self.assertTrue(self.calls[-1][0].endswith("remove cam_60"))

    def test_bad_input_never_reaches_the_camera(self):
        for bad in ({"name": ""}, {"name": "<b>"}, {"ip": "8.8.8.8"}, {"ip": "127.0.0.1"}, {"ip": "x; reboot"},
                    {"type": "other"}, {"user": "a b"}, {"user": "a/b"}, {"password": ""}, {"password": "a\nb"}):
            self.assertEqual(self.web.post("/api/cctv_cameras", json={**NEW, **bad}).status_code, 400, bad)
        self.assertEqual(self.web.post("/api/cctv_cameras", data="[]", content_type="application/json").status_code, 400)
        self.assertFalse(self.sources.called)

    def test_order(self):
        self.assertEqual(self.web.post("/api/cctv_cameras/order", json={"order": BUILTIN[::-1]}).get_json()["cams"][0]["id"], "cam_91")
        self.assertEqual(self.web.post("/api/cctv_cameras/order", json=[]).status_code, 409)


class Probe(unittest.TestCase):
    def icsee(self, ret, video=lambda *_a: True):
        with mock.patch.object(cctv_clients, "_dvrip_login", return_value=(mock.Mock(), {"Ret": ret})), \
                mock.patch.object(cctv_probe, "rtsp_has_video", side_effect=video):
            return cctv_probe.sources("cam_60", "icsee", "192.0.2.60", "viewer", "p@ss/1")

    def test_icsee_sources(self):
        lines = self.icsee(100, lambda _ip, path, *_a: "channel=1" in path)
        self.assertEqual([x.split(" ")[0] for x in lines], ["high", "low", "low", "audio", "talk"])
        self.assertIn("_channel=1_stream=0", lines[0])
        self.assertEqual(lines[2], "low ffmpeg:cam_60_low#video=h264#hardware=vaapi")
        self.assertNotIn("p@ss", lines[0])
        self.assertIn("viewer:p%40ss%2F1@", lines[-1])
        self.assertFalse(any(c in line.split(" ", 1)[1] for line in lines for c in ' "\\'))

    def test_errors(self):
        for ret, text in ((203, "refused"), (205, "locked")):
            with self.assertRaisesRegex(cctv_probe.ProbeError, text):
                self.icsee(ret)
        with self.assertRaisesRegex(cctv_probe.ProbeError, "no video"):
            self.icsee(100, lambda *_a: False)
        with mock.patch.object(cctv_clients, "_dvrip_login", side_effect=OSError), \
                self.assertRaisesRegex(cctv_probe.ProbeError, "No iCSee"):
            cctv_probe.sources("cam_60", "icsee", "192.0.2.60", "u", "p")

    def test_tapo_answers_the_digest_challenge(self):
        sent = []

        def reply(_ip, _url, auth=""):
            sent.append(auth)
            return "RTSP/1.0 200 OK\r\n\r\nm=video 0" if auth else 'RTSP/1.0 401 No\r\nWWW-Authenticate: Digest realm="r", nonce="n"\r\n\r\n'
        with mock.patch.object(cctv_probe, "_rtsp_request", side_effect=reply):
            lines = cctv_probe.sources("cam_60", "tapo", "192.0.2.60", "u", "p")
        self.assertIn("/stream1", lines[0])
        self.assertIn('realm="r"', sent[1])


if __name__ == "__main__":
    unittest.main()
