"""Spotify on the Nest Hub (spec: docs/superpowers/specs/2026-12-04-spotify-hub-design.md).
Secrets only from env: SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET."""
import ipaddress
import json
import os
import re
import time
import unicodedata

import requests

from hub_wake import WakeError, wake_hub
from tuya_power import tuya_on  # noqa: F401  (patched in tests)

TOP_N = 5
API = "https://api.spotify.com/v1"
ACCOUNTS = "https://accounts.spotify.com"
REDIRECT_URI = "https://opi.rmdonesa.com/spotify/callback"
SCOPES = "user-read-playback-state user-modify-playback-state"
BASE_DIR = os.environ.get("APP_BASE_DIR", "/home/orangepi/flask")
SETTINGS_FILE = os.path.join(BASE_DIR, "config/spotify_hub.json")
TOKEN_FILE = os.path.join(BASE_DIR, "data/spotify_token.json")
DEVICES_FILE = os.path.join(BASE_DIR, "tuya/devices.json")
DEFAULT_SETTINGS = {"tuya_device_id": "", "tuya_dp": 1, "hub_ip": "10.0.100.69",
                    "hub_name": "", "bt_wait_s": 8, "idle_off_min": 30, "quick_commands": [],
                    "after_youtube": "resume"}  # or "off", or a quick command (youtube_after.py)
WAKE_MSG = "The Hub is asleep for Spotify. Say 'Hey Google, play Spotify' once, then press play again."
_SPOTIFY_URL_RE = re.compile(
    r"^https?://open\.spotify\.com/(?:intl-[a-z]{2}/)?(track|album|playlist|artist|episode|show)/([A-Za-z0-9]+)(?:[/?#].*)?$",
    re.IGNORECASE,
)
_SPOTIFY_URI_RE = re.compile(
    r"^spotify:(track|album|playlist|artist|episode|show):([A-Za-z0-9]+)$",
    re.IGNORECASE,
)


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


def _clean_commands(raw, strict=False):
    if not isinstance(raw, list):
        if strict:
            raise ValueError("quick_commands must be a list")
        return []
    cleaned = []
    for item in raw[:24]:
        if not isinstance(item, dict):
            continue
        title = str(item.get("title") or "").strip()[:40]
        command = str(item.get("command") or "").strip()[:200]
        if not title and not command:
            continue
        if not command:
            if strict:
                raise ValueError(f'Command is required for "{title}"')
            continue
        cleaned.append({"title": title or command[:40], "command": command})
    return cleaned


def _direct_match(query, title=None):
    """Match a pasted Spotify link or URI directly without calling /search."""
    m = _SPOTIFY_URI_RE.match(query) or _SPOTIFY_URL_RE.match(query)
    if not m:
        return None
    kind, sid = m.group(1).lower(), m.group(2)
    uri = f"spotify:{kind}:{sid}"
    label = (title or "").strip()[:40] or f"Spotify {kind}"
    is_single = kind in ("track", "episode")
    return {"kind": kind, "name": label, "subtitle": kind.capitalize(),
            "context_uri": None if is_single else uri,
            "track_uri": uri if is_single else None, "artist_id": None}


def load_settings():
    data = {}
    try:
        with open(SETTINGS_FILE) as f:
            data = json.load(f)
    except (OSError, ValueError):
        pass
    s = {k: data.get(k, v) for k, v in DEFAULT_SETTINGS.items()}
    s["quick_commands"] = _clean_commands(s.get("quick_commands"))
    return s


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
    if "idle_off_min" in new:  # 0 = never switch off
        s["idle_off_min"] = max(0, min(int(new["idle_off_min"]), 240))
    if "hub_ip" in new:
        s["hub_ip"] = str(ipaddress.ip_address(str(new["hub_ip"]).strip()))
    if "quick_commands" in new:
        s["quick_commands"] = _clean_commands(new["quick_commands"], strict=True)
    if "after_youtube" in new:
        s["after_youtube"] = str(new["after_youtube"] or "resume").strip()[:200]
    if s["after_youtube"] not in ("resume", "off", *(c["command"] for c in s["quick_commands"])):
        s["after_youtube"] = "resume"  # its quick command was removed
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


def start_auth():
    """Authorize URL whose state is remembered on the Pi (cookie sessions get overwritten)."""
    import secrets
    from spotify_desktop import pending_save
    state = secrets.token_urlsafe(16)
    url = authorize_url(state)
    pending_save("web:" + state, {})
    return url


def check_auth_state(state):
    from spotify_desktop import pending_pop
    return bool(state) and pending_pop("web:" + state) is not None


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


def find_device(token, hub_name, http=requests):
    r = http.get(f"{API}/me/player/devices", headers=_h(token), timeout=5)
    want = (hub_name or "").strip().lower()
    for d in (r.json() or {}).get("devices", []) if r.status_code == 200 else []:
        if want and (d.get("name") or "").strip().lower() == want:
            return d.get("id")
    return None


def hub_device(token, s, sleep=time.sleep, http=requests):
    """The Hub's Spotify device id, waking it when it is not listed."""
    device = find_device(token, s["hub_name"], http)
    if device:
        return device
    guess = wake_hub(s["hub_ip"])
    for _ in range(5):
        device = find_device(token, s["hub_name"], http)
        if device:
            break
        sleep(1)
    return device or guess


def _h(token):
    return {"Authorization": f"Bearer {token}"}


def _body(match, token, http):
    if match["kind"] not in ("track", "episode"):
        return {"context_uri": match["context_uri"]}
    # Top-tracks/recommendations are 403 for personal apps: queue more by the artist via search.
    uris, seen = [match["track_uri"]], {normalize(match["name"])}
    queue_artist = match["kind"] == "track" and match.get("artist_id") and match.get("subtitle")
    for offset in ((0, 5, 10, 15) if queue_artist else ()):  # search pages are 5 long
        if len(uris) > 10:
            break
        r = http.get(f"{API}/search", headers=_h(token), timeout=5, params={
            "q": f'artist:"{match["subtitle"]}"', "type": "track", "limit": 5, "offset": offset})
        for t in (r.json() or {}).get("tracks", {}).get("items", []) if r.status_code == 200 else []:
            key = normalize((t or {}).get("name"))
            if t and t.get("uri") and key not in seen:  # skips lives/remasters of the same song
                uris.append(t["uri"])
                seen.add(key)
    return {"uris": uris}


def _ensure_shuffle(token, device, http):
    """Enable Spotify shuffle when not already on (keeps Smart Shuffle if active)."""
    try:
        r = http.get(f"{API}/me/player", headers=_h(token), timeout=5)
        if r.status_code == 200:
            p = r.json() or {}
            if p.get("smart_shuffle") or p.get("shuffle_state"):
                return True, bool(p.get("smart_shuffle"))
        r = http.put(f"{API}/me/player/shuffle", headers=_h(token),
                     params={"state": "true", "device_id": device}, timeout=5)
        return r.status_code in (200, 202, 204), False
    except requests.RequestException:
        return False, False


def play(query, sleep=time.sleep, http=requests, title=None, auto_shuffle=False,
         speaker=True):
    """Speaker on (unless speaker=False), wait for Bluetooth, play the best match on the Hub."""
    query = (query or "").strip()
    if not query:
        return {"ok": False, "error": "Type a song, artist or playlist first."}
    s, notes = load_settings(), []
    if not speaker:
        pass
    elif s["tuya_device_id"]:
        if not tuya_on(DEVICES_FILE, s["tuya_device_id"], s["tuya_dp"]):
            notes.append("speaker switch offline")
        sleep(s["bt_wait_s"])
    else:
        notes.append("no speaker switch chosen in Settings")
    shuffled, smart_shuffle = False, False
    try:
        token = access_token()
        match = _direct_match(query, title=title)
        if not match:
            r = http.get(f"{API}/search", headers=_h(token), timeout=5,
                         params={"q": query[:200], "type": "track,artist,playlist", "limit": TOP_N})
            if r.status_code != 200:
                return {"ok": False, "error": f"Spotify search failed ({r.status_code})."}
            match = pick_match(query, r.json())
        if not match:
            return {"ok": False, "error": f"No Spotify results for \"{query}\".", "notes": notes}
        if not s["hub_name"]:
            return {"ok": False, "error": "Set the Hub name in Settings first.", "notes": notes}
        device = hub_device(token, s, sleep, http)
        r = http.put(f"{API}/me/player/play?device_id={device}", headers=_h(token),
                     json=_body(match, token, http), timeout=5)
        if r.status_code not in (200, 202, 204):
            return {"ok": False, "error": f"Spotify could not start playback ({r.status_code}).",
                    "notes": notes}
        if auto_shuffle or match["kind"] == "playlist":
            shuffled, smart_shuffle = _ensure_shuffle(token, device, http)
    except NotConnected as e:
        return {"ok": False, "error": f"{str(e) or 'Spotify not connected'}. Connect Spotify in Settings.",
                "notes": notes}
    except WakeError:
        return {"ok": False, "error": WAKE_MSG, "notes": notes}
    except requests.RequestException:
        return {"ok": False, "error": "Spotify did not answer. Try again.", "notes": notes}
    out = {"ok": True, "now_playing": f"{match['name']} ({match['subtitle']})", "notes": notes}
    if shuffled:
        out["shuffle"] = True
        out["smart_shuffle"] = smart_shuffle
    return out
