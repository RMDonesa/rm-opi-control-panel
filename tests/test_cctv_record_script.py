"""Runs nas/cctv_record.sh for real (Linux flock/setsid) with a fake curl that streams until killed."""

import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "nas", "cctv_record.sh")
CURL = r'''#!/bin/bash
max=0; out=""; url=""
while (( $# )); do
  case "$1" in -o) out="$2"; shift;; --max-time) max="$2"; shift;; http*) url="$1";; esac; shift
done
echo "$url" >> "$FAKE_URLS"
case "${FAKE_CAM:-ok}" in
  offline) exit 22;;
  silent) end=$(( SECONDS + max )); while (( SECONDS < end )); do sleep 0.1; done; exit 28;;
esac
end=$(( SECONDS + max ))
while (( SECONDS < end )); do head -c 30000 /dev/zero >> "$out"; sleep 0.1; done
exit 28
'''


@unittest.skipUnless(sys.platform == "linux" and shutil.which("flock") and shutil.which("setsid"),
                     "needs Linux flock and setsid")
class TestRecordScript(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = self.tmp.name
        self.root = os.path.join(base, "clips")
        binp = os.path.join(base, "bin")
        os.makedirs(binp)
        for name, body in {"curl": CURL, "logger": "#!/bin/bash\nexit 0\n"}.items():
            path = os.path.join(binp, name)
            with open(path, "w") as f:
                f.write(body)
            os.chmod(path, 0o755)
        self.urls = os.path.join(base, "urls")
        self.env = dict(os.environ, PATH=binp + os.pathsep + os.environ["PATH"], CCTV_CLIP_ROOT=self.root,
                        FAKE_URLS=self.urls, CCTV_RECORD_WAIT_STEPS="5", CCTV_RECORD_SHRINK="false")

    def tearDown(self):
        self.sh("stop", "cam_49")
        self.sh("stop", "cam_54")
        self.tmp.cleanup()

    def sh(self, *args, **env):
        res = subprocess.run(["bash", SCRIPT, *args], env=dict(self.env, **env),
                             capture_output=True, text=True, timeout=30)
        return res.returncode, res.stdout.strip()

    def files(self):
        return sorted(f for d, _, names in os.walk(self.root) if ".locks" not in d for f in names)

    def test_start_status_stop_saves_both_copies(self):
        rc, out = self.sh("start", "cam_49", "60")
        self.assertEqual(rc, 0, out)
        self.assertRegex(out, r"^started \d{4}-\d\d-\d\d/cam_49_\d{6}_manual\.mp4$")
        rel = out.split()[1]
        self.assertRegex(self.sh("status")[1], rf"^active cam_49 \d+ {rel}$")
        self.assertEqual(self.sh("stop", "cam_49"), (0, f"saved {rel}"))
        name = os.path.basename(rel)
        self.assertEqual(self.files(), [name, name.replace(".mp4", "_sd.mp4")])
        self.assertEqual(self.sh("status")[1], f"last cam_49 saved {rel}")
        self.assertEqual(self.sh("stop", "cam_49"), (0, f"saved {rel}"))  # a second stop is harmless
        with open(self.urls) as f:
            urls = f.read()
        self.assertIn("src=cam_49_high", urls)
        self.assertIn("src=cam_49_low&video=h264", urls)

    def test_second_start_is_busy_but_other_camera_records(self):
        rel = self.sh("start", "cam_49", "60")[1].split()[1]
        self.assertEqual(self.sh("start", "cam_49", "60"), (3, f"busy {rel}"))
        self.assertEqual(self.sh("start", "cam_54", "60")[0], 0)
        self.assertEqual(self.sh("status")[1].count("active"), 2)
        self.sh("stop", "cam_49")
        self.assertIn("active cam_54", self.sh("status")[1])

    def test_stops_by_itself_at_the_cap(self):
        rel = self.sh("start", "cam_49", "2")[1].split()[1]
        time.sleep(3.5)
        self.assertEqual(self.sh("status")[1], f"last cam_49 saved {rel}")

    def test_offline_or_silent_camera_fails_and_leaves_nothing(self):
        for state in ("offline", "silent"):
            with self.subTest(state=state):
                rc, out = self.sh("start", "cam_49", "60", FAKE_CAM=state)
                self.assertEqual(rc, 4, out)
                self.assertTrue(out.startswith("failed "))
                self.assertEqual(self.files(), [])
                self.assertNotIn("active", self.sh("status")[1])

    def sd_size(self, rel):
        return os.path.getsize(os.path.join(self.root, rel.replace(".mp4", "_sd.mp4")))

    def record(self, **env):
        rel = self.sh("start", "cam_49", "60", **env)[1].split()[1]
        time.sleep(0.5)
        self.assertEqual(self.sh("stop", "cam_49"), (0, f"saved {rel}"))
        return rel

    def test_small_copy_is_shrunk_after_the_save(self):
        rel = self.record(CCTV_RECORD_SHRINK="head -c 25000")
        for _ in range(50):
            if self.sd_size(rel) == 25000:
                break
            time.sleep(0.1)
        self.assertEqual(self.sd_size(rel), 25000)
        self.assertEqual(len(self.files()), 2)

    def test_failed_shrink_keeps_the_first_copy(self):
        for cmd in ("false", "head -c 10", "cat"):  # error, broken output, not smaller
            with self.subTest(cmd=cmd):
                rel = self.record(CCTV_RECORD_SHRINK=cmd)
                time.sleep(1)  # also gives the next file another name
                self.assertGreater(self.sd_size(rel), 25000)
                self.assertFalse([f for f in self.files() if f.endswith(".part")])

    def test_camera_can_record_again_while_shrinking(self):
        rel = self.record(CCTV_RECORD_SHRINK="sleep 3")
        time.sleep(1)
        rc, out = self.sh("start", "cam_49", "60")
        self.assertEqual(rc, 0, out)
        self.assertNotEqual(out.split()[1], rel)

    def test_start_survives_a_status_check_at_the_same_moment(self):
        self.record()
        lock = os.path.join(self.root, ".locks", "rec_cam_49.lock")
        held = subprocess.Popen(["flock", lock, "sleep", "0.6"])
        time.sleep(0.1)
        rc, out = self.sh("start", "cam_49", "60")
        held.wait()
        self.assertEqual(rc, 0, out)

    def test_two_starts_at_once_give_one_recording(self):
        args = ["bash", SCRIPT, "start", "cam_49", "60"]
        env = dict(self.env, CCTV_RECORD_WAIT_STEPS="15")
        both = [subprocess.Popen(args, env=env, stdout=subprocess.PIPE, text=True) for _ in range(2)]
        outs = [p.communicate(timeout=20)[0].strip() for p in both]
        self.assertIn(0, [p.returncode for p in both], outs)
        self.assertRegex(self.sh("status")[1], r"^active cam_49 ")

    def test_bad_arguments(self):
        for args in (("start", "cam_49;id", "60"), ("start", "cam_49", "x"), ("start", "../x", "60"), ("stop", "x"), ("boom", "cam_1")):
            self.assertEqual(self.sh(*args)[0], 2, args)
        self.assertEqual(self.sh("status"), (0, ""))
        self.assertEqual(self.sh("stop", "cam_49"), (0, "not recording"))


if __name__ == "__main__":
    unittest.main()
