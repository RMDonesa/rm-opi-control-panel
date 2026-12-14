"""A smoke alert must never be dropped because Tuya failed, and Test Fire must play the siren."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import flask  # noqa: F401
    import numpy  # noqa: F401
    import google.oauth2  # noqa: F401
except ImportError:
    raise unittest.SkipTest("flask, numpy or google-auth not installed")
import app_harness  # noqa: E402

opi, app = app_harness.load()
URL = "/api/webhook/smoke_alarm"


def status(value, code="smoke_sensor_status"):
    return {"success": True, "result": [{"code": "battery_state", "value": "high"}, {"code": code, "value": value}]}


class TestDecision(unittest.TestCase):
    def check(self, reply, online):
        with mock.patch.object(opi.tinytuya, "Cloud") as cloud, \
                mock.patch.object(opi.os, "system", return_value=0 if online else 256) as ping:
            if isinstance(reply, Exception):
                cloud.side_effect = reply
            else:
                cloud.return_value.getstatus.return_value = reply
            return opi.smoke_alert_is_real("id", "10.0.100.9", "Sala"), ping.called

    def test_tuya_decides_when_it_answers(self):
        self.assertEqual(self.check(status("alarm"), False), (True, False))
        self.assertEqual(self.check(status("alarm", "1"), False), (True, False))
        self.assertEqual(self.check(status("normal"), True), (False, False))

    def test_any_tuya_failure_uses_the_backup_check(self):
        for reply in (OSError("no internet"), None, {}, {"success": False, "code": 28841002, "msg": "expired"},
                      {"Error": "x", "Err": "913"}, {"success": True, "result": []}, {"result": None}):
            with self.subTest(reply=reply):
                self.assertEqual(self.check(reply, True), (True, True))
                self.assertEqual(self.check(reply, False), (False, True))


class TestWebhook(unittest.TestCase):
    def setUp(self):
        for target, name, kw in ((opi.auth_sessions, "is_active", {"return_value": True}),
                                 (opi.threading, "Thread", {"side_effect": self.run_now}),
                                 (opi, "run_fire_sequence", {}),
                                 (opi, "smoke_alert_is_real", {"return_value": True})):
            p = mock.patch.object(target, name, **kw)
            setattr(self, name, p.start())
            self.addCleanup(p.stop)
        self.client = app.test_client()

    @staticmethod
    def run_now(target=None, args=(), **_):
        return mock.Mock(start=lambda: target(*args))

    def post(self, room, role=None, headers=None):
        if role:
            with self.client.session_transaction() as s:
                s.update(user_role=role, user_email="a@example.com", sid="x")
        return self.client.post(URL, json={"room": room}, headers=headers or {"Origin": "http://localhost"})

    def test_admin_test_button_plays_the_siren(self):
        self.assertEqual(self.post("Console UI", "admin").get_json()["status"], "processing")
        self.run_fire_sequence.assert_called_once_with("Console UI", test=True)

    def test_only_admins_can_play_it(self):
        self.assertEqual(self.post("Console UI", "member").status_code, 401)
        device = mock.patch.dict(os.environ, DEVICE_TOKEN_SMOKE=40 * "s")
        device.start()
        self.addCleanup(device.stop)
        r = app.test_client().post(URL, json={"room": "Console UI"}, headers={"X-Device-Token": "s" * 40})
        self.assertEqual(r.get_json()["status"], "ignored")
        self.run_fire_sequence.assert_not_called()

    def test_real_rooms(self):
        self.post("Sala", "admin")
        self.run_fire_sequence.assert_called_once_with("Sala")
        self.smoke_alert_is_real.return_value = False
        self.post("Kitchen", "admin")
        self.assertEqual(self.run_fire_sequence.call_count, 1)
        self.assertEqual(self.post("Test", "admin").get_json()["status"], "ignored")


if __name__ == "__main__":
    unittest.main()
