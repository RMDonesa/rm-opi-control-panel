import os
import tempfile
import unittest
from unittest.mock import patch

import tts_engine


class TestTtsEngine(unittest.TestCase):
    def test_resolve_voice_allowlist(self):
        self.assertEqual(tts_engine.resolve_voice(None), tts_engine.DEFAULT_VOICE)
        self.assertEqual(tts_engine.resolve_voice(""), tts_engine.DEFAULT_VOICE)
        self.assertEqual(tts_engine.resolve_voice("unknown-voice"), tts_engine.DEFAULT_VOICE)
        self.assertEqual(
            tts_engine.resolve_voice("fil-PH-BlessicaNeural"),
            "fil-PH-BlessicaNeural",
        )
        self.assertEqual(
            tts_engine.resolve_voice("  en-US-AndrewMultilingualNeural  "),
            "en-US-AndrewMultilingualNeural",
        )

    def test_synthesize_uses_edge_tts_primary(self):
        with patch.object(tts_engine, "_run_edge_tts", return_value=b"EDGE_MP3") as mock_edge, \
             patch.object(tts_engine, "_run_gtts", return_value=b"GTTS_MP3") as mock_gtts:
            data = tts_engine.synthesize_mp3_bytes("Kumusta, solar is ready!", voice="en-US-AvaMultilingualNeural")
            self.assertEqual(data, b"EDGE_MP3")
            mock_edge.assert_called_once_with("Kumusta, solar is ready!", "en-US-AvaMultilingualNeural", rate="+0%", timeout=12)
            mock_gtts.assert_not_called()

    def test_synthesize_falls_back_to_gtts_on_edge_failure(self):
        with patch.object(tts_engine, "_run_edge_tts", side_effect=RuntimeError("offline")), \
             patch.object(tts_engine, "_run_gtts", return_value=b"GTTS_MP3") as mock_gtts:
            data = tts_engine.synthesize_mp3_bytes("Magandang umaga", voice="fil-PH-BlessicaNeural")
            self.assertEqual(data, b"GTTS_MP3")
            mock_gtts.assert_called_once_with("Magandang umaga", "fil-PH-BlessicaNeural")

    def test_synthesize_to_file_atomic_write(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = os.path.join(tmpdir, "notify.mp3")
            with patch.object(tts_engine, "synthesize_mp3_bytes", return_value=b"MP3DATA"):
                ok = tts_engine.synthesize_to_file("Hello", out_path, voice="en-US-BrianMultilingualNeural")
                self.assertTrue(ok)
                with open(out_path, "rb") as f:
                    self.assertEqual(f.read(), b"MP3DATA")
                self.assertFalse(os.path.exists(f"{out_path}.tmp"))

    def test_empty_text_raises(self):
        with self.assertRaises(ValueError):
            tts_engine.synthesize_mp3_bytes("   ")


if __name__ == "__main__":
    unittest.main()
