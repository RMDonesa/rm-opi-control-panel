"""The earthquake siren must never be left without a sound. Nothing here plays or triggers a real alarm."""
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import app_harness
    MOD, APP = app_harness.load()
except ImportError as exc:
    raise unittest.SkipTest(f"app needs {exc.name}")

SOUNDS = os.path.join(MOD.BASE_DIR, "audio", "sounds")
GOOD = {"sound": "siren_b", "duration": 45, "volume": 70}


class EarthquakeSettings(unittest.TestCase):
    def setUp(self):
        os.makedirs(SOUNDS, exist_ok=True)
        for name in ("earthquake_siren", "siren_b"):
            open(os.path.join(SOUNDS, name + ".mp3"), "w").close()
        MOD.save_eq_settings(GOOD)
        self.client = APP.test_client()
        self.client.environ_base["HTTP_SEC_FETCH_SITE"] = "same-origin"
        self.client.environ_base["HTTP_ORIGIN"] = "http://localhost"
        with self.client.session_transaction() as s:
            s.update(user_id=1, username="t", user_email="t@example.com", user_role="admin", logged_in=True)

    def test_a_known_sound_is_saved(self):
        new = {"sound": "earthquake_siren", "duration": 20, "volume": 90}
        res = self.client.post("/api/earthquake/settings", json=new)
        self.assertEqual(res.status_code, 200, res.data[:200])
        self.assertEqual(self.client.get("/api/earthquake/settings").get_json(), new)

    def test_an_empty_or_unknown_sound_is_refused_and_the_file_is_kept(self):
        bad = [{**GOOD, "sound": s} for s in ("", "  ", "nope", None, 5, ["siren_b"], "../sounds/siren_b")]
        for body in bad + [{}, {"duration": 30}, []]:
            with self.subTest(body=body):
                res = self.client.post("/api/earthquake/settings", json=body)
                self.assertEqual(res.status_code, 400, res.data[:200])
                self.assertEqual(res.get_json()["status"], "error")
                with open(MOD.EQ_SETTINGS_FILE, encoding="utf-8") as f:
                    self.assertEqual(json.load(f), GOOD)


class EarthquakeSiren(unittest.TestCase):
    """Runs the siren sequence with a fake clock; every player call is a mock."""

    def play(self, sound, files):
        os.makedirs(SOUNDS, exist_ok=True)
        for name in os.listdir(SOUNDS):
            os.remove(os.path.join(SOUNDS, name))
        for name in files:
            open(os.path.join(SOUNDS, name + ".mp3"), "w").close()
        clock, played = [10000.0], []

        def tick(*_a, **_k):
            clock[0] += 10

        def run(argv, **_):
            played.append(os.path.basename(argv[-1]))
            tick()

        with mock.patch.object(MOD.subprocess, "run", side_effect=run), \
                mock.patch.object(MOD.time, "time", side_effect=lambda: clock[0]), \
                mock.patch.object(MOD.time, "sleep", side_effect=tick), \
                mock.patch.object(MOD.threading, "Thread") as thread, \
                mock.patch.object(MOD, "load_eq_settings", return_value={**GOOD, "sound": sound}), \
                mock.patch.object(MOD, "say") as say, mock.patch.object(MOD, "route"), \
                mock.patch.object(MOD, "CCTV_EMERGENCY"), mock.patch.object(MOD, "LAST_EQ_TRIGGER_TIME", 0), \
                APP.test_request_context():
            MOD.earthquake_emergency_fixed_time()
            thread.call_args.kwargs["target"]()
        self.assertFalse(MOD.IS_EARTHQUAKE_RUNNING)
        return set(played), say.called

    def test_the_saved_sound_plays(self):
        self.assertEqual(self.play("siren_b", ["siren_b", "earthquake_siren"]), ({"siren_b.mp3"}, False))

    def test_a_missing_sound_falls_back_to_the_siren(self):
        for sound in ("", "deleted", None):
            with self.subTest(sound=sound):
                self.assertEqual(self.play(sound, ["earthquake_siren"]), ({"earthquake_siren.mp3"}, False))

    def test_the_spoken_warning_is_the_last_resort(self):
        self.assertEqual(self.play("deleted", []), (set(), True))


if __name__ == "__main__":
    unittest.main()
