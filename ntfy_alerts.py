"""Phone alerts through the ntfy server on the NAS: one topic per category, so each login can be limited.

notify() is safe to call from alarm code: it works in the background and never raises.
Needs NTFY_URL and NTFY_TOKEN in .env. Server setup: docs/ntfy/README.md.
"""
import json
import logging
import os
import threading
import time

import requests
from flask import Blueprint, jsonify, request, session

logger = logging.getLogger(__name__)
bp = Blueprint("ntfy_alerts", __name__)

SWITCHES = ("isp", "solar", "earthquake", "fire", "other")  # Alerts tab
TOPICS = SWITCHES + ("cctv",)                               # cctv is switched on the CCTV tab
ADMIN_TOPIC = "admin"  # admin-only alerts of any category (alert_routes.py); only the admin login reads it
NAMES = {"isp": "ISP", "solar": "Solar and battery", "earthquake": "Earthquake", "fire": "Fire and smoke",
         "other": "Other", "cctv": "CCTV"}
# ntfy turns these tags into the emoji shown before the title, on iPhone and Android.
EMOJI = {"isp": "globe_with_meridians", "solar": "battery", "earthquake": "volcano", "fire": "fire",
         "other": "wrench", "cctv": "video_camera"}
URGENT = 5
REPEATS, REPEAT_GAP = 5, 60  # urgent alerts: sent this many times, this many seconds apart
URGENT_TRIES, RETRY_SECS = 4, 5
TIMEOUT = (4, 15)
TEST_LINK = "https://opi.rmdonesa.com/#alerts-tab"
_state = {"ntfy": None}


class Ntfy:
    def __init__(self, path):
        self.path = path
        self._last = {}
        self._lock = threading.Lock()

    @staticmethod
    def _env():
        url, token = (os.environ.get(k, "").strip() for k in ("NTFY_URL", "NTFY_TOKEN"))
        return url.rstrip("/"), "" if token in ("changeme", "change_me") else token

    def configured(self):
        return all(self._env())

    def settings(self):
        saved = {}
        try:
            with open(self.path, encoding="utf-8") as f:
                saved = json.load(f)
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as exc:
            logger.error("[NTFY] Settings unreadable, sending every category: %s", type(exc).__name__)
        if not isinstance(saved, dict):
            saved = {}
        return {name: saved.get(name) is not False for name in SWITCHES}

    def save(self, changes):
        with self._lock:
            merged = {**self.settings(), **{k: v for k, v in changes.items() if k in SWITCHES and isinstance(v, bool)}}
            temp = self.path + ".tmp"
            with open(temp, "w", encoding="utf-8") as f:
                json.dump(merged, f)
            os.replace(temp, self.path)
        return merged

    def send(self, category, title, message, priority=3, tags="", click="", photo=None, topic=None):
        """Send now, ignoring the switches. `topic`: post there instead (the category still picks the emoji).
        Returns (ok, detail) and never raises."""
        url, token = self._env()
        topic = topic or category
        if category not in TOPICS or topic not in TOPICS + (ADMIN_TOPIC,):
            return False, "Unknown category"
        if not url or not token:
            return False, "Set NTFY_URL and NTFY_TOKEN in .env"
        # Query parameters instead of headers: headers cannot carry emoji.
        params = {"title": title, "message": message, "priority": priority,
                  "tags": ",".join(t for t in (EMOJI[category], tags) if t)}
        if click:
            params["click"] = click
        if photo:
            params["filename"] = f"{category}.jpg"
        info = ""
        tries = URGENT_TRIES if priority >= URGENT else 1
        for attempt in range(tries):
            if attempt:
                time.sleep(RETRY_SECS)
            try:
                resp = requests.put(f"{url}/{topic}", params=params, data=photo or b"",
                                    headers={"Authorization": f"Bearer {token}"}, timeout=TIMEOUT)
                if resp.ok:
                    return True, "Sent"
                info = f"ntfy HTTP {resp.status_code}"
            except Exception as exc:
                info = f"ntfy not reachable ({type(exc).__name__})"
        logger.error("[NTFY] %s alert not sent: %s", topic, info)
        return False, info

    def _run(self, category, key, every, args, kwargs, switched=True):
        try:
            if not self.configured() or (switched and not self.settings().get(category, True)):
                return
            if every:
                with self._lock:
                    now = time.monotonic()
                    if now - self._last.get(key, -every) < every:
                        return
                    self._last[key] = now
            self.send(category, *args, **kwargs)
        except Exception as exc:
            logger.error("[NTFY] %s alert failed: %s", category, type(exc).__name__)

    def notify(self, category, title, message, key=None, every=0, **kwargs):
        """Send in the background if the category is on. `every`: at most one per `key` in that many seconds."""
        try:
            threading.Thread(target=self._run, daemon=True,
                             args=(category, key or category, every, (title, message), kwargs)).start()
        except Exception as exc:
            logger.error("[NTFY] %s alert not started: %s", category, type(exc).__name__)

    def repeat(self, category, title, message, stopped=lambda: False, times=REPEATS, gap=REPEAT_GAP, **kwargs):
        """Urgent alert, sent `times` times `gap` seconds apart (an iPhone sounds once per alert).
        Stops early once stopped() is true. Background, never raises. With `topic` (from alert_routes.py)
        the old category switch is not checked: the alert route already chose ntfy."""
        switched = "topic" not in kwargs
        def run():
            for n in range(1, times + 1):
                if n > 1:
                    time.sleep(gap)
                    if stopped():
                        return
                text = message if n == 1 else f"{message}\nReminder {n} of {times}."
                self._run(category, None, 0, (title, text), {"priority": URGENT, **kwargs}, switched)
        try:
            threading.Thread(target=run, daemon=True).start()
        except Exception as exc:
            logger.error("[NTFY] %s alert not started: %s", category, type(exc).__name__)

    def online(self):
        try:
            return bool(requests.get(f"{self._env()[0]}/v1/health", timeout=4).json().get("healthy"))
        except Exception:
            return False


def setup(app, path):
    """Register the routes and return the sender. app.py calls this once."""
    _state["ntfy"] = Ntfy(path)
    app.register_blueprint(bp)
    return _state["ntfy"]


@bp.before_request
def _admin_only():
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin only"}), 403


@bp.route("/api/ntfy", methods=["GET", "POST"])
def ntfy_settings():
    ntfy = _state["ntfy"]
    if request.method == "POST":
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"status": "error", "message": "Bad request"}), 400
        return jsonify({"status": "success", "switches": ntfy.save(payload)})
    configured = ntfy.configured()
    return jsonify({"status": "success", "configured": configured, "online": configured and ntfy.online(),
                    "switches": ntfy.settings()})


@bp.route("/api/ntfy/test", methods=["POST"])
def ntfy_test():
    category = (request.get_json(silent=True) or {}).get("category")
    if category not in TOPICS:
        return jsonify({"status": "error", "message": "Unknown category"}), 400
    ok, info = _state["ntfy"].send(category, f"Test: {NAMES[category]}", "This is only a test. Nothing is wrong.",
                                   tags="white_check_mark", click=TEST_LINK)
    return jsonify({"status": "success" if ok else "error", "message": info}), 200 if ok else 502
