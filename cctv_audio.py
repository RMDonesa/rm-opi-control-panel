"""Listen to a camera's mic and talk through its speaker (all signed-in members).

Listen: proxies go2rtc's AAC output of the `<cam>_audio` stream to an <audio> tag.
Talk: walkie-talkie. The browser uploads one short clip; go2rtc fetches it from
here with ffmpeg and plays it on the camera via the `<cam>_talk` backchannel stream.
Streams are defined in go2rtc.yaml on the NAS; a camera without them gets no button.
"""

import glob
import logging
import os
import secrets
import threading
import time
import urllib.parse

import requests
from flask import Blueprint, Response, jsonify, request, send_file, session

import cctv_audio_levels as levels
import cctv_clients

logger = logging.getLogger(__name__)
bp = Blueprint("cctv_audio", __name__)

GO2RTC = os.environ.get("GO2RTC_STREAMS_URL", cctv_clients.GO2RTC_STREAMS_URL).rsplit("/api/", 1)[0]
# go2rtc (on the NAS) downloads clips from this Pi address.
CLIP_BASE = os.environ.get("CCTV_TALK_CLIP_BASE", "http://10.0.100.40:5000").rstrip("/")
MAX_CLIP_BYTES = 1_500_000      # ~30 s of opus/aac
CLIP_TTL = 120                  # seconds a clip stays downloadable
TALK_GAP = 1.0                  # min seconds between clips per camera
CAPS_TTL = 60
CLIP_TYPES = {"audio/webm": ".webm", "audio/ogg": ".ogg", "audio/mp4": ".m4a", "audio/aac": ".aac"}
SERVED = (*CLIP_TYPES.values(), ".wav")  # .wav = volume-adjusted copy

_state = {"get_cameras": lambda: {}, "clip_dir": "/tmp/cctv_talk"}
_caps = {"ts": 0.0, "names": set()}
_last_talk = {}
_lock = threading.Lock()


def _member():
    return session.get("user_role") in ("admin", "member")


def stream_names():
    """Stream names defined in go2rtc, cached. Empty set if go2rtc is unreachable."""
    with _lock:
        if time.time() - _caps["ts"] < CAPS_TTL and _caps["names"]:
            return set(_caps["names"])
    try:
        names = set((requests.get(f"{GO2RTC}/api/streams", timeout=4).json() or {}).keys())
    except Exception as exc:
        logger.debug("[CCTV-AUDIO] go2rtc streams lookup failed: %s", type(exc).__name__)
        return set()
    with _lock:
        _caps["ts"], _caps["names"] = time.time(), names
    return set(names)


def caps_for(cams, names):
    return {cid: {"listen": f"{cid}_audio" in names, "talk": f"{cid}_talk" in names} for cid in cams}


@bp.route("/api/cctv_audio/caps", methods=["GET"])
def api_caps():
    if not _member():
        return jsonify({"cams": {}}), 401
    return jsonify({"cams": caps_for(_state["get_cameras"]() or {}, stream_names())})


def _known(cam_id):
    return cam_id in (_state["get_cameras"]() or {})


def _listen_adjusted(cam_id, pct):
    try:
        proc = levels.open_listen(f"{GO2RTC}/api/stream.aac?src={cam_id}_audio", pct)
    except Exception as exc:
        logger.warning("[CCTV-AUDIO] listen volume failed: %s", type(exc).__name__)
        return jsonify({"status": "error", "message": "Camera audio unavailable"}), 502
    first = proc.stdout.read1(2048)
    if not first:
        levels.close_listen(proc)
        return jsonify({"status": "error", "message": "Camera audio unreachable"}), 502

    def gen():
        chunk = first
        while chunk:
            yield chunk
            chunk = proc.stdout.read1(2048)

    # No direct_passthrough here: werkzeug would then skip call_on_close and leave ffmpeg running.
    resp = Response(gen(), mimetype="audio/aac", headers={
        "Cache-Control": "no-store", "X-Accel-Buffering": "no",
    })
    resp.call_on_close(lambda: levels.close_listen(proc))  # also when the phone just disconnects
    return resp


@bp.route("/api/cctv_audio/<cam_id>/listen", methods=["GET"])
def api_listen(cam_id):
    if not _member():
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    if not _known(cam_id) or f"{cam_id}_audio" not in stream_names():
        return jsonify({"status": "error", "message": "No audio for this camera"}), 404
    pct = levels.level(cam_id, "listen")
    if pct != levels.DEFAULT_PCT:
        return _listen_adjusted(cam_id, pct)
    try:
        upstream = requests.get(f"{GO2RTC}/api/stream.aac", params={"src": f"{cam_id}_audio"},
                                stream=True, timeout=(4, 15))
    except requests.RequestException:
        return jsonify({"status": "error", "message": "Camera audio unreachable"}), 502
    if upstream.status_code != 200:
        upstream.close()
        return jsonify({"status": "error", "message": "Camera audio unavailable"}), 502

    def gen():
        try:
            for chunk in upstream.iter_content(chunk_size=2048):
                if chunk:
                    yield chunk
        except requests.RequestException:
            pass
        finally:
            upstream.close()

    return Response(gen(), mimetype="audio/aac", direct_passthrough=True, headers={
        "Cache-Control": "no-store", "X-Accel-Buffering": "no",
    })


def _clean_clips(now):
    for path in glob.glob(os.path.join(_state["clip_dir"], "*")):
        try:
            if now - os.path.getmtime(path) > CLIP_TTL:
                os.remove(path)
        except OSError:
            pass


def play_on_camera(cam_id, clip_url):
    src = f"ffmpeg:{clip_url}#input=file#audio=pcma"
    resp = requests.post(f"{GO2RTC}/api/streams", timeout=6,
                         params={"dst": f"{cam_id}_talk", "src": src})
    if resp.status_code >= 300:
        raise RuntimeError(f"go2rtc HTTP {resp.status_code}")


@bp.route("/api/cctv_audio/<cam_id>/talk", methods=["POST"])
def api_talk(cam_id):
    if not _member():
        return jsonify({"status": "error", "message": "Unauthorized"}), 401
    if not _known(cam_id) or f"{cam_id}_talk" not in stream_names():
        return jsonify({"status": "error", "message": "This camera can't play sound"}), 404
    clip = request.files.get("clip")
    kind = (clip.mimetype or "").split(";")[0].strip().lower() if clip else ""
    if not clip or kind not in CLIP_TYPES:
        return jsonify({"status": "error", "message": "Unsupported recording"}), 400
    data = clip.read(MAX_CLIP_BYTES + 1)
    if not data or len(data) > MAX_CLIP_BYTES:
        return jsonify({"status": "error", "message": "Recording too long"}), 413
    now = time.time()
    with _lock:
        if now - _last_talk.get(cam_id, 0) < TALK_GAP:
            return jsonify({"status": "busy"}), 429
        _last_talk[cam_id] = now
    os.makedirs(_state["clip_dir"], exist_ok=True)
    _clean_clips(now)
    token = secrets.token_urlsafe(24) + CLIP_TYPES[kind]
    with open(os.path.join(_state["clip_dir"], token), "wb") as fh:
        fh.write(data)
    token = os.path.basename(levels.adjust_clip(os.path.join(_state["clip_dir"], token),
                                                levels.level(cam_id, "talk")))
    try:
        play_on_camera(cam_id, f"{CLIP_BASE}/api/cctv_audio/clip/{urllib.parse.quote(token)}")
    except Exception as exc:
        logger.warning("[CCTV-AUDIO] talk to %s failed: %s", cam_id, type(exc).__name__)
        return jsonify({"status": "error", "message": "Camera speaker unreachable"}), 502
    return jsonify({"status": "success"})


@bp.route("/api/cctv_audio/clip/<token>", methods=["GET"])
def api_clip(token):
    """Fetched by go2rtc (no login). The random token is the key; clips expire fast.
    Proxied (internet) requests carry X-Forwarded-For and are refused: LAN only."""
    if request.headers.get("X-Forwarded-For"):
        return "", 404
    name = os.path.basename(token)
    path = os.path.join(_state["clip_dir"], name)
    ext = os.path.splitext(name)[1]
    if name != token or ext not in SERVED or not os.path.isfile(path):
        return "", 404
    if time.time() - os.path.getmtime(path) > CLIP_TTL:
        return "", 404
    return send_file(path, conditional=False, max_age=0)


def setup(app, get_cameras, clip_dir=None):
    _state["get_cameras"] = get_cameras
    if clip_dir:
        _state["clip_dir"] = clip_dir
    app.register_blueprint(bp)
