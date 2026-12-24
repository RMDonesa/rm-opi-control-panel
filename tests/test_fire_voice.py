"""The fire siren must keep going when the voice warning cannot be made (no or slow internet)."""
import os
import sys
import threading
import time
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
import tts_engine  # noqa: E402

opi, _app = app_harness.load()


class TestFileWithin(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(threading.Thread, "start", app_harness.REAL_THREAD_START)
        p.start()
        self.addCleanup(p.stop)

    def test_gives_up_when_the_voice_service_hangs(self):
        release = threading.Event()
        self.addCleanup(release.set)
        with mock.patch.object(tts_engine, "get_or_synthesize_file", side_effect=lambda *a, **k: release.wait(20)):
            t0 = time.monotonic()
            self.assertIsNone(tts_engine.start_file("Fire")(0.2))
            self.assertLess(time.monotonic() - t0, 2)

    def test_error_gives_none_and_success_gives_the_file(self):
        with mock.patch.object(tts_engine, "get_or_synthesize_file", side_effect=OSError("offline")):
            self.assertIsNone(tts_engine.start_file("Fire")(2))
        with mock.patch.object(tts_engine, "get_or_synthesize_file", return_value=("/x.mp3", False)):
            self.assertEqual(tts_engine.start_file("Fire")(2), ("/x.mp3", False))


class TestFireSequence(unittest.TestCase):
    def play(self, voice):
        """Runs the sequence with a fake clock; returns the last file of every mpg123 call."""
        clock = [1000.0]
        played = []

        def run(argv, **_):
            played.append(os.path.basename(argv[-1]))
            clock[0] += 10

        with mock.patch.object(opi.subprocess, "run", side_effect=run), \
                mock.patch.object(opi.os.path, "exists", return_value=True), \
                mock.patch.object(opi.time, "time", side_effect=lambda: clock[0]), \
                mock.patch.object(opi, "load_eq_settings", return_value={"volume": 100}), \
                mock.patch.object(opi, "CCTV_EMERGENCY"), \
                mock.patch.object(opi.tts_engine, "start_file", return_value=lambda _s: voice) as made:
            opi.run_fire_sequence("Kitchen")
        self.assertFalse(opi.IS_EARTHQUAKE_RUNNING)
        return played, made

    def test_no_voice_still_plays_the_siren_loop(self):
        played, _ = self.play(None)
        self.assertEqual(set(played), {"fire_alarm.mp3"})
        self.assertGreaterEqual(len(played), 7)  # first burst + 60 s loop

    def test_voice_plays_between_the_sirens_and_is_the_saved_phrase(self):
        played, made = self.play(("/cache/voice.mp3", False))
        self.assertEqual(played[:3], ["fire_alarm.mp3", "voice.mp3", "fire_alarm.mp3"])
        self.assertIn(made.call_args.args[0], opi.FIRE_PHRASES)  # so it is ready without internet

    def test_fire_phrases_are_made_ahead(self):
        self.assertEqual(len(opi.FIRE_PHRASES), 3)
        for phrase in opi.FIRE_PHRASES:  # saved in one piece, under the same name the siren looks for
            self.assertEqual(tts_engine.split_segments(phrase), [phrase])


class TestStartup(unittest.TestCase):
    def test_service_worker_may_control_the_whole_panel(self):
        os.makedirs(os.path.join(opi.app.root_path, "static"), exist_ok=True)
        client = opi.app.test_client()
        self.assertEqual(client.get("/static/sw.js").headers.get("Service-Worker-Allowed"), "/")
        self.assertIsNone(client.get("/static/other.js").headers.get("Service-Worker-Allowed"))


if __name__ == "__main__":
    unittest.main()
