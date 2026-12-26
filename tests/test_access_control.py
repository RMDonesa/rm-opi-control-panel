"""Every route must refuse callers without a login, unless it is on the short public list."""
import os
import re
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
import access_control as ac  # noqa: E402

PUBLIC = {"/", "/tv", "/login", "/logout", "/robots.txt", "/static/<path:filename>", "/static/bundle/<name>", "/api/cctv_auth",
          "/api/movies_auth", "/movies/go", "/api/movies_gate/enter", "/billing/go",
          "/api/billing_gate/enter", "/api/billing_auth", "/api/cctv_audio/clip/<token>"}
SAME = {"Origin": "http://localhost", "Sec-Fetch-Site": "same-origin"}
TOKEN = "t" * 40


def routes():
    for rule in app.url_map.iter_rules():
        url = re.sub(r"<int:[^>]+>", "1", rule.rule)
        url = re.sub(r"<[^>]+>", "x", url)
        for method in sorted(rule.methods):
            yield rule.rule, url, method


class Base(unittest.TestCase):
    def setUp(self):
        # Handlers never run here: reaching one is recorded instead.
        self.reached = []
        views = {}
        for name in app.view_functions:
            views[name] = lambda _n=name, **_k: (self.reached.append(_n), "REACHED")[1]
        p = mock.patch.dict(app.view_functions, views)
        p.start()
        self.addCleanup(p.stop)
        p = mock.patch.object(opi.auth_sessions, "is_active", return_value=True)
        p.start()
        self.addCleanup(p.stop)
        self.client = app.test_client()

    def sign_in(self, role):
        with self.client.session_transaction() as s:
            s.update(user_role=role, user_email=role + "@example.com", sid="x")

    def env(self, **values):
        p = mock.patch.dict(os.environ, values)
        p.start()
        self.addCleanup(p.stop)

    def grace(self, groups):
        self.env(DEVICE_TOKEN_GRACE=groups)

    def call(self, method, url, **kw):
        return self.client.open(url, method=method, **kw)


class TestEveryRoute(Base):
    def test_no_login_means_401(self):
        for rule, url, method in routes():
            if rule in PUBLIC:
                continue
            for headers in ({}, SAME, {"X-Forwarded-For": "10.0.100.5"}):
                with self.subTest(route=rule, method=method, headers=headers):
                    r = self.call(method, url, headers=headers)
                    self.assertEqual(r.status_code, 401)
        self.assertEqual(self.reached, [])

    def test_every_route_has_a_policy(self):
        have = {r.rule for r in app.url_map.iter_rules()}
        self.assertEqual(have - set(ac.POLICY), set(), "add these to access_control.POLICY")
        self.assertEqual(set(ac.POLICY) - have, set(), "these routes no longer exist")

    def test_public_list_is_exact(self):
        self.assertEqual({r for r, v in ac.POLICY.items() if v == ac.PUBLIC}, PUBLIC)

    def test_device_routes_have_groups(self):
        self.assertEqual({r for r, v in ac.POLICY.items() if v == ac.DEVICE},
                         set(ac.GROUPS) - {"/api/printers/status", "/jw/network_settings"})

    def test_members_stop_at_admin_routes(self):
        self.sign_in("member")
        for rule, url, method in routes():
            level = ac.level_for(rule, method)
            if method == "OPTIONS" or level not in (ac.ADMIN, ac.MEMBER):
                continue
            with self.subTest(route=rule, method=method):
                r = self.call(method, url, headers=SAME)
                self.assertEqual(r.status_code, 403 if level == ac.ADMIN else 200)

    def test_unlisted_route_needs_admin(self):
        self.assertEqual(ac.level_for("/brand/new", "GET"), ac.ADMIN)

    def test_cross_site_changes_are_blocked(self):
        self.sign_in("admin")
        bad = ({"Origin": "https://evil.example"}, {}, {"Sec-Fetch-Site": "cross-site"},
               {"Sec-Fetch-Site": "same-site", "Origin": "https://nas.rmdonesa.com"})
        for rule, url, method in routes():
            if method in ac.SAFE_METHODS:
                continue
            for headers in bad:
                with self.subTest(route=rule, method=method, headers=headers):
                    self.assertEqual(self.call(method, url, headers=headers).status_code, 403)
        self.assertEqual(self.reached, [])

    def test_same_origin_works_by_lan_address_and_domain(self):
        self.sign_in("admin")
        for host, scheme in (("10.0.100.40:5000", "http"), ("opi.rmdonesa.com", "https")):
            r = self.client.post("/restart", base_url=f"{scheme}://{host}",
                                 headers={"Origin": f"{scheme}://{host}"})
            self.assertNotEqual(r.status_code, 403, host)


class TestDevices(Base):
    def test_right_token_only(self):
        for rule, groups in ac.GROUPS.items():
            self.env(**{"DEVICE_TOKEN_" + g: TOKEN for g in groups})
            method = "GET" if rule in ("/api/sync/local_users", "/api/guestvoucher",
                                       "/api/get_guest_codes", "/api/mikrotik/redtop_active_codes", "/api/printers/status",
                                       "/jw/network_settings") else "POST"
            with self.subTest(route=rule):
                self.assertEqual(self.call(method, rule, headers={ac.DEVICE_HEADER: TOKEN}).status_code, 200)
                self.assertEqual(self.call(method, rule, headers={ac.DEVICE_HEADER: "wrong"}).status_code, 401)
                self.assertEqual(self.call(method, rule + "?token=" + TOKEN).status_code, 401)

    def test_token_of_another_group_fails(self):
        self.env(DEVICE_TOKEN_BMS=TOKEN, DEVICE_TOKEN_SMOKE="s" * 40)
        r = self.client.post("/api/webhook/smoke_alarm", headers={ac.DEVICE_HEADER: TOKEN})
        self.assertEqual(r.status_code, 401)

    def test_empty_or_short_token_never_matches(self):
        for value in ("", "short"):
            self.env(DEVICE_TOKEN_BMS=value)
            r = self.client.post("/bms/update", headers={ac.DEVICE_HEADER: value})
            self.assertEqual(r.status_code, 401)

    def test_grace_is_direct_calls_only(self):
        self.grace("smoke, mikrotik")
        self.assertEqual(self.client.post("/api/webhook/smoke_alarm").status_code, 200)
        self.assertEqual(self.client.get("/api/isp_status").status_code, 200)
        self.assertEqual(self.client.post("/bms/update").status_code, 401)
        for h in ac._PROXY_HEADERS:
            r = self.client.post("/api/webhook/smoke_alarm", headers={h: "10.0.100.5"})
            self.assertEqual(r.status_code, 401, h)

    def test_printer_bridge_reads_status_only(self):
        self.grace("PRINTERS")
        self.assertEqual(self.client.get("/api/printers/status").status_code, 200)
        self.assertEqual(self.client.get("/api/printers/status", headers={"CF-Ray": "x"}).status_code, 401)
        for url in ("/api/printers/power-on", "/api/printers/power-off", "/api/printers/rules"):
            self.assertEqual(self.client.post(url).status_code, 401)

    def test_get_stops_after_grace(self):
        self.env(DEVICE_TOKEN_MIKROTIK=TOKEN)
        r = self.client.get("/api/isp_status", headers={ac.DEVICE_HEADER: TOKEN})
        self.assertEqual(r.status_code, 405)

    def test_voucher_page_cors_only_in_grace(self):
        home = {"Origin": "http://10.0.100.5:8080"}
        url = "/api/vouchers/generate"
        self.assertEqual(self.client.options(url, headers=home).status_code, 401)
        self.grace("NAS_WEB")
        r = self.client.options(url, headers=home)
        self.assertEqual(r.headers.get("Access-Control-Allow-Origin"), home["Origin"])
        r = self.client.post(url, headers={"Origin": "https://evil.example"})
        self.assertEqual(r.status_code, 403)
        self.assertNotIn("Access-Control-Allow-Origin", r.headers)


class TestHeaders(Base):
    def test_security_headers_and_no_open_cors(self):
        r = self.client.get("/", base_url="https://opi.rmdonesa.com")
        for name in ("Strict-Transport-Security", "Content-Security-Policy", "X-Frame-Options",
                     "X-Content-Type-Options", "Referrer-Policy", "Permissions-Policy"):
            self.assertIn(name, r.headers)
        # "same-origin" would cut off the Google sign-in popup.
        self.assertEqual(r.headers["Cross-Origin-Opener-Policy"], "same-origin-allow-popups")
        self.assertNotIn("Access-Control-Allow-Origin", r.headers)
        self.assertEqual(self.client.get("/load_devices").headers["Cache-Control"], "no-store")



class NoIndex(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_every_page_says_noindex(self):
        for url in ("/", "/robots.txt", "/movies/go", "/load_devices"):
            self.assertIn("noindex", self.client.get(url).headers.get("X-Robots-Tag", ""), url)

    def test_robots_txt_blocks_all(self):
        r = self.client.get("/robots.txt")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Disallow: /", r.get_data(as_text=True))

if __name__ == "__main__":
    unittest.main()
