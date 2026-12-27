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
    def test_only_the_monster_effect_is_accepted(self):
        self.assertTrue(monster_voice.wanted({"effect": "monster"}))
        for body in ({}, {"effect": None}, {"effect": True}, {"effect": "robot"}):
            self.assertFalse(monster_voice.wanted(body))

    @unittest.skipUnless(monster_voice.available(), "imageio-ffmpeg not installed")
    def test_real_conversion_is_deeper_and_slower_and_not_clipped(self):
        out = monster_voice.convert(tone())
        pcm = subprocess.run([monster_voice._ffmpeg(), "-loglevel", "error", "-i", "pipe:0", "-f", "s16le",
                              "-ac", "1", "-ar", "24000", "pipe:1"], input=out, capture_output=True, check=True).stdout
        x = struct.unpack(f"<{len(pcm) // 2}h", pcm)
        self.assertGreater(len(x) / 24000, 1.15)
        part = x[6000:18000]
        self.assertLess(sum(a < 0 <= b for a, b in zip(part, part[1:])) * 2, 200)  # was 220 Hz
        self.assertLess(max(map(abs, x)), 32000)

    def test_bad_audio_raises_instead_of_playing_plain(self):
        fake = mock.Mock(returncode=1, stdout=b"", stderr=b"bad data")
        with mock.patch.object(monster_voice, "_ffmpeg", return_value="ffmpeg"), \
                mock.patch.object(monster_voice.subprocess, "run", return_value=fake):
            with self.assertRaisesRegex(RuntimeError, "bad data"):
                monster_voice.convert(b"x")


if __name__ == "__main__":
    unittest.main()
