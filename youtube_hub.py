"""Play a YouTube video on the Nest Hub, then carry on with Spotify.
Spec: docs/superpowers/specs/2026-12-28-youtube-hub-design.md

One video at a time is watched in a thread, so the speaker stays on while it plays
(spotify_idle asks is_playing) and Spotify starts when it ends (youtube_after)."""
import json
import logging
import os
import re
import threading
import time
from urllib.parse import parse_qs, urlparse

import spotify_hub
import youtube_after
from tuya_power import tuya_on
from youtube_cast import CastError, HubCast
from youtube_end import YOUTUBE_APP, EndWatch

STATE_FILE = os.path.join(spotify_hub.BASE_DIR, "data/youtube_hub.json")
WATCH_S, VOL_STEP = 2, 10
_ID = re.compile(r"^[A-Za-z0-9_-]{11}$")
log = logging.getLogger(__name__)
_play_lock = threading.Lock()
_current = None         # the Session on the Hub now
_handing_over = False   # the video ended and Spotify is being started


def _url(text):
    text = (text or "").strip()
    try:
        u = urlparse(text if "://" in text else f"https://{text}")
        return u, (u.hostname or "").lower()
    except ValueError:
        return None, ""


def is_youtube(text):
    host = _url(text)[1]
    return host in ("youtu.be", "youtube.com") or host.endswith(".youtube.com")


def video_id(text):
    """The 11-character id from a YouTube video link, or None."""
    if not is_youtube(text):
        return None
    u, host = _url(text)
    parts = [p for p in u.path.split("/") if p]
    if host == "youtu.be":
        vid = parts[0] if parts else ""
    elif parts and parts[0] in ("shorts", "live", "embed"):
        vid = parts[1] if len(parts) > 1 else ""
    else:
        vid = (parse_qs(u.query).get("v") or [""])[0]
    return vid if _ID.match(vid) else None


class Session:
    def __init__(self, cast, vid, title):
        self.cast, self.vid, self.title = cast, vid, title
        self.watch = EndWatch(vid, time.time())

    def paused(self):
        return self.cast.snapshot()[1] == "PAUSED"


def _remember(data):
    try:
        os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
        with open(STATE_FILE, "w") as f:
            json.dump(data, f)
    except OSError:
        log.info("YouTube state could not be saved")


def _finish(s, quit_app):
    """Stop watching s. False when another video or Stop already replaced it."""
    global _current
    if _current is not s:
        return False
    _current = None
    _remember({})
    try:
        if quit_app:
            s.cast.quit()
    except Exception as e:
        log.info(f"YouTube could not be closed on the Hub ({type(e).__name__})")
    s.cast.close()
    return True


def _watch(s):
    global _handing_over
    while _current is s:
        time.sleep(WATCH_S)
        try:
            verdict = s.watch.step(*s.cast.snapshot(), time.time())
        except Exception:
            log.exception("YouTube watch failed")
            verdict = "lost"
        if verdict == "lost" and _finish(s, quit_app=False):
            log.info("YouTube on the Hub was stopped or replaced")
        elif verdict == "ended":
            _handing_over = True
            try:
                if _finish(s, quit_app=True):
                    youtube_after.hand_over()
            except Exception:
                log.exception("YouTube hand-over failed")
            finally:
                _handing_over = False


def _begin(cast, vid, title):
    global _current
    old, _current = _current, Session(cast, vid, title)
    if old:
        old.cast.close()
    threading.Thread(target=_watch, args=(_current,), name="YouTubeHub", daemon=True).start()


def play(text, title=None, sleep=time.sleep, connect=HubCast):
    """Speaker on, wait for Bluetooth, play the video once on the Hub."""
    vid = video_id(text)
    if not vid:
        return {"ok": False, "error": "That YouTube link has no single video in it."}
    if not _play_lock.acquire(blocking=False):
        return {"ok": False, "error": "A YouTube video is already starting."}
    cast, s, notes = None, spotify_hub.load_settings(), []
    try:
        if s["tuya_device_id"]:
            if not tuya_on(spotify_hub.DEVICES_FILE, s["tuya_device_id"], s["tuya_dp"]):
                notes.append("speaker switch offline")
            sleep(s["bt_wait_s"])
        else:
            notes.append("no speaker switch chosen in Settings")
        cast = connect(s["hub_ip"])
        cast.play_video(vid)
        name = (title or "").strip()[:40] or "YouTube video"
        _begin(cast, vid, name)
        _remember({"video_id": vid, "title": name})
        return {"ok": True, "now_playing": f"{name} (YouTube)", "notes": notes,
                "source": "youtube"}
    except CastError as e:
        if cast:
            cast.close()
        return {"ok": False, "error": str(e), "notes": notes}
    finally:
        _play_lock.release()


def release():
    """Spotify was just started by hand: stop watching, leave the Hub alone."""
    s = _current
    if s:
        _finish(s, quit_app=False)


def is_playing():
    """True while a video plays (or hands over), so the speaker is left on."""
    s = _current
    return _handing_over or bool(s and not s.paused())


def now():
    """Same shape as spotify_controls.now_playing(), or None without a video."""
    s = _current
    if not s:
        return None
    ours = s.cast.snapshot()[3] in (s.vid, None, "")
    return {"ok": True, "idle": False, "source": "youtube", "playing": not s.paused(),
            "title": s.title if ours else (s.cast.media_title() or "YouTube video"),
            "artist": "YouTube", "device": spotify_hub.load_settings()["hub_name"],
            "art": f"https://i.ytimg.com/vi/{s.vid}/default.jpg" if ours else "",
            "shuffle": False, "smart_shuffle": False,
            "volume": s.cast.volume(), "can_volume": True}


def control(action, value=None):
    """Same answers as spotify_controls.control(), or None without a video."""
    s = _current
    if not s:
        return None
    try:
        if action == "stop":
            _finish(s, quit_app=True)
            return {"ok": True, "state": "stopped"}
        if action == "toggle":
            paused = s.paused()
            s.cast.resume() if paused else s.cast.pause()
            return {"ok": True, "state": "playing" if paused else "paused"}
        if action in ("volume", "vol_up", "vol_down"):
            vol = int(value) if action == "volume" else (
                s.cast.volume() + (VOL_STEP if action == "vol_up" else -VOL_STEP))
            vol = max(0, min(100, vol))
            s.cast.set_volume(vol)
            return {"ok": True, "volume": vol}
    except (TypeError, ValueError):
        return {"ok": False, "error": "Volume must be 0 to 100."}
    except Exception as e:
        log.info(f"YouTube control {action} failed ({type(e).__name__})")
        return {"ok": False, "error": "The Hub did not answer. Try again."}
    return {"ok": False, "error": "Not available for YouTube videos."}


def _pick_up(connect=HubCast):
    """After a dashboard restart: watch the video that was already playing."""
    try:
        with open(STATE_FILE) as f:
            old = json.load(f)
    except (OSError, ValueError):
        return False
    if not old.get("video_id") or _current:
        return False
    try:
        cast = connect(spotify_hub.load_settings()["hub_ip"])
    except CastError:
        return False
    time.sleep(WATCH_S)  # let the first media status arrive
    if cast.snapshot()[0] != YOUTUBE_APP or _current:
        cast.close()
        return False
    _begin(cast, old["video_id"], old.get("title") or "YouTube video")
    return True


def start():
    threading.Thread(target=_pick_up, name="YouTubePickUp", daemon=True).start()
