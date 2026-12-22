"""cctv_audio_levels: admin gate, saving, and real loudness changes when ffmpeg is installed."""
import array
import http.server
import math
import os
import subprocess
import sys
import tempfile
import threading
import unittest
import wave
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask  # noqa: E402

import cctv_audio  # noqa: E402
import cctv_audio_levels as levels  # noqa: E402

try:
    FFMPEG = levels._ffmpeg()
except Exception:
    FFMPEG = None
REAL_POPEN, REAL_RUN = subprocess.Popen, subprocess.run
CAMS = {"cam_49": {"name": "Gate", "type": "icsee"}, "cam_91": {"name": "Hall", "type": "tapo"}}
CAPS = {"cam_49": {"listen": True, "talk": True}, "cam_91": {"listen": True, "talk": False}}
URL = "/api/cctv_audio/levels"


def rms(path):
    with wave.open(path) as w:
        a = array.array("h", w.readframes(w.getnframes()))
    return math.sqrt(sum(x * x for x in a) / len(a))


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = tmp.name
        self.path = os.path.join(tmp.name, "data", "levels.json")
        self.app = Flask(__name__)
        self.app.secret_key = "t"
        levels.setup(self.app, lambda: CAMS, lambda cams: CAPS, self.path)
        self.addCleanup(levels._levels.clear)

    def client(self, role):
        c = self.app.test_client()
        with c.session_transaction() as s:
            s["user_role"] = role
        return c

    def save(self, role="admin", **body):
        return self.client(role).post(URL, json={"cam": "cam_49", "kind": "talk", "level": 200, **body})


class TestSettings(Base):
    def test_admin_only(self):
        self.assertEqual(self.client("member").get(URL).status_code, 403)
        self.assertEqual(self.save("member").status_code, 403)

    def test_save_keeps_other_kind_and_survives_restart(self):
        self.assertEqual(self.save().status_code, 200)
        self.assertEqual(self.save(kind="listen", level=50).status_code, 200)
        levels.setup(Flask(__name__), lambda: CAMS, lambda cams: CAPS, self.path)
        self.assertEqual((levels.level("cam_49", "talk"), levels.level("cam_49", "listen")), (200, 50))
        self.assertEqual(levels.level("cam_91", "listen"), 100)

    def test_list_hides_missing_speaker(self):
        cams = self.client("admin").get(URL).get_json()["cams"]
        self.assertEqual(cams[1], {"id": "cam_91", "name": "Hall", "listen": 100, "talk": None})

    def test_bad_input(self):
        for bad in (49, 301, "200", True, None, 99.5):
            self.assertEqual(self.save(level=bad).status_code, 400, bad)
        self.assertEqual(self.save(kind="x").status_code, 400)
        self.assertEqual(self.save(cam="cam_1").status_code, 404)
        self.assertEqual(self.save(cam=["x"]).status_code, 404)

    def test_clip_untouched_at_100_and_when_ffmpeg_fails(self):
        self.assertEqual(levels.adjust_clip("/x/a.webm", 100), "/x/a.webm")
        with mock.patch.object(levels, "_ffmpeg", side_effect=ImportError):
            self.assertEqual(levels.adjust_clip("/x/a.webm", 200), "/x/a.webm")


@unittest.skipUnless(FFMPEG, "imageio-ffmpeg not installed")
class TestRealAudio(Base):
    def setUp(self):
        super().setUp()
        for name, real in (("Popen", REAL_POPEN), ("run", REAL_RUN)):  # app_harness blocks these
            p = mock.patch.object(subprocess, name, real)
            p.start()
            self.addCleanup(p.stop)
        self.tone = self.make("tone.m4a", "aac")

    def make(self, name, codec):
        out = os.path.join(self.dir, name)
        subprocess.run([FFMPEG, "-loglevel", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
                        "-ar", "8000", "-c:a", codec, out], check=True, stdin=subprocess.DEVNULL)
        return out

    def test_talk_clip_levels(self):
        base = rms(self.make("base.wav", "pcm_s16le"))
        for pct in (50, 200):
            self.assertAlmostEqual(rms(levels.adjust_clip(self.tone, pct)) / base, pct / 100, delta=0.1)

    def test_listen_route_streams_louder_and_cleans_up(self):
        data = open(self.make("tone.aac", "aac"), "rb").read()

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(data)

            def log_message(self, *a):
                pass

        srv = http.server.HTTPServer(("127.0.0.1", 0), H)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        if not t.is_alive():
            srv.server_close()
            self.skipTest("threads are blocked by app_harness; run this file alone")
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        self.app.register_blueprint(cctv_audio.bp)
        self.save(kind="listen", level=200)
        procs, real_open = [], levels.open_listen
        with mock.patch.object(cctv_audio, "GO2RTC", f"http://127.0.0.1:{srv.server_port}"), \
             mock.patch.object(cctv_audio, "stream_names", return_value={"cam_49_audio"}), \
             mock.patch.dict(cctv_audio._state, get_cameras=lambda: CAMS), \
             mock.patch.object(levels, "open_listen", lambda *a: procs.append(real_open(*a)) or procs[-1]):
            r = self.client("member").get("/api/cctv_audio/cam_49/listen")
            body = r.data
            r.close()
        self.assertEqual((r.status_code, r.mimetype), (200, "audio/aac"))
        self.assertIsNotNone(procs[0].returncode)
        src, out = os.path.join(self.dir, "o.aac"), os.path.join(self.dir, "o.wav")
        with open(src, "wb") as fh:
            fh.write(body)
        subprocess.run([FFMPEG, "-loglevel", "error", "-i", src, out], check=True)
        self.assertAlmostEqual(rms(out) / rms(self.make("base.wav", "pcm_s16le")), 2, delta=0.25)


if __name__ == "__main__":
    unittest.main()
