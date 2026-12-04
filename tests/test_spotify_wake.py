import base64
import hashlib
import json
import os
import sys
from urllib.parse import parse_qs, urlparse

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import spotify_desktop as sd  # noqa: E402
import hub_wake as hw  # noqa: E402


# ---------- desktop sign-in (PKCE) ----------
def test_login_url_has_pkce_s256():
    url, verifier, state = sd.login_url()
    q = parse_qs(urlparse(url).query)
    assert q["client_id"] == [sd.CLIENT_ID]
    assert q["redirect_uri"] == ["http://127.0.0.1:8080/login"]
    assert q["code_challenge_method"] == ["S256"]
    expect = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b"=").decode()
    assert q["code_challenge"] == [expect] and q["state"] == [state]
    assert "streaming" in q["scope"][0]


def test_parse_pasted_url_ok():
    assert sd.parse_pasted_url("http://127.0.0.1:8080/login?code=abc&state=s1", "s1") == "abc"


@pytest.mark.parametrize("url,msg", [
    ("http://127.0.0.1:8080/login?error=access_denied&state=s1", "cancelled"),
    ("http://127.0.0.1:8080/login?state=s1", "no code"),
    ("http://127.0.0.1:8080/login?code=abc&state=other", "different sign-in"),
])
def test_parse_pasted_url_errors(url, msg):
    with pytest.raises(sd.DesktopAuthError, match=msg):
        sd.parse_pasted_url(url, "s1")


class Resp:
    def __init__(self, data, status=200):
        self._d, self.status_code = data, status

    def json(self):
        return self._d


def test_refresh_rotates_and_saves(monkeypatch, tmp_path):
    f = tmp_path / "t.json"
    f.write_text(json.dumps({"access_token": "old", "refresh_token": "r1", "expires_at": 0}))
    monkeypatch.setattr(sd, "TOKEN_FILE", str(f))
    sent = {}

    def post(url, data=None, timeout=None):
        sent.update(data)
        return Resp({"access_token": "new", "refresh_token": "r2", "expires_in": 3600})

    monkeypatch.setattr(sd.requests, "post", post)
    assert sd.access_token() == "new"
    assert sent["refresh_token"] == "r1" and sent["client_id"] == sd.CLIENT_ID
    assert json.loads(f.read_text())["refresh_token"] == "r2"
    assert oct(os.stat(f).st_mode & 0o777) == "0o600"


def test_access_token_missing(monkeypatch, tmp_path):
    monkeypatch.setattr(sd, "TOKEN_FILE", str(tmp_path / "none.json"))
    with pytest.raises(sd.DesktopAuthError, match="not connected"):
        sd.access_token()


# ---------- Cast handshake ----------
def test_handshake_flow():
    sent, calls = [], []

    def refresh(token, client_id, device_id):
        calls.append((token, client_id, device_id))
        return "BLOB"

    h = hw.Handshake("Living Room display", send=sent.append, refresh=refresh, token="tok")
    h.on_launched()
    assert sent[0] == {"type": "getInfo", "payload": {
        "remoteName": "Living Room display",
        "deviceID": hashlib.md5(b"Living Room display").hexdigest(),
        "deviceAPI_isGroup": False}}
    h.on_message({"type": "getInfoResponse", "payload": {"clientID": "c1", "deviceID": "d1"}})
    assert calls == [("tok", "c1", "d1")]
    assert sent[1] == {"type": "addUser", "payload": {"blob": "BLOB", "tokenType": "accessToken"}}
    assert not h.done.is_set()
    h.on_message({"type": "addUserResponse"})
    assert h.done.is_set() and h.error is None and h.device_id == "d1"


def test_handshake_add_user_error():
    h = hw.Handshake("x", send=lambda m: None, refresh=lambda *a: "B", token="t")
    h.on_message({"type": "addUserError", "payload": {}})
    assert h.done.is_set() and "refused" in h.error


def test_handshake_refresh_failure():
    def bad(*a):
        raise hw.WakeError("device-auth 401")
    h = hw.Handshake("x", send=lambda m: None, refresh=bad, token="t")
    h.on_message({"type": "getInfoResponse", "payload": {"clientID": "c", "deviceID": "d"}})
    assert h.done.is_set() and "401" in h.error


def test_wake_hub_glue_with_fake_cast(monkeypatch):
    import types
    seen = {}

    class BaseController:
        def __init__(self, ns, app):
            self.ns, self.app = ns, app

        def launch(self, callback_function=None, force_launch=False):
            callback_function(True, None)

        def send_message(self, data, **k):
            seen.setdefault("sent", []).append(data["type"])
            if data["type"] == "getInfo":
                self.receive_message(None, {"type": "getInfoResponse",
                                            "payload": {"clientID": "c", "deviceID": "dev9"}})
            elif data["type"] == "addUser":
                self.receive_message(None, {"type": "addUserResponse"})

    class Cast:
        def wait(self, timeout=None): pass
        def register_handler(self, h): seen["ns"] = h.ns
        def disconnect(self, timeout=None, blocking=True): seen["closed"] = True

    def from_host(host, **k):
        seen["host"] = host
        return Cast()

    info = types.SimpleNamespace(friendly_name="Living Room Display", model_name="Google Nest Hub",
                                 uuid="u1")
    pc = types.SimpleNamespace(get_chromecast_from_host=from_host,
                               dial=types.SimpleNamespace(get_device_info=lambda h, timeout=None: info))
    monkeypatch.setitem(sys.modules, "pychromecast", pc)
    monkeypatch.setitem(sys.modules, "pychromecast.controllers",
                        types.SimpleNamespace(BaseController=BaseController))
    monkeypatch.setattr(sd, "access_token", lambda: "tok")
    monkeypatch.setattr(hw, "device_auth", lambda *a: "BLOB")
    assert hw.wake_hub("10.0.100.69", timeout=1) == "dev9"
    assert seen["host"] == ("10.0.100.69", 8009, "u1", "Google Nest Hub", "Living Room Display")
    assert seen["sent"] == ["getInfo", "addUser"] and seen["closed"] and seen["ns"] == hw.NAMESPACE


# ---------- server-side pending sign-ins (cookie session was racy) ----------
@pytest.fixture
def pending(monkeypatch, tmp_path):
    monkeypatch.setattr(sd, "PENDING_FILE", str(tmp_path / "pending.json"))
    return tmp_path


def test_pending_roundtrip_single_use(pending):
    sd.pending_save("s1", {"verifier": "v1"})
    assert sd.pending_pop("s1") == {"verifier": "v1"}
    assert sd.pending_pop("s1") is None


def test_pending_expires(pending, monkeypatch):
    sd.pending_save("s1", {"verifier": "v1"})
    real = sd.time.time
    monkeypatch.setattr(sd.time, "time", lambda: real() + 16 * 60)
    assert sd.pending_pop("s1") is None


def test_finish_login_uses_saved_verifier(pending, monkeypatch):
    url, verifier, state = sd.login_url()
    sd.pending_save(state, {"verifier": verifier})
    got = {}
    monkeypatch.setattr(sd, "exchange", lambda code, v: got.update(code=code, v=v))
    sd.finish_login(f"http://127.0.0.1:8080/login?code=abc&state={state}&ubi=x")
    assert got == {"code": "abc", "v": verifier}


def test_finish_login_unknown_state(pending):
    with pytest.raises(sd.DesktopAuthError, match="Start wake-up sign-in"):
        sd.finish_login("http://127.0.0.1:8080/login?code=abc&state=nope")
