"""After a YouTube video ends on the Hub, carry on with Spotify.

Setting after_youtube: 'resume' (last Spotify music), 'off', or the text/link of one of
the quick commands."""
import logging
import time

import requests

import spotify_hub
from spotify_hub import API, NotConnected, WakeError, _h

log = logging.getLogger(__name__)


def _busy_elsewhere(token, hub_name, http):
    """Name of another device Spotify is playing on now, so it is not taken away."""
    r = http.get(f"{API}/me/player", headers=_h(token), timeout=5)
    p = (r.json() or {}) if r.status_code == 200 else {}
    name = ((p.get("device") or {}).get("name") or "").strip()
    return name if p.get("is_playing") and name.lower() != hub_name.strip().lower() else None


def hand_over(http=requests, sleep=time.sleep):
    """Returns 'off', 'busy', 'playing' or 'failed'. Never touches the speaker plug."""
    s = spotify_hub.load_settings()
    choice = s["after_youtube"]
    if choice == "off" or not s["hub_name"]:
        return "off"
    try:
        token = spotify_hub.access_token()
        other = _busy_elsewhere(token, s["hub_name"], http)
        if other:
            log.info("YouTube ended: Spotify is busy on another device, left alone")
            return "busy"
        if choice != "resume":
            title = next((c["title"] for c in s["quick_commands"] if c["command"] == choice), None)
            r = spotify_hub.play(choice, sleep=sleep, http=http, title=title,
                                 auto_shuffle=True, speaker=False)
            log.info(f"YouTube ended: Spotify ok={r.get('ok')} {r.get('error', '')}")
            return "playing" if r.get("ok") else "failed"
        device = spotify_hub.hub_device(token, s, sleep, http)
        r = http.put(f"{API}/me/player/play", headers=_h(token),
                     params={"device_id": device}, timeout=5)
        log.info(f"YouTube ended: Spotify resume answered {r.status_code}")
        return "playing" if r.status_code in (200, 202, 204) else "failed"
    except (NotConnected, WakeError, requests.RequestException, ValueError) as e:
        log.info(f"YouTube ended: Spotify did not start ({type(e).__name__})")
        return "failed"
