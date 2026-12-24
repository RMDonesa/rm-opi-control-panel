"""Printer camera timelapse, with the real ffmpeg and a made-up picture instead of the camera."""
import os
import shutil
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    import imageio_ffmpeg  # noqa: F401
except ImportError:
    raise unittest.SkipTest("imageio-ffmpeg not installed")
import printer_timelapse  # noqa: E402

PICTURE = ("-re", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=10")


class TestTimelapse(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)

    def wait_for(self, check, secs=20):
        end = time.time() + secs
        while time.time() < end:
            if check():
                return True
            time.sleep(0.1)
        return False

    def make(self, args=PICTURE, frame_secs=0.2):
        return printer_timelapse.Timelapse(self.dir, args, frame_secs)

    def assert_one_video(self, tl):
        self.assertTrue(self.wait_for(lambda: tl.status()["videos"]))
        self.assertTrue(self.wait_for(lambda: not tl.status()["rendering"]))
        st = tl.status()
        self.assertEqual((st["recording"], st["frames_captured"], len(st["videos"])), (False, 0, 1))
        self.assertRegex(st["videos"][0]["name"], r"^timelapse_\d{4}-\d\d-\d\d_\d{6}\.mp4$")
        self.assertGreater(os.path.getsize(os.path.join(self.dir, st["videos"][0]["name"])), 1000)

    def test_stop_makes_the_video(self):
        tl = self.make()
        self.assertTrue(tl.start(0)[1])
        self.assertEqual(tl.status()["remaining_seconds"], 0)  # no timer shown
        self.assertFalse(tl.start(0)[1])  # already recording
        self.assertTrue(self.wait_for(lambda: tl.status()["frames_captured"] >= 4))
        self.assertTrue(tl.stop()[1])
        self.assert_one_video(tl)
        self.assertFalse(tl.stop()[1])

    def test_timer_stops_by_itself(self):
        tl = self.make()
        self.assertTrue(tl.start(3)[1])
        self.assertGreater(tl.status()["remaining_seconds"], 0)
        self.assert_one_video(tl)

    def test_camera_dropping_out_still_gives_a_video(self):
        tl = self.make(("-re", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=10:duration=2"))
        self.assertTrue(tl.start(600)[1])
        self.assert_one_video(tl)

    def test_no_camera_is_an_error_not_a_success(self):
        tl = self.make(("-i", os.path.join(self.dir, "missing.mp4")))
        message, ok = tl.start(600)
        self.assertFalse(ok)
        self.assertIn("No video", message)
        self.assertTrue(self.wait_for(lambda: not tl.status()["recording"] and not tl.status()["rendering"]))
        self.assertEqual(tl.status()["videos"], [])


if __name__ == "__main__":
    unittest.main()
