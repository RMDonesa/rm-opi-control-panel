import os
import tempfile
import unittest
from unittest.mock import patch

import tts_engine
import tts_phrases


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

    def test_resolve_rate_clamps_and_formats(self):
        self.assertEqual(tts_engine.resolve_rate(None), "+0%")
        self.assertEqual(tts_engine.resolve_rate(-10), "-10%")
        self.assertEqual(tts_engine.resolve_rate("-15%"), "-15%")
        self.assertEqual(tts_engine.resolve_rate("+5%"), "+5%")
        self.assertEqual(tts_engine.resolve_rate(-99), "-30%")
        self.assertEqual(tts_engine.resolve_rate(99), "+30%")
        self.assertEqual(tts_engine.resolve_rate("bad"), "+0%")

    def test_split_segments_groups_static_prefix_and_keeps_numbers_separate(self):
        self.assertEqual(
            tts_engine.split_segments("PLDT down, DITO is up. Speed is limited."),
            ["PLDT down, DITO is up. Speed is limited."],
        )
        self.assertEqual(
            tts_engine.split_segments("Warning. Solar insufficient. Drawing 450 watts from battery."),
            ["Warning. Solar insufficient.", "Drawing 450 watts from battery."],
        )
        self.assertEqual(
            tts_engine.split_segments("Solar production is high. Currently harvesting 3.2 kilowatts."),
            ["Solar production is high.", "Currently harvesting 3.2 kilowatts."],
        )
        self.assertEqual(
            tts_engine.split_segments("Warning! Inverter temperature is critical at 60 degrees!"),
            ["Warning!", "Inverter temperature is critical at 60 degrees!"],
        )

    def test_synthesize_uses_edge_tts_primary_and_caches(self):
        with tempfile.TemporaryDirectory() as cache_dir:
            with patch.object(tts_engine, "_run_edge_tts", return_value=b"EDGE_MP3") as mock_edge, \
                 patch.object(tts_engine, "_run_gtts", return_value=b"GTTS_MP3") as mock_gtts:
                first = tts_engine.synthesize_mp3_bytes(
                    "Kumusta, solar is ready!",
                    voice="en-US-AvaMultilingualNeural",
                    cache_dir=cache_dir,
                )
                second = tts_engine.synthesize_mp3_bytes(
                    "Kumusta, solar is ready!",
                    voice="en-US-AvaMultilingualNeural",
                    cache_dir=cache_dir,
                )
                self.assertEqual(first, b"EDGE_MP3")
                self.assertEqual(second, b"EDGE_MP3")
                mock_edge.assert_called_once()
                mock_gtts.assert_not_called()

    def test_fallback_gtts_is_not_cached(self):
        with tempfile.TemporaryDirectory() as cache_dir, tempfile.TemporaryDirectory() as tmp_dir:
            with patch.object(tts_engine, "_run_edge_tts", side_effect=RuntimeError("offline")), \
                 patch.object(tts_engine, "_run_gtts", return_value=b"GTTS_MP3") as mock_gtts:
                path, is_temp = tts_engine.get_or_synthesize_file(
                    "Magandang umaga",
                    voice="fil-PH-BlessicaNeural",
                    cache_dir=cache_dir,
                    fallback_dir=tmp_dir,
                )
                self.assertTrue(is_temp)
                self.assertTrue(os.path.exists(path))
                self.assertEqual(os.listdir(cache_dir), [])
                mock_gtts.assert_called_once_with("Magandang umaga", "fil-PH-BlessicaNeural")

    def test_get_or_synthesize_file_returns_cached_path_second_time(self):
        with tempfile.TemporaryDirectory() as cache_dir:
            with patch.object(tts_engine, "_run_edge_tts", return_value=b"EDGE_MP3") as mock_edge:
                path1, is_temp1 = tts_engine.get_or_synthesize_file(
                    "Warning. Solar insufficient.",
                    voice="en-US-AvaMultilingualNeural",
                    cache_dir=cache_dir,
                )
                path2, is_temp2 = tts_engine.get_or_synthesize_file(
                    "Warning. Solar insufficient.",
                    voice="en-US-AvaMultilingualNeural",
                    cache_dir=cache_dir,
                )
                self.assertFalse(is_temp1)
                self.assertFalse(is_temp2)
                self.assertEqual(path1, path2)
                mock_edge.assert_called_once()

    def test_synthesize_to_file_atomic_write(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = os.path.join(tmpdir, "notify.mp3")
            with patch.object(tts_engine, "synthesize_mp3_bytes", return_value=b"MP3DATA"):
                ok = tts_engine.synthesize_to_file("Hello", out_path, voice="en-US-BrianMultilingualNeural")
                self.assertTrue(ok)
                with open(out_path, "rb") as f:
                    self.assertEqual(f.read(), b"MP3DATA")

    def test_empty_text_raises(self):
        with self.assertRaises(ValueError):
            tts_engine.synthesize_mp3_bytes("   ")

    def test_saved_phrases_add_list_delete_lifecycle(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store_file = os.path.join(tmpdir, "tts_phrases.json")
            audio_dir = os.path.join(tmpdir, "tts_phrases")
            with patch.object(tts_engine, "_run_edge_tts", return_value=b"PHRASE_MP3"):
                entry = tts_phrases.add_phrase(
                    store_file, audio_dir, "Kain na po!", label="Dinner", voice="fil-PH-AngeloNeural"
                )
                self.assertEqual(entry["label"], "Dinner")
                self.assertEqual(entry["voice"], "fil-PH-AngeloNeural")
                self.assertTrue(entry["cached"])

                mp3_path = tts_phrases.phrase_audio_path(audio_dir, entry["id"])
                self.assertTrue(os.path.exists(mp3_path))

                listed = tts_phrases.list_phrases(store_file, audio_dir)
                self.assertEqual(len(listed), 1)
                self.assertTrue(listed[0]["cached"])

                deleted = tts_phrases.delete_phrase(store_file, audio_dir, entry["id"])
                self.assertTrue(deleted)
                self.assertFalse(os.path.exists(mp3_path))
                self.assertEqual(tts_phrases.list_phrases(store_file, audio_dir), [])

    def test_prewarmed_alert_audio_survives_pruning(self):
        with tempfile.TemporaryDirectory() as d, patch.object(tts_engine, "_run_edge_tts", return_value=b"MP3"), \
                patch.object(tts_engine, "_pinned", set()):
            with patch.object(tts_engine.threading, "Thread") as thread:
                tts_engine.prewarm_phrases_async(["Brownout. Grid power is out."], None, d)
                thread.call_args.kwargs["target"]()
            alert = tts_engine._cache_path(d, tts_engine.DEFAULT_VOICE, "+0%", "Brownout. Grid power is out.")
            os.utime(alert, (1, 1))     # the oldest file, so first in line for removal
            for i in range(5):
                open(os.path.join(d, f"{i}.mp3"), "wb").close()
            tts_engine._prune_cache(d, max_files=2)
            self.assertTrue(os.path.exists(alert))
            self.assertEqual(len(os.listdir(d)), 3)

    def test_prewarm_continues_after_a_failure_and_retries_it(self):
        answers = [TimeoutError(), b"B", b"A"]
        with tempfile.TemporaryDirectory() as d, patch.object(tts_engine, "_run_edge_tts", side_effect=answers) as tts, \
                patch.object(tts_engine, "_pinned", set()), patch.object(tts_engine.time, "sleep"), \
                patch.object(tts_engine.threading, "Thread") as thread:
            tts_engine.prewarm_phrases_async(["First.", "Second."], None, d)
            thread.call_args.kwargs["target"]()
            self.assertEqual([c.args[0] for c in tts.call_args_list], ["First.", "Second.", "First."])
            self.assertEqual(len(os.listdir(d)), 2)


if __name__ == "__main__":
    unittest.main()
