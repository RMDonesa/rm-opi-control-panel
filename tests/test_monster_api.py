"""Monster voice on the Speak routes: only when asked, and never a plain voice instead."""
import inspect
import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import app_harness
    MOD, APP = app_harness.load()
except ImportError as exc:
    raise unittest.SkipTest(f"app needs {exc.name}")


class MonsterApi(unittest.TestCase):
    def setUp(self):
        self.client = APP.test_client()
        self.client.environ_base["HTTP_SEC_FETCH_SITE"] = "same-origin"
        self.client.environ_base["HTTP_ORIGIN"] = "http://localhost"
        with self.client.session_transaction() as s:
            s.update(user_id=1, username="t", user_email="t@example.com", user_role="admin", logged_in=True)

    def speak(self, body, ready=True):
        with mock.patch.object(MOD, "say") as say, \
                mock.patch.object(MOD.monster_voice, "available", return_value=ready):
            return self.client.post("/api/speak", json=body), say

    def test_speak_passes_the_effect_only_when_asked(self):
        for body, want in (({"text": "hi"}, None), ({"text": "hi", "effect": "ghost"}, "ghost")):
            res, say = self.speak(body)
            self.assertEqual(res.status_code, 200, res.data[:200])
            self.assertEqual(say.call_args.kwargs["effect"], want)

    def test_speak_says_so_when_the_effect_is_unavailable(self):
        res, say = self.speak({"text": "hi", "effect": "monster"}, ready=False)
        self.assertEqual(res.status_code, 503)
        say.assert_not_called()

    def test_alerts_default_to_the_normal_voice(self):
        self.assertIsNone(inspect.signature(MOD.say).parameters["effect"].default)

    def test_phone_speak_converts_only_when_asked(self):
        with mock.patch.object(MOD.tts_engine, "synthesize_mp3_bytes", return_value=b"plain"), \
                mock.patch.object(MOD.monster_voice, "convert", return_value=b"monster"):
            self.assertEqual(self.client.post("/api/phone_speak", json={"text": "hi"}).data, b"plain")
            res = self.client.post("/api/phone_speak", json={"text": "hi", "effect": "monster"})
            self.assertEqual(res.data, b"monster")

    def test_picker_matches_the_effects(self):
        with open(os.path.join(app_harness.ROOT, "templates", "index.html"), encoding="utf-8") as f:
            values = re.findall(r'name="tts-effect" value="(\w*)"', f.read())
        self.assertEqual(values, ["", *MOD.monster_voice.EFFECTS])


if __name__ == "__main__":
    unittest.main()
