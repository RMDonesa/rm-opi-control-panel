"""The Tapo answers at once while it sees motion: checks must be spaced out, and no event lost."""
import os
import sys
import threading
import types
import unittest
from unittest import mock

try:
    import requests  # noqa: F401
except ImportError:
    raise unittest.SkipTest("requests not installed")
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import cctv_clients as cc  # noqa: E402


class Pace(unittest.TestCase):
    def run_session(self, answer_secs, pulls=3):
        """Returns (events, waits) after `pulls` checks that each take `answer_secs`."""
        now, waits, events, count = [100.0], [], [], [0]
        stop = threading.Event()

        def wait(secs):
            waits.append(round(secs, 3))
            now[0] += secs
            return stop.is_set()

        def post(url, data=None, **_kw):
            if "CreatePullPointSubscription" in data:
                return types.SimpleNamespace(status_code=200, text="<a:Address>http://cam:1024/x</a:Address>")
            if "PullMessages" in data:
                count[0] += 1
                now[0] += answer_secs
                if count[0] == pulls:
                    stop.set()
            return types.SimpleNamespace(status_code=200, text="ok")

        sess = mock.MagicMock()
        sess.post.side_effect = post
        fake_stop = types.SimpleNamespace(is_set=stop.is_set, wait=wait)
        with mock.patch.object(cc.requests, "Session", return_value=sess), \
                mock.patch.object(cc.time, "monotonic", lambda: now[0]), \
                mock.patch.object(cc, "parse_onvif_events", return_value=[("human", "IsPeople")]):
            cc.run_onvif_session("192.0.2.91", "u", "p", fake_stop, lambda *a: None,
                                 lambda kind, raw: events.append(kind))
        return events, waits

    def test_instant_answers_are_spaced_to_one_second(self):
        events, waits = self.run_session(0.1)
        self.assertEqual(events, ["human"] * 3)  # each is handled before the pause
        self.assertEqual(waits[:2], [0.9, 0.9])

    def test_no_pause_after_a_quiet_long_check(self):
        self.assertEqual([w for w in self.run_session(10.0)[1] if w > 0], [])


if __name__ == "__main__":
    unittest.main()
