"""Admin-only PTZ (pan/tilt/zoom) for the CCTV tab.

Every request is one short "nudge": start moving, wait, then stop, in the same
call. The camera can never be left moving if the browser drops a release event.
iCSee cameras use DVRIP OPPTZControl (msg 1400); Tapo uses ONVIF PTZ.
"""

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

_state = {"get_cameras": lambda: {}}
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


def nudge_dvrip(ip, user, password, is_hashed, command, secs):
    """Login, start the move (Preset 65535), wait, stop (Preset -1), logout."""
    pw = password if is_hashed else cctv_clients.sofia_hash(password)
    sock, resp = cctv_clients._dvrip_login(ip, user, pw)
    if resp.get("Ret") == 203 and not is_hashed:
        sock.close()
        sock, resp = cctv_clients._dvrip_login(ip, user, password)
    sid_hex, seq = str(resp.get("SessionID") or "0x00000000"), 1
    try:
        if resp.get("Ret") != 100:
            raise PtzError(f"Camera login failed (Ret={resp.get('Ret')})")
        sid = int(sid_hex, 16)

        def send(preset):
            nonlocal seq
            seq += 1
            cctv_clients._dvrip_send(sock, sid, seq, DVRIP_PTZ_MSG, {
                "Name": "OPPTZControl", "SessionID": sid_hex,
                "OPPTZControl": {"Command": command, "Parameter": _dvrip_param(preset)},
            })
            _, _, reply = cctv_clients._dvrip_recv(sock, timeout=3.0)
            return reply.get("Ret")

        ret = send(65535)
        try:
            if ret not in (100, None):
                raise PtzError(f"Camera has no PTZ or refused it (Ret={ret})")
            time.sleep(secs)
        finally:
            send(-1)  # always stop, even if the start reply was odd
        try:
            cctv_clients._dvrip_send(sock, sid, seq + 1, 1002, {"Name": "", "SessionID": sid_hex})
        except Exception:
            pass
    finally:
        try:
            sock.close()
        except Exception:
            pass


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


def nudge(cam, cam_id, direction, secs):
    cmd, pan, tilt, zoom = DIRECTIONS[direction]
    user, password, is_hashed = cctv_clients.resolve_camera_creds(cam_id, cam["type"])
    if not password:
        raise PtzError("No camera login configured")
    if cam["type"] == "tapo":
        nudge_onvif(cam["ip"], user, password, pan, tilt, zoom, secs)
    else:
        nudge_dvrip(cam["ip"], user, password, is_hashed, cmd, secs)


@bp.route("/api/cctv_ptz/<cam_id>", methods=["POST"])
def api_cctv_ptz(cam_id):
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin authorization required"}), 403
    payload = request.get_json(silent=True) or {}
    direction = str(payload.get("direction") or "").strip().lower()
    if direction not in DIRECTIONS:
        return jsonify({"status": "error", "message": "Invalid direction"}), 400
    cam = (_state["get_cameras"]() or {}).get(cam_id)
    if not cam or not cam.get("ip"):
        return jsonify({"status": "error", "message": "Unknown camera"}), 404
    try:
        secs = min(max(float(payload.get("secs") or NUDGE_SECS), 0.1), MAX_NUDGE_SECS)
    except (TypeError, ValueError):
        secs = NUDGE_SECS
    lock = _cam_lock(cam_id)
    if not lock.acquire(blocking=False):
        return jsonify({"status": "busy"}), 429
    try:
        nudge(cam, cam_id, direction, secs)
    except PtzError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 502
    except Exception as exc:
        logger.warning("[CCTV-PTZ] %s %s failed: %s", cam_id, direction, type(exc).__name__)
        return jsonify({"status": "error", "message": "Camera unreachable"}), 502
    finally:
        lock.release()
    return jsonify({"status": "success"})


def setup(app, get_cameras):
    """get_cameras() -> {cam_id: {"ip", "type", ...}} (the CCTV alarm camera list)."""
    _state["get_cameras"] = get_cameras
    app.register_blueprint(bp)
