"""Ruijie reader: login, session reuse, no repeated wrong passwords, and only read commands."""
import os
import sys
import unittest
from unittest import mock

import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ruijie_wifi as rw  # noqa: E402

APS = [
    {"serialNumber": "S1", "hostName": "Main", "devModel": "EW1", "ip": "192.0.2.1", "status": "ON",
     "software": "ReyeeOS 1.3;EW_3", "band": "2.4G,5G", "channel": "6,36"},
    {"serialNumber": "S2", "hostName": "", "devModel": "RAP", "ip": "192.0.2.2", "status": "OFF"}]
USERS = [
    {"sn": "S1", "connectType": "wireless", "name": "", "hostName": "Phone", "userIp": "192.0.2.9",
     "mac": "aa:bb", "ssid": "Home", "band": "5G", "rssi": "-54"},
    {"sn": "S1", "connectType": "wire", "hostName": "", "userIp": "192.0.2.8", "mac": "cc:dd", "rssi": ""},
    {"sn": "gone", "connectType": "wireless", "name": "TV", "rssi": ""}]


class Reply:
    def __init__(self, body, status=200, text=""):
        self.body, self.status_code, self.text = body, status, text

    def json(self):
        if self.body is None:
            raise ValueError
        return self.body


class FakeRouter:
    def __init__(self, login=None):
        self.login = login or {"sid": "SECRETSID", "token": "t"}
        self.logins, self.commands, self.expired = 0, [], False

    def get(self, url, **_):
        return Reply(None, text='params.pwd = GibberishAES.enc(passwordEl.value, "k3y")')

    def post(self, url, json=None, **_):
        if url.endswith("/api/auth"):
            self.logins += 1
            self.expired = False
            return Reply({"code": 0, "data": self.login})
        self.commands.append((json["method"], json["params"]["module"]))
        if self.expired:
            return Reply({"msg": "403 Forbidden"}, 403)
        rows = APS if json["params"]["module"] == "ap_list" else USERS
        return Reply({"code": 0, "data": {"code": "0", "list": rows}})


class Client(unittest.TestCase):
    def client(self, router, password="pw"):
        return rw.RuijieClient("192.0.2.1", password, http=router)

    def test_encrypt_matches_the_router(self):
        # Decrypted correctly by the router's own aes.js on 2026-12-31.
        import base64
        text = "U2FsdGVkX18zwEZVF1+NgkUWv5OJHhz+ixOV3k09J0g="
        salt = base64.b64decode(text)[8:16]
        self.assertEqual(rw.encrypt("dummy text 123", "49331e213bd247f1f916e05cb3901196", salt), text)

    def test_groups_users_by_access_point(self):
        d = self.client(FakeRouter()).overview()
        main, off = d["access_points"]
        self.assertEqual((main["name"], main["online"], main["version"], main["channels"]),
                         ("Main", True, "ReyeeOS 1.3", ["2.4G ch 6", "5G ch 36"]))
        self.assertEqual((off["name"], off["online"], off["users"], off["channels"]), ("RAP", False, [], []))
        phone, wired = main["users"]
        self.assertEqual((phone["name"], phone["signal"], phone["wired"]), ("Phone", -54, False))
        self.assertEqual((wired["name"], wired["signal"], wired["wired"]), ("", None, True))
        self.assertEqual([u["name"] for u in d["other_users"]], ["TV"])
        self.assertEqual(d["total_users"], 3)

    def test_one_login_is_reused_and_renewed_when_it_ends(self):
        router = FakeRouter()
        c = self.client(router)
        c.overview()
        c.overview()
        self.assertEqual(router.logins, 1)
        router.expired = True
        c.overview()
        self.assertEqual(router.logins, 2)

    def test_only_read_commands(self):
        router = FakeRouter()
        self.client(router).overview()
        self.assertEqual(router.commands, [("devSta.get", "ap_list"), ("devSta.get", "user_list")])

    def test_refused_password_is_not_tried_again_soon(self):
        router = FakeRouter(login={"lockTime": 0})
        c = self.client(router)
        for _ in range(4):
            with self.assertRaises(rw.RuijieError) as e:
                c.overview()
            self.assertEqual(e.exception.code, "password")
        self.assertEqual(router.logins, 1)
        c.hold_until = 0
        with self.assertRaises(rw.RuijieError):
            c.overview()
        self.assertEqual(router.logins, 2)

    def test_no_password_never_calls_the_router(self):
        with self.assertRaises(rw.RuijieError) as e:
            self.client(None, password="").overview()
        self.assertEqual(e.exception.code, "setup")

    def test_errors_do_not_show_the_session(self):
        router = FakeRouter()
        c = self.client(router)
        c.overview()
        router.post = mock.Mock(side_effect=requests.ConnectionError("http://x/api/cmd?auth=SECRETSID"))
        with self.assertRaises(rw.RuijieError) as e:
            c.overview()
        self.assertEqual(e.exception.code, "offline")
        self.assertNotIn("SECRETSID", str(e.exception))

    def test_unreadable_list_is_an_error_not_an_empty_house(self):
        router = FakeRouter()
        c = self.client(router)
        c.overview()
        router.post = lambda *a, **k: Reply({"code": 0, "data": ""})
        with self.assertRaises(rw.RuijieError):
            c.overview()


try:
    import flask  # noqa: F401
    import app_harness
except ImportError:
    app_harness = None


@unittest.skipIf(app_harness is None, "flask is not installed")
class Route(unittest.TestCase):
    def setUp(self):
        self.opi, self.app = app_harness.load()
        self.opi._TTL_CACHE.pop("ruijie_overview", None)

    def get(self):
        with self.app.test_request_context("/ruijie/overview"):
            return self.opi.ruijie_overview().get_json()

    def test_ok_is_cached_and_errors_are_not(self):
        bad = rw.RuijieError("offline", "no answer")
        good = rw.summarize(APS, USERS)
        with mock.patch.object(self.opi.ruijie_wifi.client, "overview", side_effect=[bad, good]) as o:
            first, second, third = self.get(), self.get(), self.get()
        self.assertEqual((first["status"], first["code"]), ("error", "offline"))
        self.assertEqual((second["status"], third["total_users"], o.call_count), ("success", 3, 2))

    def test_admin_only(self):
        import access_control
        self.assertEqual(access_control.POLICY["/ruijie/overview"], access_control.ADMIN)


if __name__ == "__main__":
    unittest.main()
