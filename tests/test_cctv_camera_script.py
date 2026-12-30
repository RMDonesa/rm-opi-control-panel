"""Runs nas/cctv_camera.sh against copies of small config files, with a fake curl."""
import os
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CURL = r'''#!/bin/bash
echo "$*" >> "$FAKE_LOG"
if [[ "$*" == *"-K -"* ]]; then
  body="$(cat)"; echo "$body" >> "$FAKE_LOG"
  [[ -n "${FAKE_REFUSE:-}" && "$body" == *"$FAKE_REFUSE"* ]] && exit 22
fi
exit 0
'''
GO = "streams:\n  cam_49_high:\n    - rtsp://a\n"
MTX = ("hls: yes\npaths:\n  cam_49_high:\n    source: rtsp://a\n    sourceOnDemand: yes\n"
       "  cam_49_low:\n    source: rtsp://b\n")
LINES = "high rtsp://h/pw=secret/1\nlow rtsp://h/pw=secret/2\nlow ffmpeg:cam_60_low#video=h264#hardware=vaapi\n"


class Script(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.d = tmp.name
        for name, text in (("curl", CURL), ("go.yaml", GO), ("mtx.yml", MTX)):
            with open(os.path.join(self.d, name), "w") as f:
                f.write(text)
        os.chmod(os.path.join(self.d, "curl"), 0o755)

    def read(self, name):
        with open(os.path.join(self.d, name)) as f:
            return f.read()

    def run_it(self, *args, stdin="", **env):
        return subprocess.run(["bash", os.path.join(ROOT, "nas/cctv_camera.sh"), *args], input=stdin, text=True,
                              capture_output=True, timeout=20, env={
                                  "PATH": f"{self.d}:{os.environ['PATH']}", "FAKE_LOG": f"{self.d}/log",
                                  "GO2RTC_YML": f"{self.d}/go.yaml", "MEDIAMTX_YML": f"{self.d}/mtx.yml",
                                  "MEDIAMTX_RESTART": "true", **env})

    def test_add_then_remove_restores_the_file(self):
        inode = os.stat(f"{self.d}/mtx.yml").st_ino
        done = self.run_it("add", "cam_60", stdin=LINES)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "added cam_60"), done.stderr)
        self.assertIn("cam_60_low?video=h264", self.read("mtx.yml"))
        log = self.read("log")
        self.assertEqual(log.count('request = "PUT"'), 2)
        self.assertNotIn("secret", "".join(l for l in log.splitlines() if l.startswith("-sf")))
        self.assertEqual(self.run_it("add", "cam_60", stdin=LINES).returncode, 3)
        self.assertEqual(self.run_it("remove", "cam_60").returncode, 0)
        self.assertEqual(self.read("mtx.yml"), MTX)
        self.assertEqual(os.stat(f"{self.d}/mtx.yml").st_ino, inode)

    def test_remote_camera_is_pulled_only_while_watched(self):
        self.assertEqual(self.run_it("add-remote", "cam_200", stdin=LINES).returncode, 0)
        added = self.read("mtx.yml")[len(MTX):]
        wait = "    rtspTransport: tcp\n    sourceOnDemand: yes\n    sourceOnDemandStartTimeout: 30s\n"
        self.assertEqual(added, "".join(
            f"  cam_200_{q}:\n    source: rtsp://10.0.100.5:8556/cam_200_{q}?video=h264\n{wait}" for q in ("high", "low")))
        self.assertEqual(self.run_it("remove", "cam_200").returncode, 0)
        self.assertEqual(self.read("mtx.yml"), MTX)
        self.run_it("add", "cam_60", stdin=LINES)
        self.assertEqual(self.read("mtx.yml").count("sourceOnDemand"), 2)  # cam_49_high and cam_60_high, as before

    def test_refused_stream_is_rolled_back(self):
        done = self.run_it("add", "cam_60", stdin=LINES, FAKE_REFUSE="cam_60_low")
        self.assertEqual(done.returncode, 4)
        self.assertEqual(self.read("mtx.yml"), MTX)
        self.assertIn("-X DELETE", self.read("log"))

    def test_bad_arguments(self):
        for args, stdin in ((("add", "cam_x"), LINES), (("add", "cam_60; id"), LINES), (("drop", "cam_60"), ""),
                            (("add", "cam_60"), "high rtsp://a\n"), (("add", "cam_60"), 'high a"b\nlow c\n')):
            self.assertEqual(self.run_it(*args, stdin=stdin).returncode, 2, args)
        self.assertEqual(self.read("mtx.yml"), MTX)


if __name__ == "__main__":
    unittest.main()
