"""Saved "home" position for PTZ cameras, with auto-return.

Members may send a camera home; only an admin may save or clear the home.
An admin saves the current view as camera preset HOME_PRESET (stored in the
camera itself). A background loop sends every camera with a saved home back to
it once nobody has moved it from the dashboard for idle_secs() (Settings → Camera
alarm, default 5 min), and again every idle_secs() after that, so moves from the iCSee app or auto-tracking are undone too.
Going to a preset the camera is already at does nothing visible.
iCSee (DVRIP) cameras only; tested on cam_49/54/79.
"""

import json
import logging
import os
import threading
import time

from flask import Blueprint, jsonify, request, session

import cctv_clients
import cctv_ptz

logger = logging.getLogger(__name__)
bp = Blueprint("cctv_ptz_home", __name__)

HOME_PRESET = 10      # preset slot used for "home" (kept away from slot 1, which people use in the iCSee app)
DEFAULT_IDLE_MIN = 5  # return home after this long without a dashboard move
MIN_IDLE_MIN, MAX_IDLE_MIN = 1, 120
CHECK_SECS = 30       # how often the loop looks

_state = {"get_cameras": lambda: {}, "path": None, "idle_min": DEFAULT_IDLE_MIN}
_homes = {}           # cam_id -> saved_at (only these auto-return)
_last = {}            # cam_id -> last dashboard move or home trip
_guard = threading.Lock()


def _load():
    try:
        with open(_state["path"]) as fh:
            data = json.load(fh)
        return {str(k): float(v) for k, v in data.items()} if isinstance(data, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def _write_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(data, fh)
    os.replace(tmp, path)


def _save():
    if _state["path"]:
        _write_json(_state["path"], _homes)


def _settings_path():
    """Settings live next to the homes file: data/cctv_ptz_settings.json."""
    return os.path.join(os.path.dirname(_state["path"]), "cctv_ptz_settings.json")


def _valid_minutes(value):
    """Whole minutes in range, else None."""
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value if MIN_IDLE_MIN <= value <= MAX_IDLE_MIN else None


def _load_idle_min():
    try:
        with open(_settings_path()) as fh:
            return _valid_minutes(json.load(fh).get("idle_minutes")) or DEFAULT_IDLE_MIN
    except (OSError, ValueError, AttributeError):
        return DEFAULT_IDLE_MIN


def idle_minutes():
    return _state["idle_min"]


def idle_secs():
    return _state["idle_min"] * 60


def note_move(cam_id):
    """Called by cctv_ptz after every joystick nudge: restarts the idle timer."""
    _last[cam_id] = time.time()


def home_ids():
    return list(_homes)


def run_preset(cam_id, cam, command):
    """command is "SetPreset" or "GotoPreset" on slot HOME_PRESET."""
    if cam.get("type") == "tapo":
        raise cctv_ptz.PtzError("Home position works on iCSee cameras only")
    user, password, is_hashed = cctv_clients.resolve_camera_creds(cam_id, cam["type"])
    if not password:
        raise cctv_ptz.PtzError("No camera login configured")
    with cctv_ptz.dvrip_session(cam["ip"], user, password, is_hashed) as send:
        ret = send(command, HOME_PRESET)
    if ret not in (100, None):
        raise cctv_ptz.PtzError(f"Camera refused (Ret={ret})")


def tick(now=None):
    """Send idle cameras home. Returns the camera ids it sent."""
    now = time.time() if now is None else now
    cams = _state["get_cameras"]() or {}
    sent = []
    for cam_id in list(_homes):
        cam = cams.get(cam_id)
        if not cam or not cam.get("ip") or now - _last.get(cam_id, 0) < idle_secs():
            continue
        lock = cctv_ptz._cam_lock(cam_id)
        if not lock.acquire(blocking=False):
            continue  # someone is using the joystick right now
        try:
            run_preset(cam_id, cam, "GotoPreset")
            sent.append(cam_id)
        except Exception as exc:
            logger.warning("[CCTV-PTZ] auto-home %s failed: %s", cam_id, type(exc).__name__)
        finally:
            _last[cam_id] = now  # success or not, try again one interval later
            lock.release()
    return sent


def _loop():
    while True:
        time.sleep(CHECK_SECS)
        try:
            tick()
        except Exception as exc:
            logger.warning("[CCTV-PTZ] auto-home loop error: %s", type(exc).__name__)


@bp.route("/api/cctv_ptz/<cam_id>/home", methods=["POST"])
def api_cctv_ptz_home(cam_id):
    role = session.get("user_role")
    if role not in ("admin", "member"):
        return jsonify({"status": "error", "message": "Sign in required"}), 403
    action = str((request.get_json(silent=True) or {}).get("action") or "").strip().lower()
    if role != "admin" and action != "go":
        return jsonify({"status": "error", "message": "Admin authorization required"}), 403
    if action not in ("save", "go", "clear"):
        return jsonify({"status": "error", "message": "Invalid action"}), 400
    cam = (_state["get_cameras"]() or {}).get(cam_id)
    if not cam or not cam.get("ip"):
        return jsonify({"status": "error", "message": "Unknown camera"}), 404
    if action == "clear":
        with _guard:
            _homes.pop(cam_id, None)
            _save()
        return jsonify({"status": "success", "home": False})
    if action == "go" and cam_id not in _homes:
        return jsonify({"status": "error", "message": "No home saved yet"}), 409
    if not cctv_ptz.has_ptz(cam_id, cam):
        return jsonify({"status": "error", "message": "This camera can't pan or tilt"}), 409
    lock = cctv_ptz._cam_lock(cam_id)
    if not lock.acquire(blocking=False):
        return jsonify({"status": "busy"}), 429
    try:
        run_preset(cam_id, cam, "SetPreset" if action == "save" else "GotoPreset")
    except cctv_ptz.PtzError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 502
    except Exception as exc:
        logger.warning("[CCTV-PTZ] home %s %s failed: %s", action, cam_id, type(exc).__name__)
        return jsonify({"status": "error", "message": "Camera unreachable"}), 502
    finally:
        lock.release()
    _last[cam_id] = time.time()
    if action == "save":
        with _guard:
            _homes[cam_id] = time.time()
            _save()
    return jsonify({"status": "success", "home": True})


@bp.route("/api/cctv_ptz/settings", methods=["GET", "POST"])
def api_cctv_ptz_settings():
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin authorization required"}), 403
    if request.method == "POST":
        payload = request.get_json(silent=True)
        minutes = _valid_minutes(payload.get("idle_minutes") if isinstance(payload, dict) else None)
        if minutes is None:
            return jsonify({"status": "error",
                            "message": f"Enter whole minutes from {MIN_IDLE_MIN} to {MAX_IDLE_MIN}"}), 400
        try:
            with _guard:
                _write_json(_settings_path(), {"idle_minutes": minutes})
                _state["idle_min"] = minutes
        except OSError as exc:
            logger.warning("[CCTV-PTZ] settings not saved: %s", type(exc).__name__)
            return jsonify({"status": "error", "message": "Could not save"}), 500
    return jsonify({"status": "success", "idle_minutes": idle_minutes()})


def setup(app, get_cameras, path, start_loop=True):
    """path: JSON file listing cameras with a saved home (runtime data, gitignored)."""
    _state["get_cameras"] = get_cameras
    _state["path"] = path
    _state["idle_min"] = _load_idle_min()
    _homes.clear()
    _homes.update(_load())
    now = time.time()
    for cam_id in _homes:
        _last.setdefault(cam_id, now)  # after a restart, wait one idle period first
    cctv_ptz._state["on_move"] = note_move
    cctv_ptz._state["homes"] = home_ids
    cctv_ptz._state["idle_minutes"] = idle_minutes
    app.register_blueprint(bp)
    if start_loop:
        threading.Thread(target=_loop, name="cctv-ptz-home", daemon=True).start()
