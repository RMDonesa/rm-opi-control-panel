"""cctv_audio: member gate, caps from go2rtc stream names, talk upload, clip download rules."""
import io
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask  # noqa: E402

import cctv_audio  # noqa: E402

CAMS = {"cam_49": {"ip": "192.0.2.49", "type": "icsee"}, "cam_91": {"ip": "192.0.2.91", "type": "tapo"}}
NAMES = {"cam_49_low", "cam_49_audio", "cam_49_talk", "cam_91_low", "cam_91_audio"}


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        cctv_audio._state.update(get_cameras=lambda: CAMS, clip_dir=self.tmp.name)
        cctv_audio._last_talk.clear()
        p = mock.patch.object(cctv_audio, "stream_names", return_value=set(NAMES))
        p.start()
        self.addCleanup(p.stop)
        app = Flask(__name__)
        app.secret_key = "t"
        app.register_blueprint(cctv_audio.bp)
        self.app = app

    def client(self, role="member"):
        c = self.app.test_client()
        if role:
            with c.session_transaction() as s:
                s["user_role"] = role
        return c

    def talk(self, c, cam="cam_49", data=b"x" * 2000, mimetype="audio/webm;codecs=opus"):
        return c.post(f"/api/cctv_audio/{cam}/talk", content_type="multipart/form-data",
                      data={"clip": (io.BytesIO(data), "clip.webm", mimetype)})


class TestCaps(Base):
    def test_caps_follow_go2rtc_streams(self):
        cams = self.client().get("/api/cctv_audio/caps").get_json()["cams"]
        self.assertEqual(cams, {"cam_49": {"listen": True, "talk": True},
                                "cam_91": {"listen": True, "talk": False}})

    def test_guest_refused(self):
        self.assertEqual(self.client(None).get("/api/cctv_audio/caps").status_code, 401)
        self.assertEqual(self.talk(self.client(None)).status_code, 401)


class TestTalk(Base):
    def test_member_talk_plays_clip_via_go2rtc(self):
        with mock.patch.object(cctv_audio, "play_on_camera") as play:
            r = self.talk(self.client())
        self.assertEqual(r.status_code, 200)
        cam, url = play.call_args[0]
        self.assertEqual(cam, "cam_49")
        token = url.rsplit("/", 1)[1]
        self.assertTrue(token.endswith(".webm"))
        self.assertTrue(os.path.isfile(os.path.join(self.tmp.name, token)))

    def test_camera_without_speaker_refused(self):
        with mock.patch.object(cctv_audio, "play_on_camera") as play:
            self.assertEqual(self.talk(self.client(), cam="cam_91").status_code, 404)
            play.assert_not_called()

    def test_bad_type_and_too_big(self):
        with mock.patch.object(cctv_audio, "play_on_camera"):
            self.assertEqual(self.talk(self.client(), mimetype="text/html").status_code, 400)
            big = b"x" * (cctv_audio.MAX_CLIP_BYTES + 1)
            self.assertEqual(self.talk(self.client(), data=big).status_code, 413)

    def test_rapid_second_clip_is_busy(self):
        with mock.patch.object(cctv_audio, "play_on_camera"):
            c = self.client()
            self.assertEqual(self.talk(c).status_code, 200)
            self.assertEqual(self.talk(c).status_code, 429)

    def test_go2rtc_failure_is_502(self):
        with mock.patch.object(cctv_audio, "play_on_camera", side_effect=OSError("boom")):
            self.assertEqual(self.talk(self.client()).status_code, 502)


class TestClip(Base):
    def make(self, name="abc.webm"):
        with open(os.path.join(self.tmp.name, name), "wb") as fh:
            fh.write(b"OPUS")
        return name

    def test_lan_fetch_ok(self):
        name = self.make()
        r = self.client(None).get(f"/api/cctv_audio/clip/{name}")
        self.assertEqual((r.status_code, r.data), (200, b"OPUS"))

    def test_proxied_fetch_refused(self):
        name = self.make()
        r = self.client(None).get(f"/api/cctv_audio/clip/{name}", headers={"X-Forwarded-For": "203.0.113.9"})
        self.assertEqual(r.status_code, 404)

    def test_unknown_or_odd_names_refused(self):
        self.make("secret.txt")
        for name in ("nope.webm", "secret.txt", "..%2Fapp.py"):
            with self.subTest(name=name):
                self.assertEqual(self.client(None).get(f"/api/cctv_audio/clip/{name}").status_code, 404)

    def test_expired_clip_refused(self):
        name = self.make()
        old = os.path.getmtime(os.path.join(self.tmp.name, name)) - cctv_audio.CLIP_TTL - 5
        os.utime(os.path.join(self.tmp.name, name), (old, old))
        self.assertEqual(self.client(None).get(f"/api/cctv_audio/clip/{name}").status_code, 404)


class TestListen(Base):
    def test_no_audio_stream_is_404(self):
        with mock.patch.object(cctv_audio, "stream_names", return_value={"cam_49_low"}):
            self.assertEqual(self.client().get("/api/cctv_audio/cam_49/listen").status_code, 404)

    def test_streams_upstream_bytes(self):
        up = mock.Mock(status_code=200)
        up.iter_content.return_value = [b"AAC1", b"AAC2"]
        with mock.patch.object(cctv_audio.requests, "get", return_value=up):
            r = self.client().get("/api/cctv_audio/cam_49/listen")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.headers["X-Accel-Buffering"], "no")
        self.assertEqual(r.data, b"AAC1AAC2")
        up.close.assert_called()


if __name__ == "__main__":
    unittest.main()
