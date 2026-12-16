"""Tests for alarm video clips (cctv_clip.py) and the alarm hook in cctv_alarm.py."""

import datetime
import json
import os
import tempfile
import unittest

import cctv_alarm
import cctv_clip


class FakeClock:
    def __init__(self, t=1000.0):
        self.t = t

    def __call__(self):
        return self.t


class TestBuildCommand(unittest.TestCase):
    def test_command_uses_env_and_validated_args(self):
        env = {"NAS_IP": "10.0.100.5", "NAS_USER": "root", "NAS_SSH_KEY": "/root/.ssh/k"}
        argv = cctv_clip.build_ssh_command("cam_49", 90, "human", env=env)
        self.assertEqual(argv[0], "ssh")
        self.assertIn("BatchMode=yes", argv)
        self.assertEqual(argv[argv.index("-i") + 1], "/root/.ssh/k")
        self.assertEqual(argv[-2], "root@10.0.100.5")
        self.assertEqual(argv[-1], f"{cctv_clip.DEFAULT_SCRIPT} start cam_49 90 human")

    def test_rejects_bad_camera_and_length(self):
        for cam in ("cam_49; rm -rf /", "../cam", "", None):
            with self.assertRaises(ValueError):
                cctv_clip.build_ssh_command(cam, 90, "human", env={})
        for secs in (0, 4, 301, "90"):
            with self.assertRaises(ValueError):
                cctv_clip.build_ssh_command("cam_49", secs, "human", env={})

    def test_odd_kind_falls_back_to_motion(self):
        argv = cctv_clip.build_ssh_command("cam_91", 60, "Human $(x)", env={})
        self.assertTrue(argv[-1].endswith("start cam_91 60 motion"))


class TestClipRecorder(unittest.TestCase):
    def make(self, results=None):
        calls = []
        results = list(results or [])

        def runner(argv, stdin_text=None):
            calls.append((argv, stdin_text))
            return results.pop(0) if results else (0, "started /mnt/x.mp4", "")

        clock = FakeClock()
        rec = cctv_clip.ClipRecorder(runner=runner, seconds=90, enabled=True,
                                     clock=clock, async_start=False)
        return rec, calls, clock

    def test_starts_once_and_skips_overlap_on_same_camera(self):
        rec, calls, clock = self.make()
        self.assertEqual(rec.request("cam_49", "human"), "started")
        clock.t += 30
        self.assertEqual(rec.request("cam_49", "human"), "busy")
        self.assertEqual(len(calls), 1)
        self.assertEqual(rec.status()["recording"], ["cam_49"])

    def test_other_camera_records_in_parallel(self):
        rec, calls, _ = self.make()
        self.assertEqual(rec.request("cam_49"), "started")
        self.assertEqual(rec.request("cam_54"), "started")
        self.assertEqual(len(calls), 2)

    def test_camera_free_again_after_clip_length(self):
        rec, calls, clock = self.make()
        rec.request("cam_49")
        clock.t += 90 + cctv_clip.GUARD_SLACK + 1
        self.assertEqual(rec.request("cam_49"), "started")
        self.assertEqual(len(calls), 2)

    def test_failed_start_frees_camera_for_next_alert(self):
        rec, calls, clock = self.make(results=[(255, "", "ssh: connect timed out")])
        rec.request("cam_49")
        self.assertFalse(rec.status()["last"]["cam_49"]["ok"])
        clock.t += 5
        self.assertEqual(rec.request("cam_49"), "started")

    def test_nas_busy_keeps_guard(self):
        rec, _, clock = self.make(results=[(3, "busy cam_49", "")])
        rec.request("cam_49")
        clock.t += 5
        self.assertEqual(rec.request("cam_49"), "busy")

    def test_runner_exception_never_raises(self):
        def boom(argv, stdin_text=None):
            raise TimeoutError()
        rec = cctv_clip.ClipRecorder(runner=boom, seconds=90, enabled=True, async_start=False)
        self.assertEqual(rec.request("cam_49"), "started")
        self.assertEqual(rec.status()["recording"], [])

    def test_telegram_details_go_on_stdin_not_argv(self):
        rec, calls, _ = self.make()
        rec._telegram_fn = lambda: ("123:abcDEF", "-100200")
        rec.request("cam_54", "human", telegram=True, caption="🎥 Person\nat gate")
        argv, stdin_text = calls[0]
        self.assertTrue(argv[-1].endswith("start cam_54 90 human tg"))
        self.assertNotIn("123:abcDEF", " ".join(argv))
        self.assertEqual(stdin_text, "123:abcDEF\n-100200\n🎥 Person at gate"
                         + cctv_clip.clip_link_suffix() + "\n")

    def test_link_suffix_default_override_and_off(self):
        self.assertEqual(cctv_clip.clip_link_suffix({}),
                         " · ▶ https://opi.rmdonesa.com/?clip={clip}#cctv-tab")
        self.assertEqual(cctv_clip.clip_link_suffix({"CCTV_CLIPS_LINK_BASE": "https://x.test/"}),
                         " · ▶ https://x.test/?clip={clip}#cctv-tab")
        self.assertEqual(cctv_clip.clip_link_suffix({"CCTV_CLIPS_LINK_BASE": "off"}), "")

    def test_caption_capped_at_400_chars(self):
        line = cctv_clip.telegram_stdin("1:a", "-1", "x" * 900).splitlines()[2]
        self.assertEqual(len(line), 400)

    def test_no_telegram_when_not_asked_or_not_configured(self):
        rec, calls, clock = self.make()
        rec._telegram_fn = lambda: ("123:abc", "-1")
        rec.request("cam_49", "human")
        rec._telegram_fn = lambda: None
        rec.request("cam_54", "human", telegram=True)
        for argv, stdin_text in calls:
            self.assertFalse(argv[-1].endswith(" tg"))
            self.assertIsNone(stdin_text)

    def test_disabled_and_invalid(self):
        rec = cctv_clip.ClipRecorder(runner=lambda a, i=None: (0, "started", ""), seconds=90, enabled=False)
        self.assertEqual(rec.request("cam_49"), "disabled")
        rec.enabled = True
        self.assertEqual(rec.request("bad id"), "invalid")

    def test_env_seconds_are_clamped(self):
        old = os.environ.get("CCTV_CLIP_SECONDS")
        try:
            os.environ["CCTV_CLIP_SECONDS"] = "9999"
            self.assertEqual(cctv_clip.ClipRecorder(runner=lambda a, i=None: (0, "", "")).seconds, 300)
            os.environ["CCTV_CLIP_SECONDS"] = "junk"
            self.assertEqual(cctv_clip.ClipRecorder(runner=lambda a, i=None: (0, "", "")).seconds, 90)
        finally:
            if old is None:
                os.environ.pop("CCTV_CLIP_SECONDS", None)
            else:
                os.environ["CCTV_CLIP_SECONDS"] = old


class TestAlarmHook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        path = os.path.join(self.tmp.name, "cctv_alarm.json")
        with open(path, "w") as f:
            json.dump({"mode": "armed", "manual_methods": ["telegram"], "filter_mode": "all"}, f)
        self.order = []
        self.mgr = cctv_alarm.CctvAlarmManager(
            config_path=path, say_fn=lambda *a, **k: None,
            telegram_fn=lambda *a, **k: self.order.append("telegram"),
            clip_fn=lambda cam, kind, **kw: self.order.append(("clip", cam, kind, kw["telegram"])),
        )

    def tearDown(self):
        self.tmp.cleanup()

    def test_alarm_sends_snapshot_first_then_starts_clip(self):
        now = datetime.datetime(2026, 12, 16, 23, 0)
        self.assertEqual(self.mgr.handle_camera_event("cam_49", "human", "x", now=now), "alarmed")
        self.assertEqual(self.order, ["telegram", ("clip", "cam_49", "human", True)])

    def test_cooldown_event_starts_no_clip(self):
        now = datetime.datetime(2026, 12, 16, 23, 0)
        self.mgr.handle_camera_event("cam_49", "human", "x", now=now)
        self.mgr.handle_camera_event("cam_49", "human", "x", now=now)
        self.assertEqual(sum(1 for o in self.order if o[0] == "clip"), 1)

    def test_clip_error_does_not_break_alarm(self):
        def bad(cam, kind, **kw):
            raise RuntimeError("nas down")
        self.mgr._clip_fn = bad
        now = datetime.datetime(2026, 12, 16, 23, 0)
        self.assertEqual(self.mgr.handle_camera_event("cam_49", "human", "x", now=now), "alarmed")
        self.assertIn("telegram", self.order)


if __name__ == "__main__":
    unittest.main()
