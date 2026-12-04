"""Spotify desktop-client sign-in (PKCE), used only to wake the Nest Hub over Cast.

Unofficial, same method as the maintained spotcast fork (Mincka/spotcast, 2026): the
Cast handshake needs a token from Spotify's desktop client id, not our own app's.
Sign-in is manual: the browser lands on http://127.0.0.1:8080/login?code=... (which
does not load) and the admin pastes that address into Settings.
The refresh token rotates on every use, so the new one is always saved.
"""
import base64
import hashlib
import json
import os
import secrets
import time
from urllib.parse import parse_qs, urlencode, urlparse

import requests

CLIENT_ID = "65b708073fc0480ea92a077233ca87bd"  # Spotify desktop app (public id)
REDIRECT_URI = "http://127.0.0.1:8080/login"
AUTHORIZE_URL = "https://accounts.spotify.com/authorize"
TOKEN_URL = "https://accounts.spotify.com/api/token"
SCOPES = ("streaming app-remote-control playlist-modify playlist-read user-modify "
          "user-modify-private user-personalized user-read-birthdate user-read-play-history "
          "user-read-playback-state user-read-email")
BASE_DIR = os.environ.get("APP_BASE_DIR", "/home/orangepi/flask")
TOKEN_FILE = os.path.join(BASE_DIR, "data/spotify_desktop_token.json")
PENDING_FILE = os.path.join(BASE_DIR, "data/spotify_pending_logins.json")
PENDING_TTL = 15 * 60


class DesktopAuthError(Exception):
    pass


def login_url():
    """Return (authorize_url, code_verifier, state). Keep verifier and state server-side."""
    verifier = secrets.token_urlsafe(64)[:96]
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    state = secrets.token_urlsafe(16)
    q = urlencode({"client_id": CLIENT_ID, "response_type": "code", "redirect_uri": REDIRECT_URI,
                   "code_challenge_method": "S256", "code_challenge": challenge,
                   "state": state, "scope": SCOPES})
    return f"{AUTHORIZE_URL}?{q}", verifier, state


def parse_pasted_url(url, expected_state):
    """Pull the code out of the pasted 127.0.0.1 address, checking state."""
    q = parse_qs(urlparse((url or "").strip()).query)
    if q.get("error"):
        raise DesktopAuthError("Spotify sign-in was cancelled")
    code = (q.get("code") or [""])[0]
    if not code:
        raise DesktopAuthError("That address has no code. Paste the full address from the address bar")
    if (q.get("state") or [""])[0] != expected_state:
        raise DesktopAuthError("That address is from a different sign-in. Start again")
    return code


def _save(tok, old=None):
    data = {"access_token": tok["access_token"],
            "refresh_token": tok.get("refresh_token") or (old or {}).get("refresh_token"),
            "expires_at": time.time() + int(tok.get("expires_in", 3600)) - 60}
    os.makedirs(os.path.dirname(TOKEN_FILE), exist_ok=True)
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f)
    os.chmod(TOKEN_FILE, 0o600)
    return data


def _post(form):
    try:
        r = requests.post(TOKEN_URL, data=dict(form, client_id=CLIENT_ID), timeout=10)
        data = r.json()
    except (requests.RequestException, ValueError):
        raise DesktopAuthError("Spotify sign-in server did not answer")
    if r.status_code != 200 or "access_token" not in data:
        raise DesktopAuthError(f"Spotify refused the wake-up sign-in ({r.status_code})")
    return data


def exchange(code, verifier):
    _save(_post({"grant_type": "authorization_code", "code": code,
                 "redirect_uri": REDIRECT_URI, "code_verifier": verifier}))


def is_connected():
    return os.path.exists(TOKEN_FILE)


def access_token():
    try:
        with open(TOKEN_FILE) as f:
            data = json.load(f)
    except (OSError, ValueError):
        raise DesktopAuthError("Hub wake-up not connected")
    if data.get("expires_at", 0) > time.time():
        return data["access_token"]
    if not data.get("refresh_token"):
        raise DesktopAuthError("Hub wake-up sign-in expired")
    return _save(_post({"grant_type": "refresh_token", "refresh_token": data["refresh_token"]}),
                 data)["access_token"]


def _pending_load():
    try:
        with open(PENDING_FILE) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    now = time.time()
    return {k: v for k, v in data.items() if now - v.get("ts", 0) < PENDING_TTL}


def _pending_write(data):
    os.makedirs(os.path.dirname(PENDING_FILE), exist_ok=True)
    fd = os.open(PENDING_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(data, f)


def pending_save(state, data):
    """Remember a sign-in on the Pi (not in the cookie, which polls can overwrite)."""
    pending = _pending_load()
    pending[state] = dict(data, ts=time.time())
    _pending_write(pending)


def pending_pop(state):
    """Return and forget a sign-in started in the last 15 minutes, else None."""
    pending = _pending_load()
    item = pending.pop(state or "", None)
    _pending_write(pending)
    if item:
        item.pop("ts", None)
    return item


def start_login():
    url, verifier, state = login_url()
    pending_save(state, {"verifier": verifier})
    return url


def finish_login(pasted_url):
    state = (parse_qs(urlparse((pasted_url or "").strip()).query).get("state") or [""])[0]
    item = pending_pop(state)
    if not item:
        raise DesktopAuthError('Sign-in not found or older than 15 minutes. Tap "Start wake-up sign-in" again')
    exchange(parse_pasted_url(pasted_url, state), item["verifier"])
