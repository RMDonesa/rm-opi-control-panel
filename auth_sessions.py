"""Server-side login registry for the Flask cookie session.

Flask's default session is a signed cookie, so clearing it on logout cannot stop
an older copy coming back (a poll that was in flight re-sends Set-Cookie with
the old contents). Each login therefore gets a random `sid`; the sid is listed
here, and a session whose sid is not listed is treated as logged out.

Store: data/auth_sessions.json  {sid: {"email": ..., "last_seen": epoch}}
"""
import json
import os
import secrets
import threading
import time

from flask.sessions import SecureCookieSessionInterface

_LOCK = threading.Lock()
_TOUCH_EVERY = 3600  # write last_seen at most once an hour per sid


class AuthSessions:
    def __init__(self, path, lifetime_seconds):
        self.path = path
        self.lifetime = int(lifetime_seconds)
        self._data = self._load()

    def _load(self):
        try:
            with open(self.path) as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def _save(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = self.path + '.tmp'
        with open(tmp, 'w') as f:
            json.dump(self._data, f)
        os.replace(tmp, self.path)

    def _prune(self, now):
        cutoff = now - self.lifetime
        for sid in [s for s, v in self._data.items() if v.get('last_seen', 0) < cutoff]:
            del self._data[sid]

    def create(self, email, label=""):
        now = time.time()
        sid = secrets.token_urlsafe(24)
        with _LOCK:
            self._prune(now)
            self._data[sid] = {'email': email, 'last_seen': now, **({'label': label} if label else {})}
            self._save()
        return sid

    def is_active(self, sid):
        """True if sid is listed and unexpired; refreshes its last_seen."""
        if not sid:
            return False
        now = time.time()
        with _LOCK:
            entry = self._data.get(sid)
            if not entry:
                return False
            if now - entry.get('last_seen', 0) > self.lifetime:
                del self._data[sid]
                self._save()
                return False
            if now - entry.get('last_seen', 0) > _TOUCH_EVERY:
                entry['last_seen'] = now
                self._save()
        return True

    def entries(self):
        """Unexpired logins, newest first: [{"sid", "email", "label", "last_seen"}]."""
        cutoff = time.time() - self.lifetime
        with _LOCK:
            found = [{"sid": sid, "email": v.get("email", ""),
                      "label": v.get("label", ""), "last_seen": v.get("last_seen", 0)}
                     for sid, v in self._data.items() if v.get("last_seen", 0) >= cutoff]
        return sorted(found, key=lambda e: e["last_seen"], reverse=True)

    def revoke(self, sid):
        if not sid:
            return
        with _LOCK:
            if self._data.pop(sid, None) is not None:
                self._save()


class RequestAwareSessionInterface(SecureCookieSessionInterface):
    """Secure flag follows the request: set over HTTPS (opi.rmdonesa.com via
    the proxy, see ProxyFix x_proto), left off on plain-HTTP LAN access so
    logging in at the Pi's LAN address still works."""

    def get_cookie_secure(self, app):
        from flask import request
        try:
            return bool(request.is_secure)
        except RuntimeError:
            return bool(app.config.get('SESSION_COOKIE_SECURE'))
