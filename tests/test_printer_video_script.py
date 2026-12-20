"""nas/printer_video.sh with a fake curl/stat on PATH: size check, refusals, rm."""

import os
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "nas", "printer_video.sh")
FAKE_CURL = r'''#!/bin/bash
out=""
while (( $# )); do case "$1" in -o) out="$2"; shift;; esac; shift; done
cat >> "$FAKE_URLS"   # the -K config arrives on stdin
head -c "${FAKE_BYTES:-100}" /dev/zero > "$out"
'''
FAKE_STAT = '#!/bin/bash\n[ -f "${@: -1}" ] || exit 1\nwc -c < "${@: -1}" | tr -d " "\n'


class PrinterVideoScript(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        b = self.tmp.name
        os.makedirs(f"{b}/bin")
        for name, body in (("curl", FAKE_CURL), ("stat", FAKE_STAT)):
            with open(f"{b}/bin/{name}", "w") as fh:
                fh.write(body)
            os.chmod(f"{b}/bin/{name}", 0o755)
        self.env = dict(os.environ, PATH=f"{b}/bin:" + os.environ["PATH"],
                        PRINTER_VIDEOS_DIR=f"{b}/out", FAKE_URLS=f"{b}/urls")
        self.out = f"{b}/out/snapmaker_u1"

    def tearDown(self):
        self.tmp.cleanup()

    def run_sh(self, *args, stdin="", **env):
        r = subprocess.run(["bash", SCRIPT, *args], input=stdin, capture_output=True, text=True,
                           env=dict(self.env, **env), timeout=20)
        return r.returncode, r.stdout.strip()

    def test_fetch_ok_with_thumbnail(self):
        rc, out = self.run_sh("fetch", "snapmaker_u1", "2026-a", "100",
                              stdin="http://10.0.100.85:7125/v.mp4\nhttp://10.0.100.85:7125/v.jpg\n")
        self.assertEqual((rc, out), (0, "ok 100"))
        self.assertEqual(sorted(os.listdir(self.out)), ["2026-a.jpg", "2026-a.mp4"])
        rc, out = self.run_sh("fetch", "snapmaker_u1", "2026-a", "100", stdin="http://10.0.100.85/v.mp4\n")
        self.assertEqual(out, "ok exists 100")

    def test_size_mismatch_keeps_nothing(self):
        rc, out = self.run_sh("fetch", "snapmaker_u1", "2026-a", "999",
                              stdin="http://10.0.100.85/v.mp4\n\n")
        self.assertEqual(rc, 4)
        self.assertEqual(os.listdir(self.out), [])

    def test_refuses_bad_input(self):
        for args, stdin in ((("fetch", "other", "a", "1"), "http://10.0.100.85/v\n"),
                            (("fetch", "snapmaker_u1", "../x", "1"), "http://10.0.100.85/v\n"),
                            (("fetch", "snapmaker_u1", "a", "1"), "http://evil.example/v\n"),
                            (("fetch", "snapmaker_u1", "a", "1"), 'http://10.0.100.85/"x\n')):
            rc, _ = self.run_sh(*args, stdin=stdin)
            self.assertEqual(rc, 2, args)

    def test_rm(self):
        self.run_sh("fetch", "snapmaker_u1", "2026-a", "100", stdin="http://10.0.100.85/v.mp4\n\n")
        self.assertEqual(self.run_sh("rm", "snapmaker_u1", "2026-a"), (0, "ok removed"))
        self.assertEqual(os.listdir(self.out), [])


if __name__ == "__main__":
    unittest.main()
