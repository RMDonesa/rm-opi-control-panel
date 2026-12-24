"""Emergency recording: every camera records while an earthquake/fire alarm is active.

On `trigger(kind)` the Pi runs one SSH command on the NAS (`nas/cctv_emergency.sh start
<kind> <cap> <cams...>`); the NAS records one continuous `<cam>_high` file per camera into
the same SSD folder as alarm clips (`/mnt/cache_drive/cctv_clips/<day>/`), so the daily
mover handles them too.

A watcher thread on the Pi keeps the recording going while `is_active()` is true and sends
`stop` once the alarm has been over for TAIL seconds (default 180). A new alarm during the
tail simply keeps it running. The NAS stops by itself after CAP seconds (default 1800) in
case the Pi never sends stop; if the alarm is still active then, a new recording starts.

If `telegram_fn(kind)` returns (bot token, chat id), the first start also asks the NAS to send
a short H.264 clip of each camera to Telegram; the details go on SSH stdin, never on argv.

`trigger()` never blocks and never raises: emergency code paths must not be delayed.
"""

import logging
import os
import re
import subprocess
import threading
import time

from cctv_clip import CAM_RE, clip_link_suffix, nas_ssh_argv, telegram_stdin

logger = logging.getLogger(__name__)

KIND_RE = re.compile(r"^[a-z]{1,12}$")
DEFAULT_SCRIPT = "/mnt/cache_drive/appdata/cctv_clips/cctv_emergency.sh"
DEFAULT_CAMS = ("cam_49", "cam_54", "cam_79", "cam_93", "cam_91")
TAIL_SECONDS = 180
CAP_SECONDS = 1800
POLL_SECONDS = 5
SSH_TIMEOUT = 20


def _env_cams(env) -> list:
    raw = str(env.get("CCTV_EMERGENCY_CAMS", "")).replace(",", " ").split()
    cams = [c for c in raw if CAM_RE.match(c)]
    return cams or list(DEFAULT_CAMS)


def build_command(action: str, kind: str = "", cams=None, cap: int = CAP_SECONDS, env=None,
                  telegram: bool = False) -> list:
    """ssh argv for `start` or `stop`. Raises ValueError on bad input."""
    env = os.environ if env is None else env
    script = env.get("CCTV_EMERGENCY_SCRIPT") or DEFAULT_SCRIPT
    if action == "stop":
        return nas_ssh_argv(f"{script} stop", env)
    if action != "start":
        raise ValueError("bad action")
    if not KIND_RE.match(str(kind or "")):
        raise ValueError("bad kind")
    cams = list(cams or [])
    if not cams or not all(CAM_RE.match(str(c)) for c in cams):
        raise ValueError("bad camera list")
    if not isinstance(cap, int) or not (60 <= cap <= 7200):
        raise ValueError("bad cap")
    tg = " tg" if telegram else ""
    return nas_ssh_argv(f"{script} start {kind} {cap}{tg} " + " ".join(cams), env)


CAPTIONS = {"earthquake": "🚨 EARTHQUAKE", "fire": "🔥 FIRE", "firetest": "🧪 Fire alarm TEST"}


def caption_for(kind: str, when: float) -> str:
    stamp = time.strftime("%d %b %H:%M", time.localtime(when))
    return f"{CAPTIONS.get(kind, kind.upper())} · {stamp} · full video saved on NAS"


def _default_runner(argv: list, stdin_text: str = None):
    res = subprocess.run(argv, capture_output=True, text=True, timeout=SSH_TIMEOUT,
                         input=stdin_text if stdin_text is not None else "")
    return res.returncode, (res.stdout or "").strip(), (res.stderr or "").strip()


class EmergencyRecorder:
    def __init__(self, is_active, runner=None, cams=None, tail: int = TAIL_SECONDS,
                 cap: int = CAP_SECONDS, poll: float = POLL_SECONDS, clock=time.time,
                 sleep=time.sleep, enabled: bool = None, env=None, telegram_fn=None):
        env = os.environ if env is None else env
        self._is_active = is_active
        self._telegram_fn = telegram_fn  # (kind) -> (bot_token, chat_id) or None
        self._runner = runner or _default_runner
        self.cams = list(cams) if cams else _env_cams(env)
        self.tail, self.cap, self._poll = tail, cap, poll
        self._clock, self._sleep, self._env = clock, sleep, env
        flag = str(env.get("CCTV_EMERGENCY_ENABLED", "")).strip().lower()
        self.enabled = enabled if enabled is not None else flag not in ("0", "false", "no", "off")
        self._lock = threading.Lock()
        self._recording = False
        self._kind = ""
        self._started = 0.0
        self._last_active = 0.0
        self._last = {}

    def trigger(self, kind: str) -> str:
        """Start (or extend) the all-camera recording. Returns started, extended,
        disabled or invalid. Never raises."""
        if not self.enabled:
            return "disabled"
        kind = str(kind or "")
        if not KIND_RE.match(kind):
            return "invalid"
        now = self._clock()
        with self._lock:
            self._last_active = now
            if self._recording:
                return "extended"
            self._recording, self._kind, self._started = True, kind, now
        threading.Thread(target=self._run, name="CctvEmergency", daemon=True).start()
        return "started"

    def _ssh(self, argv: list, label: str, stdin_text: str = None) -> bool:
        try:
            rc, out, err = self._runner(argv, stdin_text)
        except Exception as exc:  # timeout, ssh missing, ...
            rc, out, err = -1, "", type(exc).__name__
        ok = rc == 0 or (label == "start" and rc == 3)  # 3 = NAS already recording
        with self._lock:
            self._last[label] = {"ts": self._clock(), "ok": ok, "result": (out or err)[:160]}
        log = logger.warning if ok else logger.error
        log("[CCTV-EMERGENCY] %s rc=%s %s", label, rc, (out or err)[:160])
        return ok

    def _telegram_input(self):
        if not self._telegram_fn:
            return None
        try:
            creds = self._telegram_fn(self._kind)
        except Exception as exc:
            logger.error("[CCTV-EMERGENCY] Telegram details unavailable: %s", type(exc).__name__)
            return None
        if not creds or not all(creds[:2]):
            return None
        # The NAS fills {cam} and {clip} per camera.
        caption = caption_for(self._kind, self._started) + " · {cam}" + clip_link_suffix()
        return telegram_stdin(creds[0], creds[1], caption)

    def _start_nas(self, first: bool = False) -> bool:
        stdin_text = self._telegram_input() if first else None
        try:
            argv = build_command("start", self._kind, self.cams, self.cap, self._env,
                                 telegram=stdin_text is not None)
        except ValueError as exc:
            logger.error("[CCTV-EMERGENCY] not started: %s", exc)
            return False
        return self._ssh(argv, "start", stdin_text)

    def _run(self):
        """Watcher: start, stay while active, stop TAIL seconds after the alarm ends."""
        if not self._start_nas(first=True):
            with self._lock:
                self._recording = False  # a later alarm may try again
            return
        was_active = True
        while True:
            self._sleep(self._poll)
            now = self._clock()
            try:
                active = bool(self._is_active())
            except Exception:
                active = False
            with self._lock:
                # The quiet time counts from the first poll that sees the alarm over,
                # so the tail is never shorter than TAIL seconds.
                if active or was_active:
                    self._last_active = now
                was_active = active
                quiet_for = now - self._last_active
                running_for = now - self._started
            if running_for >= self.cap - self._poll:
                self._ssh(build_command("stop", env=self._env), "stop")
                if quiet_for < self.tail:  # alarm still going: begin a fresh set of files
                    with self._lock:
                        self._started = self._clock()
                    if self._start_nas():
                        continue
                break
            if quiet_for >= self.tail:
                self._ssh(build_command("stop", env=self._env), "stop")
                with self._lock:  # an alarm that came in while stopping gets new files
                    again = self._last_active > now
                    if again:
                        self._started = self._clock()
                if again and self._start_nas():
                    continue
                break
        with self._lock:
            self._recording = False

    def status(self) -> dict:
        with self._lock:
            return {"enabled": self.enabled, "recording": self._recording, "kind": self._kind,
                    "cams": list(self.cams), "tail": self.tail, "cap": self.cap,
                    "last": dict(self._last)}
