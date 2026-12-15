"""ntfy phone alerts: right topic, respects switches, and can never break or delay an alarm."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import flask  # noqa: F401
    import requests  # noqa: F401
except ImportError:
    raise unittest.SkipTest("flask or requests not installed")
import ntfy_alerts  # noqa: E402

ENV = {"NTFY_URL": "http://nas.test:8095", "NTFY_TOKEN": "tk_test"}


class Base(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "ntfy.json")
        for p in (mock.patch.dict(os.environ, ENV), mock.patch.object(ntfy_alerts.time, "sleep")):
            p.start()
            self.addCleanup(p.stop)
        p = mock.patch.object(ntfy_alerts.requests, "put", return_value=mock.Mock(ok=True, status_code=200))
        self.put = p.start()
        self.addCleanup(p.stop)
        self.ntfy = ntfy_alerts.Ntfy(self.path)
        # run background sends at once
        p = mock.patch.object(ntfy_alerts.threading, "Thread",
                              side_effect=lambda target=None, args=(), kwargs=None, **_: mock.Mock(
                                  start=lambda: target(*args, **(kwargs or {}))))
        p.start()
        self.addCleanup(p.stop)


class TestSend(Base):
    def test_topic_login_and_emoji_title(self):
        ok, _ = self.ntfy.send("fire", "\U0001f6a8 Smoke", "Sala", priority=5, tags="fire")
        self.assertTrue(ok)
        (url,), kw = self.put.call_args
        self.assertEqual(url, "http://nas.test:8095/fire")
        self.assertEqual(kw["headers"], {"Authorization": "Bearer tk_test"})
        self.assertEqual(kw["params"]["title"], "\U0001f6a8 Smoke")
        self.assertEqual(kw["params"]["priority"], 5)
        self.assertEqual(kw["params"]["tags"], "fire,fire")
        self.ntfy.send("isp", "a", "b")
        self.assertEqual(self.put.call_args[1]["params"]["tags"], "globe_with_meridians")
        self.assertNotIn("click", self.put.call_args[1]["params"])
        self.assertIsNotNone(kw["timeout"])

    def test_photo_is_attached(self):
        self.ntfy.send("cctv", "CCTV", "Person", photo=b"jpg")
        kw = self.put.call_args[1]
        self.assertEqual(kw["data"], b"jpg")
        self.assertEqual(kw["params"]["message"], "Person")
        self.assertTrue(kw["params"]["filename"].endswith(".jpg"))

    def test_not_set_up(self):
        for value in ("", "changeme", "change_me"):
            with mock.patch.dict(os.environ, {"NTFY_TOKEN": value}):
                self.assertFalse(self.ntfy.configured())
                self.assertFalse(self.ntfy.send("isp", "a", "b")[0])
        self.put.assert_not_called()

    def test_failure_never_raises_and_never_shows_the_token(self):
        self.put.side_effect = OSError("tk_test refused")
        ok, info = self.ntfy.send("isp", "a", "b")
        self.assertFalse(ok)
        self.assertNotIn("tk_test", info)

    def test_urgent_alerts_are_retried(self):
        self.put.side_effect = [OSError("down"), mock.Mock(ok=False, status_code=503), mock.Mock(ok=True)]
        self.assertTrue(self.ntfy.send("fire", "a", "b", priority=5)[0])
        self.assertEqual(self.put.call_count, 3)

    def test_unknown_category(self):
        self.assertFalse(self.ntfy.send("../x", "a", "b")[0])
        self.put.assert_not_called()


class TestNotify(Base):
    def test_switch_off_stops_only_that_category(self):
        self.ntfy.save({"isp": False})
        self.ntfy.notify("isp", "a", "b")
        self.put.assert_not_called()
        self.ntfy.notify("solar", "a", "b")
        self.assertEqual(self.put.call_count, 1)

    def test_every_limits_repeats_per_key(self):
        for key in ("x", "x", "y"):
            self.ntfy.notify("solar", "a", "b", key=key, every=3600)
        self.assertEqual(self.put.call_count, 2)

    def test_never_raises(self):
        with mock.patch.object(ntfy_alerts.threading, "Thread", side_effect=RuntimeError("no threads")):
            self.ntfy.notify("earthquake", "a", "b")


class TestRepeat(Base):
    def test_five_times_then_stops(self):
        self.ntfy.repeat("fire", "FIRE", "Smoke")
        texts = [c[1]["params"]["message"] for c in self.put.call_args_list]
        self.assertEqual(len(texts), 5)
        self.assertEqual(texts[0], "Smoke")
        self.assertTrue(texts[4].endswith("Reminder 5 of 5."))
        self.assertEqual({c[1]["params"]["priority"] for c in self.put.call_args_list}, {5})

    def test_stop_ends_the_repeats(self):
        sent = []
        self.put.side_effect = lambda *a, **k: (sent.append(1), mock.Mock(ok=True))[1]
        self.ntfy.repeat("earthquake", "EQ", "Cover", stopped=lambda: len(sent) >= 2)
        self.assertEqual(len(sent), 2)

    def test_switch_off_sends_none(self):
        self.ntfy.save({"fire": False})
        self.ntfy.repeat("fire", "FIRE", "Smoke")
        self.put.assert_not_called()


class TestSettings(Base):
    def test_all_on_by_default_and_when_the_file_is_broken(self):
        self.assertTrue(all(self.ntfy.settings().values()))
        for text in ("{broken", "[]", '"x"'):
            with open(self.path, "w") as f:
                f.write(text)
            self.assertTrue(self.ntfy.settings()["fire"])

    def test_save_keeps_known_true_false_only(self):
        self.ntfy.save({"fire": False, "evil": True, "isp": "no"})
        with open(self.path) as f:
            saved = json.load(f)
        self.assertEqual(saved, {"isp": True, "solar": True, "earthquake": True, "fire": False, "other": True})


if __name__ == "__main__":
    unittest.main()
