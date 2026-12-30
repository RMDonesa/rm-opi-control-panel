"""Saved positions for PTZ cameras: 1 to 4, and "home" with auto-return.

Members may send a camera to a saved position or home; only an admin may save or clear one.
Positions are presets POSITION_PRESETS in the camera; going to one restarts the idle timer,
so the camera still returns home later.
An admin saves the current view as camera preset HOME_PRESET (stored in the
camera itself). A background loop sends every camera with a saved home back to
it once nobody has moved it from the dashboard for idle_secs() (Settings → Camera
alarm, default 5 min), and again every idle_secs() after that, so moves from the iCSee app or auto-tracking are undone too.
Going to a preset the camera is already at does nothing visible.
An admin can switch auto-return off per camera ("auto_off" in the settings file);
the saved home and the home button keep working for it.
A camera at another place (cctv_cameras.is_remote) goes home only once after a move made
here: its own panel and the iCSee app are used there, and must not be undone all the time.
iCSee (DVRIP) cameras only; tested on cam_49/54/79.
"""

import json
import logging
import os
import threading
import time

from flask import Blueprint, jsonify, request, session

import cctv_cameras
import cctv_clients
import cctv_ptz

logger = logging.getLogger(__name__)
bp = Blueprint("cctv_ptz_home", __name__)

HOME_PRESET = 10      # preset slot used for "home" (kept away from slot 1, which people use in the iCSee app)
POSITION_PRESETS = {1: 11, 2: 12, 3: 13, 4: 14}  # button -> preset slot in the camera
DEFAULT_IDLE_MIN = 5  # return home after this long without a dashboard move
MIN_IDLE_MIN, MAX_IDLE_MIN = 1, 120
CHECK_SECS = 30       # how often the loop looks

_state = {"get_cameras": lambda: {}, "path": None, "idle_min": DEFAULT_IDLE_MIN}
_homes = {}           # cam_id -> saved_at (only these auto-return)
_positions = {}       # cam_id -> sorted saved buttons, e.g. [1, 3]
_last = {}            # cam_id -> last dashboard move or home trip
_auto_off = set()     # cam_ids that keep their saved home but are not sent there automatically
_moved = set()        # cam_ids moved from here and not sent home since
_guard = threading.Lock()


def _load():
    try:
        with open(_state["path"]) as fh:
            data = json.load(fh)
        return {str(k): float(v) for k, v in data.items()} if isinstance(data, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def _positions_path():
    """Next to the homes file: data/cctv_ptz_positions.json."""
    return os.path.join(os.path.dirname(_state["path"]), "cctv_ptz_positions.json")


def _load_positions():
    try:
        with open(_positions_path()) as fh:
            data = json.load(fh)
        return {str(cam): sorted({n for n in saved if n in POSITION_PRESETS}) for cam, saved in data.items()}
    except (OSError, ValueError, TypeError, AttributeError):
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


def _load_auto_off():
    try:
        with open(_settings_path()) as fh:
            saved = json.load(fh).get("auto_off")
    except (OSError, ValueError, AttributeError):
        return set()
    return {cam for cam in saved if isinstance(cam, str)} if isinstance(saved, list) else set()


def idle_minutes():
    return _state["idle_min"]


def idle_secs():
    return _state["idle_min"] * 60


def note_move(cam_id):
    """Called by cctv_ptz after every joystick nudge: restarts the idle timer."""
    _last[cam_id] = time.time()
    _moved.add(cam_id)


def home_ids():
    return list(_homes)


def positions():
    return {cam_id: list(saved) for cam_id, saved in _positions.items()}


def run_preset(cam_id, cam, command, preset=HOME_PRESET):
    """command is "SetPreset" or "GotoPreset"."""
    if cam.get("type") == "tapo":
        raise cctv_ptz.PtzError("Saved positions work on iCSee cameras only")
    user, password, is_hashed = cctv_clients.resolve_camera_creds(cam_id, cam["type"])
    if not password:
        raise cctv_ptz.PtzError("No camera login configured")
    with cctv_ptz.dvrip_session(cam["ip"], user, password, is_hashed) as send:
        ret = send(command, preset)
    if ret not in (100, None):
        raise cctv_ptz.PtzError(f"Camera refused (Ret={ret})")


def tick(now=None):
    """Send idle cameras home. Returns the camera ids it sent."""
    now = time.time() if now is None else now
    cams = _state["get_cameras"]() or {}
    sent = []
    for cam_id in list(_homes):
        if cam_id in _auto_off or (cctv_cameras.is_remote(cam_id) and cam_id not in _moved):
            continue
        cam = cams.get(cam_id)
        if not cam or not cam.get("ip") or now - _last.get(cam_id, 0) < idle_secs():
            continue
        lock = cctv_ptz._cam_lock(cam_id)
        if not lock.acquire(blocking=False):
            continue  # someone is using the joystick right now
        try:
            run_preset(cam_id, cam, "GotoPreset")
            sent.append(cam_id)
            _moved.discard(cam_id)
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


def _remember(cam_id, slot, saved):
    """Note that home (slot None) or a position is saved or cleared, and keep it on disk."""
    with _guard:
        if slot is None:
            if saved:
                _homes[cam_id] = time.time()
            else:
                _homes.pop(cam_id, None)
            _save()
            return
        now = set(_positions.get(cam_id, []))
        now = now | {slot} if saved else now - {slot}
        _positions[cam_id] = sorted(now)
        _write_json(_positions_path(), _positions)


def _saved_reply(cam_id):
    return jsonify({"status": "success", "home": cam_id in _homes, "positions": _positions.get(cam_id, [])})


@bp.route("/api/cctv_ptz/<cam_id>/home", methods=["POST"])
def api_cctv_ptz_home(cam_id):
    role = session.get("user_role")
    if role not in ("admin", "member"):
        return jsonify({"status": "error", "message": "Sign in required"}), 403
    payload = request.get_json(silent=True)
    payload = payload if isinstance(payload, dict) else {}
    action = str(payload.get("action") or "").strip().lower()
    slot = payload.get("slot")  # 1 to 4, or left out for home
    if role != "admin" and action != "go":
        return jsonify({"status": "error", "message": "Admin authorization required"}), 403
    if action not in ("save", "go", "clear"):
        return jsonify({"status": "error", "message": "Invalid action"}), 400
    if slot is not None and (type(slot) is not int or slot not in POSITION_PRESETS):
        return jsonify({"status": "error", "message": "Invalid position"}), 400
    cam = (_state["get_cameras"]() or {}).get(cam_id)
    if not cam or not cam.get("ip"):
        return jsonify({"status": "error", "message": "Unknown camera"}), 404
    if action == "clear":
        _remember(cam_id, slot, False)
        return _saved_reply(cam_id)
    if action == "go" and not (cam_id in _homes if slot is None else slot in _positions.get(cam_id, [])):
        what = "No home" if slot is None else f"Position {slot} is not"
        return jsonify({"status": "error", "message": f"{what} saved yet"}), 409
    if not cctv_ptz.has_ptz(cam_id, cam):
        return jsonify({"status": "error", "message": "This camera can't pan or tilt"}), 409
    lock = cctv_ptz._cam_lock(cam_id)
    if not lock.acquire(blocking=False):
        return jsonify({"status": "busy"}), 429
    try:
        run_preset(cam_id, cam, "SetPreset" if action == "save" else "GotoPreset",
                   HOME_PRESET if slot is None else POSITION_PRESETS[slot])
    except cctv_ptz.PtzError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 502
    except Exception as exc:
        logger.warning("[CCTV-PTZ] home %s %s failed: %s", action, cam_id, type(exc).__name__)
        return jsonify({"status": "error", "message": "Camera unreachable"}), 502
    finally:
        lock.release()
    _last[cam_id] = time.time()
    if slot is None:
        _moved.discard(cam_id)  # at home now
    elif action == "go":
        _moved.add(cam_id)
    if action == "save":
        _remember(cam_id, slot, True)
    return _saved_reply(cam_id)


def _settings_reply():
    cams = _state["get_cameras"]() or {}
    return jsonify({"status": "success", "idle_minutes": idle_minutes(),
                    "cameras": [{"id": cam_id, "name": cam.get("name") or cam_id, "auto_home": cam_id not in _auto_off}
                                for cam_id, cam in cams.items() if cam_id in _homes]})


@bp.route("/api/cctv_ptz/settings", methods=["GET", "POST"])
def api_cctv_ptz_settings():
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin authorization required"}), 403
    if request.method == "POST":
        payload = request.get_json(silent=True)
        payload = payload if isinstance(payload, dict) else {}
        minutes = _valid_minutes(payload.get("idle_minutes"))
        if minutes is None and ("idle_minutes" in payload or "auto_home" not in payload):
            return jsonify({"status": "error",
                            "message": f"Enter whole minutes from {MIN_IDLE_MIN} to {MAX_IDLE_MIN}"}), 400
        switches = payload.get("auto_home", {})
        if not isinstance(switches, dict) or not all(
                cam_id in _homes and isinstance(on, bool) for cam_id, on in switches.items()):
            return jsonify({"status": "error", "message": "Invalid camera list"}), 400
        try:
            with _guard:
                minutes = _state["idle_min"] if minutes is None else minutes
                off = (_auto_off - set(switches)) | {cam_id for cam_id, on in switches.items() if not on}
                _write_json(_settings_path(), {"idle_minutes": minutes, "auto_off": sorted(off)})
                for cam_id in _auto_off - off:
                    _last[cam_id] = time.time()  # switched back on: wait one full idle period first
                _state["idle_min"] = minutes
                _auto_off.difference_update(_auto_off - off)
                _auto_off.update(off)
        except OSError as exc:
            logger.warning("[CCTV-PTZ] settings not saved: %s", type(exc).__name__)
            return jsonify({"status": "error", "message": "Could not save"}), 500
    return _settings_reply()


def setup(app, get_cameras, path, start_loop=True):
    """path: JSON file listing cameras with a saved home (runtime data, gitignored)."""
    _state["get_cameras"] = get_cameras
    _state["path"] = path
    _state["idle_min"] = _load_idle_min()
    _homes.clear()
    _homes.update(_load())
    _positions.clear()
    _positions.update(_load_positions())
    _auto_off.clear()
    _auto_off.update(_load_auto_off())
    now = time.time()
    for cam_id in _homes:
        _last.setdefault(cam_id, now)  # after a restart, wait one idle period first
    cctv_ptz._state["on_move"] = note_move
    cctv_ptz._state["homes"] = home_ids
    cctv_ptz._state["positions"] = positions
    cctv_ptz._state["idle_minutes"] = idle_minutes
    cctv_ptz._state["auto_off"] = lambda: sorted(_auto_off)
    app.register_blueprint(bp)
    if start_loop:
        threading.Thread(target=_loop, name="cctv-ptz-home", daemon=True).start()
