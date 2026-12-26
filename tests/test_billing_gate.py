"""billing_gate: dashboard login -> per-device pass for redtop.rmdonesa.com."""
import os
import sys
import tempfile
import unittest
from unittest import mock
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
try:
    from flask import Flask, session
except ImportError:
    raise unittest.SkipTest("flask not installed")
import billing_gate  # noqa: E402
from auth_sessions import AuthSessions  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
YEAR = 365 * 24 * 3600
FAM, OTHER = "fam@example.com", "other@example.com"
RESTART = "https://opi.rmdonesa.com/billing/go"


def make_app(tmp=None, whitelist=None, billing=None):
    app = Flask(__name__, template_folder=os.path.join(ROOT, "templates"))
    app.config["SECRET_KEY"] = "test-secret"
    tmp = tmp or tempfile.mkdtemp()
    app.logins = AuthSessions(os.path.join(tmp, "s.json"), 3600)
    app.devices = AuthSessions(os.path.join(tmp, "d.json"), YEAR)
    app.whitelist = {FAM: "member", OTHER: "member"} if whitelist is None else whitelist
    app.billing = {FAM} if billing is None else billing

    @app.route("/_login/<email>")
    def _login(email):
        session.update(user_role="member", user_email=email, sid=app.logins.create(email))
        return session["sid"]

    billing_gate.setup(app, app.logins, app.devices, app.whitelist, app.billing)
    return app


class BillingGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = make_app(self.tmp)
        self.opi = self.app.test_client()
        self.redtop = self.app.test_client()  # other host: no dashboard cookie

    def ticket(self, nxt="/ledger/3", email=FAM):
        self.sid = self.opi.get("/_login/" + email).get_data(as_text=True)
        r = self.opi.get("/billing/go?next=" + nxt)
        self.assertEqual(r.status_code, 302)
        loc = urlsplit(r.headers["Location"])
        self.assertEqual((loc.scheme, loc.netloc, loc.path), ("https", "redtop.rmdonesa.com", "/_gate/enter"))
        return loc.query

    def use(self, query):
        return self.redtop.get("/api/billing_gate/enter?" + query, base_url="https://localhost")

    def enter(self, nxt="/ledger/3"):
        r = self.use(self.ticket(nxt))
        self.assertEqual(r.status_code, 302)
        return r

    def auth(self, client=None):
        return (client or self.redtop).get("/api/billing_auth", base_url="https://localhost")

    def assertRestarts(self, r):
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].startswith(RESTART))
        self.assertNotIn("Set-Cookie", r.headers)
        self.assertEqual(self.app.devices.entries(), [])

    def test_handoff(self):
        r = self.enter()
        self.assertEqual(r.headers["Location"], "/ledger/3")
        parts = r.headers["Set-Cookie"].split("; ")
        self.assertTrue(parts[0].startswith("billing_pass="))
        for part in ("Secure", "HttpOnly", "SameSite=Lax", "Path=/", "Max-Age=31536000"):
            self.assertIn(part, parts)
        self.assertEqual(self.auth().status_code, 204)

    def test_auth_renews_cookie(self):
        self.enter()
        cookie = self.auth().headers["Set-Cookie"]
        self.assertIn("billing_pass=", cookie)
        self.assertIn("Max-Age=31536000", cookie)

    def test_used_pass_outlives_a_year(self):
        self.enter()
        import time as t
        now = t.time()
        for months in (10, 20):  # opened now and then: each visit renews
            with mock.patch("time.time", return_value=now + months * 30 * 24 * 3600):
                self.assertEqual(self.auth().status_code, 204)
        with mock.patch("time.time", return_value=now + 20 * 30 * 24 * 3600 + YEAR + 60):
            self.assertEqual(self.auth().status_code, 401)

    def test_no_or_forged_cookie(self):
        self.assertEqual(self.auth().status_code, 401)
        self.redtop.set_cookie("billing_pass", "junk")
        r = self.auth()
        self.assertEqual(r.status_code, 401)
        self.assertNotIn("Set-Cookie", r.headers)

    def test_dashboard_logout_keeps_billing(self):
        self.enter()
        self.app.logins.revoke(self.sid)
        self.assertEqual(self.auth().status_code, 204)

    def test_removed_device(self):
        self.enter()
        self.app.devices.revoke(self.app.devices.entries()[0]["sid"])
        self.assertEqual(self.auth().status_code, 401)

    def test_removed_from_either_list(self):
        for name in ("whitelist", "billing"):
            with self.subTest(name):
                self.setUp()
                self.enter()
                getattr(self.app, name).clear()
                self.assertEqual(self.auth().status_code, 401)

    def test_member_not_on_list(self):
        self.opi.get("/_login/" + OTHER)
        r = self.opi.get("/billing/go")
        self.assertEqual(r.status_code, 403)
        self.assertIn(b"not on the billing list", r.data)
        self.assertNotIn("Location", r.headers)

    def test_signed_out(self):
        r = self.opi.get("/billing/go?next=/ledger/3?a=1&b=2")
        self.assertEqual(r.status_code, 401)
        self.assertIn(b"Sign in", r.data)
        self.assertIn(b"/ledger/3?a=1&amp;b=2", r.data)

    def test_ticket_after_logout(self):
        q = self.ticket()
        self.app.logins.revoke(self.sid)
        self.assertRestarts(self.use(q))

    def test_expired_or_forged_ticket(self):
        import time as t
        q = self.ticket()
        with mock.patch("time.time", return_value=t.time() + 125):
            self.assertRestarts(self.use(q))
        self.assertRestarts(self.use("t=junk&next=/a"))

    def test_next_keeps_whole_query(self):
        nxt = "/x?month=1&year=2"
        self.assertEqual(self.enter(nxt).headers["Location"], nxt)
        # The restart link sends `next` escaped; it must read back the same.
        back = urlsplit(self.use("t=junk&next=%2Fx%3Fmonth%3D1%26year%3D2").headers["Location"])
        self.opi.get("/_login/" + FAM)
        loc = self.opi.get("/billing/go?" + back.query).headers["Location"]
        self.assertEqual(parse_qs(urlsplit(loc).query)["next"], [nxt])

    def test_bad_next(self):
        for bad in ("//evil.com", "https://evil.com", "%2F%2Fevil.com", ""):
            with self.subTest(bad):
                loc = self.enter(bad).headers["Location"]
                self.assertEqual(loc, "/")

    def test_answers_are_not_stored(self):
        self.enter()
        for r in (self.auth(), self.opi.get("/billing/go"), self.use("t=junk")):
            self.assertEqual(r.headers["Cache-Control"], "no-store")

    def test_parse_users(self):
        self.assertEqual(billing_gate.parse_users(" A@x.com, ,b@x.com "), {"a@x.com", "b@x.com"})
        self.assertEqual(billing_gate.parse_users(""), set())

    def test_devices_survive_restart(self):
        r = self.enter()
        again = make_app(self.tmp).test_client()
        again.set_cookie("billing_pass", r.headers["Set-Cookie"].split(";")[0].split("=", 1)[1])
        self.assertEqual(self.auth(again).status_code, 204)


if __name__ == "__main__":
    unittest.main()
