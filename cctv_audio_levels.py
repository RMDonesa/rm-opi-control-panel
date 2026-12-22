"""Per-camera Listen and Talk volume, set by an admin in Settings → CCTV, used for everyone.

100 % = untouched (no ffmpeg at all). Anything else goes through ffmpeg here in the container
(pip package imageio-ffmpeg), so it works on every phone. A limiter keeps boosts from clipping.
"""
import json
import logging
import os
import subprocess
import threading

from flask import Blueprint, jsonify, request, session

logger = logging.getLogger(__name__)
bp = Blueprint("cctv_audio_levels", __name__)

MIN_PCT, MAX_PCT, DEFAULT_PCT = 50, 300, 100
KINDS = ("listen", "talk")
CONVERT_SECS = 15      # a 30 s clip takes well under a second

_state = {"get_cameras": lambda: {}, "caps": lambda cams: {}, "path": None}
_levels = {}           # cam_id -> {"listen": pct, "talk": pct}
_guard = threading.Lock()


def _valid(value):
    ok = isinstance(value, int) and not isinstance(value, bool) and MIN_PCT <= value <= MAX_PCT
    return value if ok else None


def _load():
    try:
        with open(_state["path"]) as fh:
            data = json.load(fh)
        return {cam: {k: _valid(row.get(k)) or DEFAULT_PCT for k in KINDS} for cam, row in data.items()}
    except (OSError, ValueError, TypeError, AttributeError):
        return {}


def _save(levels):
    path = _state["path"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w") as fh:
        json.dump(levels, fh)
    os.replace(path + ".tmp", path)


def level(cam_id, kind):
    return _levels.get(cam_id, {}).get(kind, DEFAULT_PCT)


def _ffmpeg():
    import imageio_ffmpeg  # only needed when a level is not 100 %
    return imageio_ffmpeg.get_ffmpeg_exe()


def _filter(pct):
    return f"volume={pct / 100:.2f},alimiter=limit=0.95:level=disabled"


def open_listen(url, pct):
    """ffmpeg process that reads the camera's AAC stream and writes a louder/quieter one to stdout."""
    return subprocess.Popen(
        [_ffmpeg(), "-nostdin", "-loglevel", "error", "-rw_timeout", "15000000",
         "-fflags", "nobuffer", "-probesize", "4096", "-analyzeduration", "500000",
         "-f", "aac", "-i", url, "-vn", "-af", _filter(pct),
         "-c:a", "aac", "-b:a", "48k", "-flush_packets", "1", "-f", "adts", "pipe:1"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)


def close_listen(proc):
    if proc.poll() is None:
        proc.kill()
    proc.stdout.close()
    proc.wait()


def adjust_clip(path, pct):
    """Write a volume-adjusted WAV next to a talk clip and return its path. The original is
    returned if ffmpeg fails, so a message is never lost over its volume."""
    if pct == DEFAULT_PCT:
        return path
    out = os.path.splitext(path)[0] + ".wav"
    try:
        subprocess.run([_ffmpeg(), "-nostdin", "-y", "-loglevel", "error", "-i", path, "-vn",
                        "-af", _filter(pct), "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", out],
                       check=True, timeout=CONVERT_SECS, stdin=subprocess.DEVNULL,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return out
    except Exception as exc:
        logger.warning("[CCTV-AUDIO] talk volume not applied: %s", type(exc).__name__)
        return path


@bp.route("/api/cctv_audio/levels", methods=["GET", "POST"])
def api_levels():
    if session.get("user_role") != "admin":
        return jsonify({"status": "error", "message": "Admin authorization required"}), 403
    cams = _state["get_cameras"]() or {}
    if request.method == "POST":
        body = request.get_json(silent=True)
        body = body if isinstance(body, dict) else {}
        cam_id, kind, pct = body.get("cam"), body.get("kind"), _valid(body.get("level"))
        if not isinstance(cam_id, str) or cam_id not in cams:
            return jsonify({"status": "error", "message": "Unknown camera"}), 404
        if kind not in KINDS or pct is None:
            return jsonify({"status": "error", "message": f"Volume must be {MIN_PCT} to {MAX_PCT}%"}), 400
        with _guard:
            row = {k: level(cam_id, k) for k in KINDS}
            row[kind] = pct
            try:
                _save({**_levels, cam_id: row})
            except OSError as exc:
                logger.warning("[CCTV-AUDIO] levels not saved: %s", type(exc).__name__)
                return jsonify({"status": "error", "message": "Could not save"}), 500
            _levels[cam_id] = row
        return jsonify({"status": "success", "level": pct})
    caps = _state["caps"](cams)
    return jsonify({"status": "success", "min": MIN_PCT, "max": MAX_PCT, "cams": [
        {"id": cid, "name": cam.get("name") or cid,
         **{k: level(cid, k) if caps.get(cid, {}).get(k) else None for k in KINDS}}
        for cid, cam in cams.items()]})


def setup(app, get_cameras, caps, path):
    """caps(cams) -> {cam_id: {"listen": bool, "talk": bool}}; path: runtime JSON file."""
    _state.update(get_cameras=get_cameras, caps=caps, path=path)
    _levels.clear()
    _levels.update(_load())
    app.register_blueprint(bp)
