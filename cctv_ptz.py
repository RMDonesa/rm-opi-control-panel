"""PTZ (pan/tilt/zoom) for the CCTV tab. Any signed-in user may move a camera.

Every request is one short "nudge": start moving, wait, then stop, in the same
call. The camera can never be left moving if the browser drops a release event.
iCSee cameras use DVRIP OPPTZControl (msg 1400); Tapo uses ONVIF PTZ.
"""

import contextlib
import logging
import threading
import time

import requests
from flask import Blueprint, jsonify, request, session

import cctv_clients

logger = logging.getLogger(__name__)
bp = Blueprint("cctv_ptz", __name__)

NUDGE_SECS = 0.45        # how long one press moves the camera
MAX_NUDGE_SECS = 1.0     # hard cap whatever the client sends
DEFAULT_SPEED = 5        # motor speed 1 (slowest) .. 8; DVRIP "Step", ONVIF velocity / 10
DVRIP_PTZ_MSG = 1400
TAPO_PROFILE = "profile_1"

# direction -> (DVRIP command, ONVIF pan x, ONVIF tilt y, ONVIF zoom)
DIRECTIONS = {
    "up": ("DirectionUp", 0.0, 0.5, 0.0),
    "down": ("DirectionDown", 0.0, -0.5, 0.0),
    "left": ("DirectionLeft", -0.5, 0.0, 0.0),
    "right": ("DirectionRight", 0.5, 0.0, 0.0),
    "zoom_in": ("ZoomTile", 0.0, 0.0, 0.5),
    "zoom_out": ("ZoomWide", 0.0, 0.0, -0.5),
}

_state = {"get_cameras": lambda: {}, "on_move": lambda cam_id: None, "homes": lambda: [], "positions": lambda: {},
          "idle_minutes": lambda: 5, "auto_off": lambda: []}
_support = {}            # cam_id -> (checked_at, has_ptz)
SUPPORT_TTL = 600        # re-ask a camera at most every 10 minutes
_locks = {}
_locks_guard = threading.Lock()


class PtzError(Exception):
    """Camera refused or could not be reached. Message is safe to show (no secrets)."""


def _cam_lock(cam_id):
    with _locks_guard:
        return _locks.setdefault(cam_id, threading.Lock())


def _dvrip_param(preset, step=5):
    return {
        "AUX": {"Number": 0, "Status": "On"}, "Channel": 0, "MenuOpts": "Enter",
        "POINT": {"bottom": 0, "left": 0, "right": 0, "top": 0},
        "Pattern": "SetBegin", "Preset": preset, "Step": step, "Tour": 0,
    }


@contextlib.contextmanager
def dvrip_session(ip, user, password, is_hashed):
    """Login and yield send(command, preset) -> Ret; logs out and closes after."""
    pw = password if is_hashed else cctv_clients.sofia_hash(password)
    sock, resp = cctv_clients._dvrip_login(ip, user, pw)
    if resp.get("Ret") == 203 and not is_hashed:
        sock.close()
        sock, resp = cctv_clients._dvrip_login(ip, user, password)
    sid_hex, seq = str(resp.get("SessionID") or "0x00000000"), [1]
    try:
        if resp.get("Ret") != 100:
            raise PtzError(f"Camera login failed (Ret={resp.get('Ret')})")
        sid = int(sid_hex, 16)

        def send(command, preset, step=DEFAULT_SPEED):
            seq[0] += 1
            cctv_clients._dvrip_send(sock, sid, seq[0], DVRIP_PTZ_MSG, {
                "Name": "OPPTZControl", "SessionID": sid_hex,
                "OPPTZControl": {"Command": command, "Parameter": _dvrip_param(preset, step)},
            })
            _, _, reply = cctv_clients._dvrip_recv(sock, timeout=3.0)
            return reply.get("Ret")

        yield send
        try:
            cctv_clients._dvrip_send(sock, sid, seq[0] + 1, 1002, {"Name": "", "SessionID": sid_hex})
        except Exception:
            pass
    finally:
        try:
            sock.close()
        except Exception:
            pass


def nudge_dvrip(ip, user, password, is_hashed, command, secs, speed=DEFAULT_SPEED):
    """Start the move (Preset 65535), wait, always stop (Preset -1)."""
    with dvrip_session(ip, user, password, is_hashed) as send:
        ret = send(command, 65535, speed)
        try:
            if ret not in (100, None):
                raise PtzError(f"Camera has no PTZ or refused it (Ret={ret})")
            time.sleep(secs)
        finally:
            send(command, -1, speed)  # always stop, even if the start reply was odd


def _onvif_post(url, user, password, action, body):
    xml = cctv_clients._soap_envelope(action, url, user, password, body)
    resp = requests.post(url, data=xml, timeout=4,
                         headers={"Content-Type": "application/soap+xml; charset=utf-8"})
    if resp.status_code != 200:
        raise PtzError(f"Camera refused PTZ (HTTP {resp.status_code})")


def nudge_onvif(ip, user, password, pan, tilt, zoom, secs, port=cctv_clients.TAPO_ONVIF_PORT):
    url = f"http://{ip}:{port}/onvif/service"
    ns = 'xmlns:tptz="http://www.onvif.org/ver20/ptz/wsdl" xmlns:tt="http://www.onvif.org/ver10/schema"'
    vel = f'<tt:PanTilt x="{pan}" y="{tilt}"/>' if not zoom else f'<tt:Zoom x="{zoom}"/>'
    move = (f'<tptz:ContinuousMove {ns}><tptz:ProfileToken>{TAPO_PROFILE}</tptz:ProfileToken>'
            f'<tptz:Velocity>{vel}</tptz:Velocity></tptz:ContinuousMove>')
    stop = (f'<tptz:Stop {ns}><tptz:ProfileToken>{TAPO_PROFILE}</tptz:ProfileToken>'
            '<tptz:PanTilt>true</tptz:PanTilt><tptz:Zoom>true</tptz:Zoom></tptz:Stop>')
    _onvif_post(url, user, password, "http://www.onvif.org/ver20/ptz/wsdl/ContinuousMove", move)
    try:
        time.sleep(secs)
    finally:
        _onvif_post(url, user, password, "http://www.onvif.org/ver20/ptz/wsdl/Stop", stop)


def _tapo_has_ptz(ip, user, password, port=cctv_clients.TAPO_ONVIF_PORT):
    """Ask the camera's ONVIF capabilities. Fixed models (e.g. Tapo C100) list no PTZ."""
    url = f"http://{ip}:{port}/onvif/device_service"
    body = ('<tds:GetCapabilities xmlns:tds="http://www.onvif.org/ver10/device/wsdl">'
            '<tds:Category>All</tds:Category></tds:GetCapabilities>')
    xml = cctv_clients._soap_envelope("http://www.onvif.org/ver10/device/wsdl/GetCapabilities",
                                      url, user, password, body)
    resp = requests.post(url, data=xml, timeout=4,
                         headers={"Content-Type": "application/soap+xml; charset=utf-8"})
    return resp.status_code == 200 and "PTZ>" in resp.text


def has_ptz(cam_id, cam):
    """iCSee: assumed (all ours pan/tilt). Tapo: asked once, cached. Errors are not cached."""
    if cam.get("type") != "tapo":
        return True
    hit = _support.get(cam_id)
    if hit and time.time() - hit[0] < SUPPORT_TTL:
        return hit[1]
    try:
        user, password, _ = cctv_clients.resolve_camera_creds(cam_id, "tapo")
        ok = bool(password) and _tapo_has_ptz(cam["ip"], user, password)
    except Exception:
        return False
    _support[cam_id] = (time.time(), ok)
    return ok


def nudge(cam, cam_id, direction, secs, speed=DEFAULT_SPEED):
    cmd, pan, tilt, zoom = DIRECTIONS[direction]
    scale = speed / DEFAULT_SPEED  # table velocities are 0.5 at the default speed
    pan, tilt, zoom = pan * scale, tilt * scale, zoom * scale
    user, password, is_hashed = cctv_clients.resolve_camera_creds(cam_id, cam["type"])
    if not password:
        raise PtzError("No camera login configured")
    if cam["type"] == "tapo":
        nudge_onvif(cam["ip"], user, password, pan, tilt, zoom, secs)
    else:
        nudge_dvrip(cam["ip"], user, password, is_hashed, cmd, secs, speed)


@bp.route("/api/cctv_ptz/<cam_id>", methods=["POST"])
def api_cctv_ptz(cam_id):
    if session.get("user_role") not in ("admin", "member"):
        return jsonify({"status": "error", "message": "Sign in required"}), 403
    payload = request.get_json(silent=True) or {}
    direction = str(payload.get("direction") or "").strip().lower()
    if direction not in DIRECTIONS:
        return jsonify({"status": "error", "message": "Invalid direction"}), 400
    cam = (_state["get_cameras"]() or {}).get(cam_id)
    if not cam or not cam.get("ip"):
        return jsonify({"status": "error", "message": "Unknown camera"}), 404
    if not has_ptz(cam_id, cam):
        return jsonify({"status": "error", "message": "This camera can't pan or tilt"}), 409
    try:
        secs = min(max(float(payload.get("secs") or NUDGE_SECS), 0.1), MAX_NUDGE_SECS)
    except (TypeError, ValueError):
        secs = NUDGE_SECS
    try:
        speed = min(max(int(payload.get("speed") or DEFAULT_SPEED), 1), 8)
    except (TypeError, ValueError):
        speed = DEFAULT_SPEED
    lock = _cam_lock(cam_id)
    if not lock.acquire(blocking=False):
        return jsonify({"status": "busy"}), 429
    try:
        nudge(cam, cam_id, direction, secs, speed)
        _state["on_move"](cam_id)
    except PtzError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 502
    except Exception as exc:
        logger.warning("[CCTV-PTZ] %s %s failed: %s", cam_id, direction, type(exc).__name__)
        return jsonify({"status": "error", "message": "Camera unreachable"}), 502
    finally:
        lock.release()
    return jsonify({"status": "success"})


@bp.route("/api/cctv_ptz/cams", methods=["GET"])
def api_cctv_ptz_cams():
    """Camera ids that have a joystick. Empty when signed out so the pad never shows."""
    if session.get("user_role") not in ("admin", "member"):
        return jsonify({"cams": []})
    cams = _state["get_cameras"]() or {}
    ids = [cid for cid, cam in cams.items() if cam.get("ip") and has_ptz(cid, cam)]
    return jsonify({"cams": ids, "homes": [c for c in _state["homes"]() if c in ids],
                    "positions": {c: p for c, p in _state["positions"]().items() if c in ids},
                    "idle_minutes": _state["idle_minutes"](),
                    "auto_off": [c for c in _state["auto_off"]() if c in ids]})


def setup(app, get_cameras):
    """get_cameras() -> {cam_id: {"ip", "type", ...}} (the CCTV alarm camera list)."""
    _state["get_cameras"] = get_cameras
    app.register_blueprint(bp)
