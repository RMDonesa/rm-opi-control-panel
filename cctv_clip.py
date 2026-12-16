"""Alarm video clips: ask the NAS to record a short go2rtc clip of one camera.

The video never touches the Pi. On an alarm the Pi runs one SSH command on the NAS
(`nas/cctv_clip.sh start <cam> <seconds> <kind>`); the NAS script detaches, pulls
`<cam>_high` from go2rtc on localhost into the SSD cache, and a daily NAS job
(`nas/cctv_clips_mover.sh`) moves clips to the HDD and prunes old ones.

When the alarm also goes to Telegram, the Pi passes the bot token, chat id and a caption on
the SSH session's stdin (never on the command line or on disk); the NAS then records a small
H.264 copy of `<cam>_low` too and uploads it itself (the Pi uplink is only ~20 KB/s).

`request()` never blocks: the SSH call runs in a daemon thread, so the snapshot
alerts are never delayed. A camera already recording is skipped (no overlaps).
"""

import logging
import os
import re
import subprocess
import threading
import time

logger = logging.getLogger(__name__)

CAM_RE = re.compile(r"^cam_\d{1,4}$")
KIND_RE = re.compile(r"^[a-z]{1,12}$")
DEFAULT_SECONDS = 90
MIN_SECONDS, MAX_SECONDS = 5, 300
DEFAULT_SCRIPT = "/mnt/cache_drive/appdata/cctv_clips/cctv_clip.sh"
SSH_TIMEOUT = 20
GUARD_SLACK = 10  # seconds added to the clip length before a camera may record again


def _env_flag(name: str, default: bool) -> bool:
    raw = str(os.environ.get(name, "")).strip().lower()
    if not raw:
        return default
    return raw in ("1", "true", "yes", "on")


def _env_seconds() -> int:
    try:
        secs = int(os.environ.get("CCTV_CLIP_SECONDS", DEFAULT_SECONDS))
    except (TypeError, ValueError):
        secs = DEFAULT_SECONDS
    return max(MIN_SECONDS, min(MAX_SECONDS, secs))


def build_ssh_command(cam_id: str, seconds: int, kind: str, env=None, telegram: bool = False) -> list:
    """SSH argv that starts one detached recording on the NAS. Raises ValueError on bad input."""
    env = os.environ if env is None else env
    if not CAM_RE.match(str(cam_id or "")):
        raise ValueError("bad camera id")
    if not isinstance(seconds, int) or not (MIN_SECONDS <= seconds <= MAX_SECONDS):
        raise ValueError("bad clip length")
    kind = kind if KIND_RE.match(str(kind or "")) else "motion"
    script = env.get("CCTV_CLIP_SCRIPT") or DEFAULT_SCRIPT
    return nas_ssh_argv(f"{script} start {cam_id} {seconds} {kind}" + (" tg" if telegram else ""), env)


def nas_ssh_argv(remote_cmd: str, env=None) -> list:
    """ssh argv that runs remote_cmd on the NAS (shared with cctv_emergency)."""
    env = os.environ if env is None else env
    host = env.get("NAS_IP") or env.get("NAS_HOST") or "10.0.100.5"
    user = env.get("NAS_USER") or "root"
    cmd = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=6",
           "-o", "StrictHostKeyChecking=accept-new"]
    key = env.get("NAS_SSH_KEY")
    if key:
        cmd += ["-i", key]
    return cmd + [f"{user}@{host}", remote_cmd]


DEFAULT_LINK_BASE = "https://opi.rmdonesa.com"
CAPTION_MAX = 400


def clip_link_suffix(env=None) -> str:
    """Caption tail with a gallery link; the NAS swaps {clip} for "<day>/<file>".
    Base from CCTV_CLIPS_LINK_BASE ("off" = no link)."""
    env = os.environ if env is None else env
    base = str(env.get("CCTV_CLIPS_LINK_BASE") or DEFAULT_LINK_BASE).strip().rstrip("/")
    if base.lower() == "off" or not base.startswith("http"):
        return ""
    return f" · ▶ {base}/?clip={{clip}}#cctv-tab"


def _one_line(value) -> str:
    return " ".join(str(value or "").split())


def telegram_stdin(token: str, chat_id: str, caption: str) -> str:
    """The 3 lines cctv_clip.sh reads in "tg" mode."""
    return f"{_one_line(token)}\n{_one_line(chat_id)}\n{_one_line(caption)[:CAPTION_MAX]}\n"


def _default_runner(argv: list, stdin_text: str = None):
    res = subprocess.run(argv, capture_output=True, text=True, timeout=SSH_TIMEOUT,
                         input=stdin_text if stdin_text is not None else "")
    return res.returncode, (res.stdout or "").strip(), (res.stderr or "").strip()


class ClipRecorder:
    """Starts at most one NAS recording per camera at a time."""

    def __init__(self, runner=None, seconds: int = None, enabled: bool = None,
                 clock=time.time, async_start: bool = True, telegram_fn=None):
        self._runner = runner or _default_runner
        self.seconds = seconds if seconds is not None else _env_seconds()
        self.enabled = enabled if enabled is not None else _env_flag("CCTV_CLIPS_ENABLED", True)
        self._clock = clock
        self._async = async_start
        self._telegram_fn = telegram_fn  # () -> (bot_token, chat_id) or None
        self._lock = threading.Lock()
        self._busy_until = {}
        self._last = {}

    def _telegram_input(self, caption: str):
        if not self._telegram_fn:
            return None
        try:
            creds = self._telegram_fn()
        except Exception as exc:
            logger.error("[CCTV-CLIP] Telegram details unavailable: %s", type(exc).__name__)
            return None
        if not creds or not all(creds[:2]):
            return None
        # Trim the text, never the link (Telegram links must stay whole).
        suffix = clip_link_suffix()
        text = _one_line(caption)[:CAPTION_MAX - len(suffix)]
        return telegram_stdin(creds[0], creds[1], text + suffix)

    def request(self, cam_id: str, kind: str = "motion", telegram: bool = False, caption: str = "") -> str:
        """Start a clip for cam_id (and a Telegram copy if asked). Returns started, busy,
        disabled or invalid. Never raises."""
        if not self.enabled:
            return "disabled"
        stdin_text = self._telegram_input(caption) if telegram else None
        try:
            argv = build_ssh_command(cam_id, self.seconds, kind, telegram=stdin_text is not None)
        except ValueError:
            return "invalid"
        now = self._clock()
        with self._lock:
            if self._busy_until.get(cam_id, 0.0) > now:
                logger.info("[CCTV-CLIP] %s already recording; skipped", cam_id)
                return "busy"
            self._busy_until[cam_id] = now + self.seconds + GUARD_SLACK
        if self._async:
            threading.Thread(target=self._start, args=(cam_id, argv, stdin_text),
                             name=f"CctvClip-{cam_id}", daemon=True).start()
        else:
            self._start(cam_id, argv, stdin_text)
        return "started"

    def _start(self, cam_id: str, argv: list, stdin_text: str = None):
        try:
            rc, out, err = self._runner(argv, stdin_text)
        except Exception as exc:  # timeout, ssh missing, ...
            rc, out, err = -1, "", type(exc).__name__
        ok = rc == 0 and out.startswith("started")
        with self._lock:
            if not ok and rc != 3:  # 3 = NAS says this camera is already recording
                self._busy_until[cam_id] = 0.0
            self._last[cam_id] = {"ts": self._clock(), "ok": ok, "result": (out or err)[:160]}
        if ok:
            logger.info("[CCTV-CLIP] %s recording %ss: %s", cam_id, self.seconds, out[:160])
        elif rc == 3:
            logger.info("[CCTV-CLIP] %s busy on NAS; skipped", cam_id)
        else:
            logger.error("[CCTV-CLIP] %s failed (rc=%s): %s", cam_id, rc, (err or out)[:160])

    def status(self) -> dict:
        now = self._clock()
        with self._lock:
            return {
                "enabled": self.enabled, "seconds": self.seconds,
                "recording": sorted(c for c, t in self._busy_until.items() if t > now),
                "last": dict(self._last),
            }
