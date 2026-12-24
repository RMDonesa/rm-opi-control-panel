"""/api/glance never waits for the router: saved values now, one refresh behind it."""
import os
import sys
import threading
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


class GlanceSpeed(unittest.TestCase):
    def setUp(self):
        opi._cache_invalidate("k", "dito_telemetry", "pldt_icmp")
        opi._REFRESHING.clear()
        self.addCleanup(opi._REFRESHING.clear)
        self.started = []
        p = mock.patch.object(threading.Thread, "start", lambda t: self.started.append(t))
        p.start()
        self.addCleanup(p.stop)

    def test_one_refresh_then_fresh(self):
        view = mock.Mock(side_effect=lambda: opi._cache_set("k", {"n": 1}, 10))
        self.assertIsNone(opi._cached_or_refresh("k", view))
        self.assertIsNone(opi._cached_or_refresh("k", view))
        self.assertEqual(len(self.started), 1)
        view.assert_not_called()
        self.started[0].run()
        self.assertEqual(opi._cached_or_refresh("k", view), {"n": 1})
        self.assertEqual(len(self.started), 1)

    def test_just_expired_is_shown_but_old_is_not(self):
        opi._cache_set("k", {"n": 1}, -5)
        self.assertEqual(opi._cached_or_refresh("k", mock.Mock()), {"n": 1})
        opi._cache_set("k", {"n": 1}, -61)
        self.assertIsNone(opi._cached_or_refresh("k", mock.Mock()))

    def test_failed_refresh_may_run_again(self):
        opi._cached_or_refresh("k", mock.Mock(side_effect=OSError("router off")))
        self.started[0].run()
        opi._cached_or_refresh("k", mock.Mock())
        self.assertEqual(len(self.started), 2)

    def test_route_answers_while_router_is_pending(self):
        with mock.patch.object(opi, "get_api", side_effect=AssertionError("waited for the router")), \
                mock.patch.object(opi.auth_sessions, "is_active", return_value=True):
            client = app.test_client()
            with client.session_transaction() as s:
                s.update(user_role="member", user_email="m@example.com", sid="x")
            first = client.get("/api/glance").get_json()
            opi._cache_set("dito_telemetry", {"status": "success"}, 20)
            opi._cache_set("pldt_icmp", {"status": "success"}, 10)
            second = client.get("/api/glance").get_json()
        self.assertEqual((first["pending"], first["dito"], first["icmp"]), (True, {}, {}))
        self.assertEqual((second["pending"], second["icmp"]["status"]), (False, "success"))


if __name__ == "__main__":
    unittest.main()
