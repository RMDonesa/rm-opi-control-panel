"""cctv_ptz: sign-in gate, input checks, and every nudge ends with a stop."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask  # noqa: E402

import cctv_ptz  # noqa: E402

CAMS = {"cam_49": {"ip": "192.0.2.49", "type": "icsee"}, "cam_91": {"ip": "192.0.2.91", "type": "tapo"}}


def make_client(role):
    app = Flask(__name__)
    app.secret_key = "test"
    cctv_ptz._state["get_cameras"] = lambda: CAMS
    if "cctv_ptz" not in app.blueprints:
        app.register_blueprint(cctv_ptz.bp)
    client = app.test_client()
    if role:
        with client.session_transaction() as s:
            s["user_role"] = role
    return client


class TestRoute(unittest.TestCase):
    def post(self, role, cam="cam_49", body=None):
        return make_client(role).post(f"/api/cctv_ptz/{cam}", json=body or {"direction": "up"})

    def test_guest_refused_member_allowed(self):
        with mock.patch.object(cctv_ptz, "nudge") as n:
            self.assertEqual(self.post(None).status_code, 403)
            n.assert_not_called()
            self.assertEqual(self.post("member").status_code, 200)
            n.assert_called_once()

    def test_bad_direction_and_unknown_cam(self):
        with mock.patch.object(cctv_ptz, "nudge") as n:
            self.assertEqual(self.post("admin", body={"direction": "spin"}).status_code, 400)
            self.assertEqual(self.post("admin", cam="cam_1").status_code, 404)
            n.assert_not_called()

    def test_admin_nudges_with_capped_time(self):
        with mock.patch.object(cctv_ptz, "nudge") as n:
            r = self.post("admin", body={"direction": "left", "secs": 30})
            self.assertEqual(r.status_code, 200)
            n.assert_called_once_with(CAMS["cam_49"], "cam_49", "left", cctv_ptz.MAX_NUDGE_SECS,
                                      cctv_ptz.DEFAULT_SPEED)

    def test_speed_is_clamped_and_defaults(self):
        with mock.patch.object(cctv_ptz, "nudge") as n:
            self.post("admin", body={"direction": "left", "secs": 0.2, "speed": 99})
            self.post("admin", body={"direction": "left", "secs": 0.2, "speed": "x"})
            self.post("admin", body={"direction": "left", "secs": 0.2, "speed": 1})
        self.assertEqual([c.args[4] for c in n.call_args_list], [8, cctv_ptz.DEFAULT_SPEED, 1])

    def test_slow_speed_scales_onvif_velocity(self):
        cam = {"ip": "192.0.2.91", "type": "tapo"}
        with mock.patch.object(cctv_ptz.cctv_clients, "resolve_camera_creds", return_value=("u", "p", False)), \
             mock.patch.object(cctv_ptz, "nudge_onvif") as o:
            cctv_ptz.nudge(cam, "cam_91", "left", 0.2, 1)
        self.assertAlmostEqual(o.call_args.args[3], -0.1)

    def test_busy_camera_returns_429(self):
        lock = cctv_ptz._cam_lock("cam_49")
        lock.acquire()
        try:
            with mock.patch.object(cctv_ptz, "nudge") as n:
                self.assertEqual(self.post("admin").status_code, 429)
                n.assert_not_called()
        finally:
            lock.release()

    def test_camera_error_is_502_without_details(self):
        with mock.patch.object(cctv_ptz, "nudge", side_effect=OSError("secret-ish detail")):
            r = self.post("admin")
            self.assertEqual(r.status_code, 502)
            self.assertNotIn("secret", r.get_data(as_text=True))

    def test_fixed_tapo_refused_and_hidden(self):
        cctv_ptz._support.clear()
        with mock.patch.object(cctv_ptz, "_tapo_has_ptz", return_value=False), \
             mock.patch.object(cctv_ptz.cctv_clients, "resolve_camera_creds", return_value=("u", "p", False)), \
             mock.patch.object(cctv_ptz, "nudge") as n:
            self.assertEqual(self.post("admin", cam="cam_91").status_code, 409)
            n.assert_not_called()
            cams = make_client("admin").get("/api/cctv_ptz/cams").get_json()["cams"]
            self.assertEqual(cams, ["cam_49"])

    def test_ptz_tapo_listed_and_cached(self):
        cctv_ptz._support.clear()
        with mock.patch.object(cctv_ptz, "_tapo_has_ptz", return_value=True) as probe, \
             mock.patch.object(cctv_ptz.cctv_clients, "resolve_camera_creds", return_value=("u", "p", False)):
            c = make_client("admin")
            self.assertEqual(c.get("/api/cctv_ptz/cams").get_json()["cams"], ["cam_49", "cam_91"])
            c.get("/api/cctv_ptz/cams")
            self.assertEqual(probe.call_count, 1)

    def test_probe_error_hides_but_is_not_cached(self):
        cctv_ptz._support.clear()
        with mock.patch.object(cctv_ptz, "_tapo_has_ptz", side_effect=OSError), \
             mock.patch.object(cctv_ptz.cctv_clients, "resolve_camera_creds", return_value=("u", "p", False)):
            self.assertFalse(cctv_ptz.has_ptz("cam_91", CAMS["cam_91"]))
        self.assertNotIn("cam_91", cctv_ptz._support)

    def test_member_gets_cam_list_guest_does_not(self):
        with mock.patch.object(cctv_ptz, "has_ptz", return_value=True):
            self.assertEqual(make_client("member").get("/api/cctv_ptz/cams").get_json()["cams"], list(CAMS))
            self.assertEqual(make_client(None).get("/api/cctv_ptz/cams").get_json()["cams"], [])


class TestNudgeStops(unittest.TestCase):
    def test_dvrip_sends_start_then_stop(self):
        sent = []
        sock = mock.Mock()
        with mock.patch.object(cctv_ptz.cctv_clients, "_dvrip_login",
                               return_value=(sock, {"Ret": 100, "SessionID": "0x1"})), \
             mock.patch.object(cctv_ptz.cctv_clients, "_dvrip_send",
                               side_effect=lambda s, sid, seq, mid, p: sent.append((mid, p))), \
             mock.patch.object(cctv_ptz.cctv_clients, "_dvrip_recv", return_value=(1, 1400, {"Ret": 100})), \
             mock.patch.object(cctv_ptz.time, "sleep"):
            cctv_ptz.nudge_dvrip("192.0.2.49", "admin", "h", True, "DirectionUp", 0.4, 2)
        ptz = [p["OPPTZControl"]["Parameter"]["Preset"] for mid, p in sent if mid == 1400]
        self.assertEqual(ptz, [65535, -1])
        steps = [p["OPPTZControl"]["Parameter"]["Step"] for mid, p in sent if mid == 1400]
        self.assertEqual(steps, [2, 2])
        sock.close.assert_called()

    def test_dvrip_stops_even_when_refused(self):
        sent = []
        with mock.patch.object(cctv_ptz.cctv_clients, "_dvrip_login",
                               return_value=(mock.Mock(), {"Ret": 100, "SessionID": "0x1"})), \
             mock.patch.object(cctv_ptz.cctv_clients, "_dvrip_send",
                               side_effect=lambda s, sid, seq, mid, p: sent.append(mid)), \
             mock.patch.object(cctv_ptz.cctv_clients, "_dvrip_recv", return_value=(1, 1400, {"Ret": 103})):
            with self.assertRaises(cctv_ptz.PtzError):
                cctv_ptz.nudge_dvrip("192.0.2.49", "admin", "h", True, "DirectionUp", 0.4)
        self.assertEqual(sent.count(1400), 2)

    def test_onvif_stops_even_if_sleep_interrupted(self):
        actions = []
        with mock.patch.object(cctv_ptz, "_onvif_post",
                               side_effect=lambda url, u, p, action, body: actions.append(action.rsplit("/", 1)[-1])), \
             mock.patch.object(cctv_ptz.time, "sleep", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                cctv_ptz.nudge_onvif("192.0.2.91", "u", "p", 0.5, 0, 0, 0.4)
        self.assertEqual(actions, ["ContinuousMove", "Stop"])


if __name__ == "__main__":
    unittest.main()
