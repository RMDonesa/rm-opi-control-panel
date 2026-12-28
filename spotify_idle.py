"""Spotify watcher for the Hub speaker's Tuya plug.

Auto-on: when playback STARTS on the Hub (e.g. "Hey Google, play ..."), switch the
plug on. Only the start (not-playing -> playing) counts, so a plug switched off by
hand while music plays is left off.

Auto-off: when Spotify has not played for N minutes (Settings, idle_off_min),
pause it and switch the plug off. Only "armed" sessions are switched off: armed when
the dashboard starts or sees playback, disarmed after switching off, so a plug
switched on by hand for something else is left alone.

A YouTube video on the Hub (youtube_hub.py) counts as playing."""
import json
import logging
import os
import threading
import time

import requests

import spotify_hub
import youtube_hub
from spotify_hub import API, NotConnected, _h
from tuya_power import tuya_off, tuya_on

CHECK_S = 10  # also how soon a voice-started song turns the speaker on
STATE_FILE = os.path.join(spotify_hub.BASE_DIR, "data/spotify_idle.json")
log = logging.getLogger(__name__)
_lock = threading.Lock()


def _read():
    try:
        with open(STATE_FILE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def _write(state):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)


def arm(now=None):
    """Something is playing or was just used: (re)start the idle countdown."""
    with _lock:
        # keep "playing" so arming during playback doesn't look like a new start
        _write({"armed": True, "last_active": time.time() if now is None else now,
                "playing": _read().get("playing", False)})


def _on_hub(player, s):
    want = (s.get("hub_name") or "").strip().lower()
    name = ((player.get("device") or {}).get("name") or "").strip().lower()
    return bool(want) and name == want


def check(now=None, http=requests, switch_off=tuya_off, switch_on=tuya_on):
    """One pass. Returns 'on', 'disarmed', 'disabled', 'active', 'waiting' or 'off'."""
    with _lock:
        state = _read()
        s = spotify_hub.load_settings()
        now = time.time() if now is None else now
        if youtube_hub.is_playing():
            # "playing" so Spotify taking over afterwards is not a new start for the plug
            _write({"armed": True, "last_active": now, "playing": True})
            return "active"
        token, player = None, None
        try:
            token = spotify_hub.access_token()
            r = http.get(f"{API}/me/player", headers=_h(token), timeout=5)
            if r.status_code == 200:
                player = r.json() or {}
            elif r.status_code == 204:
                player = {}  # nothing active: a real "not playing"
        except (NotConnected, requests.RequestException, ValueError):
            pass  # unknown counts as not playing; the countdown still runs
        playing = bool(player and player.get("is_playing"))
        mins = int(s.get("idle_off_min") or 0)
        if playing:
            started = not state.get("playing")
            _write({"armed": True, "last_active": now, "playing": True})
            if started and s.get("tuya_device_id") and _on_hub(player, s):
                ok = switch_on(spotify_hub.DEVICES_FILE, s["tuya_device_id"], s["tuya_dp"])
                log.info("Spotify started on the Hub: speaker "
                         + ("switched on" if ok else "switch offline"))
                return "on"
            return "active"
        if state.get("playing") and player is not None:
            state["playing"] = False  # only a real "not playing" answer ends a play
            _write(state)
        if not state.get("armed"):
            return "disarmed"
        if mins <= 0:
            return "disabled"
        if now - state.get("last_active", now) < mins * 60:
            return "waiting"
        if token and player and player.get("device"):
            try:
                http.put(f"{API}/me/player/pause", headers=_h(token), timeout=5)
            except requests.RequestException:
                pass
        youtube_hub.control("stop")  # a paused video, if any
        plug = "no speaker switch set"
        if s.get("tuya_device_id"):
            ok = switch_off(spotify_hub.DEVICES_FILE, s["tuya_device_id"], s["tuya_dp"])
            plug = "speaker switched off" if ok else "speaker switch offline"
        _write({"armed": False, "last_active": state.get("last_active"), "off_at": now,
                "playing": False})
        log.info(f"Spotify idle {mins} min: paused, {plug}")
        return "off"


def _loop():
    while True:
        time.sleep(CHECK_S)
        try:
            check()
        except Exception:
            log.exception("Spotify idle check failed")


def start():
    threading.Thread(target=_loop, name="SpotifyIdle", daemon=True).start()
