import io
import math
import struct
import subprocess
import unittest
import wave
from unittest import mock

import monster_voice


def tone(secs=1.0, hz=220):
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
        w.writeframes(b"".join(struct.pack("<h", int(12000 * math.sin(2 * math.pi * hz * i / 24000)))
                               for i in range(int(24000 * secs))))
    return buf.getvalue()


class MonsterVoice(unittest.TestCase):
    def test_only_known_effects_are_accepted(self):
        self.assertEqual(monster_voice.wanted({"effect": "monster"}), "monster")
        for body in ({}, {"effect": None}, {"effect": True}, {"effect": ["ghost"]}, {"effect": "nope"}):
            self.assertIsNone(monster_voice.wanted(body))

    def decode(self, mp3):
        pcm = subprocess.run([monster_voice._ffmpeg(), "-loglevel", "error", "-i", "pipe:0", "-f", "s16le",
                              "-ac", "1", "-ar", "24000", "pipe:1"], input=mp3, capture_output=True, check=True).stdout
        return struct.unpack(f"<{len(pcm) // 2}h", pcm)

    @unittest.skipUnless(monster_voice.available(), "imageio-ffmpeg not installed")
    def test_every_effect_is_loud_but_not_clipped(self):
        for effect in monster_voice.EFFECTS:
            with self.subTest(effect):
                x = self.decode(monster_voice.convert(tone(hz=500), effect))
                part = x[6000:15000]
                self.assertGreater(math.sqrt(sum(a * a for a in part) / len(part)), 5000)
                self.assertLess(max(map(abs, x)), 32700)

    @unittest.skipUnless(monster_voice.available(), "imageio-ffmpeg not installed")
    def test_monster_is_slower(self):
        self.assertGreater(len(self.decode(monster_voice.convert(tone(), "monster"))) / 24000, 1.15)

    def test_bad_audio_raises_instead_of_playing_plain(self):
        fake = mock.Mock(returncode=1, stdout=b"", stderr=b"bad data")
        with mock.patch.object(monster_voice, "_ffmpeg", return_value="ffmpeg"), \
                mock.patch.object(monster_voice.subprocess, "run", return_value=fake):
            with self.assertRaisesRegex(RuntimeError, "bad data"):
                monster_voice.convert(b"x", "monster")


if __name__ == "__main__":
    unittest.main()
