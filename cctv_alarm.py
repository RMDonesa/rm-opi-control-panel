"""CCTV person/motion alarm manager with per-camera schedules and multi-channel alerts."""

import collections
import copy
import datetime
import json
import logging
import os
import threading
import time

import cctv_cameras
import cctv_clients
import tts_engine

logger = logging.getLogger(__name__)

VALID_MODES = ("disarmed", "schedule", "armed")
VALID_FILTERS = ("human", "all")
VALID_CAM_FILTERS = ("default", "human", "all")
VALID_METHODS = ("tts", "pushover", "telegram", "ntfy")
ALL_CAMERAS = "all"
MAX_SCHEDULES = 40

DEFAULT_SCHEDULES = [
    {"camera": ALL_CAMERAS, "start": "22:00", "end": "06:00", "methods": ["tts"]},
]

DEFAULT_CONFIG = {
    "mode": "disarmed",
    "schedules": DEFAULT_SCHEDULES,
    "manual_methods": ["tts"],
    "cooldown_sec": 30,
    "filter_mode": "human",
    "tts_voice": "",
    "tts_template": "Alert! {event} detected at {camera}.",
    "bypass_mute": True,
}


def _base_config() -> dict:
    """Defaults plus today's cameras at home, in display order. Remote ones never reach the alarm."""
    return {**copy.deepcopy(DEFAULT_CONFIG), "cameras": cctv_cameras.home_cameras()}


def _parse_hhmm(value: str, fallback: str) -> datetime.time:
    for candidate in (value, fallback):
        try:
            return datetime.datetime.strptime(str(candidate).strip(), "%H:%M").time()
        except Exception:
            continue
    return datetime.time(22, 0)


def _valid_hhmm(value, fallback: str) -> str:
    val = str(value or "").strip()
    if len(val) == 5:
        try:
            datetime.datetime.strptime(val, "%H:%M")
            return val
        except ValueError:
            pass
    return fallback


def _normalize_methods(raw_methods, default=None) -> list:
    if raw_methods is None:
        return list(default) if default is not None else []
    if isinstance(raw_methods, str):
        raw_methods = [raw_methods]
    if not isinstance(raw_methods, (list, tuple, set)):
        return list(default) if default is not None else []
    picked = {str(m).strip().lower() for m in raw_methods}
    return [m for m in VALID_METHODS if m in picked]


def is_time_in_window(cur: datetime.time, start: str, end: str) -> bool:
    start_t = _parse_hhmm(start, "22:00")
    end_t = _parse_hhmm(end, "06:00")
    if start_t == end_t:
        return True
    return (start_t <= cur < end_t) if start_t < end_t else (cur >= start_t or cur < end_t)


def _effective_schedules(cfg: dict) -> list:
    if isinstance(cfg.get("schedules"), list):
        return cfg["schedules"]
    if "schedule_start" in cfg or "schedule_end" in cfg:
        methods = ["tts"] + (["pushover"] if cfg.get("pushover_enabled") else [])
        return [{
            "camera": ALL_CAMERAS,
            "start": _valid_hhmm(cfg.get("schedule_start"), "22:00"),
            "end": _valid_hhmm(cfg.get("schedule_end"), "06:00"),
            "methods": methods,
        }]
    return []


def get_active_methods(cfg: dict, cam_id: str, now: datetime.datetime = None) -> list:
    """Return ordered alarm methods currently active for `cam_id` at `now`."""
    if not isinstance(cfg, dict):
        return []
    mode = cfg.get("mode", "disarmed")
    if mode == "disarmed":
        return []
    if mode == "armed":
        if "manual_methods" in cfg:
            return _normalize_methods(cfg.get("manual_methods"))
        return ["tts"] + (["pushover"] if cfg.get("pushover_enabled") else [])
    if mode != "schedule":
        return []
    cur = (now or datetime.datetime.now()).time()
    matched = set()
    for row in _effective_schedules(cfg):
        if not isinstance(row, dict):
            continue
        target = row.get("camera", ALL_CAMERAS)
        if target not in (ALL_CAMERAS, cam_id):
            continue
        if is_time_in_window(cur, row.get("start", "22:00"), row.get("end", "06:00")):
            matched.update(_normalize_methods(row.get("methods")))
    return [m for m in VALID_METHODS if m in matched]


def is_armed_now(cfg: dict, now: datetime.datetime = None, cam_id: str = None) -> bool:
    """Return True if `cam_id` (or any enabled camera when None) is armed at `now`."""
    if not isinstance(cfg, dict):
        return False
    if cam_id is not None:
        return bool(get_active_methods(cfg, cam_id, now=now))
    mode = cfg.get("mode", "disarmed")
    if mode == "disarmed":
        return False
    cams = cfg.get("cameras")
    if isinstance(cams, dict) and cams:
        enabled_ids = [cid for cid, c in cams.items() if isinstance(c, dict) and c.get("enabled", True)]
        return any(get_active_methods(cfg, cid, now=now) for cid in enabled_ids)
    if mode == "armed":
        return bool(get_active_methods(cfg, ALL_CAMERAS, now=now))
    cur = (now or datetime.datetime.now()).time()
    return any(
        bool(_normalize_methods(row.get("methods")))
        and is_time_in_window(cur, row.get("start", "22:00"), row.get("end", "06:00"))
        for row in _effective_schedules(cfg)
        if isinstance(row, dict)
    )


def format_announcement(template: str, cam_name: str, kind: str) -> str:
    """Render the alert announcement text safely."""
    event_word = "Person" if kind == "human" else "Motion"
    tpl = (template or DEFAULT_CONFIG["tts_template"]).strip() or DEFAULT_CONFIG["tts_template"]
    return tpl.replace("{camera}", cam_name).replace("{event}", event_word)


def effective_camera_filter(cfg: dict, cam: dict) -> str:
    """Resolve effective filter ('human' or 'all') for a camera."""
    cam_f = (cam or {}).get("filter_mode", "default")
    if cam_f in VALID_FILTERS:
        return cam_f
    g = (cfg or {}).get("filter_mode", "human")
    return g if g in VALID_FILTERS else "human"


def build_cache_phrases(cfg: dict) -> list:
    """Return deduplicated TTS phrases to pre-cache for all enabled cameras."""
    if not isinstance(cfg, dict):
        return []
    tpl = cfg.get("tts_template") or DEFAULT_CONFIG["tts_template"]
    phrases, seen = [], set()
    for cam in (cfg.get("cameras") or {}).values():
        if not isinstance(cam, dict) or not cam.get("enabled", True):
            continue
        name = cam.get("name") or ""
        if not name:
            continue
        kinds = ("human", "motion") if effective_camera_filter(cfg, cam) == "all" else ("human",)
        for kind in kinds:
            text = format_announcement(tpl, name, kind)
            if text not in seen:
                seen.add(text)
                phrases.append(text)
    return phrases


def _normalize_schedules(raw: dict) -> list:
    if isinstance(raw.get("schedules"), list):
        rows = []
        valid_cams = {ALL_CAMERAS, *cctv_cameras.home_cameras()}
        for item in raw["schedules"][:MAX_SCHEDULES]:
            if not isinstance(item, dict):
                continue
            cam = str(item.get("camera") or ALL_CAMERAS).strip()
            if cam not in valid_cams:
                continue
            rows.append({
                "camera": cam,
                "start": _valid_hhmm(item.get("start"), "22:00"),
                "end": _valid_hhmm(item.get("end"), "06:00"),
                "methods": _normalize_methods(item.get("methods")),
            })
        return rows
    # Legacy single-window config migration
    legacy_methods = ["tts"] + (["pushover"] if raw.get("pushover_enabled") else [])
    return [{
        "camera": ALL_CAMERAS,
        "start": _valid_hhmm(raw.get("schedule_start"), "22:00"),
        "end": _valid_hhmm(raw.get("schedule_end"), "06:00"),
        "methods": legacy_methods,
    }]


def _normalize_config(raw: dict) -> dict:
    cfg = _base_config()
    if not isinstance(raw, dict):
        return cfg
    if raw.get("mode") in VALID_MODES:
        cfg["mode"] = raw["mode"]
    cfg["schedules"] = _normalize_schedules(raw)
    if "manual_methods" in raw:
        cfg["manual_methods"] = _normalize_methods(raw.get("manual_methods"))
    else:
        cfg["manual_methods"] = ["tts"] + (["pushover"] if raw.get("pushover_enabled") else [])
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

    raw_cams = raw.get("cameras") if isinstance(raw.get("cameras"), dict) else {}
    for cid, base in cfg["cameras"].items():
        override = raw_cams.get(cid)
        if isinstance(override, dict):
            base["name"] = str(override.get("name") or base["name"]).strip()[:40] or base["name"]
            base["enabled"] = bool(override.get("enabled", base["enabled"]))
            cf = str(override.get("filter_mode") or "default").strip().lower()
            base["filter_mode"] = cf if cf in VALID_CAM_FILTERS else "default"
    return cfg


class CctvAlarmManager:
    """Coordinates per-camera alarm listener threads and multi-channel alerts."""

    def __init__(self, config_path: str, say_fn, pushover_fn=None, telegram_fn=None,
                 channels_status_fn=None, async_dispatch: bool = False, prewarm_fn=None, ntfy_fn=None,
                 clip_fn=None):
        self.config_path = config_path
        self._say_fn = say_fn
        self._pushover_fn = pushover_fn
        self._telegram_fn = telegram_fn
        self._ntfy_fn = ntfy_fn
        self._channels_status_fn = channels_status_fn
        self._async_dispatch = async_dispatch
        self._prewarm_fn = prewarm_fn
        self._clip_fn = clip_fn  # non-blocking: starts a NAS video clip (cctv_clip.ClipRecorder.request)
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
        return _base_config()

    def _save_config_locked(self):
        os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
        tmp = f"{self.config_path}.tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self._config, fh, indent=2)
        os.replace(tmp, self.config_path)

    def prewarm_voice_cache(self):
        """Pre-warm TTS disk cache for enabled cameras in the configured voice."""
        if not self._prewarm_fn:
            return
        with self._lock:
            cfg = copy.deepcopy(self._config)
        phrases = build_cache_phrases(cfg)
        if phrases:
            try:
                self._prewarm_fn(phrases, cfg.get("tts_voice") or None)
            except Exception as exc:
                logger.warning("[CCTV-ALARM] Voice cache prewarm skipped: %s", exc)

    def start(self):
        should_prewarm = False
        with self._lock:
            if not self._started:
                self._started = True
                self._sync_workers_locked()
                should_prewarm = True
        if should_prewarm:
            self.prewarm_voice_cache()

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
            wanted = cam["enabled"] and cctv_cameras.in_use(cid)
            if wanted and cid not in self._workers:
                stop_ev = threading.Event()
                t = threading.Thread(
                    target=self._camera_loop, args=(cid, cam["ip"], cam["type"], stop_ev),
                    name=f"CctvAlarm-{cid}", daemon=True,
                )
                self._workers[cid] = (stop_ev, t)
                self._set_cam_status(cid, "connecting", "Connecting...")
                t.start()
            elif not wanted and cid in self._workers:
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
            if not cam or not cam.get("enabled") or not cctv_cameras.in_use(cam_id):
                return "disabled"
            cam_name = cam["name"]
            self._cam_status.setdefault(cam_id, {}).update({"last_event_ts": ts, "last_event_kind": kind})
            methods = get_active_methods(cfg, cam_id, now=now)
            if not methods:
                action = "disarmed"
            elif effective_camera_filter(cfg, cam) == "human" and kind != "human":
                action = "filtered"
            elif ts - self._last_fire_ts.get(cam_id, 0.0) < cfg["cooldown_sec"]:
                action = "cooldown"
            else:
                self._last_fire_ts[cam_id] = ts
                action = "alarmed"
            self._recent_events.appendleft({
                "ts": ts, "time_str": (now or datetime.datetime.now()).strftime("%H:%M:%S"),
                "cam_id": cam_id, "cam_name": cam_name, "kind": kind, "raw_event": raw_event,
                "action": action, "methods": methods if action == "alarmed" else [],
            })
        if action == "alarmed":
            self._fire_alarm(cfg, cam_id, cam_name, kind, methods)
        return action

    def _dispatch_remote(self, cam_id: str, text: str, methods: list):
        if "pushover" in methods and self._pushover_fn:
            try:
                self._pushover_fn("CCTV Alert", text, priority=1)
            except Exception as exc:
                logger.error("[CCTV-ALARM] Pushover trigger failed: %s", exc)
        if "telegram" in methods and self._telegram_fn:
            try:
                self._telegram_fn("CCTV Alert", text, cam_id=cam_id)
            except Exception as exc:
                logger.error("[CCTV-ALARM] Telegram trigger failed: %s", exc)
        if "ntfy" in methods and self._ntfy_fn:
            try:
                self._ntfy_fn("CCTV Alert", text, cam_id=cam_id)
            except Exception as exc:
                logger.error("[CCTV-ALARM] ntfy trigger failed: %s", exc)

    def _fire_alarm(self, cfg: dict, cam_id: str, cam_name: str, kind: str, methods: list):
        text = format_announcement(cfg["tts_template"], cam_name, kind)
        logger.warning("[CCTV-ALARM] Triggered (%s / %s -> %s): %s", cam_name, kind, ",".join(methods), text)
        if "tts" in methods:
            try:
                self._say_fn(text, use_tts_volume=bool(cfg.get("bypass_mute", True)), voice=cfg.get("tts_voice") or None)
            except Exception as exc:
                logger.error("[CCTV-ALARM] TTS trigger failed: %s", exc)
        remote = [m for m in methods if m in ("pushover", "telegram", "ntfy")]
        if remote:
            if self._async_dispatch:
                threading.Thread(
                    target=self._dispatch_remote, args=(cam_id, text, remote),
                    name=f"CctvNotify-{cam_id}", daemon=True,
                ).start()
            else:
                self._dispatch_remote(cam_id, text, remote)
        if self._clip_fn:
            try:
                self._clip_fn(cam_id, kind, telegram="telegram" in methods, caption=f"🎥 {text}")
            except Exception as exc:
                logger.error("[CCTV-ALARM] Clip start failed: %s", exc)

    def set_mode(self, mode: str) -> dict:
        if mode not in VALID_MODES:
            raise ValueError("Invalid mode")
        with self._lock:
            self._config["mode"] = mode
            self._save_config_locked()
        return self.get_status()

    def reload_cameras(self):
        """After a camera was added, removed or moved: same settings, new list, workers in step."""
        with self._lock:
            old = self._config["cameras"]
            self._config = _normalize_config(copy.deepcopy(self._config))
            new = self._config["cameras"]
            for cid in [c for c in old if c not in new]:
                stop_ev, _ = self._workers.pop(cid, (None, None))
                if stop_ev:
                    stop_ev.set()
                self._cam_status.pop(cid, None)
            self._save_config_locked()
            self._sync_workers_locked()
        self.prewarm_voice_cache()

    def update_config(self, patch: dict) -> dict:
        need_prewarm = False
        with self._lock:
            prev_key = (
                self._config.get("tts_voice"),
                self._config.get("tts_template"),
                self._config.get("filter_mode"),
                tuple((cid, c.get("name"), c.get("enabled"), c.get("filter_mode")) for cid, c in sorted(self._config.get("cameras", {}).items())),
            )
            merged = copy.deepcopy(self._config)
            for k in ("mode", "schedules", "manual_methods", "cooldown_sec",
                      "filter_mode", "tts_voice", "tts_template", "bypass_mute"):
                if k in patch:
                    merged[k] = patch[k]
            if isinstance(patch.get("cameras"), dict):
                for cid, cpatch in patch["cameras"].items():
                    if cid in merged["cameras"] and isinstance(cpatch, dict):
                        merged["cameras"][cid].update(cpatch)
            self._config = _normalize_config(merged)
            self._save_config_locked()
            self._sync_workers_locked()
            new_key = (
                self._config.get("tts_voice"),
                self._config.get("tts_template"),
                self._config.get("filter_mode"),
                tuple((cid, c.get("name"), c.get("enabled"), c.get("filter_mode")) for cid, c in sorted(self._config.get("cameras", {}).items())),
            )
            need_prewarm = (new_key != prev_key)
        if need_prewarm:
            self.prewarm_voice_cache()
        return self.get_status()

    def trigger_test(self, cam_id: str = None, method: str = "tts",
                     voice_override: str = None, template_override: str = None) -> str:
        method = str(method or "tts").strip().lower()
        if method not in VALID_METHODS:
            raise ValueError("Invalid alarm method")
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

        if method == "tts":
            self._say_fn(text, use_tts_volume=True, voice=cfg["tts_voice"] or None)
        elif method == "pushover":
            if not self._pushover_fn:
                raise RuntimeError("Pushover is not configured")
            res = self._pushover_fn("CCTV Alert (Test)", text, priority=1)
            if isinstance(res, tuple) and not res[0]:
                raise RuntimeError(res[1] or "Pushover delivery failed")
        elif method == "telegram":
            if not self._telegram_fn:
                raise RuntimeError("Telegram is not configured")
            res = self._telegram_fn("CCTV Alert (Test)", text, cam_id=cid)
            if isinstance(res, tuple) and not res[0]:
                raise RuntimeError(res[1] or "Telegram delivery failed")
        elif method == "ntfy":
            if not self._ntfy_fn:
                raise RuntimeError("ntfy is not configured")
            res = self._ntfy_fn("CCTV Alert (Test)", text, cam_id=cid)
            if isinstance(res, tuple) and not res[0]:
                raise RuntimeError(res[1] or "ntfy delivery failed")

        with self._lock:
            self._recent_events.appendleft({
                "ts": time.time(), "time_str": datetime.datetime.now().strftime("%H:%M:%S"),
                "cam_id": cid, "cam_name": cam_name, "kind": "human", "raw_event": f"ManualTest:{method}",
                "action": "test", "methods": [method],
            })
        return text

    def get_status(self) -> dict:
        now = datetime.datetime.now()
        with self._lock:
            cfg = copy.deepcopy(self._config)
            cams = {}
            armed_cameras = []
            for cid, cam in cfg["cameras"].items():
                away = not cctv_cameras.in_use(cid)  # the Tapo, at the 3D printer
                active = get_active_methods(cfg, cid, now=now) if cam.get("enabled") and not away else []
                if active:
                    armed_cameras.append(cid)
                cams[cid] = {
                    **cam, "id": cid,
                    **self._cam_status.get(cid, {"state": "connecting", "message": ""}),
                    **({"state": "disabled", "message": "At the 3D printer"} if away else {}),
                    "away": away,
                    "active_methods": active,
                    "armed_now": bool(active),
                }
            channels = (
                self._channels_status_fn()
                if self._channels_status_fn
                else {"tts": True, "pushover": bool(self._pushover_fn), "telegram": bool(self._telegram_fn),
                      "ntfy": bool(self._ntfy_fn)}
            )
            return {
                **cfg,
                "armed_now": bool(armed_cameras),
                "armed_cameras": armed_cameras,
                "cameras": cams,
                "camera_order": list(cams),  # JSON objects arrive sorted by key
                "channels": channels,
                "voices": tts_engine.TTS_VOICES,
                "recent_events": list(self._recent_events),
                "server_time": now.strftime("%H:%M:%S"),
            }


def status_for_role(status: dict, is_admin: bool) -> dict:
    """Return full alarm status for admins, or bar-only summary for members."""
    if is_admin:
        return {**status, "is_admin": True}
    cams = {
        cid: {
            "id": cam.get("id", cid),
            "name": cam.get("name", cid),
            "enabled": bool(cam.get("enabled")) and not cam.get("away"),
            "state": cam.get("state", "connecting"),
            "armed_now": bool(cam.get("armed_now")),
        }
        for cid, cam in (status.get("cameras") or {}).items()
    }
    return {
        "mode": status.get("mode", "disarmed"),
        "armed_now": bool(status.get("armed_now")),
        "armed_cameras": list(status.get("armed_cameras") or []),
        "schedule_count": len(status.get("schedules") or []),
        "cameras": cams,
        "camera_order": list(status.get("camera_order") or cams),
        "server_time": status.get("server_time", ""),
        "is_admin": False,
    }
