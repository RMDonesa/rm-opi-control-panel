"""Transport + volume controls for whatever Spotify is playing on (normally the Hub).
Uses the token from spotify_hub. Spotify has no real "stop": pause + rewind to 0."""
import requests

import spotify_hub
from spotify_hub import API, NotConnected, _h

VOL_STEP = 10
ACTIONS = ("toggle", "stop", "previous", "next", "shuffle", "vol_up", "vol_down")
OK = (200, 202, 204)


def _player(token, http):
    r = http.get(f"{API}/me/player", headers=_h(token), timeout=5)
    return (r.json() or {}) if r.status_code == 200 else None


def now_playing(http=requests):
    """What Spotify is playing right now, for the Home player after a refresh."""
    try:
        p = _player(spotify_hub.access_token(), http)
    except NotConnected as e:
        return {"ok": False, "error": f"{str(e) or 'Spotify not connected'}. Connect Spotify in Settings."}
    except requests.RequestException:
        return {"ok": False, "error": "Spotify did not answer."}
    if not p or not p.get("device"):
        return {"ok": True, "idle": True}
    item, dev = p.get("item") or {}, p["device"]
    names = [a.get("name") for a in item.get("artists") or [] if a.get("name")]
    show = (item.get("show") or {}).get("name")  # podcasts have a show, not artists
    imgs = (item.get("album") or {}).get("images") or item.get("images") or []
    return {"ok": True, "idle": False, "playing": bool(p.get("is_playing")),
            "shuffle": bool(p.get("shuffle_state")), "smart_shuffle": bool(p.get("smart_shuffle")),
            "title": item.get("name") or "", "artist": ", ".join(names) or show or "",
            "art": (imgs[-1] if imgs else {}).get("url", ""), "device": dev.get("name") or "",
            "volume": dev.get("volume_percent"), "can_volume": dev.get("supports_volume") is not False}


def control(action, http=requests, value=None):
    """Run one control action. Returns {'ok', 'state'?, 'volume'?, 'error'?}.
    action 'volume' sets an exact level (value 0-100) for the drag slider."""
    if action == "volume":
        try:
            value = max(0, min(100, int(value)))
        except (TypeError, ValueError):
            return {"ok": False, "error": "Volume must be 0 to 100."}
    elif action not in ACTIONS:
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
        elif action == "shuffle":
            target = (not bool(p.get("shuffle_state"))) if value is None else bool(value)
            r = http.put(f"{API}/me/player/shuffle", headers=h,
                         params={"state": "true" if target else "false"}, timeout=5)
            out["shuffle"] = target
            out["smart_shuffle"] = False
        else:
            vol = p["device"].get("volume_percent")
            if vol is None or p["device"].get("supports_volume") is False:
                return {"ok": False, "error": "This speaker does not allow volume control from Spotify."}
            step = VOL_STEP if action == "vol_up" else -VOL_STEP
            vol = value if action == "volume" else max(0, min(100, vol + step))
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
