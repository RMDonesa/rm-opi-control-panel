"""Runs the NAS clip scripts (run mode) with fake curl/stat/flock/logger on PATH.

Checks the small _sd copy is kept next to each full clip and that the Telegram caption
gets the gallery path in place of {clip} / the camera id in place of {cam}.
"""

import os
import subprocess
import tempfile
import time
import unittest

FAKE_BOT = ":".join(("1", "fake"))  # dummy bot id, never a real one
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAKES = {
    "curl": r'''#!/bin/bash
out=""; url=""; cfg=0; caption=""
while (( $# )); do
  case "$1" in
    -o) out="$2"; shift;;
    -K) cfg=1; shift;;
    --form-string) [[ "$2" == caption=* ]] && caption="${2#caption=}"; shift;;
    -F|--max-time) shift;;
    http*) url="$1";;
  esac; shift
done
if (( cfg )); then cat >/dev/null; printf '%s\n' "$caption" >> "$FAKE_LOG"; echo '{"ok":true}'; exit 0; fi
echo "$url" >> "$FAKE_URLS"
head -c "${FAKE_BYTES:-60000}" /dev/zero > "$out"
''',
    "stat": '#!/bin/bash\nwc -c < "${@: -1}" | tr -d " "\n',
    "flock": "#!/bin/bash\nexit 0\n",
    "logger": "#!/bin/bash\nexit 0\n",
}


class NasScriptCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = self.tmp.name
        self.bin = os.path.join(base, "bin")
        self.root = os.path.join(base, "clips")
        os.makedirs(self.bin)
        for name, body in FAKES.items():
            path = os.path.join(self.bin, name)
            with open(path, "w") as f:
                f.write(body)
            os.chmod(path, 0o755)
        self.log = os.path.join(base, "tg.log")
        self.urls = os.path.join(base, "urls.log")
        self.day = time.strftime("%Y-%m-%d")

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, script, args, caption):
        env = dict(os.environ, PATH=self.bin + os.pathsep + os.environ["PATH"],
                   CCTV_CLIP_ROOT=self.root, FAKE_LOG=self.log, FAKE_URLS=self.urls,
                   TG_TOKEN=FAKE_BOT, TG_CHAT="-100", TG_CAPTION=caption)
        res = subprocess.run(["bash", os.path.join(ROOT, "nas", script)] + args,
                             env=env, capture_output=True, text=True, timeout=30)
        return res

    def captions(self):
        with open(self.log) as f:
            return f.read().splitlines()

    def files(self):
        return sorted(os.listdir(os.path.join(self.root, self.day)))


class TestClipScript(NasScriptCase):
    def out(self):
        return os.path.join(self.root, self.day, "cam_49_101500_human.mp4")

    def test_saves_full_and_sd_and_fills_clip_link(self):
        res = self.run_script("cctv_clip.sh", ["run", "cam_49", "90", "human", self.out()],
                              "🎥 Person · ▶ https://x.test/?clip={clip}#cctv-tab")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(self.files(), ["cam_49_101500_human.mp4", "cam_49_101500_human_sd.mp4"])
        self.assertEqual(self.captions(), [
            f"🎥 Person · ▶ https://x.test/?clip={self.day}/cam_49_101500_human.mp4#cctv-tab"])
        with open(self.urls) as f:
            urls = f.read()
        self.assertIn("src=cam_49_low&video=h264", urls)
        self.assertIn("src=cam_49_high", urls)

    def test_caption_without_placeholder_is_unchanged(self):
        self.run_script("cctv_clip.sh", ["run", "cam_49", "90", "human", self.out()], "🎥 Person")
        self.assertEqual(self.captions(), ["🎥 Person"])

    def test_no_files_kept_when_streams_are_empty(self):
        os.environ["FAKE_BYTES"] = "10"
        try:
            res = self.run_script("cctv_clip.sh", ["run", "cam_49", "90", "human", self.out()], "x")
        finally:
            del os.environ["FAKE_BYTES"]
        self.assertEqual(res.returncode, 1)
        self.assertEqual(self.files(), [])


class TestEmergencyScript(NasScriptCase):
    def test_sd_copy_per_camera_and_caption_per_camera(self):
        res = self.run_script("cctv_emergency.sh", ["run", "fire", "60", "cam_49", "cam_54"],
                              "🔥 FIRE · {cam} · ▶ https://x.test/?clip={clip}#cctv-tab")
        self.assertEqual(res.returncode, 0, res.stderr)
        files = self.files()
        self.assertEqual(len(files), 4, files)
        stamp = files[0].split("_")[2]
        self.assertIn(f"cam_54_{stamp}_fire_sd.mp4", files)
        self.assertEqual(sorted(self.captions()), [
            f"🔥 FIRE · cam_49 · ▶ https://x.test/?clip={self.day}/cam_49_{stamp}_fire.mp4#cctv-tab",
            f"🔥 FIRE · cam_54 · ▶ https://x.test/?clip={self.day}/cam_54_{stamp}_fire.mp4#cctv-tab",
        ])

    def test_old_caption_still_gets_camera_appended(self):
        self.run_script("cctv_emergency.sh", ["run", "fire", "60", "cam_49"], "🔥 FIRE")
        self.assertEqual(self.captions(), ["🔥 FIRE · cam_49"])


if __name__ == "__main__":
    unittest.main()
