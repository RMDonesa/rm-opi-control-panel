"""Tests for the all-camera emergency recorder (cctv_emergency.py)."""

import unittest

import cctv_clip
import cctv_emergency as ce


class Sim:
    """Fake clock + sleep; `active_until` says when the alarm (siren) ends."""

    def __init__(self, active_until=0.0):
        self.t = 1000.0
        self.active_until = active_until
        self.calls = []
        self.stdins = []
        self.on_sleep = None

    def clock(self):
        return self.t

    def sleep(self, secs):
        self.t += secs
        if self.on_sleep:
            self.on_sleep(self.t)

    def active(self):
        return self.t < self.active_until

    def runner(self, argv, stdin_text=None):
        self.calls.append((self.t, argv[-1]))
        self.stdins.append(stdin_text)
        return 0, "started" if " start " in argv[-1] else "stopped", ""


def make(sim, **kw):
    rec = ce.EmergencyRecorder(is_active=sim.active, runner=sim.runner, clock=sim.clock,
                               sleep=sim.sleep, env={}, **kw)
    return rec


def run_sync(rec, kind):
    # Run the watcher in this thread instead of a daemon thread.
    import threading
    real = threading.Thread

    class Inline:
        def __init__(self, target=None, **_):
            self.target = target

        def start(self):
            self.target()

    ce.threading.Thread = Inline
    try:
        return rec.trigger(kind)
    finally:
        ce.threading.Thread = real


class TestCommand(unittest.TestCase):
    def test_start_and_stop_commands(self):
        argv = ce.build_command("start", "fire", ["cam_49", "cam_91"], 1800, env={"NAS_IP": "1.2.3.4"})
        self.assertEqual(argv[-2], "root@1.2.3.4")
        self.assertEqual(argv[-1], f"{ce.DEFAULT_SCRIPT} start fire 1800 cam_49 cam_91")
        self.assertEqual(ce.build_command("stop", env={})[-1], f"{ce.DEFAULT_SCRIPT} stop")

    def test_rejects_bad_input(self):
        with self.assertRaises(ValueError):
            ce.build_command("start", "fire; rm", ["cam_49"], env={})
        with self.assertRaises(ValueError):
            ce.build_command("start", "fire", ["cam_49 x"], env={})
        with self.assertRaises(ValueError):
            ce.build_command("start", "fire", [], env={})
        with self.assertRaises(ValueError):
            ce.build_command("start", "fire", ["cam_49"], cap=10, env={})
        with self.assertRaises(ValueError):
            ce.build_command("rm", env={})

    def test_env_cams(self):
        self.assertEqual(ce._env_cams({}), list(ce.DEFAULT_CAMS))
        self.assertEqual(ce._env_cams({"CCTV_EMERGENCY_CAMS": "cam_1, bad cam_2"}), ["cam_1", "cam_2"])


class TestWatcher(unittest.TestCase):
    def test_stops_three_minutes_after_alarm_ends(self):
        sim = Sim(active_until=1060)  # siren runs 60 s
        rec = make(sim)
        self.assertEqual(run_sync(rec, "fire"), "started")
        self.assertIn(" start fire 1800 cam_49 cam_54 cam_79 cam_93 cam_91", sim.calls[0][1])
        stop_t, stop_cmd = sim.calls[-1]
        self.assertTrue(stop_cmd.endswith(" stop"))
        self.assertGreaterEqual(stop_t, 1060 + 180)
        self.assertLessEqual(stop_t, 1060 + 180 + ce.POLL_SECONDS)
        self.assertEqual(len(sim.calls), 2)
        self.assertFalse(rec.status()["recording"])

    def test_alarm_during_tail_extends(self):
        sim = Sim(active_until=1030)

        def second_alarm(t):
            if 1100 <= t < 1105:
                sim.active_until = 1200  # a second siren starts in the tail

        sim.on_sleep = second_alarm
        run_sync(make(sim), "earthquake")
        self.assertEqual(len(sim.calls), 2)  # still one recording
        self.assertGreaterEqual(sim.calls[-1][0], 1200 + 180)

    def test_trigger_while_recording_is_extended(self):
        sim = Sim()
        rec = make(sim)
        rec._recording = True
        self.assertEqual(rec.trigger("fire"), "extended")
        self.assertEqual(sim.calls, [])

    def test_cap_restarts_if_alarm_still_active(self):
        sim = Sim(active_until=1000 + 400)
        run_sync(make(sim, cap=300), "fire")
        kinds = [c[1].split()[1] for c in sim.calls]
        self.assertEqual(kinds, ["start", "stop", "start", "stop"])

    def test_failed_start_allows_retry(self):
        sim = Sim(active_until=1060)
        sim.runner = lambda argv, stdin_text=None: (255, "", "ssh: connect failed")
        rec = make(sim)
        run_sync(rec, "fire")
        self.assertFalse(rec.status()["recording"])
        self.assertFalse(rec.status()["last"]["start"]["ok"])

    def test_telegram_only_on_first_start(self):
        sim = Sim(active_until=1000 + 400)
        asked = []

        def creds(kind):
            asked.append(kind)
            return ("123:abc", "-100")

        run_sync(make(sim, cap=300, telegram_fn=creds), "firetest")
        starts = [i for i, c in enumerate(sim.calls) if " start " in c[1]]
        self.assertIn(" start firetest 300 tg cam_49", sim.calls[starts[0]][1])
        self.assertNotIn(" tg ", sim.calls[starts[1]][1])
        token, chat, caption = sim.stdins[starts[0]].splitlines()
        self.assertEqual((token, chat), ("123:abc", "-100"))
        self.assertIn("Fire alarm TEST", caption)
        self.assertTrue(caption.endswith(" · {cam}" + cctv_clip.clip_link_suffix()))
        self.assertIsNone(sim.stdins[starts[1]])
        self.assertEqual(asked, ["firetest"])

    def test_no_telegram_when_not_ticked_or_error(self):
        for fn in (lambda kind: None, lambda kind: 1 / 0):
            sim = Sim(active_until=1010)
            run_sync(make(sim, telegram_fn=fn), "fire")
            self.assertNotIn(" tg ", sim.calls[0][1])
            self.assertIsNone(sim.stdins[0])

    def test_disabled_and_invalid(self):
        sim = Sim()
        self.assertEqual(make(sim, enabled=False).trigger("fire"), "disabled")
        self.assertEqual(make(sim).trigger("Fire!"), "invalid")
        off = ce.EmergencyRecorder(is_active=lambda: False, env={"CCTV_EMERGENCY_ENABLED": "off"})
        self.assertFalse(off.enabled)


if __name__ == "__main__":
    unittest.main()
