"""Each alert type reaches the right ntfy category, and the alarms work with or without ntfy."""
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
SAME = {"Origin": "http://localhost"}


class Base(unittest.TestCase):
    def setUp(self):
        self.order = []
        for target, name, kw in ((opi.auth_sessions, "is_active", {"return_value": True}),
                                 (opi.threading, "Thread", {"side_effect": self.run_now}),
                                 (opi.ntfy, "notify", {"side_effect": lambda c, *a, **k: self.order.append(c)}),
                                 (opi.ntfy, "repeat", {"side_effect": lambda c, *a, **k: self.order.append(c)}),
                                 (opi, "run_fire_sequence", {"side_effect": lambda *a, **k: self.order.append("siren")}),
                                 (opi, "smoke_alert_is_real", {"return_value": True}),
                                 (opi, "say", {})):
            p = mock.patch.object(target, name, **kw)
            setattr(self, name, p.start())
            self.addCleanup(p.stop)
        self.client = app.test_client()
        self.sign_in("admin")

    def run_now(self, target=None, args=(), **_):
        if getattr(target, "__name__", "") == "run_siren_sequence":
            return mock.Mock(start=lambda: self.order.append("siren"))
        return mock.Mock(start=lambda: target(*args))

    def sign_in(self, role):
        with self.client.session_transaction() as s:
            s.update(user_role=role, user_email="a@example.com", sid="x")

    def post(self, url, body):
        return self.client.post(url, json=body, headers=SAME)


class TestEmergencies(Base):
    def test_earthquake_siren_first_then_phones(self):
        opi.IS_EARTHQUAKE_RUNNING, opi.LAST_EQ_TRIGGER_TIME = False, 0
        self.addCleanup(setattr, opi, "IS_EARTHQUAKE_RUNNING", False)
        self.assertEqual(self.post("/api/webhook/earthquake", {}).status_code, 200)
        self.assertEqual(self.order, ["siren", "earthquake"])
        self.post("/api/webhook/earthquake", {})  # duplicate within 2 minutes
        self.assertEqual(self.order, ["siren", "earthquake"])
        stopped = self.repeat.call_args[1]["stopped"]
        self.assertFalse(stopped())
        self.client.post("/api/stop_earthquake", headers=SAME)
        self.assertTrue(stopped())

    def test_real_smoke_notifies_and_sounds(self):
        self.post("/api/webhook/smoke_alarm", {"room": "Sala"})
        self.assertEqual(self.order, ["fire", "siren"])
        self.assertIn("Sala", self.repeat.call_args[0][1])

    def test_battery_check_and_siren_test_do_not_notify(self):
        self.post("/api/webhook/smoke_alarm", {"room": "Console UI"})
        self.smoke_alert_is_real.return_value = False
        self.post("/api/webhook/smoke_alarm", {"room": "Sala"})
        self.notify.assert_not_called()
        self.repeat.assert_not_called()


class TestIsp(Base):
    def test_phone_alert_does_not_depend_on_the_voice_switch(self):
        with mock.patch.dict(opi.alert_config, isp_failover=False):
            self.client.post("/api/isp_status", data={"active": "PLDT"}, headers=SAME)
            self.notify.reset_mock()
            self.client.post("/api/isp_status", data={"active": "DITO"}, headers=SAME)
        self.say.assert_not_called()
        self.notify.assert_called_once()
        self.assertEqual(self.notify.call_args[0][0], "isp")


class TestSolar(Base):
    def names(self, voice, phone):
        with mock.patch.dict(opi.alert_config, inverter_alarm=voice), \
                mock.patch.object(opi.ntfy, "configured", return_value=True), \
                mock.patch.object(opi.ntfy, "settings", return_value={"solar": phone}):
            return set(opi._solar_alarm_channels("t", "m", "spoken", False))

    def test_inverter_alarm_channels(self):
        self.assertEqual(self.names(True, True), {"ntfy", "Pushover", "Telegram", "Voice"})
        self.assertEqual(self.names(True, False), {"Pushover", "Telegram", "Voice"})
        self.assertEqual(self.names(False, True), {"ntfy"})

    def test_notice(self):
        with mock.patch.dict(opi.alert_config, low_soc=False):
            opi.solar_notice("low_soc", "Battery at 20 percent.", "Low battery")
        self.say.assert_not_called()
        self.assertEqual(self.notify.call_args[0][0], "solar")


class TestRoutes(Base):
    def test_admin_only(self):
        self.sign_in("member")
        self.assertIn(self.client.get("/api/ntfy", headers=SAME).status_code, (401, 403))
        self.assertIn(self.post("/api/ntfy/test", {"category": "isp"}).status_code, (401, 403))

    def test_save_and_read(self):
        self.assertFalse(self.post("/api/ntfy", {"isp": False}).get_json()["switches"]["isp"])
        data = self.client.get("/api/ntfy", headers=SAME).get_json()
        self.assertEqual((data["switches"]["isp"], data["switches"]["fire"], data["configured"]), (False, True, False))
        self.post("/api/ntfy", {"isp": True})
        self.assertEqual(self.post("/api/ntfy", ["x"]).status_code, 400)

    def test_test_button(self):
        self.assertEqual(self.post("/api/ntfy/test", {"category": "nope"}).status_code, 400)
        with mock.patch.object(opi.ntfy, "send", return_value=(True, "Sent")) as send:
            self.assertEqual(self.post("/api/ntfy/test", {"category": "fire"}).status_code, 200)
        self.assertLess(send.call_args[1].get("priority", 3), 5)


if __name__ == "__main__":
    unittest.main()
