"""Where each house alert goes: TTS (house speaker), Pushover (admin), Telegram (family chat) and ntfy.
ntfy alone can be family (the alert's own topic) or admin only (topic `admin`, read only by the admin login).

app.py calls setup() once and then route.send("low_soc", ...). send() never raises and never blocks on phones.
Earthquake and fire have no TTS box: their siren always sounds (app.py), the boxes choose phones only.
Settings: config/alert_routes.json. Alerts not saved there yet start from the old voice and ntfy switches.
"""
import json
import logging
import os
import threading
import time

from flask import Blueprint, jsonify, request, session

logger = logging.getLogger(__name__)
bp = Blueprint("alert_routes", __name__)

CHANNELS = ("tts", "pushover", "telegram", "ntfy")
ADMIN_TOPIC = "admin"
# (id, name, hint, ntfy topic, channels ticked before this feature)
GROUPS = (
    ("Solar and battery", (
        ("high_discharge", "Solar insufficient", "Battery covering the load (from 8 AM)", "solar", "tts ntfy"),
        ("low_soc", "Low battery", "25% and below", "solar", "tts ntfy"),
        ("full_charge", "Battery full", "Reached 100%", "solar", "tts ntfy"),
        ("overload_warning", "Inverter overload", "Load above 7 kW", "solar", "tts ntfy"),
        ("peak_sun", "Peak sun", "Solar above 5 kW", "solar", "tts ntfy"),
        ("sunset_alert", "Sunset", "Solar ended for the day", "solar", "tts ntfy"),
        ("inverter_alarm", "Inverter alarms", "Brownout and inverter faults", "solar", "tts pushover telegram ntfy"),
        ("inverter_temp", "Inverter overheat", "55 °C warning, 65 °C critical", "solar", "tts pushover ntfy"),
        ("battery_temp", "Battery overheat", "45 °C warning, 52 °C critical", "solar", "tts pushover ntfy"),
    )),
    ("Internet", (
        ("isp_failover", "ISP failover", "Line switched, restored or all down", "isp", "tts ntfy"),
    )),
    ("Emergency", (
        ("earthquake", "Earthquake", "The siren always sounds", "earthquake", "ntfy"),
        ("fire", "Fire and smoke", "The siren always sounds", "fire", "ntfy"),
    )),
    ("Redtop", (
        ("redtop_offline", "Redtop offline", "Not reachable for 5 minutes, and when it is back", "other", "ntfy"),
    )),
    ("System", (
        ("pi_thermal", "Orange Pi hot", "CPU above 75 °C", "other", "tts ntfy"),
        ("printer", "3D printer failure", "Obico failure detection", "other", "telegram ntfy"),
    )),
)
ALERTS = {a[0]: {"name": a[1], "hint": a[2], "topic": a[3], "was": a[4].split()} for _, items in GROUPS for a in items}
ADMIN_FIRST = {"redtop_offline"}  # starts as "Admin only"; the family has no use for it
NO_TTS = {"earthquake", "fire"}
OLD_VOICE = {"inverter_temp": None, "battery_temp": None, "earthquake": None, "fire": None, "printer": None}
_state = {"router": None}


class Router:
    def __init__(self, path, say, pushover, telegram, ntfy, old_voice=lambda key: True):
        self.path, self.say, self.pushover, self.telegram, self.ntfy = path, say, pushover, telegram, ntfy
        self.old_voice = old_voice
        self._last = {}
        self._lock = threading.Lock()

    def _start(self, alert):
        """Ticks for an alert never saved: what it did before this feature."""
        info = ALERTS[alert]
        route = {ch: ch in info["was"] for ch in CHANNELS}
        voice_key = OLD_VOICE.get(alert, alert)
        if voice_key and not self.old_voice(voice_key):
            route["tts"] = False
            if alert == "inverter_alarm":  # its old switch also held Pushover and Telegram
                route["pushover"] = route["telegram"] = False
        try:
            if not self.ntfy.settings().get(info["topic"], True):
                route["ntfy"] = False
        except Exception:
            pass
        route["admin"] = alert in ADMIN_FIRST
        if alert in NO_TTS:
            route["tts"] = False
        return route

    def settings(self):
        saved = {}
        try:
            with open(self.path, encoding="utf-8") as f:
                saved = json.load(f)
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as exc:
            logger.error("[ALERTS] Routes unreadable, using the old switches: %s", type(exc).__name__)
        if not isinstance(saved, dict):
            saved = {}
        out = {}
        for alert in ALERTS:
            route = self._start(alert)
            mine = saved.get(alert)
            if isinstance(mine, dict):
                route.update({k: v for k, v in mine.items() if k in route and isinstance(v, bool)})
            if alert in NO_TTS:
                route["tts"] = False
            out[alert] = route
        return out

    def save(self, changes):
        with self._lock:
            merged = self.settings()
            for alert, route in changes.items():
                if alert in merged and isinstance(route, dict):
                    merged[alert].update({k: v for k, v in route.items() if k in merged[alert] and isinstance(v, bool)})
                    if alert in NO_TTS:
                        merged[alert]["tts"] = False
            temp = self.path + ".tmp"
            with open(temp, "w", encoding="utf-8") as f:
                json.dump(merged, f)
            os.replace(temp, self.path)
        return merged

    def _due(self, key, every):
        if not every:
            return True
        with self._lock:
            now = time.monotonic()
            if now - self._last.get(key, -every) < every:
                return False
            self._last[key] = now
            return True

    def senders(self, alert, title, message, spoken=None, priority=3, link="", sound="pushover",
                push_priority=None, ntfy_priority=None, tags=""):
        """{name: sender() -> (ok, detail)} for the channels ticked for this alert."""
        route = self.settings()[alert]
        topic = ADMIN_TOPIC if route["admin"] else ALERTS[alert]["topic"]
        out = {}
        if route["tts"] and spoken:
            out["Voice"] = lambda: (self.say(spoken), (True, "Sent"))[1]
        if route["pushover"]:
            pp = push_priority if push_priority is not None else (1 if priority >= 5 else 0)
            out["Pushover"] = lambda: self.pushover(title, message, priority=pp, sound=sound)
        if route["telegram"]:
            out["Telegram"] = lambda: self.telegram(title, message, link=(link, "Open panel") if link else None)
        if route["ntfy"] and self.ntfy.configured():
            np = ntfy_priority if ntfy_priority is not None else priority
            out["ntfy"] = lambda: self.ntfy.send(ALERTS[alert]["topic"], title, message, priority=np, tags=tags,
                                                 click=link, topic=topic)
        return out

    def send(self, alert, title, message, spoken=None, key=None, every=0, phones=True, repeat_until=None, **kw):
        """Speak now (if ticked) and send to phones in the background. `every`: phones at most once per `key`
        in that many seconds. `repeat_until`: urgent ntfy repeats until it returns True. Never raises."""
        try:
            route = self.settings()[alert]
            senders = self.senders(alert, title, message, spoken=spoken, **kw)
            voice = senders.pop("Voice", None)
            if voice:
                voice()
            if not phones or not (senders or route["ntfy"]) or not self._due(key or alert, every):
                return
            if repeat_until and route["ntfy"]:
                senders.pop("ntfy", None)
                self.ntfy.repeat(ALERTS[alert]["topic"], title, message, stopped=repeat_until,
                                 tags=kw.get("tags", ""), click=kw.get("link", ""),
                                 topic=ADMIN_TOPIC if route["admin"] else ALERTS[alert]["topic"])
            if senders:
                threading.Thread(target=_run_all, args=(alert, senders), daemon=True).start()
        except Exception as exc:
            logger.error("[ALERTS] %s not sent: %s", alert, type(exc).__name__)


def _run_all(alert, senders):
    for name, sender in senders.items():
        try:
            ok, info = sender()
            if not ok:
                logger.error("[ALERTS] %s via %s: %s", alert, name, info)
        except Exception as exc:
            logger.error("[ALERTS] %s via %s failed: %s", alert, name, type(exc).__name__)


def setup(app, path, **senders):
    """Register the routes and return the Router. app.py calls this once."""
    _state["router"] = Router(path, **senders)
    app.register_blueprint(bp)
    return _state["router"]


@bp.before_request
def _admin_only():
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin only"}), 403


@bp.route("/api/alert_routes", methods=["GET", "POST"])
def alert_routes():
    router = _state["router"]
    if request.method == "POST":
        payload = request.get_json(silent=True)
        if not isinstance(payload, dict):
            return jsonify({"status": "error", "message": "Bad request"}), 400
        return jsonify({"status": "success", "routes": router.save(payload)})
    groups = [{"name": g, "alerts": [{"id": a[0], "name": a[1], "hint": a[2], "tts": a[0] not in NO_TTS}
                                     for a in items]} for g, items in GROUPS]
    return jsonify({"status": "success", "groups": groups, "routes": router.settings()})


@bp.route("/api/alert_routes/test", methods=["POST"])
def alert_routes_test():
    alert = (request.get_json(silent=True) or {}).get("alert")
    if alert not in ALERTS:
        return jsonify({"status": "error", "message": "Unknown alert"}), 400
    name = ALERTS[alert]["name"]
    senders = _state["router"].senders(alert, f"Test: {name}", "This is only a test. Nothing is wrong.",
                                       spoken=f"Test. {name} alert.", tags="white_check_mark",
                                       link="https://opi.rmdonesa.com/#alerts-tab")
    if not senders:
        return jsonify({"status": "error", "message": "No channel is ticked"}), 400
    results = {}
    for name_, sender in senders.items():
        try:
            ok, info = sender()
        except Exception as exc:
            ok, info = False, type(exc).__name__
        results[name_] = "Sent" if ok else info
    ok = all(v == "Sent" for v in results.values())
    return jsonify({"status": "success" if ok else "error", "results": results}), 200 if ok else 502
