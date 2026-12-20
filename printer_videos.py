"""Copy finished 3D printer timelapses to the NAS and keep them there until deleted.

Every SYNC_EVERY seconds (and on "Sync now") each printer that is online and not printing is
asked for its finished videos (printer_video_sources.py). For each new one the Pi runs
`nas/printer_video.sh fetch` over SSH: the NAS downloads it straight from the printer into
/mnt/main_data/Backup/printer_videos/<printer>/ and checks the size. Only then is it marked saved
and, on the Snapmaker, deleted from the printer (the Elegoo has no delete). The gallery reads the
NAS folder through NPM /cctv/clips/printers/ (cctv-clips container), never through the Pi.

Saved ids live in data/printer_videos.json so the Elegoo's videos (which stay on the printer)
are copied once. Env: PRINTER_VIDEOS_ENABLED (1), PRINTER_VIDEOS_DELETE (1),
PRINTER_VIDEO_SCRIPT, ELEGOO_SN, ELEGOO_ACCESS_CODE (factory default 123456).
"""

import json
import shlex
import logging
import os
import re
import threading
import time
import urllib.request

import printer_video_sources as src
from cctv_clip import nas_ssh_argv

logger = logging.getLogger(__name__)

PRINTERS = ("snapmaker_u1", "elegoo_cc2")
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+()-]{0,150}$")
DEFAULT_SCRIPT = "/mnt/cache_drive/appdata/cctv_clips/printer_video.sh"
SYNC_EVERY = 600
FETCH_TIMEOUT = 960
BUSY_STATES = ("printing", "paused", "busy", "preparing")


def _flag(env, name, default=True):
    raw = str(env.get(name, "")).strip().lower()
    return default if not raw else raw in ("1", "true", "yes", "on")


def _run(argv, stdin_text, timeout):
    import subprocess
    r = subprocess.run(argv, input=stdin_text, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()


def _http_delete(url):
    req = urllib.request.Request(url, method="DELETE", headers={"User-Agent": "OPiDashboard/1.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return resp.status


class PrinterVideos:
    def __init__(self, get_printer, state_file, env=None, runner=None, lister=None,
                 deleter=None, clock=time.time):
        self.env = os.environ if env is None else env
        self._get_printer = get_printer          # key -> dict(online, state, ip, port)
        self._state_file = state_file
        self._run = runner or _run
        self._list = lister or self._list_printer
        self._delete = deleter or _http_delete
        self._clock = clock
        self.enabled = _flag(self.env, "PRINTER_VIDEOS_ENABLED")
        self.delete_after = _flag(self.env, "PRINTER_VIDEOS_DELETE")
        self._lock = threading.Lock()
        self._wake = threading.Event()
        self._saved = self._load()
        self._status = {k: {"last_run": 0, "result": "not run yet", "saved": 0, "failed": 0}
                        for k in PRINTERS}
        self.running = False

    # ---- state file -------------------------------------------------------------
    def _load(self):
        try:
            with open(self._state_file) as fh:
                data = json.load(fh).get("saved") or {}
        except (OSError, ValueError):
            data = {}
        return {k: dict(data.get(k) or {}) for k in PRINTERS}

    def _save(self):
        tmp = self._state_file + ".tmp"
        os.makedirs(os.path.dirname(self._state_file) or ".", exist_ok=True)
        with open(tmp, "w") as fh:
            json.dump({"saved": self._saved}, fh, indent=1)
        os.replace(tmp, self._state_file)

    # ---- printers ---------------------------------------------------------------
    def _list_printer(self, key, p):
        if key == "snapmaker_u1":
            return src.snapmaker_items(p.get("ip"), int(p.get("port") or 7125))
        code = self.env.get("ELEGOO_ACCESS_CODE") or "123456"
        sn = self.env.get("ELEGOO_SN") or "F010N6JTFZS1VD3"
        return src.elegoo_items(src.elegoo_history(p.get("ip"), sn, code), p.get("ip"), code)

    def _nas(self, args, stdin_text="", timeout=60):
        script = self.env.get("PRINTER_VIDEO_SCRIPT") or DEFAULT_SCRIPT
        try:
            return self._run(nas_ssh_argv(f"{script} {args}", self.env), stdin_text, timeout)
        except Exception as exc:  # timeout, ssh missing
            return -1, "", type(exc).__name__

    def _fetch(self, key, item):
        if not NAME_RE.match(item["name"]):
            return False, "bad name"
        rc, out, err = self._nas(f"fetch {key} {shlex.quote(item['name'])} {int(item['size'])}",
                                 f"{item['url']}\n{item.get('thumb_url') or ''}\n", FETCH_TIMEOUT)
        return rc == 0 and out.startswith("ok"), (out or err)[:160]

    def sync_printer(self, key):
        """Copy new videos from one printer. Returns a short result string."""
        p = self._get_printer(key) or {}
        if not p.get("online"):
            return "offline"
        if str(p.get("state") or "").lower() in BUSY_STATES:
            return "printing; later"
        try:
            items = self._list(key, p)
        except Exception as exc:
            logger.error("[PRINTER-VIDEOS] %s list failed: %s", key, exc)
            return f"list failed: {type(exc).__name__}"
        saved_now = failed = 0
        for item in items:
            if str((self._get_printer(key) or {}).get("state") or "").lower() in BUSY_STATES:
                break  # a print started meanwhile: leave the printer alone
            known = self._saved[key].get(item["id"])
            if not known:
                ok, msg = self._fetch(key, item)
                if not ok:
                    failed += 1
                    logger.error("[PRINTER-VIDEOS] %s %s: %s", key, item["name"], msg)
                    continue
                with self._lock:
                    self._saved[key][item["id"]] = {"name": item["name"], "size": item["size"],
                                                    "at": int(self._clock())}
                    self._save()
                saved_now += 1
                logger.info("[PRINTER-VIDEOS] %s saved %s (%s)", key, item["name"], msg)
            if self.delete_after and item.get("delete_urls"):
                self._delete_from_printer(key, item)
        return f"{len(items)} on printer, {saved_now} new" + (f", {failed} failed" if failed else "")

    def _delete_from_printer(self, key, item):
        for url in item["delete_urls"]:
            try:
                self._delete(url)
            except Exception as exc:
                logger.error("[PRINTER-VIDEOS] %s delete failed for %s: %s", key, item["name"], exc)
                return

    def sync_all(self):
        with self._lock:
            if self.running:
                return False
            self.running = True
        try:
            for key in PRINTERS:
                res = self.sync_printer(key)
                self._status[key].update(last_run=int(self._clock()), result=res,
                                         saved=len(self._saved[key]),
                                         failed=int(m.group(1)) if (m := re.search(r"(\d+) failed", res)) else 0)
        finally:
            self.running = False
        return True

    # ---- gallery actions ----------------------------------------------------------
    def delete_saved(self, key, name):
        """Delete one saved video from the NAS (it stays marked saved, so it isn't fetched again)."""
        if key not in PRINTERS or not NAME_RE.match(str(name or "")):
            return False, "bad request"
        rc, out, err = self._nas(f"rm {key} {shlex.quote(name)}")
        return rc == 0 and out.startswith("ok"), (out or err)[:160]

    def status(self):
        return {"enabled": self.enabled, "running": self.running, "delete_after": self.delete_after,
                "printers": {k: dict(v) for k, v in self._status.items()}}

    def trigger(self):
        self._wake.set()

    def start(self):
        if not self.enabled:
            logger.info("[PRINTER-VIDEOS] disabled")
            return

        def loop():
            time.sleep(60)  # let the printer monitor see the printers first
            while True:
                try:
                    self.sync_all()
                except Exception as exc:
                    logger.error("[PRINTER-VIDEOS] sync crashed: %s", exc)
                self._wake.wait(SYNC_EVERY)
                self._wake.clear()

        threading.Thread(target=loop, name="PrinterVideos", daemon=True).start()
