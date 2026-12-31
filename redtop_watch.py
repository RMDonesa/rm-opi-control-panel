"""Is Redtop (the boarding house) online? One check a minute, without logging in there. Card on Home, admin only.

Design: docs/superpowers/specs/2026-12-31-redtop-card-design.md. One alert after ALERT_AFTER failed checks in a
row and one when Redtop is back. The outage is saved to disk, so a restart does not repeat the alert.
Users online and uptime need a router login, so they are read only while somebody has the card open.
"""
import json
import logging
import os
import socket
import threading
import time

import requests
from flask import Blueprint, jsonify

logger = logging.getLogger(__name__)
bp = Blueprint("redtop_watch", __name__)

PANEL = "http://10.0.0.40:5000/healthz"
ROUTER = ("10.0.0.1", 8728)
PANEL_LINK = "https://redtop-panel.rmdonesa.com"
INTERNET = (("8.8.8.8", 53), ("9.9.9.9", 53))  # 1.1.1.1 refuses the Pi
EVERY = 60
ALERT_AFTER = 5       # failed checks in a row
NUMBERS_EVERY = 60    # one router login a minute at most

ONLINE, PANEL_DOWN, ROUTER_DOWN, UNREACHABLE = "online", "panel_down", "router_down", "unreachable"
UNKNOWN, CHECKING = "unknown", "checking"
TROUBLE = {
    PANEL_DOWN: "The Redtop Orange Pi is not answering. The router there still answers.",
    ROUTER_DOWN: "The Redtop router is not answering home. The Orange Pi there still answers.",
    UNREACHABLE: "Redtop cannot be reached from home. Its power, its internet or Tailscale may be down.",
}


def _connects(address):
    try:
        with socket.create_connection(address, timeout=4):
            return True
    except OSError:
        return False


def _panel_up():
    try:
        return requests.get(PANEL, timeout=5, allow_redirects=False).status_code == 200
    except requests.RequestException:
        return False


def _twice(check):
    """A single lost packet is no trouble."""
    return check() or check()


def look():
    """The state now. UNKNOWN when home itself has no internet."""
    panel, router = _twice(_panel_up), _twice(lambda: _connects(ROUTER))
    if panel and router:
        return ONLINE
    if router:
        return PANEL_DOWN
    if panel:
        return ROUTER_DOWN
    return UNREACHABLE if any(_connects(a) for a in INTERNET) else UNKNOWN


def duration(seconds):
    minutes = max(1, round(seconds / 60))
    if minutes < 60:
        return f"{minutes} min"
    hours, minutes = divmod(minutes, 60)
    if hours < 24:
        return f"{hours} h {minutes} min"
    return f"{hours // 24} d {hours % 24} h"


class Watch:
    def __init__(self, path, notify, read_router, look=look, clock=time.time):
        """notify(title, message, back: bool). read_router() -> {"uptime", "users"}."""
        self.path, self.notify, self.read_router = path, notify, read_router
        self.look, self.clock = look, clock
        self.state, self.checked, self.failed = CHECKING, None, 0
        self.numbers, self.numbers_at, self.asked = None, None, None
        self._lock, self._reading = threading.Lock(), threading.Lock()
        self.since, self.alerted = self._load()

    def _load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                since = float(json.load(f)["since"])
            return since, True
        except FileNotFoundError:
            pass
        except (OSError, ValueError, TypeError, KeyError) as e:
            logger.error("[REDTOP] saved outage unreadable: %s", type(e).__name__)
        return None, False

    def _save(self):
        """Only an outage that was reported is on disk."""
        try:
            if not self.alerted:
                if os.path.exists(self.path):
                    os.remove(self.path)
                return
            with open(self.path + ".new", "w", encoding="utf-8") as f:
                json.dump({"since": self.since}, f)
            os.replace(self.path + ".new", self.path)
        except OSError as e:
            logger.error("[REDTOP] outage not saved: %s", type(e).__name__)

    def check(self):
        state, now, message = self.look(), self.clock(), None
        with self._lock:
            self.state, self.checked = state, now
            if state == UNKNOWN:  # says nothing about Redtop: neither better nor worse
                return
            if state == ONLINE:
                if self.alerted:
                    message = ("Redtop is back", f"Redtop is online again. It was away for {duration(now - self.since)}.", True)
                self.since, self.failed, self.alerted = None, 0, False
            else:
                self.failed += 1
                self.since = self.since or now
                if self.failed >= ALERT_AFTER and not self.alerted:
                    self.alerted = True
                    message = ("Redtop is offline", TROUBLE[state], False)
        if message:
            self._save()
            logger.warning("[REDTOP] %s %s", message[0], message[1])
            self.notify(*message)

    def _read_numbers(self):
        try:
            found = self.read_router()
            with self._lock:
                self.numbers, self.numbers_at = found, self.clock()
        except Exception as e:
            logger.warning("[REDTOP] router numbers not read: %s", type(e).__name__)
        finally:
            self._reading.release()

    def _refresh(self, now):
        """In the background, so the card never waits for Redtop."""
        if self.state not in (ONLINE, PANEL_DOWN) or (self.asked and 0 <= now - self.asked < NUMBERS_EVERY):
            return
        if self._reading.acquire(blocking=False):
            self.asked = now
            try:
                threading.Thread(target=self._read_numbers, name="RedtopNumbers", daemon=True).start()
            except RuntimeError:
                self._reading.release()

    def view(self):
        now = self.clock()
        self._refresh(now)

        def ago(at):
            return None if at is None else max(0, round(now - at))

        with self._lock:
            numbers = self.numbers and {**self.numbers, "ago": ago(self.numbers_at)}
            return {"state": self.state, "checked_ago": ago(self.checked), "numbers": numbers,
                    "down_ago": ago(self.since) if self.state in TROUBLE else None}

    def run(self):
        while True:
            try:
                self.check()
            except Exception:
                logger.exception("[REDTOP] check failed")
            time.sleep(EVERY)


_watch = {"it": None}


def setup(app, path, notify, read_router):
    """Registers the route. app.py starts `run` in a thread."""
    _watch["it"] = Watch(path, notify, read_router)
    app.register_blueprint(bp)
    return _watch["it"]


@bp.route("/api/redtop")
def redtop():
    return jsonify({"status": "success", "panel": PANEL_LINK, **_watch["it"].view()})
