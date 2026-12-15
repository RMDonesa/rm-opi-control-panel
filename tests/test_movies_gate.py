"""movies_gate: ticket handoff from the dashboard and the nginx auth_request check."""
import os
import sys
import tempfile
import unittest
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
try:
    from flask import Flask, session
except ImportError:
    raise unittest.SkipTest("flask not installed")
import movies_gate  # noqa: E402
from auth_sessions import AuthSessions  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def make_app():
    app = Flask(__name__, template_folder=os.path.join(ROOT, "templates"))
    app.config["SECRET_KEY"] = "test-secret"
    tmp = tempfile.mkdtemp()
    sessions = AuthSessions(os.path.join(tmp, "s.json"), 3600)
    whitelist = {"fam@example.com": "member"}

    @app.route("/_login/<email>")
    def _login(email):
        session["user_role"] = "member"
        session["user_email"] = email
        session["sid"] = sessions.create(email)
        return session["sid"]

    movies_gate.setup(app, sessions, whitelist)
    return app, sessions, whitelist


class MoviesGate(unittest.TestCase):
    def setUp(self):
        self.app, self.sessions, self.whitelist = make_app()
        self.c = self.app.test_client()

    def enter(self, next_path="/player/?code=1"):
        sid = self.c.get("/_login/fam@example.com").get_data(as_text=True)
        r = self.c.get("/movies/go", query_string={"next": next_path})
        self.assertEqual(r.status_code, 302)
        loc = urlsplit(r.headers["Location"])
        self.assertEqual(loc.netloc, "movies.rmdonesa.com")
        self.assertEqual(loc.path, "/_gate/enter")
        q = parse_qs(loc.query)
        movies = self.app.test_client()  # other host: no dashboard cookie
        r = movies.get("/api/movies_gate/enter", query_string={"t": q["t"][0], "next": q["next"][0]})
        return sid, movies, r

    def test_not_signed_in_gets_denied_page(self):
        r = self.c.get("/movies/go")
        self.assertEqual(r.status_code, 403)
        self.assertIn(b"Not allowed", r.data)

    def test_no_cookie_is_401(self):
        self.assertEqual(self.c.get("/api/movies_auth").status_code, 401)

    def test_handoff_sets_pass_and_auth_passes(self):
        _, movies, r = self.enter()
        self.assertEqual(r.status_code, 302)
        self.assertEqual(r.headers["Location"], "/player/?code=1")
        cookie = r.headers["Set-Cookie"]
        for part in ("movies_pass=", "Secure", "HttpOnly", "SameSite=Lax", "Max-Age=2592000"):
            self.assertIn(part, cookie)
        self.assertEqual(movies.get("/api/movies_auth").status_code, 204)

    def test_logout_revokes_pass(self):
        sid, movies, _ = self.enter()
        self.sessions.revoke(sid)
        self.assertEqual(movies.get("/api/movies_auth").status_code, 401)

    def test_removed_from_whitelist_revokes_pass(self):
        _, movies, _ = self.enter()
        self.whitelist.clear()
        self.assertEqual(movies.get("/api/movies_auth").status_code, 401)

    def test_forged_ticket_starts_over(self):
        r = self.c.get("/api/movies_gate/enter", query_string={"t": "junk"})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].startswith("https://opi.rmdonesa.com/movies/go"))
        self.assertNotIn("Set-Cookie", r.headers)

    def test_forged_cookie_is_401(self):
        self.c.set_cookie("movies_pass", "junk")
        self.assertEqual(self.c.get("/api/movies_auth").status_code, 401)

    def test_safe_next(self):
        for bad in (None, "", "https://evil.com", "//evil.com", "/\\evil.com", "/a\r\nSet-Cookie: x"):
            self.assertEqual(movies_gate.safe_next(bad), "/")
        self.assertEqual(movies_gate.safe_next("/player/?code=5"), "/player/?code=5")


if __name__ == "__main__":
    unittest.main()
