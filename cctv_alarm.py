"""CCTV person/motion alarm manager with Arm/Disarm, schedules, and Pi speaker TTS."""

import collections
import copy
import datetime
import json
import logging
import os
import threading
import time

import cctv_clients
import tts_engine

logger = logging.getLogger(__name__)

VALID_MODES = ("disarmed", "schedule", "armed")
VALID_FILTERS = ("human", "all")

DEFAULT_CAMERAS = {
    "cam_49": {"name": "Camera 49", "ip": "10.0.100.49", "type": "icsee", "enabled": True},
    "cam_54": {"name": "Camera 54", "ip": "10.0.100.54", "type": "icsee", "enabled": True},
    "cam_79": {"name": "Camera 79", "ip": "10.0.100.79", "type": "icsee", "enabled": True},
    "cam_91": {"name": "Camera 91", "ip": "10.0.100.91", "type": "tapo", "enabled": True},
}

DEFAULT_CONFIG = {
    "mode": "disarmed",
    "schedule_start": "22:00",
    "schedule_end": "06:00",
    "cooldown_sec": 30,
    "filter_mode": "human",
    "tts_voice": "",
    "tts_template": "Alert! {event} detected at {camera}.",
    "bypass_mute": True,
    "pushover_enabled": False,
    "cameras": DEFAULT_CAMERAS,
}


def _parse_hhmm(value: str, fallback: str) -> datetime.time:
    for candidate in (value, fallback):
        try:
            return datetime.datetime.strptime(str(candidate).strip(), "%H:%M").time()
        except Exception:
            continue
    return datetime.time(22, 0)


def is_armed_now(cfg: dict, now: datetime.datetime = None) -> bool:
    """Return True if the CCTV alarm should trigger at `now`."""
    mode = (cfg or {}).get("mode", "disarmed")
    if mode == "armed":
        return True
    if mode != "schedule":
        return False
    cur = (now or datetime.datetime.now()).time()
    start_t = _parse_hhmm(cfg.get("schedule_start", "22:00"), "22:00")
    end_t = _parse_hhmm(cfg.get("schedule_end", "06:00"), "06:00")
    if start_t == end_t:
        return True
    return (start_t <= cur < end_t) if start_t < end_t else (cur >= start_t or cur < end_t)


def format_announcement(template: str, cam_name: str, kind: str) -> str:
    """Render the TTS announcement text safely."""
    event_word = "Person" if kind == "human" else "Motion"
    tpl = (template or DEFAULT_CONFIG["tts_template"]).strip() or DEFAULT_CONFIG["tts_template"]
    return tpl.replace("{camera}", cam_name).replace("{event}", event_word)


def _normalize_config(raw: dict) -> dict:
    cfg = copy.deepcopy(DEFAULT_CONFIG)
    if not isinstance(raw, dict):
        return cfg
    if raw.get("mode") in VALID_MODES:
        cfg["mode"] = raw["mode"]
    for key in ("schedule_start", "schedule_end"):
        val = str(raw.get(key) or "").strip()
        if len(val) == 5:
            try:
                datetime.datetime.strptime(val, "%H:%M")
                cfg[key] = val
            except ValueError:
                pass
    try:
        cfg["cooldown_sec"] = max(5, min(600, int(raw.get("cooldown_sec", cfg["cooldown_sec"]))))
    except (TypeError, ValueError):
        pass
    if raw.get("filter_mode") in VALID_FILTERS:
        cfg["filter_mode"] = raw["filter_mode"]
    voice = str(raw.get("tts_voice") or "").strip()
    cfg["tts_voice"] = voice if voice in tts_engine.ALLOWED_VOICES else ""
    tpl = str(raw.get("tts_template") or "").strip()
    if tpl:
        cfg["tts_template"] = tpl[:180]
    cfg["bypass_mute"] = bool(raw.get("bypass_mute", True))
    cfg["pushover_enabled"] = bool(raw.get("pushover_enabled", False))

    raw_cams = raw.get("cameras") if isinstance(raw.get("cameras"), dict) else {}
    for cid, base in cfg["cameras"].items():
        override = raw_cams.get(cid)
        if isinstance(override, dict):
            base["name"] = str(override.get("name") or base["name"]).strip()[:40] or base["name"]
            base["enabled"] = bool(override.get("enabled", base["enabled"]))
    return cfg


class CctvAlarmManager:
    """Coordinates per-camera alarm listener threads and Pi speaker announcements."""

    def __init__(self, config_path: str, say_fn, pushover_fn=None):
        self.config_path = config_path
        self._say_fn, self._pushover_fn = say_fn, pushover_fn
        self._lock = threading.RLock()
        self._config = self._load_config()
        self._cam_status, self._last_fire_ts, self._workers = {}, {}, {}
        self._recent_events = collections.deque(maxlen=25)
        self._started = False
        for cid, cam in self._config["cameras"].items():
            self._cam_status[cid] = {
                "state": "disabled" if not cam["enabled"] else "connecting",
                "message": "Disabled" if not cam["enabled"] else "Waiting to start",
                "updated_at": time.time(), "last_event_ts": None, "last_event_kind": None,
            }

    def _load_config(self) -> dict:
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as fh:
                    return _normalize_config(json.load(fh))
            except Exception as exc:
                logger.warning("[CCTV-ALARM] Failed reading %s: %s", self.config_path, exc)
        return copy.deepcopy(DEFAULT_CONFIG)

    def _save_config_locked(self):
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        tmp = f"{self.config_path}.tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self._config, fh, indent=2)
        os.replace(tmp, self.config_path)

    def start(self):
        with self._lock:
            if not self._started:
                self._started = True
                self._sync_workers_locked()

    def stop(self):
        with self._lock:
            self._started = False
            for stop_ev, _ in self._workers.values():
                stop_ev.set()
            self._workers.clear()

    def _sync_workers_locked(self):
        if not self._started:
            return
        for cid, cam in self._config["cameras"].items():
            if cam["enabled"] and cid not in self._workers:
                stop_ev = threading.Event()
                t = threading.Thread(
                    target=self._camera_loop, args=(cid, cam["ip"], cam["type"], stop_ev),
                    name=f"CctvAlarm-{cid}", daemon=True,
                )
                self._workers[cid] = (stop_ev, t)
                self._set_cam_status(cid, "connecting", "Connecting...")
                t.start()
            elif not cam["enabled"] and cid in self._workers:
                stop_ev, _ = self._workers.pop(cid)
                stop_ev.set()
                self._set_cam_status(cid, "disabled", "Disabled")

    def _set_cam_status(self, cam_id: str, state: str, message: str):
        with self._lock:
            entry = self._cam_status.setdefault(cam_id, {})
            entry.update({"state": state, "message": message, "updated_at": time.time()})

    def _camera_loop(self, cam_id: str, ip: str, cam_type: str, stop_event: threading.Event):
        while not stop_event.is_set():
            user, password, is_hashed = cctv_clients.resolve_camera_creds(cam_id, cam_type)
            if not user or not password:
                self._set_cam_status(cam_id, "error", "Missing camera credentials")
                stop_event.wait(60.0)
                continue
            try:
                self._set_cam_status(cam_id, "connecting", "Connecting...")
                on_st = lambda st, msg: self._set_cam_status(cam_id, st, msg)
                on_ev = lambda kind, raw: self.handle_camera_event(cam_id, kind, raw)
                if cam_type == "tapo":
                    backoff = cctv_clients.run_onvif_session(ip, user, password, stop_event, on_st, on_ev)
                else:
                    backoff = cctv_clients.run_dvrip_session(ip, user, password, is_hashed, stop_event, on_st, on_ev)
            except Exception as exc:
                self._set_cam_status(cam_id, "error", f"Disconnected: {str(exc)[:60]}")
                backoff = 20.0
            stop_event.wait(max(3.0, backoff))

    def handle_camera_event(self, cam_id: str, kind: str, raw_event: str, now: datetime.datetime = None) -> str:
        """Process one incoming detection event and return the resulting action."""
        ts = time.time()
        with self._lock:
            cfg = copy.deepcopy(self._config)
            cam = cfg["cameras"].get(cam_id)
            if not cam or not cam.get("enabled"):
                return "disabled"
            cam_name = cam["name"]
            self._cam_status.setdefault(cam_id, {}).update({"last_event_ts": ts, "last_event_kind": kind})
            if not is_armed_now(cfg, now=now):
                action = "disarmed"
            elif cfg["filter_mode"] == "human" and kind != "human":
                action = "filtered"
            elif ts - self._last_fire_ts.get(cam_id, 0.0) < cfg["cooldown_sec"]:
                action = "cooldown"
            else:
                self._last_fire_ts[cam_id] = ts
                action = "alarmed"
            self._recent_events.appendleft({
                "ts": ts, "time_str": (now or datetime.datetime.now()).strftime("%H:%M:%S"),
                "cam_id": cam_id, "cam_name": cam_name, "kind": kind, "raw_event": raw_event, "action": action,
            })
        if action == "alarmed":
            self._fire_alarm(cfg, cam_name, kind)
        return action

    def _fire_alarm(self, cfg: dict, cam_name: str, kind: str):
        text = format_announcement(cfg["tts_template"], cam_name, kind)
        logger.warning("[CCTV-ALARM] Triggered (%s / %s): %s", cam_name, kind, text)
        try:
            self._say_fn(text, use_tts_volume=bool(cfg.get("bypass_mute", True)), voice=cfg.get("tts_voice") or None)
        except Exception as exc:
            logger.error("[CCTV-ALARM] TTS trigger failed: %s", exc)
        if cfg.get("pushover_enabled") and self._pushover_fn:
            try:
                self._pushover_fn("CCTV Alert", text, priority=1)
            except Exception as exc:
                logger.error("[CCTV-ALARM] Pushover trigger failed: %s", exc)

    def set_mode(self, mode: str) -> dict:
        if mode not in VALID_MODES:
            raise ValueError("Invalid mode")
        with self._lock:
            self._config["mode"] = mode
            self._save_config_locked()
        return self.get_status()

    def update_config(self, patch: dict) -> dict:
        with self._lock:
            merged = copy.deepcopy(self._config)
            for k in ("mode", "schedule_start", "schedule_end", "cooldown_sec",
                      "filter_mode", "tts_voice", "tts_template", "bypass_mute", "pushover_enabled"):
                if k in patch:
                    merged[k] = patch[k]
            if isinstance(patch.get("cameras"), dict):
                for cid, cpatch in patch["cameras"].items():
                    if cid in merged["cameras"] and isinstance(cpatch, dict):
                        merged["cameras"][cid].update(cpatch)
            self._config = _normalize_config(merged)
            self._save_config_locked()
            self._sync_workers_locked()
        return self.get_status()

    def trigger_test(self, cam_id: str = None, voice_override: str = None, template_override: str = None) -> str:
        with self._lock:
            cfg = copy.deepcopy(self._config)
        cid = cam_id if cam_id in cfg["cameras"] else "cam_49"
        cam_name = cfg["cameras"][cid]["name"]
        if voice_override is not None:
            v = str(voice_override).strip()
            cfg["tts_voice"] = v if v in tts_engine.ALLOWED_VOICES else ""
        if template_override:
            cfg["tts_template"] = str(template_override).strip()[:180]
        text = format_announcement(cfg["tts_template"], cam_name, "human")
        self._say_fn(text, use_tts_volume=True, voice=cfg["tts_voice"] or None)
        with self._lock:
            self._recent_events.appendleft({
                "ts": time.time(), "time_str": datetime.datetime.now().strftime("%H:%M:%S"),
                "cam_id": cid, "cam_name": cam_name, "kind": "human", "raw_event": "ManualTest", "action": "test",
            })
        return text

    def get_status(self) -> dict:
        with self._lock:
            cfg = copy.deepcopy(self._config)
            cams = {
                cid: {**cam, "id": cid, **self._cam_status.get(cid, {"state": "connecting", "message": ""})}
                for cid, cam in cfg["cameras"].items()
            }
            return {
                **cfg,
                "armed_now": is_armed_now(cfg),
                "cameras": cams,
                "voices": tts_engine.TTS_VOICES,
                "recent_events": list(self._recent_events),
                "server_time": datetime.datetime.now().strftime("%H:%M:%S"),
            }
