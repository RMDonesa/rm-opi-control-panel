"""Runs the NAS `obico` container only while a 3D printer needs it.

Auto mode: start when a printer is online or its power button was pressed; stop
once every printer has been offline for OFF_DELAY_SECS. Always-on mode never stops
it. With printer monitoring paused nothing is stopped, because printer state is
unknown. app.py supplies printer state and the alert function.
"""
import json
import logging
import os
import subprocess
import threading
import time
import urllib.error
import urllib.request

log = logging.getLogger(__name__)

CONTAINER = "obico"
MODES = ("auto", "on")
OFF_DELAY_SECS = 600     # offline this long before stopping; also how long a button press counts
ALERT_AFTER_SECS = 300   # normal start is ~75 s
TICK_SECS = 10
CHECK_STEADY_SECS = 300  # how often to ask the NAS when nothing is changing
RETRY_SECS = 30


def make_ssh(host, user, key):
    """Returns ssh(cmd, timeout) -> (exit code, stdout), or None if the NAS is unreachable."""
    def ssh(cmd, timeout=15):
        argv = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
                "-o", "StrictHostKeyChecking=no", "-i", key, f"{user}@{host}", cmd]
        try:
            r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        except (subprocess.TimeoutExpired, OSError):
            return None
        return None if r.returncode == 255 else (r.returncode, r.stdout.strip())
    return ssh


def make_http_ready(url):
    """Returns a check that Obico's web server answers (any HTTP reply counts)."""
    def ready():
        try:
            urllib.request.urlopen(url, timeout=4).close()
            return True
        except urllib.error.HTTPError:
            return True
        except Exception:
            return False
    return ready


class ObicoPower:
    def __init__(self, printers_online, monitoring_enabled, notify, settings_file,
                 ssh, http_ready, clock=time.time):
        self._online, self._monitoring, self._notify = printers_online, monitoring_enabled, notify
        self._file, self._ssh, self._http_ready, self._clock = settings_file, ssh, http_ready, clock
        self._wake = threading.Event()
        self._mode = self._load_mode()
        self._needed_at = clock()    # last time Obico was needed; the stop countdown runs from here
        self._button_until = 0.0
        self._state = "checking"     # checking|running|starting|stopping|stopped|missing|unreachable
        self._checked_at = None
        self._next_check = 0.0
        self._was_wanted = None
        self._waiting_since = None   # a printer is online but Obico is not ready, since then
        self._alerted = False

    # --- called from Flask routes ---
    def printer_power_on(self):
        self._needed_at = self._clock()
        self._button_until = self._needed_at + OFF_DELAY_SECS
        self._wake.set()

    def set_mode(self, mode):
        if mode not in MODES:
            raise ValueError("mode must be 'auto' or 'on'")
        self._needed_at = self._clock()
        self._mode = mode
        os.makedirs(os.path.dirname(self._file), exist_ok=True)
        with open(self._file, "w") as f:
            json.dump({"mode": mode}, f)
        self._wake.set()

    def status(self):
        counting = (self._mode == "auto" and self._was_wanted is None
                    and self._monitoring() and self._state in ("running", "starting"))
        return {"mode": self._mode, "state": self._state, "checked_at": self._checked_at,
                "stops_at": self._needed_at + OFF_DELAY_SECS if counting else None,
                "monitoring": self._monitoring()}

    # --- worker ---
    def start(self):
        threading.Thread(target=self._loop, daemon=True, name="obico-power").start()

    def _loop(self):
        while True:
            try:
                self.tick()
            except Exception as e:
                log.error(f"[ObicoPower] {e}")
            self._wake.wait(TICK_SECS)
            self._wake.clear()

    def tick(self):
        now = self._clock()
        wanted = self._decide(now)
        if wanted != self._was_wanted:
            self._was_wanted = wanted
            self._next_check = 0.0
        if now >= self._next_check:
            self._apply(wanted)
            settled = {True: ("running",), False: ("stopped", "missing")}.get(
                wanted, ("running", "stopped", "missing"))
            self._next_check = now + (CHECK_STEADY_SECS if self._state in settled else RETRY_SECS)
        self._check_alert(now)

    def _decide(self, now):
        """True = must run, False = must stop, None = leave as it is."""
        if self._mode == "on":
            self._needed_at = now
            return True
        if now < self._button_until and not self._online():
            return True  # booting; the countdown already runs from the button press
        if not self._monitoring():
            self._needed_at = now
            return None
        if self._online():
            self._needed_at = now
            return True
        return False if now - self._needed_at >= OFF_DELAY_SECS else None

    def _apply(self, wanted):
        container = self._inspect()
        if wanted is True and container not in ("running", "missing", "unreachable"):
            self._state = "starting"
            log.info("[ObicoPower] Starting Obico on the NAS")
            self._ssh(f"docker start {CONTAINER}", timeout=45)
            container = self._inspect()
        elif wanted is False and container in ("running", "restarting"):
            self._state = "stopping"
            log.info("[ObicoPower] Printers offline, stopping Obico on the NAS")
            self._ssh(f"docker stop -t 60 {CONTAINER}", timeout=90)
            container = self._inspect()
        if container == "running":
            self._state = "running" if self._http_ready() else "starting"
        else:
            self._state = container if container in ("missing", "unreachable") else "stopped"
        self._checked_at = self._clock()

    def _inspect(self):
        res = self._ssh(f"docker inspect -f '{{{{.State.Status}}}}' {CONTAINER}")
        if res is None:
            return "unreachable"
        return res[1] if res[0] == 0 and res[1] else "missing"

    def _check_alert(self, now):
        if self._state == "running" or not (self._monitoring() and self._online()):
            self._waiting_since, self._alerted = None, False
            return
        if self._waiting_since is None:
            self._waiting_since = now
        if not self._alerted and now - self._waiting_since >= ALERT_AFTER_SECS:
            self._alerted = True
            why = {"unreachable": "the NAS can't be reached", "missing": "its container is missing",
                   "starting": "it started but isn't answering"}.get(self._state, "it won't start")
            log.error(f"[ObicoPower] Printer online but Obico is not ready: {why}")
            self._notify("Obico is not watching your printer",
                         f"A printer is on, but {why}. Failure detection is off until this is fixed.")

    def _load_mode(self):
        try:
            with open(self._file) as f:
                mode = json.load(f).get("mode")
            return mode if mode in MODES else "auto"
        except (OSError, ValueError, AttributeError):
            return "auto"
