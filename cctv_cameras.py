"""The list of CCTV cameras: the built-in ones plus those added in Settings → CCTV, in display order.

File: config/cctv_cameras.json (only on the Pi, owner-only, holds the added cameras' logins):
  {"order": ["cam_49", ...], "added": {"cam_60": {"name", "ip", "type", "user", "password"}}, "tapo_use": "cctv"}
An added camera at another place (Redtop) also has "remote": true. It streams only while watched, and the person
alarm, the emergency recording and the TV page must not use it: check `is_remote()`.
The Tapo is moved between the living room and the 3D printer. While `tapo_use` is "printer" it stays in
`cameras()` and keeps its settings, but `in_use()` is False and nothing on the CCTV side may use it.
Everything that needs the camera list reads `cameras()`; logins come only from `creds()`.
"""
import json
import logging
import os
import re
import threading

logger = logging.getLogger(__name__)

TYPES = ("icsee", "tapo")
CAM_ID = re.compile(r"cam_\d{1,3}")
BUILTIN = {
    "cam_49": {"name": "Camera 49", "ip": "10.0.100.49", "type": "icsee", "enabled": True, "filter_mode": "default"},
    "cam_54": {"name": "Camera 54", "ip": "10.0.100.54", "type": "icsee", "enabled": True, "filter_mode": "default"},
    "cam_79": {"name": "Camera 79", "ip": "10.0.100.79", "type": "icsee", "enabled": True, "filter_mode": "default"},
    "cam_93": {"name": "Garden", "ip": "10.0.100.93", "type": "icsee", "enabled": True, "filter_mode": "default"},
    "cam_91": {"name": "Camera 91", "ip": "10.0.100.91", "type": "tapo", "enabled": True, "filter_mode": "default"},
}

TAPO_CAM = "cam_91"
TAPO_USES = ("cctv", "printer")

_lock = threading.RLock()
_state = {"path": None, "order": [], "added": {}, "tapo_use": "cctv"}


def _valid_added(cam) -> bool:
    return isinstance(cam, dict) and cam.get("type") in TYPES and all(
        isinstance(cam.get(k), str) and cam[k] for k in ("name", "ip", "user", "password"))


def setup(path: str):
    """Load the saved list. A missing or broken file means the built-in cameras only."""
    raw = {}
    if os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as fh:
                raw = json.load(fh)
        except (OSError, ValueError) as exc:
            logger.warning("[CCTV-CAMS] %s not read: %s", path, type(exc).__name__)
    raw = raw if isinstance(raw, dict) else {}
    added = raw.get("added") if isinstance(raw.get("added"), dict) else {}
    order = raw.get("order") if isinstance(raw.get("order"), list) else []
    with _lock:
        _state["path"] = path
        _state["added"] = {cid: cam for cid, cam in added.items()
                           if CAM_ID.fullmatch(cid) and cid not in BUILTIN and _valid_added(cam)}
        _state["order"] = [c for c in order if isinstance(c, str)]
        _state["tapo_use"] = "printer" if raw.get("tapo_use") == "printer" else "cctv"


def _save(order, added, tapo_use=None):
    """Write first, then use: a failed save leaves the running list as it was."""
    path, tapo_use = _state["path"], tapo_use or _state["tapo_use"]
    if path:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = f"{path}.tmp"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"order": order, "added": added, "tapo_use": tapo_use}, fh, indent=2)
        os.replace(tmp, path)
    _state["order"], _state["added"], _state["tapo_use"] = order, added, tapo_use


def _ids(order, added) -> list:
    known = [*BUILTIN, *added]
    picked = [c for c in dict.fromkeys(order) if c in known]
    return picked + [c for c in known if c not in picked]


def ids() -> list:
    with _lock:
        return _ids(_state["order"], _state["added"])


def cameras() -> dict:
    """{cam_id: {name, ip, type, enabled, filter_mode}} in display order, never with logins."""
    with _lock:
        out = {}
        for cid in ids():
            cam = BUILTIN.get(cid) or _state["added"][cid]
            out[cid] = {"name": cam["name"], "ip": cam["ip"], "type": cam["type"],
                        "enabled": True, "filter_mode": "default"}
        return out


def tapo_use() -> str:
    """"cctv" or "printer"."""
    return _state["tapo_use"]


def set_tapo_use(use: str):
    if use not in TAPO_USES:
        raise ValueError("Choose CCTV or 3D printer.")
    with _lock:
        _save(_state["order"], _state["added"], use)


def in_use(cam_id: str) -> bool:
    """False only for the Tapo while it is at the 3D printer."""
    return cam_id != TAPO_CAM or _state["tapo_use"] == "cctv"


def is_remote(cam_id: str) -> bool:
    """True for an added camera at another place, reached over a slow link."""
    with _lock:
        return _state["added"].get(cam_id, {}).get("remote") is True


def home_cameras() -> dict:
    """cameras() without the remote ones."""
    return {cid: cam for cid, cam in cameras().items() if not is_remote(cid)}


def remote_cameras() -> dict:
    return {cid: cam for cid, cam in cameras().items() if is_remote(cid)}


def is_added(cam_id: str) -> bool:
    with _lock:
        return cam_id in _state["added"]


def creds(cam_id: str):
    """(user, password) of an added camera, else None."""
    with _lock:
        cam = _state["added"].get(cam_id)
        return (cam["user"], cam["password"]) if cam else None


def set_order(new_order) -> list:
    if not isinstance(new_order, list) or sorted(map(str, new_order)) != sorted(ids()):
        raise ValueError("The camera list changed. Reload the page and try again.")
    with _lock:
        _save(list(new_order), _state["added"])
        return ids()


def add(cam_id: str, name: str, ip: str, cam_type: str, user: str, password: str, remote: bool = False):
    cam = {"name": name, "ip": ip, "type": cam_type, "user": user, "password": password}
    if remote:
        cam["remote"] = True
    with _lock:
        order = ids()
        if cam_id in order or not CAM_ID.fullmatch(cam_id) or not _valid_added(cam):
            raise ValueError("Camera already there or not valid")
        # A Tapo kept at the end stays at the end.
        at = len(order) - 1 if cameras()[order[-1]]["type"] == "tapo" else len(order)
        order.insert(at, cam_id)
        _save(order, {**_state["added"], cam_id: cam})


def remove(cam_id: str):
    with _lock:
        if cam_id not in _state["added"]:
            raise ValueError("Only cameras added here can be removed")
        added = {c: v for c, v in _state["added"].items() if c != cam_id}
        _save([c for c in ids() if c != cam_id], added)
