"""Transport + volume controls for whatever Spotify is playing on (normally the Hub).
Uses the token from spotify_hub. Spotify has no real "stop": pause + rewind to 0."""
import requests

import spotify_hub
from spotify_hub import API, NotConnected, _h

VOL_STEP = 10
ACTIONS = ("toggle", "stop", "previous", "next", "vol_up", "vol_down")
OK = (200, 202, 204)


def _player(token, http):
    r = http.get(f"{API}/me/player", headers=_h(token), timeout=5)
    return (r.json() or {}) if r.status_code == 200 else None


def control(action, http=requests):
    """Run one control action. Returns {'ok', 'state'?, 'volume'?, 'error'?}."""
    if action not in ACTIONS:
        return {"ok": False, "error": "Unknown control."}
    try:
        token = spotify_hub.access_token()
        h = _h(token)
        p = _player(token, http)
        if not p or not p.get("device"):
            return {"ok": False, "error": "Nothing is playing on Spotify right now."}
        out = {"ok": True, "volume": p["device"].get("volume_percent")}
        if action == "toggle":
            if p.get("is_playing"):
                r = http.put(f"{API}/me/player/pause", headers=h, timeout=5)
                out["state"] = "paused"
            else:
                r = http.put(f"{API}/me/player/play", headers=h, timeout=5)
                out["state"] = "playing"
        elif action == "stop":
            r = http.put(f"{API}/me/player/pause", headers=h, timeout=5)
            if r.status_code in OK:
                http.put(f"{API}/me/player/seek", headers=h, params={"position_ms": 0}, timeout=5)
            out["state"] = "stopped"
        elif action in ("previous", "next"):
            r = http.post(f"{API}/me/player/{action}", headers=h, timeout=5)
            out["state"] = "playing"
        else:
            vol = p["device"].get("volume_percent")
            if vol is None or p["device"].get("supports_volume") is False:
                return {"ok": False, "error": "This speaker does not allow volume control from Spotify."}
            vol = max(0, min(100, vol + (VOL_STEP if action == "vol_up" else -VOL_STEP)))
            r = http.put(f"{API}/me/player/volume", headers=h,
                         params={"volume_percent": vol}, timeout=5)
            out["volume"] = vol
        if r.status_code not in OK:
            return {"ok": False, "error": f"Spotify refused that ({r.status_code})."}
        return out
    except NotConnected as e:
        return {"ok": False, "error": f"{str(e) or 'Spotify not connected'}. Connect Spotify in Settings."}
    except requests.RequestException:
        return {"ok": False, "error": "Spotify did not answer. Try again."}
