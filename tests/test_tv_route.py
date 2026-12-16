"""/tv: the light TV page. Signed out goes to the login on /, signed in gets the page."""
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


class TvRoute(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(opi.auth_sessions, "is_active", return_value=True)
        p.start()
        self.addCleanup(p.stop)
        self.client = app.test_client()

    def test_signed_out_redirects_home(self):
        r = self.client.get("/tv")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/"))

    def test_signed_in_renders(self):
        with self.client.session_transaction() as s:
            s.update(user_role="member", user_email="m@example.com", sid="x")
        r = self.client.get("/tv")
        self.assertEqual(r.status_code, 200)
        self.assertIn(b'id="tv-app"', r.data)
        self.assertEqual(r.headers["Cache-Control"], "no-store")


if __name__ == "__main__":
    unittest.main()
