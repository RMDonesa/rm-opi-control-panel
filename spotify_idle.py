"""Auto-off: when Spotify has not played for N minutes (Settings, idle_off_min),
pause it and switch the Hub speaker's Tuya plug off.

Only "armed" sessions are watched: armed when the dashboard starts or sees playback,
disarmed after switching off, so a plug switched on by hand for something else is
left alone and Spotify is not polled while nothing is going on."""
import json
import logging
import os
import threading
import time

import requests

import spotify_hub
from spotify_hub import API, NotConnected, _h
from tuya_power import tuya_off

CHECK_S = 60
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
        _write({"armed": True, "last_active": time.time() if now is None else now})


def check(now=None, http=requests, switch_off=tuya_off):
    """One pass. Returns 'disarmed', 'disabled', 'active', 'waiting' or 'off'."""
    with _lock:
        state = _read()
        if not state.get("armed"):
            return "disarmed"
        s = spotify_hub.load_settings()
        mins = int(s.get("idle_off_min") or 0)
        if mins <= 0:
            return "disabled"
        now = time.time() if now is None else now
        token, player = None, None
        try:
            token = spotify_hub.access_token()
            r = http.get(f"{API}/me/player", headers=_h(token), timeout=5)
            player = (r.json() or {}) if r.status_code == 200 else None
        except (NotConnected, requests.RequestException, ValueError):
            pass  # unknown counts as not playing; the countdown still runs
        if player and player.get("is_playing"):
            _write({"armed": True, "last_active": now})
            return "active"
        if now - state.get("last_active", now) < mins * 60:
            return "waiting"
        if token and player and player.get("device"):
            try:
                http.put(f"{API}/me/player/pause", headers=_h(token), timeout=5)
            except requests.RequestException:
                pass
        plug = "no speaker switch set"
        if s.get("tuya_device_id"):
            ok = switch_off(spotify_hub.DEVICES_FILE, s["tuya_device_id"], s["tuya_dp"])
            plug = "speaker switched off" if ok else "speaker switch offline"
        _write({"armed": False, "last_active": state.get("last_active"), "off_at": now})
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
