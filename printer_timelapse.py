"""Timelapse of the Tapo C100 printer camera (Printers tab → "Tapo C100 Timelapse").

One photo every FRAME_SECS from the camera into <folder>/frames, then one MP4 in <folder>. A watcher
thread makes the video however the recording ends: Stop button, timer, or the camera dropping out.
ffmpeg comes from the pip package imageio-ffmpeg (there is none in the container itself).
"""
import logging
import os
import re
import subprocess
import threading
import time
from datetime import datetime

logger = logging.getLogger(__name__)

FRAME_SECS = 10
VIDEO_FPS = 30
MAX_SECS = 72 * 3600  # also the limit when no timer is set, so frames cannot fill the disk
FIRST_FRAME_WAIT = 30  # the real camera needs about 16 s for its first photo
STOP_WAIT = 5          # ffmpeg can hang on the camera connection when asked to stop
RENDER_TIMEOUT = 2 * 3600
FRAME_RE = re.compile(r"raw_frame_\d+\.jpg")


def _ffmpeg():
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


class Timelapse:
    def __init__(self, folder, input_args, frame_secs=FRAME_SECS):
        self.folder = folder
        self.frames_dir = os.path.join(folder, "frames")
        self._input = list(input_args)  # holds the camera login: never log it
        self._frame_secs = frame_secs
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._state = "idle"  # idle | recording | rendering
        self._ends_at = 0.0

    def _frames(self):
        try:
            return sorted(f for f in os.listdir(self.frames_dir) if FRAME_RE.fullmatch(f))
        except OSError:
            return []

    def _clear_frames(self):
        for name in self._frames():
            os.remove(os.path.join(self.frames_dir, name))

    def start(self, seconds):
        """(message, ok). seconds 0 = until Stop."""
        seconds = max(0, min(MAX_SECS, int(seconds)))
        with self._lock:
            if self._state != "idle":
                return "The last video is still being made. Try again in a few minutes." \
                    if self._state == "rendering" else "Already recording.", False
            self._state = "recording"
        self._stop.clear()
        try:
            os.makedirs(self.frames_dir, exist_ok=True)
            self._clear_frames()
            proc = subprocess.Popen(
                [_ffmpeg(), "-nostdin", "-y", "-loglevel", "error", *self._input, "-an",
                 "-vf", f"fps=1/{self._frame_secs}", "-q:v", "2", os.path.join(self.frames_dir, "raw_frame_%06d.jpg")],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception as exc:
            logger.error("[TIMELAPSE] could not start: %s", type(exc).__name__)
            self._state = "idle"
            return "The recorder could not start.", False
        self._ends_at = time.time() + (seconds or MAX_SECS)
        self._timed = bool(seconds)
        threading.Thread(target=self._watch, args=(proc,), name="Timelapse", daemon=True).start()
        deadline = time.time() + FIRST_FRAME_WAIT
        while time.time() < deadline and proc.poll() is None and not self._frames():
            time.sleep(0.2)
        if not self._frames():
            self._stop.set()
            return "No video from the camera. Nothing is recording.", False
        return (f"Recording started. It stops by itself after {seconds // 60} minutes." if seconds
                else "Recording started. Press Stop when the print is done."), True

    def busy(self):
        return self._state != "idle"

    def stop(self):
        with self._lock:
            if self._state != "recording":
                return "Nothing is recording.", False
        self._stop.set()
        return "Recording stopped. The video will be in the list in a few minutes.", True

    def _watch(self, proc):
        try:
            while proc.poll() is None and not self._stop.wait(0.5) and time.time() < self._ends_at:
                pass
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(STOP_WAIT)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()
            self._state = "rendering"
            self._render()
        except Exception as exc:  # the frames stay until the next start
            logger.error("[TIMELAPSE] video failed: %s", type(exc).__name__)
        finally:
            self._state = "idle"

    def _render(self):
        if len(self._frames()) < 2:
            self._clear_frames()
            return
        name = f"timelapse_{datetime.now():%Y-%m-%d_%H%M%S}.mp4"
        tmp = os.path.join(self.folder, f"{name}.part")
        try:
            subprocess.run(
                [_ffmpeg(), "-nostdin", "-y", "-loglevel", "error", "-framerate", str(VIDEO_FPS),
                 "-i", os.path.join(self.frames_dir, "raw_frame_%06d.jpg"),
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-threads", "2",
                 "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-f", "mp4", tmp],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=RENDER_TIMEOUT)
            os.replace(tmp, os.path.join(self.folder, name))
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
        self._clear_frames()
        logger.info("[TIMELAPSE] saved %s", name)

    def status(self):
        videos = []
        try:
            for name in os.listdir(self.folder):
                if name.endswith(".mp4"):
                    info = os.stat(os.path.join(self.folder, name))
                    videos.append({"name": name, "size": f"{info.st_size / 1048576:.2f} MB",
                                   "date": f"{datetime.fromtimestamp(info.st_mtime):%Y-%m-%d %I:%M %p}",
                                   "timestamp": info.st_mtime})
        except OSError:
            pass
        recording = self._state == "recording"
        return {
            "status": "success", "recording": recording, "rendering": self._state == "rendering",
            "remaining_seconds": max(0, int(self._ends_at - time.time())) if recording and self._timed else 0,
            "frames_captured": len(self._frames()),
            "videos": sorted(videos, key=lambda v: v["timestamp"], reverse=True),
        }

    _timed = False
