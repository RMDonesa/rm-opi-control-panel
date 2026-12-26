"""Billing devices page (admin): list and remove. Uses the real app for the access rules."""
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_billing_gate import FAM, make_app  # noqa: E402
import billing_gate  # noqa: E402

IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 19_0 like Mac OS X) AppleWebKit/605"


class Devices(unittest.TestCase):
    def setUp(self):
        self.app = make_app()
        self.c = self.app.test_client()

    def test_empty(self):
        self.assertIn(b"No devices yet", self.c.get("/billing/devices").data)

    def test_lists_without_the_secret(self):
        sid = self.app.devices.create(FAM, "iPhone")
        html = self.c.get("/billing/devices").get_data(as_text=True)
        for part in (FAM, "iPhone", "Last used", billing_gate.device_id(sid)):
            self.assertIn(part, html)
        self.assertNotIn(sid, html)

    def test_remove_only_that_device(self):
        lost, kept = self.app.devices.create(FAM), self.app.devices.create(FAM)
        r = self.c.post("/billing/devices/remove", data={"id": billing_gate.device_id(lost)})
        self.assertEqual((r.status_code, r.headers["Location"]), (303, "/billing/devices"))
        self.assertEqual([e["sid"] for e in self.app.devices.entries()], [kept])

    def test_removed_phone_cannot_come_straight_back(self):
        phone, admin = self.app.test_client(), self.app.test_client()
        phone.get("/_login/" + FAM)
        other = admin.get("/_login/other@example.com").get_data(as_text=True)
        self.assertEqual(phone.get("/billing/go").status_code, 302)
        lost = self.app.devices.create(FAM)
        admin.post("/billing/devices/remove", data={"id": billing_gate.device_id(lost)})
        self.assertEqual([e["sid"] for e in self.app.logins.entries()], [other])

    def test_admin_removing_an_own_device_stays_signed_in(self):
        here = self.c.get("/_login/" + FAM).get_data(as_text=True)
        self.app.logins.create(FAM)
        own = self.app.devices.create(FAM)
        self.c.post("/billing/devices/remove", data={"id": billing_gate.device_id(own)})
        self.assertEqual([e["sid"] for e in self.app.logins.entries()], [here])

    def test_remove_all_of_one_person(self):
        # Browser and home screen app are two entries that look the same.
        ids = [billing_gate.device_id(self.app.devices.create(FAM, "iPhone")) for _ in range(2)]
        kept = self.app.devices.create("other@example.com", "iPhone")
        html = self.c.get("/billing/devices").get_data(as_text=True)
        self.assertEqual(html.count("Remove all 2 devices"), 1)
        self.c.post("/billing/devices/remove", data={"id": ids[0], "all": "1"})
        self.assertEqual([e["sid"] for e in self.app.devices.entries()], [kept])

    def test_logins_end_before_devices(self):
        # Otherwise a ticket still in hand could make a new device in between.
        self.app.logins.create(FAM)
        lost = self.app.devices.create(FAM)
        order = []
        for store, name in ((self.app.logins, "login"), (self.app.devices, "device")):
            real = store.revoke
            store.revoke = lambda sid, n=name, r=real: (order.append(n), r(sid))
        self.c.post("/billing/devices/remove", data={"id": billing_gate.device_id(lost)})
        self.assertEqual(order, ["login", "device"])

    def test_unknown_id_changes_nothing(self):
        self.app.devices.create(FAM)
        for data in ({"id": "nope"}, {}):
            self.c.post("/billing/devices/remove", data=data)
        self.assertEqual(len(self.app.devices.entries()), 1)

    def test_device_type_is_kept(self):
        self.c.get("/_login/" + FAM)
        query = self.c.get("/billing/go").headers["Location"].split("?", 1)[1]
        self.c.get("/api/billing_gate/enter?" + query, headers={"User-Agent": IPHONE})
        self.assertEqual(self.app.devices.entries()[0]["label"], "iPhone")


class Access(unittest.TestCase):
    def setUp(self):
        try:
            import flask, numpy, google.oauth2  # noqa: F401,E401
        except ImportError:
            self.skipTest("numpy or google-auth not installed")
        import app_harness
        opi, app = app_harness.load()
        p = mock.patch.object(opi.auth_sessions, "is_active", return_value=True)
        p.start()
        self.addCleanup(p.stop)
        self.c = app.test_client()

    def as_role(self, role):
        with self.c.session_transaction() as s:
            s.update(user_role=role, user_email=role + "@example.com", sid="x")

    def test_admin_only_and_same_site_only(self):
        same = {"Origin": "http://localhost", "Sec-Fetch-Site": "same-origin"}
        self.as_role("member")
        self.assertEqual(self.c.get("/billing/devices").status_code, 403)
        self.assertEqual(self.c.post("/billing/devices/remove", headers=same).status_code, 403)
        self.as_role("admin")
        self.assertEqual(self.c.get("/billing/devices").status_code, 200)
        self.assertEqual(self.c.post("/billing/devices/remove", headers=same).status_code, 303)
        bad = {"Origin": "https://evil.com", "Sec-Fetch-Site": "cross-site"}
        self.assertEqual(self.c.post("/billing/devices/remove", headers=bad).status_code, 403)


if __name__ == "__main__":
    unittest.main()
