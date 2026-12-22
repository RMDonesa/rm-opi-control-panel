"""view_as: an admin can drop to member and return; a real member can never become admin."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask  # noqa: E402

import view_as  # noqa: E402

URL = "/api/view_as"


class TestViewAs(unittest.TestCase):
    def setUp(self):
        self.users = {"a@example.com": "admin", "m@example.com": "member"}
        self.app = Flask(__name__)
        self.app.secret_key = "test"
        view_as.setup(self.app, self.users)

    def client(self, role, email):
        c = self.app.test_client()
        with c.session_transaction() as s:
            s["user_role"], s["user_email"] = role, email
        return c

    def test_admin_round_trip(self):
        c = self.client("admin", "a@example.com")
        self.assertEqual(c.post(URL, json={"member": True}).get_json()["role"], "member")
        with c.session_transaction() as s:
            self.assertEqual(s["user_role"], "member")
        self.assertTrue(c.get(URL).get_json()["viewing"])
        self.assertEqual(c.post(URL, json={"member": False}).get_json()["role"], "admin")
        self.assertFalse(c.get(URL).get_json()["viewing"])

    def test_member_cannot_become_admin(self):
        c = self.client("member", "m@example.com")
        c.post(URL, json={"member": True})  # must not set the flag
        self.assertEqual(c.post(URL, json={"member": False}).status_code, 403)
        self.assertEqual(c.get(URL).get_json(), {"status": "success", "role": "member", "viewing": False})

    def test_removed_admin_cannot_return(self):
        c = self.client("admin", "a@example.com")
        c.post(URL, json={"member": True})
        self.users["a@example.com"] = "member"
        self.assertEqual(c.post(URL, json={"member": False}).status_code, 403)

    def test_guest_and_bad_body(self):
        self.assertEqual(self.app.test_client().post(URL, json={"member": False}).status_code, 401)
        for bad in (None, {}, [], {"member": "false"}):
            self.assertEqual(self.client("admin", "a@example.com").post(URL, json=bad).status_code, 400)


if __name__ == "__main__":
    unittest.main()
