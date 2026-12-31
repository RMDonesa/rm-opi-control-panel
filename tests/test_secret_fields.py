"""Secrets stay on the server, and callers cannot pass unsafe values to devices."""
import json
import os
import sys
import unittest
import uuid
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
import access_control  # noqa: E402
SECRET, OLD_WIFI, NEW_WIFI = (uuid.uuid4().hex for _ in range(3))  # made up for each run
SAME = {"Origin": "http://localhost"}


def write(path, data):
    with open(path, "w") as f:
        json.dump(data, f)


def read(path):
    with open(path) as f:
        return json.load(f)


class TestSecrets(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        p = mock.patch.object(opi.auth_sessions, "is_active", return_value=True)
        p.start()
        self.addCleanup(p.stop)
        self.sign_in("admin")
        write(opi.DEVICES_FILE, [{"id": "d1", "name": "Lamp", "ip": "10.0.100.9", "key": SECRET, "mapping": {}},
                                 {"id": "d2", "name": "Gate", "ip": "10.0.100.8", "key": SECRET, "mapping": {}}])
        opi.save_app_settings({"member_tabs": [], "member_tuya_devices": [{"id": "d1", "dp": 1, "key": SECRET}]})

    def sign_in(self, role):
        with self.client.session_transaction() as s:
            s.update(user_role=role, user_email=role + "@example.com", sid="x")

    def post(self, url, body=None):
        return self.client.post(url, json=body if body is not None else {}, headers=SAME)

    def test_no_reply_has_a_device_key(self):
        write(opi.TUYA_GUI_FILE, [{"id": "d1", "key": SECRET}])
        with mock.patch.dict(opi.power_state, meters={"d1": {"name": "Lamp", "w": 1.0, "key": SECRET}}):
            for url in ("/load_devices", "/api/app_settings", "/get_tuya_gui_devices", "/power/live"):
                r = self.client.get(url)
                self.assertEqual(r.status_code, 200, url)
                self.assertNotIn(SECRET, r.get_data(as_text=True), url)
                self.assertIn("d1", r.get_data(as_text=True), url)

    def test_gui_devices_keep_their_key_on_save(self):
        write(opi.TUYA_GUI_FILE, [{"id": "d1", "key": SECRET, "name": "old"}])
        self.assertEqual(self.post("/save_tuya_gui_devices", [{"id": "d1", "name": "new"}]).status_code, 200)
        self.assertEqual(read(opi.TUYA_GUI_FILE), [{"id": "d1", "key": SECRET, "name": "new"}])

    def test_wizard_hides_keys_and_uses_no_shell(self):
        done = mock.Mock(returncode=0, stdout=SECRET, stderr=SECRET)
        with mock.patch.object(opi.subprocess, "run", return_value=done) as run:
            self.assertNotIn(SECRET, self.post("/run_wizard").get_data(as_text=True))
            self.assertIsInstance(run.call_args.args[0], list)
            done.returncode = 1
            self.assertNotIn(SECRET, self.post("/run_wizard").get_data(as_text=True))

    def test_wifi_password_is_never_sent_and_blank_keeps_it(self):
        write(opi.JW_NET_CONFIG_FILE, {"ssid": "home", "password": OLD_WIFI, "mac": "aa"})
        r = self.client.get("/jw/network_settings")
        self.assertNotIn(OLD_WIFI, r.get_data(as_text=True))
        self.assertTrue(r.get_json()["has_password"])
        self.post("/jw/network_settings", {"ssid": "home2", "password": "", "mac": "aa", "server_ip": "x"})
        self.assertEqual(read(opi.JW_NET_CONFIG_FILE)["password"], OLD_WIFI)
        self.assertEqual(read(opi.JW_NET_CONFIG_FILE)["ssid"], "home2")
        self.post("/jw/network_settings", {"ssid": "home2", "password": NEW_WIFI})
        self.assertEqual(read(opi.JW_NET_CONFIG_FILE)["password"], NEW_WIFI)

    def test_only_the_esp32_token_reads_the_wifi_password(self):
        write(opi.JW_NET_CONFIG_FILE, {"ssid": "home", "password": OLD_WIFI, "mac": "aa"})
        url, esp = "/jw/network_settings", app.test_client()
        token = uuid.uuid4().hex
        header = {"X-Device-Token": token}
        grace = ",".join(access_control.GROUPS["/bms/update"])
        with mock.patch.dict(os.environ, DEVICE_TOKEN_BMS=token, DEVICE_TOKEN_GRACE=grace):
            self.assertEqual(esp.get(url, headers=header).get_json()["password"], OLD_WIFI)
            self.assertEqual(esp.get(url).status_code, 401)  # grace never opens this one
            self.assertEqual(esp.post(url, json={"ssid": "x"}, headers=header).status_code, 401)
            self.assertEqual(esp.get(url, headers={**header, "X-Forwarded-For": "1.2.3.4"}).status_code, 401)
            self.assertNotIn(OLD_WIFI, self.client.get(url).get_data(as_text=True))
            self.sign_in("member")
            self.assertEqual(self.client.get(url, headers=header).status_code, 403)
        self.assertEqual(read(opi.JW_NET_CONFIG_FILE)["ssid"], "home")

    def test_members_switch_only_their_devices(self):
        self.sign_in("member")
        with mock.patch.object(opi.tinytuya, "OutletDevice") as dev:
            for body in ({"device_id": "d2", "dps": {"1": True}}, {"device_id": "d1", "dps": {"2": True}},
                         {"device_id": "d1", "dps": {"1": True, "2": True}}, {"device_id": "d1", "dps": {"1": 5}}):
                self.assertEqual(self.post("/send_tuya_command", body).status_code, 403, body)
            dev.assert_not_called()
            self.assertEqual(self.post("/send_tuya_command", {"device_id": "d1", "dps": {"1": True}}).status_code, 200)
            dev.assert_called_once_with("d1", "10.0.100.9", SECRET)

    def test_command_ignores_address_and_key_from_caller(self):
        self.assertEqual(self.client.get("/command?device_id=d1&dp=1&state=true").status_code, 401)
        with mock.patch.object(opi.socket, "socket") as sock, mock.patch.object(opi.tinytuya, "OutletDevice") as dev:
            sock.return_value.__enter__.return_value.connect_ex.return_value = 0
            dev.return_value.set_status.return_value = {"ok": 1}
            r = self.post("/command", {"device_id": "d1", "dp": 1, "state": "true", "device_ip": "6.6.6.6", "local_key": "x"})
            self.assertEqual(r.status_code, 200)
            dev.assert_called_once_with("d1", "10.0.100.9", SECRET)

    def test_router_script_can_use_command(self):
        url = "/command?device_id=d1&device_ip=10.0.100.9&dp=1&state=true&local_key="
        router, token = app.test_client(), uuid.uuid4().hex
        header = {"X-Device-Token": token}
        with mock.patch.object(opi.socket, "socket") as sock, mock.patch.object(opi.tinytuya, "OutletDevice") as dev, \
                mock.patch.dict(os.environ, DEVICE_TOKEN_MIKROTIK=token):
            sock.return_value.__enter__.return_value.connect_ex.return_value = 0
            dev.return_value.set_status.return_value = {"ok": 1}
            self.assertEqual(router.get(url + SECRET).status_code, 401)  # no grace, no token
            with mock.patch.dict(os.environ, DEVICE_TOKEN_GRACE=",".join(access_control.GROUPS["/command"])):
                self.assertEqual(router.get(url + "wrong").status_code, 401)
                self.assertEqual(router.get(url).status_code, 401)
                self.assertEqual(self.client.get(url).status_code, 401)  # link clicked by a signed-in admin
                self.assertEqual(router.get(url + SECRET, headers={"X-Forwarded-For": "1.2.3.4"}).status_code, 401)
                dev.assert_not_called()
                self.assertEqual(router.get(url + SECRET).status_code, 200)  # script as it is today
                self.assertEqual(router.get(url, headers=header).status_code, 200)
            self.assertEqual(router.get(url, headers=header).status_code, 405)
            self.assertEqual(router.post("/command?device_id=d1&dp=1&state=true", headers=header).status_code, 200)

    def test_backup_upload_stays_in_its_folder(self):
        with mock.patch.object(opi.paramiko, "SSHClient") as ssh:
            for name in ("../app.py", "/etc/passwd", "..", "", None, "missing.backup"):
                self.assertEqual(self.post("/upload_backup_to_mt", {"filename": name, "target": "home"}).get_json()["status"], "error")
            ssh.assert_not_called()

    def test_voucher_text_cannot_reach_the_router_command(self):
        with mock.patch.object(opi.paramiko, "SSHClient") as ssh, mock.patch.object(opi.boarder_vouchers, "add") as save:
            for bad in ('a" ; /system reset', "a$b", "a\\", "a\nb", "a" * 65):
                for user in (bad, {"username": "ok", "profile": bad}):
                    self.assertEqual(self.post("/api/vouchers/generate", {"users": [user]}).status_code, 400)
            ssh.assert_not_called()
            save.assert_not_called()
            run = ssh.return_value.exec_command
            run.return_value = (None, mock.Mock(), mock.Mock(read=lambda: b""))
            user = {"username": "ABC1", "password": "", "profile": "5 pesos", "server": "all",
                    "comment": "batch 1", "limit_uptime": "1d", "limit_bytes_total": "0"}
            self.assertEqual(self.post("/api/vouchers/generate", {"users": [user], "price": 5}).status_code, 200)
            run.assert_called_once_with('/ip hotspot user add name="ABC1" server="all" profile="5 pesos" '
                                        'comment="batch 1" limit-uptime="1d"')

    def test_jellyfin_uses_the_signed_in_email(self):
        self.sign_in("member")
        with mock.patch.object(opi.requests, "get") as get, mock.patch.object(opi.requests, "post") as post:
            get.return_value = mock.Mock(status_code=200, json=lambda: [{"Name": "admin@example.com", "Id": "1"}])
            r = self.post("/api/jellyfin/quick_connect", {"code": "ABC123", "email": "admin@example.com"})
            self.assertEqual(r.get_json()["status"], "error")
            post.assert_not_called()

    def test_isp_status_accepts_post(self):
        with mock.patch.object(opi, "say"), mock.patch.dict(os.environ, DEVICE_TOKEN_MIKROTIK="m" * 40):
            c = app.test_client()
            h = {"X-Device-Token": "m" * 40}
            self.assertEqual(c.post("/api/isp_status?active=pldt", headers=h).get_json()["active"], "PLDT")
            self.assertEqual(c.post("/api/isp_status?isp=<b>&status=online", headers=h).status_code, 400)

    def test_cctv_auth_answers_204_or_401(self):
        self.assertEqual(self.client.get("/api/cctv_auth").status_code, 204)
        self.assertEqual(app.test_client().get("/api/cctv_auth").status_code, 401)


if __name__ == "__main__":
    unittest.main()
