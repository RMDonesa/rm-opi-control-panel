"""Settings → CCTV → Cameras: list, add, remove and reorder. List data lives in cctv_cameras.py.

Adding: check the camera (cctv_probe) → add its streams on the NAS (nas/cctv_camera.sh over SSH,
login on stdin) → save it on the Pi → tell the person alarm and the emergency recorder.
"""
import ipaddress
import logging
import re
import subprocess
import threading

from flask import Blueprint, jsonify, request, session

import cctv_cameras
import cctv_probe
from cctv_clip import nas_ssh_argv

logger = logging.getLogger(__name__)
bp = Blueprint("cctv_cameras", __name__)

SCRIPT = "/mnt/cache_drive/appdata/cctv_clips/cctv_camera.sh"
SSH_TIMEOUT = 60
HOME_NET = ipaddress.IPv4Network("10.0.100.0/24")
USER_RE = re.compile(r"[A-Za-z0-9.@_-]{1,64}")
_busy = threading.Lock()
_state = {"get_cameras": lambda: {}, "on_change": lambda: None, "runner": None,
          "timelapse_busy": lambda: False}


class NasError(Exception):
    """Shown to the user as is."""


def _nas(action: str, cam_id: str, lines=()):
    argv = nas_ssh_argv(f"{SCRIPT} {action} {cam_id}")
    try:
        done = (_state["runner"] or subprocess.run)(
            argv, input="".join(f"{line}\n" for line in lines), capture_output=True, text=True, timeout=SSH_TIMEOUT)
    except (OSError, subprocess.SubprocessError) as exc:
        logger.warning("[CCTV-CAMS] NAS %s %s: %s", action, cam_id, type(exc).__name__)
        raise NasError("Could not reach the NAS. Nothing was saved.")
    if done.returncode != 0:
        # The script prints short fixed messages, never a source line
        logger.warning("[CCTV-CAMS] NAS %s %s failed (%s)", action, cam_id, done.returncode)
        raise NasError(f"The NAS said: {(done.stdout or '').strip()[:120] or 'error'}")


def _listing(is_admin: bool, every: bool = False) -> list:
    """The cameras in use, or `every` known one (Settings), where the Tapo can be `away`."""
    live = _state["get_cameras"]() or {}
    rows = []
    for cid, base in cctv_cameras.cameras().items():
        away = not cctv_cameras.in_use(cid)
        if away and not every:
            continue
        row = {"id": cid, "name": (live.get(cid) or base).get("name") or base["name"]}
        if cctv_cameras.is_remote(cid):
            row["remote"] = True  # the TV page leaves these out
        if is_admin:
            row.update(ip=base["ip"], type=base["type"], added=cctv_cameras.is_added(cid), away=away)
        rows.append(row)
    return rows


def _reply(message=""):
    return jsonify({"status": "success", "message": message, "cams": _listing(True),
                    "all": _listing(True, every=True), "tapo_use": cctv_cameras.tapo_use()})


def _error(message, code=400):
    return jsonify({"status": "error", "message": message}), code


def _clean(body: dict):
    """Validated fields, or raises ValueError with a message for the user."""
    text = {k: str(body.get(k) or "").strip() for k in ("name", "ip", "type", "user")}
    password = str(body.get("password") or "")
    name = " ".join(text["name"].split())[:40]
    if not name or re.search(r"[<>\"'&{}]", name):
        raise ValueError("Give the camera a name, without < > \" ' & { }")
    try:
        ip = ipaddress.IPv4Address(text["ip"])
    except ValueError:
        raise ValueError("That IP address is not valid.")
    if not ip.is_private or ip.is_loopback or ip.is_link_local:
        raise ValueError("Use the camera's home network IP address.")
    remote = body.get("remote") is True
    if ip not in HOME_NET and not remote:
        raise ValueError("That address is outside the home network. Tick \"At another place\".")
    if text["type"] not in cctv_cameras.TYPES:
        raise ValueError("Choose the camera type.")
    if not USER_RE.fullmatch(text["user"]):
        raise ValueError("The username can only have letters, numbers and . @ _ -")
    if not password or len(password) > 64 or not password.isprintable():
        raise ValueError("Enter the camera's password (up to 64 characters).")
    return name, str(ip), text["type"], text["user"], password, remote


@bp.route("/api/cctv_cameras", methods=["GET", "POST"])
def api_cameras():
    is_admin = session.get("user_role") == "admin"
    if request.method == "GET":
        if session.get("user_role") not in ("admin", "member"):
            return _error("Unauthorized", 401)
        return _reply() if is_admin else jsonify({"status": "success", "cams": _listing(False)})
    if not is_admin:
        return _error("Admin authorization required", 403)
    body = request.get_json(silent=True)
    try:
        name, ip, cam_type, user, password, remote = _clean(body if isinstance(body, dict) else {})
    except ValueError as exc:
        return _error(str(exc))
    cam_id = f"cam_{ip.rsplit('.', 1)[1]}"
    if cam_id in cctv_cameras.ids():
        return _error(f"There is already a camera at .{cam_id[4:]}.", 409)
    if not _busy.acquire(blocking=False):
        return _error("Another camera is being added or removed. Try again in a minute.", 409)
    try:
        _nas("add-remote" if remote else "add", cam_id,
             cctv_probe.sources(cam_id, cam_type, ip, user, password, remote))
        try:
            cctv_cameras.add(cam_id, name, ip, cam_type, user, password, remote)
        except (OSError, ValueError):
            _nas("remove", cam_id)
            return _error("Could not save the camera on the Pi. Nothing was added.", 500)
        _state["on_change"]()
    except (cctv_probe.ProbeError, NasError) as exc:
        return _error(str(exc), 502)
    finally:
        _busy.release()
    logger.info("[CCTV-CAMS] added %s (%s)", cam_id, cam_type)
    return _reply(f"{name} added.")


@bp.route("/api/cctv_cameras/order", methods=["POST"])
def api_order():
    if session.get("user_role") != "admin":
        return _error("Admin authorization required", 403)
    body = request.get_json(silent=True)
    try:
        cctv_cameras.set_order(body.get("order") if isinstance(body, dict) else None)
    except ValueError as exc:
        return _error(str(exc), 409)
    except OSError:
        return _error("Could not save the order.", 500)
    _state["on_change"]()
    return _reply("Order saved.")


@bp.route("/api/cctv_cameras/tapo", methods=["POST"])
def api_tapo_use():
    """{use: "cctv"|"printer"}: where the Tapo is now. The other side stops using it."""
    if session.get("user_role") != "admin":
        return _error("Admin authorization required", 403)
    body = request.get_json(silent=True)
    use = body.get("use") if isinstance(body, dict) else None
    if use == "cctv" and _state["timelapse_busy"]():
        return _error("A timelapse is recording or its video is being made. Stop it or wait, then switch.", 409)
    try:
        cctv_cameras.set_tapo_use(use)
    except ValueError as exc:
        return _error(str(exc))
    except OSError:
        return _error("Could not save the change on the Pi.", 500)
    _state["on_change"]()
    logger.info("[CCTV-CAMS] Tapo used for %s", use)
    return _reply("The Tapo is now a CCTV camera." if use == "cctv" else "The Tapo is now the 3D printer camera.")


@bp.route("/api/cctv_cameras/<cam_id>", methods=["DELETE"])
def api_remove(cam_id):
    if session.get("user_role") != "admin":
        return _error("Admin authorization required", 403)
    if not cctv_cameras.is_added(cam_id):
        return _error("Only cameras added here can be removed.", 404)
    if not _busy.acquire(blocking=False):
        return _error("Another camera is being added or removed. Try again in a minute.", 409)
    try:
        _nas("remove", cam_id)
        cctv_cameras.remove(cam_id)
        _state["on_change"]()
    except NasError as exc:
        return _error(str(exc), 502)
    except OSError:
        return _error("Could not save the change on the Pi.", 500)
    finally:
        _busy.release()
    return _reply("Camera removed.")


def setup(app, get_cameras, on_change, runner=None, timelapse_busy=lambda: False):
    """get_cameras() -> alarm cameras (for their names); on_change() runs after every change."""
    _state.update(get_cameras=get_cameras, on_change=on_change, runner=runner, timelapse_busy=timelapse_busy)
    app.register_blueprint(bp)
