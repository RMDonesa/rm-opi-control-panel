import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import spotify_idle  # noqa: E402
from test_spotify_controls import FakeHttp  # noqa: E402

SET = {"idle_off_min": 30, "tuya_device_id": "plug1", "tuya_dp": 1}


def setup(monkeypatch, tmp_path, settings=SET):
    monkeypatch.setattr(spotify_idle, "STATE_FILE", str(tmp_path / "idle.json"))
    monkeypatch.setattr(spotify_idle.spotify_hub, "load_settings", lambda: dict(settings))
    monkeypatch.setattr(spotify_idle.spotify_hub, "access_token", lambda: "t")
    offs = []
    return offs, (lambda f, dev, dp: offs.append((dev, dp)) or True)


PAUSED = {"is_playing": False, "device": {"name": "Hub"}}


def test_not_armed_does_nothing(monkeypatch, tmp_path):
    offs, sw = setup(monkeypatch, tmp_path)
    assert spotify_idle.check(now=10_000, http=FakeHttp(PAUSED), switch_off=sw) == "disarmed"
    assert not offs


def test_playing_keeps_it_on(monkeypatch, tmp_path):
    offs, sw = setup(monkeypatch, tmp_path)
    spotify_idle.arm(now=0)
    out = spotify_idle.check(now=3600, http=FakeHttp(dict(PAUSED, is_playing=True)), switch_off=sw)
    assert out == "active" and not offs


def test_waits_until_timeout(monkeypatch, tmp_path):
    offs, sw = setup(monkeypatch, tmp_path)
    spotify_idle.arm(now=0)
    assert spotify_idle.check(now=29 * 60, http=FakeHttp(PAUSED), switch_off=sw) == "waiting"
    assert not offs


def test_idle_pauses_then_switches_off_once(monkeypatch, tmp_path):
    offs, sw = setup(monkeypatch, tmp_path)
    spotify_idle.arm(now=0)
    http = FakeHttp(PAUSED)
    assert spotify_idle.check(now=31 * 60, http=http, switch_off=sw) == "off"
    assert ("PUT", "pause", None) in http.calls and offs == [("plug1", 1)]
    assert spotify_idle.check(now=99 * 60, http=http, switch_off=sw) == "disarmed"
    assert len(offs) == 1


def test_zero_minutes_means_never(monkeypatch, tmp_path):
    offs, sw = setup(monkeypatch, tmp_path, dict(SET, idle_off_min=0))
    spotify_idle.arm(now=0)
    assert spotify_idle.check(now=10 ** 6, http=FakeHttp(PAUSED), switch_off=sw) == "disabled"
    assert not offs
