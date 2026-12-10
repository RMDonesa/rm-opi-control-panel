import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import spotify_controls  # noqa: E402


class Resp:
    def __init__(self, code, data=None):
        self.status_code, self._d = code, data

    def json(self):
        return self._d


class FakeHttp:
    def __init__(self, player):
        self.player, self.calls = player, []

    def get(self, url, **kw):
        return Resp(200, self.player) if self.player else Resp(204)

    def put(self, url, **kw):
        self.calls.append(("PUT", url.rsplit("/", 1)[-1], kw.get("params")))
        return Resp(204)

    def post(self, url, **kw):
        self.calls.append(("POST", url.rsplit("/", 1)[-1], None))
        return Resp(204)


def run(action, player, monkeypatch):
    monkeypatch.setattr(spotify_controls.spotify_hub, "access_token", lambda: "t")
    http = FakeHttp(player)
    return spotify_controls.control(action, http=http), http.calls


P = {"is_playing": True, "device": {"volume_percent": 95, "supports_volume": True}}


def test_toggle_pauses_when_playing(monkeypatch):
    out, calls = run("toggle", P, monkeypatch)
    assert out == {"ok": True, "state": "paused", "volume": 95} and calls[0][1] == "pause"


def test_toggle_resumes_when_paused(monkeypatch):
    out, calls = run("toggle", dict(P, is_playing=False), monkeypatch)
    assert out["state"] == "playing" and calls[0][1] == "play"


def test_stop_pauses_and_rewinds(monkeypatch):
    out, calls = run("stop", P, monkeypatch)
    assert [c[1] for c in calls] == ["pause", "seek"] and calls[1][2] == {"position_ms": 0}


def test_next_previous(monkeypatch):
    for a in ("next", "previous"):
        out, calls = run(a, P, monkeypatch)
        assert out["ok"] and calls == [("POST", a, None)]


def test_volume_clamped(monkeypatch):
    out, calls = run("vol_up", P, monkeypatch)
    assert out["volume"] == 100 and calls[0][2] == {"volume_percent": 100}
    out, _ = run("vol_down", P, monkeypatch)
    assert out["volume"] == 85


def test_nothing_playing(monkeypatch):
    out, calls = run("next", None, monkeypatch)
    assert not out["ok"] and not calls


def test_unknown_action(monkeypatch):
    assert not run("rm -rf", P, monkeypatch)[0]["ok"]


def test_set_exact_volume(monkeypatch):
    monkeypatch.setattr(spotify_controls.spotify_hub, "access_token", lambda: "t")
    http = FakeHttp(P)
    out = spotify_controls.control("volume", http=http, value="37")
    assert out["volume"] == 37 and http.calls[0][2] == {"volume_percent": 37}
    assert not spotify_controls.control("volume", http=http, value="loud")["ok"]


def test_now_playing(monkeypatch):
    monkeypatch.setattr(spotify_controls.spotify_hub, "access_token", lambda: "t")
    p = dict(P, shuffle_state=True, smart_shuffle=True,
             item={"name": "Halo", "artists": [{"name": "Beyoncé"}],
                   "album": {"images": [{"url": "big"}, {"url": "small"}]}},
             device=dict(P["device"], name="Living Room"))
    out = spotify_controls.now_playing(http=FakeHttp(p))
    assert out["title"] == "Halo" and out["artist"] == "Beyoncé" and out["art"] == "small"
    assert out["playing"] and out["volume"] == 95 and out["device"] == "Living Room"
    assert out["shuffle"] is True and out["smart_shuffle"] is True
    assert spotify_controls.now_playing(http=FakeHttp(None)) == {"ok": True, "idle": True}


def test_shuffle_toggle(monkeypatch):
    out, calls = run("shuffle", dict(P, shuffle_state=False), monkeypatch)
    assert out["ok"] and out["shuffle"] is True and out["smart_shuffle"] is False
    assert calls == [("PUT", "shuffle", {"state": "true"})]

    out, calls = run("shuffle", dict(P, shuffle_state=True, smart_shuffle=True), monkeypatch)
    assert out["ok"] and out["shuffle"] is False and out["smart_shuffle"] is False
    assert calls == [("PUT", "shuffle", {"state": "false"})]


def test_shuffle_explicit_value(monkeypatch):
    monkeypatch.setattr(spotify_controls.spotify_hub, "access_token", lambda: "t")
    http = FakeHttp(dict(P, shuffle_state=True))
    out = spotify_controls.control("shuffle", http=http, value=True)
    assert out["ok"] and out["shuffle"] is True
    assert http.calls == [("PUT", "shuffle", {"state": "true"})]
