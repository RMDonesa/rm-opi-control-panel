"""Spotify on the Nest Hub (spec: docs/superpowers/specs/2026-12-04-spotify-hub-design.md).
Secrets only from env: SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_SP_DC."""
import ipaddress
import json
import os
import re
import time
import unicodedata

import requests

from hub_wake import WakeError, wake_hub

TOP_N = 5
API = "https://api.spotify.com/v1"
ACCOUNTS = "https://accounts.spotify.com"
REDIRECT_URI = "https://rmdonesa.com/spotify/callback"
SCOPES = "user-read-playback-state user-modify-playback-state"
BASE_DIR = os.environ.get("APP_BASE_DIR", "/home/orangepi/flask")
SETTINGS_FILE = os.path.join(BASE_DIR, "config/spotify_hub.json")
TOKEN_FILE = os.path.join(BASE_DIR, "data/spotify_token.json")
DEVICES_FILE = os.path.join(BASE_DIR, "tuya/devices.json")
DEFAULT_SETTINGS = {"tuya_device_id": "", "tuya_dp": 1, "hub_ip": "10.0.100.69",
                    "hub_name": "", "bt_wait_s": 8}
WAKE_MSG = "The Hub is asleep for Spotify. Say 'Hey Google, play Spotify' once, then press play again."


class NotConnected(Exception):
    pass


def normalize(s):
    """Lowercase, strip accents and punctuation, drop ' - ...' / '(...)' suffixes."""
    s = (s or "").split(" - ")[0]
    s = re.sub(r"[\(\[].*?[\)\]]", " ", s)
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^\w\s]", "", s.lower())
    return re.sub(r"\s+", " ", s).strip()


def _items(results, kind):
    items = ((results or {}).get(kind) or {}).get("items") or []
    return [i for i in items if i][:TOP_N]


def _track_match(t):
    artist = (t.get("artists") or [{}])[0]
    return {"kind": "track", "name": t.get("name", ""), "subtitle": artist.get("name", ""),
            "context_uri": None, "track_uri": t.get("uri"), "artist_id": artist.get("id")}


def pick_match(query, results):
    """Pick artist (exact name) > track (exact title) > top playlist > top track."""
    q = normalize(query)
    artists = _items(results, "artists")
    tracks = _items(results, "tracks")
    playlists = _items(results, "playlists")
    for a in artists[:1]:
        if normalize(a.get("name")) == q:
            return {"kind": "artist", "name": a.get("name", ""), "subtitle": "Artist",
                    "context_uri": a.get("uri"), "track_uri": None, "artist_id": a.get("id")}
    for t in tracks:
        if normalize(t.get("name")) == q:
            return _track_match(t)
    if playlists:
        p = playlists[0]
        return {"kind": "playlist", "name": p.get("name", ""),
                "subtitle": (p.get("owner") or {}).get("display_name", "Playlist"),
                "context_uri": p.get("uri"), "track_uri": None, "artist_id": None}
    if tracks:
        return _track_match(tracks[0])
    return None


def load_settings():
    data = {}
    try:
        with open(SETTINGS_FILE) as f:
            data = json.load(f)
    except (OSError, ValueError):
        pass
    return {k: data.get(k, v) for k, v in DEFAULT_SETTINGS.items()}


def save_settings(new):
    """Merge known keys over current settings, coerce types, write, return result."""
    s = load_settings()
    new = new or {}
    if "tuya_device_id" in new:
        s["tuya_device_id"] = str(new["tuya_device_id"] or "").strip()
    if "hub_name" in new:
        s["hub_name"] = str(new["hub_name"] or "").strip()[:80]
    if "tuya_dp" in new:
        s["tuya_dp"] = max(1, min(int(new["tuya_dp"]), 255))
    if "bt_wait_s" in new:
        s["bt_wait_s"] = max(0, min(int(new["bt_wait_s"]), 15))
    if "hub_ip" in new:
        s["hub_ip"] = str(ipaddress.ip_address(str(new["hub_ip"]).strip()))
    os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
    with open(SETTINGS_FILE, "w") as f:
        json.dump(s, f, indent=2)
    return s


def _client():
    cid, secret = os.environ.get("SPOTIFY_CLIENT_ID"), os.environ.get("SPOTIFY_CLIENT_SECRET")
    if not cid or not secret:
        raise NotConnected("SPOTIFY_CLIENT_ID / SPOTIFY_CLIENT_SECRET missing in .env")
    return cid, secret


def authorize_url(state):
    cid, _ = _client()
    q = requests.compat.urlencode({"client_id": cid, "response_type": "code", "state": state,
                                   "redirect_uri": REDIRECT_URI, "scope": SCOPES})
    return f"{ACCOUNTS}/authorize?{q}"


def _save_token(tok, old=None):
    data = {"access_token": tok["access_token"],
            "refresh_token": tok.get("refresh_token") or (old or {}).get("refresh_token"),
            "expires_at": time.time() + int(tok.get("expires_in", 3600)) - 60}
    os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f)
    return data


def _token_request(form):
    r = requests.post(f"{ACCOUNTS}/api/token", data=form, auth=_client(), timeout=5)
    if r.status_code != 200:
        raise NotConnected(f"Spotify token request failed ({r.status_code})")
    return r.json()


def exchange_code(code):
    _save_token(_token_request({"grant_type": "authorization_code", "code": code,
                                "redirect_uri": REDIRECT_URI}))


def is_connected():
    return os.path.exists(TOKEN_FILE)


def access_token():
    try:
        with open(TOKEN_FILE) as f:
            data = json.load(f)
    except (OSError, ValueError):
        raise NotConnected("Spotify not connected")
    if data.get("expires_at", 0) > time.time():
        return data["access_token"]
    if not data.get("refresh_token"):
        raise NotConnected("Spotify sign-in expired")
    tok = _token_request({"grant_type": "refresh_token", "refresh_token": data["refresh_token"]})
    return _save_token(tok, data)["access_token"]


def tuya_on(devices_file, device_id, dp):
    """Switch a Tuya DP on locally. Returns False when offline or unknown."""
    try:
        import tinytuya
        with open(devices_file) as f:
            dev = next((d for d in json.load(f) if d.get("id") == device_id), None)
        if not dev or not dev.get("ip") or not dev.get("key"):
            return False
        out = tinytuya.OutletDevice(device_id, dev["ip"], dev["key"],
                                    connection_retry_limit=1, connection_retry_delay=0)
        out.set_socketTimeout(0.4)
        for v in (3.5, 3.4, 3.3, 3.1):
            try:
                out.set_version(v)
                res = out.set_status(True, int(dp))
                if res and "Error" not in str(res):
                    return True
            except Exception:
                continue
    except Exception:
        pass
    return False


def find_device(token, hub_name, http=requests):
    r = http.get(f"{API}/me/player/devices", headers=_h(token), timeout=5)
    want = (hub_name or "").strip().lower()
    for d in (r.json() or {}).get("devices", []) if r.status_code == 200 else []:
        if want and (d.get("name") or "").strip().lower() == want:
            return d.get("id")
    return None


def _h(token):
    return {"Authorization": f"Bearer {token}"}


def _body(match, token, http):
    if match["kind"] != "track":
        return {"context_uri": match["context_uri"]}
    uris = [match["track_uri"]]
    if match.get("artist_id"):
        r = http.get(f"{API}/artists/{match['artist_id']}/top-tracks", headers=_h(token),
                     params={"market": "from_token"}, timeout=5)
        if r.status_code == 200:
            uris += [t["uri"] for t in (r.json() or {}).get("tracks", [])
                     if t and t.get("uri") and t["uri"] not in uris]
    return {"uris": uris}


def play(query, sleep=time.sleep, http=requests):
    """Speaker on, wait for Bluetooth, play the best match on the Hub."""
    query = (query or "").strip()
    if not query:
        return {"ok": False, "error": "Type a song, artist or playlist first."}
    s, notes = load_settings(), []
    if s["tuya_device_id"]:
        if not tuya_on(DEVICES_FILE, s["tuya_device_id"], s["tuya_dp"]):
            notes.append("speaker switch offline")
        sleep(s["bt_wait_s"])
    else:
        notes.append("no speaker switch chosen in Settings")
    try:
        token = access_token()
        r = http.get(f"{API}/search", headers=_h(token), timeout=5,
                     params={"q": query[:200], "type": "track,artist,playlist", "limit": TOP_N})
        if r.status_code != 200:
            return {"ok": False, "error": f"Spotify search failed ({r.status_code})."}
        match = pick_match(query, r.json())
        if not match:
            return {"ok": False, "error": f"No Spotify results for \"{query}\".", "notes": notes}
        if not s["hub_name"]:
            return {"ok": False, "error": "Set the Hub name in Settings first.", "notes": notes}
        device = find_device(token, s["hub_name"], http)
        if not device:
            device = wake_hub(s["hub_ip"], os.environ.get("SPOTIFY_SP_DC", ""))
        r = http.put(f"{API}/me/player/play?device_id={device}", headers=_h(token),
                     json=_body(match, token, http), timeout=5)
        if r.status_code not in (200, 202, 204):
            return {"ok": False, "error": f"Spotify could not start playback ({r.status_code}).",
                    "notes": notes}
    except NotConnected as e:
        return {"ok": False, "error": f"{str(e) or 'Spotify not connected'}. Connect Spotify in Settings.",
                "notes": notes}
    except WakeError:
        return {"ok": False, "error": WAKE_MSG, "notes": notes}
    except requests.RequestException:
        return {"ok": False, "error": "Spotify did not answer. Try again.", "notes": notes}
    return {"ok": True, "now_playing": f"{match['name']} ({match['subtitle']})", "notes": notes}
