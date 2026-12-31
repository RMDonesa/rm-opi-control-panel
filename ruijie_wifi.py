"""Ruijie access points and their users for the Access points tab. Read-only.

Talks only to the master router (RUIJIE_HOST), which also knows the other access points.
The router locks its login for a minute after five wrong passwords, so a refused password is
not tried again for HOLD_SECONDS. Errors never hold the address used: it has the session id in it.
"""
import base64
import hashlib
import json
import os
import re
import threading
import time

import requests
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

TIMEOUT = 8
HOLD_SECONDS = 600
EXPIRED = {"401", "403", "-1"}
KEY_IN_PAGE = re.compile(r"GibberishAES\.enc\([^,]+,\s*[\"']([^\"']+)[\"']")


class RuijieError(Exception):
    """`code` tells the page what to say: setup, password or offline."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


class _Expired(Exception):
    pass


def encrypt(text, passphrase, salt=None):
    """What the router's own login page does: OpenSSL "Salted__" AES-256-CBC with an MD5 key."""
    salt = salt or os.urandom(8)
    block, derived = b"", b""
    while len(derived) < 48:
        block = hashlib.md5(block + passphrase.encode() + salt).digest()
        derived += block
    data = text.encode()
    pad = 16 - len(data) % 16
    enc = Cipher(algorithms.AES(derived[:32]), modes.CBC(derived[32:48])).encryptor()
    body = enc.update(data + bytes([pad]) * pad) + enc.finalize()
    return base64.b64encode(b"Salted__" + salt + body).decode()


def _int(value):
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _user(row):
    wired = row.get("connectType") != "wireless"
    return {
        "name": row.get("name") or row.get("hostName") or "",
        "ip": row.get("userIp") or "", "mac": row.get("mac") or "", "wired": wired,
        "ssid": "" if wired else row.get("ssid") or "", "band": "" if wired else row.get("band") or "",
        "signal": None if wired else _int(row.get("rssi")),
    }


def summarize(ap_rows, user_rows):
    """Access points with their users. Users of an unknown access point go in `other_users`."""
    aps = {}
    for r in ap_rows:
        aps[r.get("serialNumber")] = {
            "sn": r.get("serialNumber") or "", "name": r.get("hostName") or r.get("devModel") or "",
            "model": r.get("devModel") or "", "ip": r.get("ip") or "", "online": r.get("status") == "ON",
            "version": (r.get("software") or "").split(";")[0],
            "channels": [f"{b} ch {c}" for b, c in
                         zip((r.get("band") or "").split(","), (r.get("channel") or "").split(",")) if b and c],
            "users": [],
        }
    other = []
    for r in user_rows:
        (aps[r["sn"]]["users"] if r.get("sn") in aps else other).append(_user(r))
    return {"access_points": list(aps.values()), "other_users": other, "total_users": len(user_rows)}


class RuijieClient:
    def __init__(self, host, password, http=None):
        self.base = f"http://{host}/cgi-bin/luci"
        self.password = password
        self.http = http or requests.Session()
        self.sid = None
        self.hold_until = 0
        self.lock = threading.Lock()

    def _call(self, send, *args, **kwargs):
        try:
            return send(*args, timeout=TIMEOUT, **kwargs)
        except requests.RequestException as e:
            raise RuijieError("offline", f"The router did not answer ({type(e).__name__})") from None

    @staticmethod
    def _json(reply):
        try:
            body = reply.json()
        except ValueError:
            body = None
        if not isinstance(body, dict):
            raise RuijieError("offline", f"The router sent an unreadable answer (HTTP {reply.status_code})")
        return body

    def _login(self):
        if time.monotonic() < self.hold_until:
            raise RuijieError("password", "The router refused the saved password")
        page = self._call(self.http.get, f"{self.base}/")
        key = KEY_IN_PAGE.search(page.text)
        if not key:
            raise RuijieError("offline", "The router's login page was not recognised")
        params = {"username": "admin", "time": str(int(time.time())), "encry": True,
                  "pwd": encrypt(self.password, key[1])}
        data = self._json(self._call(self.http.post, f"{self.base}/api/auth",
                                     json={"method": "login", "params": params})).get("data")
        if isinstance(data, dict) and data.get("sid"):
            self.sid = data["sid"]
            return
        if isinstance(data, dict) and data.get("reload"):  # the key changed in between
            raise RuijieError("offline", "The router changed its login key, trying again")
        self.hold_until = time.monotonic() + HOLD_SECONDS
        raise RuijieError("password", "The router refused the saved password")

    def _get(self, module, data=None):
        params = {"module": module, "device": "pc"}
        if data:
            params["data"] = data
        reply = self._call(self.http.post, f"{self.base}/api/cmd", params={"auth": self.sid},
                           json={"method": "devSta.get", "params": params})
        if reply.status_code in (401, 403):
            raise _Expired
        body = self._json(reply)
        if str(body.get("code")) in EXPIRED or str(body.get("rcode")) in EXPIRED:
            raise _Expired
        out = body.get("data")
        try:
            rows = (json.loads(out) if isinstance(out, str) else out)["list"]
        except (ValueError, TypeError, KeyError):
            rows = None
        if not isinstance(rows, list):
            raise RuijieError("offline", f"The router did not send its {module}")
        return rows

    def _read(self):
        return summarize(self._get("ap_list"), self._get("user_list", {"devType": "all", "dataType": "timely"}))

    def overview(self):
        if not self.password:
            raise RuijieError("setup", "RUIJIE_PASSWORD is not set")
        with self.lock:
            try:
                if self.sid:
                    return self._read()
            except _Expired:
                self.sid = None
            self._login()
            try:
                return self._read()
            except _Expired:
                self.sid = None
                raise RuijieError("offline", "The router ended the session") from None


client = RuijieClient(os.getenv("RUIJIE_HOST") or "10.0.100.10", os.getenv("RUIJIE_PASSWORD") or "")
