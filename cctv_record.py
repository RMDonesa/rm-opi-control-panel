"""Record button on each CCTV camera (all signed-in members).

A tap runs `nas/cctv_record.sh start|stop <cam>` on the NAS over SSH; the NAS records from
go2rtc into the clip folders, so the video never touches the Pi and the clip gallery shows it.
A recording stops by itself after CAP_SECONDS.

The NAS is the source of truth. This module keeps a copy of its state for the panel's polling and
refreshes it in the background: once after a restart, and every SYNC_SECONDS while something
records (a camera that drops out ends its recording early).
"""

import logging
import os
import re
import subprocess
import threading
import time

from flask import Blueprint, jsonify, session

from cctv_clip import CAM_RE, nas_ssh_argv

logger = logging.getLogger(__name__)
bp = Blueprint("cctv_record", __name__)

DEFAULT_SCRIPT = "/mnt/cache_drive/appdata/cctv_clips/cctv_record.sh"
CAP_SECONDS = 600
SYNC_SECONDS = 10
RETRY_SECONDS = 30   # NAS did not answer and nothing is known to record
SSH_TIMEOUT = 30     # the script itself waits up to ~16 s for a silent camera
LAST_KEEP = 60       # how long a finished recording is reported to the panel
FILE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}/cam_\d{1,4}_\d{6}_manual\.mp4$")
UNREACHABLE = "The NAS did not answer"


def build_command(action: str, cam_id: str = "", env=None) -> list:
    """ssh argv for start, stop or status. Raises ValueError on bad input."""
    env = os.environ if env is None else env
    script = env.get("CCTV_RECORD_SCRIPT") or DEFAULT_SCRIPT
    if action == "status":
        return nas_ssh_argv(f"{script} status", env)
    if action not in ("start", "stop"):
        raise ValueError("bad action")
    if not CAM_RE.fullmatch(str(cam_id or "")):
        raise ValueError("bad camera id")
    return nas_ssh_argv(f"{script} {action} {cam_id}" + (f" {CAP_SECONDS}" if action == "start" else ""), env)


def _default_runner(argv: list):
    res = subprocess.run(argv, capture_output=True, text=True, timeout=SSH_TIMEOUT, input="")
    return res.returncode, (res.stdout or "").strip(), (res.stderr or "").strip()


def _result(out: str):
    """("saved", "<day>/<file>") from the script's last line; the file is "" if it is not one."""
    words = (out.splitlines() or [""])[-1].split()
    word = words[0] if words else ""
    return word, words[1] if len(words) > 1 and FILE_RE.match(words[1]) else ""


class ManualRecorder:
    def __init__(self, runner=None, clock=time.time, background: bool = True):
        self._runner = runner or _default_runner
        self._clock = clock
        self._background = background
        self._lock = threading.Lock()
        self._active = {}      # cam -> {"started": ts, "file": rel}
        self._last = {}        # cam -> {"ok": bool, "file": rel, "ts": ts}
        self._pending = set()  # cameras with a start or stop under way
        self._changes = 0      # a NAS answer older than the newest tap is thrown away
        self._ok = None        # None = never asked, False = NAS did not answer last time
        self._synced = 0.0
        self._syncing = False

    def _ssh(self, action, cam_id=""):
        try:
            rc, out, err = self._runner(build_command(action, cam_id))
        except Exception as exc:  # timeout, ssh missing, ...
            rc, out, err = -1, "", type(exc).__name__
        if rc:
            logger.warning("[CCTV-RECORD] %s %s rc=%s %s", action, cam_id, rc, (out or err)[:160])
        return rc, out

    def _begin(self, cam_id) -> bool:
        with self._lock:
            if cam_id in self._pending:
                return False
            self._pending.add(cam_id)
            return True

    def _finish(self, cam_id, resync=False, ok=True, active=None, last=None):
        with self._lock:
            self._pending.discard(cam_id)
            self._changes += 1
            self._ok = ok
            if resync:
                self._synced = 0.0
            if active:
                self._active[cam_id] = active
                self._last.pop(cam_id, None)
            if last:
                self._active.pop(cam_id, None)
                self._last[cam_id] = last

    def start(self, cam_id):
        """(message or None, HTTP status)."""
        if not self._begin(cam_id):
            return "Still working on the last tap", 409
        rc, out = self._ssh("start", cam_id)
        word, rel = _result(out)
        now = self._clock()
        if rc == 0 and word == "started" and rel:
            self._finish(cam_id, active={"started": now, "file": rel})
            return None, 200
        if rc == 3:  # somebody else's tap was first: show that recording
            self._finish(cam_id, resync=True, active={"started": now, "file": rel})
            return None, 200
        if rc == 4:
            self._finish(cam_id)
            return "No video from this camera", 502
        self._finish(cam_id, resync=True, ok=False)  # it may have started after all: ask again
        return UNREACHABLE, 502

    def stop(self, cam_id):
        if not self._begin(cam_id):
            return "Still working on the last tap", 409
        rc, out = self._ssh("stop", cam_id)
        word, rel = _result(out)
        if rc == 0 and word in ("saved", "failed", "not"):
            saved = word == "saved" and bool(rel)
            self._finish(cam_id, last={"ok": saved, "file": rel, "ts": self._clock()})
            return (None, 200) if saved else ("Nothing was saved", 502)
        self._finish(cam_id, resync=True, ok=False)
        return f"{UNREACHABLE}. The recording stops by itself after {CAP_SECONDS // 60} minutes", 502

    def sync(self):
        """Copy the NAS state."""
        with self._lock:
            before = self._changes
        rc, out = self._ssh("status")
        now = self._clock()
        with self._lock:
            self._syncing = False
            if self._pending or self._changes != before:
                return  # a tap happened meanwhile; the next sync is newer
            self._synced, self._ok = now, rc == 0
            if rc:
                return
            active, ended = {}, {}
            for line in out.splitlines():
                w = line.split()
                if len(w) != 4 or not CAM_RE.fullmatch(w[1]) or not FILE_RE.match(w[3]):
                    continue
                if w[0] == "active" and w[2].isdigit():
                    active[w[1]] = {"started": now - int(w[2]), "file": w[3]}
                elif w[0] == "last":
                    ended[w[1]] = {"ok": w[2] == "saved", "file": w[3], "ts": now}
            for cam in set(self._active) - set(active):  # reached the cap or the camera dropped out
                self._last[cam] = ended.get(cam) or {"ok": False, "file": "", "ts": now}
            self._active = active

    def _sync_if_due(self):
        now = self._clock()
        with self._lock:
            if self._active:
                wait = SYNC_SECONDS
            else:
                wait = 0 if self._synced == 0.0 else (RETRY_SECONDS if self._ok is False else None)
            if self._syncing or self._pending or wait is None or now - self._synced < wait:
                return
            self._syncing = True
        if self._background:
            threading.Thread(target=self.sync, name="CctvRecordSync", daemon=True).start()
        else:
            self.sync()

    def status(self) -> dict:
        self._sync_if_due()
        now = self._clock()
        with self._lock:
            return {
                "ok": self._ok is not False, "cap": CAP_SECONDS,
                "cams": {c: {"elapsed": max(0, int(now - a["started"])), "file": a["file"]}
                         for c, a in self._active.items()},
                "last": {c: {"ok": e["ok"], "file": e["file"], "ago": int(now - e["ts"])}
                         for c, e in self._last.items() if now - e["ts"] < LAST_KEEP},
            }


_state = {"get_cameras": lambda: {}, "recorder": None}


def _member():
    return session.get("user_role") in ("admin", "member")


def _error(message, code):
    return jsonify({"status": "error", "message": message}), code


@bp.route("/api/cctv_record/status", methods=["GET"])
def api_status():
    if not _member():
        return _error("Unauthorized", 401)
    resp = jsonify(_state["recorder"].status())
    resp.headers["Cache-Control"] = "no-store"
    return resp


@bp.route("/api/cctv_record/<cam_id>/<action>", methods=["POST"])
def api_record(cam_id, action):
    if not _member():
        return _error("Unauthorized", 401)
    if action not in ("start", "stop"):
        return _error("Not found", 404)
    if not CAM_RE.fullmatch(cam_id) or cam_id not in (_state["get_cameras"]() or {}):
        return _error("Unknown camera", 404)
    recorder = _state["recorder"]
    message, code = recorder.start(cam_id) if action == "start" else recorder.stop(cam_id)
    if message:
        return _error(message, code)
    logger.info("[CCTV-RECORD] %s %s", action, cam_id)
    return jsonify({"status": "success", **recorder.status()})


def setup(app, get_cameras, recorder=None):
    _state["get_cameras"] = get_cameras
    _state["recorder"] = recorder or ManualRecorder()
    app.register_blueprint(bp)
