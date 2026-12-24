"""cctv_record: member gate, start/stop over a fake SSH runner, state copied back from the NAS."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask  # noqa: E402

import cctv_record  # noqa: E402

REL = "2026-12-24/cam_49_101500_manual.mp4"


class Base(unittest.TestCase):
    def setUp(self):
        self.now = 1000.0
        self.calls = []
        self.answers = {"status": (0, "", ""), "start": (0, f"started {REL}", ""), "stop": (0, f"saved {REL}", "")}
        self.rec = cctv_record.ManualRecorder(runner=self.run_ssh, clock=lambda: self.now, background=False)
        cctv_record._state.update(get_cameras=lambda: {"cam_49": {}, "cam_54": {}}, recorder=self.rec)
        self.app = Flask(__name__)
        self.app.secret_key = "t"
        self.app.register_blueprint(cctv_record.bp)

    def run_ssh(self, argv):
        words = argv[-1].split()
        self.calls.append(" ".join(words[1:]))
        answer = self.answers[words[1]]
        if isinstance(answer, Exception):
            raise answer
        return answer

    def client(self, role="member"):
        c = self.app.test_client()
        if role:
            with c.session_transaction() as s:
                s["user_role"] = role
        return c

    def post(self, action, cam="cam_49", role="member"):
        r = self.client(role).post(f"/api/cctv_record/{cam}/{action}")
        return r.status_code, r.get_json()


class TestRoutes(Base):
    def test_guest_refused_and_unknown_camera(self):
        self.assertEqual(self.post("start", role=None)[0], 401)
        self.assertEqual(self.client(None).get("/api/cctv_record/status").status_code, 401)
        self.assertEqual(self.post("start", cam="cam_99")[0], 404)
        self.assertEqual(self.post("start", cam="cam_49;id")[0], 404)
        self.assertEqual(self.post("erase")[0], 404)
        self.assertEqual(self.calls, [])

    def test_start_then_stop(self):
        self.rec.status()  # the panel polls before anybody can tap
        code, data = self.post("start")
        self.assertEqual(code, 200)
        self.assertEqual(data["cams"], {"cam_49": {"elapsed": 0, "file": REL}})
        self.assertIn("start cam_49 600", self.calls)
        self.now += 5
        code, data = self.post("stop")
        self.assertEqual((code, data["cams"]), (200, {}))
        self.assertEqual(data["last"]["cam_49"], {"ok": True, "file": REL, "ago": 0})

    def test_errors_are_told(self):
        self.answers["start"] = (4, f"failed {REL}", "")
        self.assertEqual(self.post("start"), (502, {"status": "error", "message": "No video from this camera"}))
        self.answers["start"] = (255, "", "ssh: no route")
        self.assertEqual(self.post("start")[1]["message"], cctv_record.UNREACHABLE)
        self.answers["stop"] = (0, "not recording", "")
        self.assertEqual(self.post("stop")[0], 502)


class TestState(Base):
    def test_busy_on_the_nas_shows_that_recording(self):
        self.answers["start"] = (3, f"busy {REL}", "")
        self.answers["status"] = (0, f"active cam_49 42 {REL}", "")
        self.assertEqual(self.rec.start("cam_49"), (None, 200))
        self.assertEqual(self.rec.status()["cams"]["cam_49"]["elapsed"], 42)

    def test_second_tap_while_the_first_is_under_way(self):
        self.rec._pending.add("cam_49")
        self.assertEqual(self.rec.start("cam_49")[1], 409)
        self.assertEqual(self.calls, [])

    def test_restart_reads_running_recordings_back(self):
        self.answers["status"] = (0, f"active cam_49 90 {REL}\nlast cam_54 saved {REL}\njunk", "")
        st = self.rec.status()
        self.assertEqual(st["cams"], {"cam_49": {"elapsed": 90, "file": REL}})
        self.assertEqual(st["last"], {})  # old results are not news
        self.assertTrue(st["ok"])

    def test_idle_polling_does_not_reach_the_nas(self):
        for _ in range(5):
            self.rec.status()
            self.now += 60
        self.assertEqual(self.calls, ["status"])

    def test_recording_that_ends_by_itself(self):
        self.rec.start("cam_49")
        self.now += 600
        self.answers["status"] = (0, f"last cam_49 saved {REL}", "")
        st = self.rec.status()
        self.assertEqual((st["cams"], st["last"]["cam_49"]["ok"]), ({}, True))
        self.now += cctv_record.LAST_KEEP
        self.assertEqual(self.rec.status()["last"], {})

    def test_nas_lost_while_recording_is_marked(self):
        self.rec.start("cam_49")
        self.now += 20
        self.answers["status"] = TimeoutError()
        st = self.rec.status()
        self.assertFalse(st["ok"])
        self.assertIn("cam_49", st["cams"])

    def test_start_that_timed_out_is_checked_again(self):
        self.rec.status()
        self.answers["start"] = TimeoutError()
        self.answers["status"] = (0, f"active cam_49 3 {REL}", "")
        self.assertEqual(self.rec.start("cam_49")[1], 502)
        self.assertIn("cam_49", self.rec.status()["cams"])

    def test_answer_older_than_a_tap_is_ignored(self):
        def slow(argv):
            if argv[-1].endswith("status"):
                self.rec._finish("cam_49", active={"started": self.now, "file": REL})
            return 0, "", ""
        self.rec._runner = slow
        self.rec.sync()
        self.assertIn("cam_49", self.rec.status()["cams"])


if __name__ == "__main__":
    unittest.main()
