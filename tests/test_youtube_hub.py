import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import spotify_idle  # noqa: E402
import youtube_after  # noqa: E402
import youtube_hub as yh  # noqa: E402
from test_spotify_controls import FakeHttp  # noqa: E402
from youtube_cast import CastError  # noqa: E402
from youtube_end import YOUTUBE_APP as YT, EndWatch  # noqa: E402

VID = "zWrNAR0CxRQ"
SET = dict(yh.spotify_hub.DEFAULT_SETTINGS, hub_name="Hub", tuya_device_id="plug")


@pytest.mark.parametrize("text,want", [
    (f"https://youtu.be/{VID}", VID), (f"https://youtu.be/{VID}?si=abc&t=5", VID),
    (f"https://www.youtube.com/watch?v={VID}&list=PL1", VID), (f"youtu.be/{VID}", VID),
    (f"https://music.youtube.com/watch?v={VID}", VID),
    (f"https://m.youtube.com/shorts/{VID}", VID),
    ("https://www.youtube.com/playlist?list=PL1", None), ("lullaby", None), ("", None),
    (f"https://notyoutube.com/watch?v={VID}", None), ("http://[bad", None),
    ("https://open.spotify.com/track/abc", None)])
def test_video_id(text, want):
    assert yh.video_id(text) == want


def run(steps):
    """steps: (seconds, app, state, idle_reason, content, pos, length); 2 s apart."""
    w, now = EndWatch(VID, 0), 0
    for secs, *status in steps:
        for _ in range(0, secs, 2):
            now += 2
            out = w.step(*status, now)
            if out:
                return out
    return None


PLAY = (20, YT, "PLAYING", None, VID, 100, 3600)
LAST = (4, YT, "PLAYING", None, VID, 3590, 3600)


@pytest.mark.parametrize("steps,want", [
    ([PLAY, LAST, (10, YT, "IDLE", "FINISHED", VID, 0, 3600)], "ended"),
    ([PLAY, LAST, (10, YT, "PLAYING", None, "otherotherr", 3, 200)], "ended"),   # autoplay
    ([PLAY, LAST, (10, None, "UNKNOWN", None, VID, 0, 0)], "ended"),
    ([PLAY, (10, YT, "PLAYING", None, VID, 3600, 3600)], "ended"),               # frozen at end
    ([PLAY, LAST, (10, "CC32E753", "PLAYING", None, "x", 0, 9)], "lost"),        # Spotify opened
    ([PLAY, (10, None, "UNKNOWN", None, None, 0, 0)], "lost"),                   # "Hey Google, stop"
    ([PLAY, (600, YT, "PLAYING", None, "otherotherr", 3, 200)], None),           # picked by hand
    ([(20, YT, "PAUSED", None, VID, 100, 3600)] * 9, None),
    # a 15 s ad, a short gap, then the video
    ([(14, YT, "PLAYING", None, VID, 10, 15), (2, YT, "IDLE", "FINISHED", VID, 15, 15), PLAY], None),
    ([(30, None, "UNKNOWN", None, None, 0, 0), PLAY], None),                     # slow start
    ([(80, None, "UNKNOWN", None, None, 0, 0)], "lost")])                        # never started
def test_end(steps, want):
    assert run(steps) == want


class Cast:
    def __init__(self, ip="", fail=False):
        self.fail, self.log, self.vol = fail, [], 40
        self.status = (YT, "PLAYING", None, VID, 5, 3600)

    def play_video(self, vid):
        if self.fail:
            raise CastError("YouTube did not open on the Hub. Try again.")
        self.log.append(vid)

    def snapshot(self): return self.status
    def media_title(self): return "Other"
    def volume(self): return self.vol
    def set_volume(self, v): self.vol = v
    def pause(self): self.status = (YT, "PAUSED", None, VID, 5, 3600)
    def resume(self): self.status = (YT, "PLAYING", None, VID, 5, 3600)
    def quit(self): self.log.append("quit")
    def close(self): self.log.append("close")


@pytest.fixture
def hub(monkeypatch, tmp_path):
    order = []
    monkeypatch.setattr(yh, "STATE_FILE", str(tmp_path / "yt.json"))
    monkeypatch.setattr(yh, "_current", None)
    monkeypatch.setattr(yh, "_watch", lambda s: None)
    monkeypatch.setattr(yh.spotify_hub, "load_settings", lambda: dict(SET))
    monkeypatch.setattr(yh, "tuya_on", lambda *a: order.append("speaker") or True)
    cast = Cast()
    r = yh.play(f"https://youtu.be/{VID}", title="Lullaby",
                sleep=lambda s: order.append(s), connect=lambda ip: order.append("cast") or cast)
    assert r["ok"] and r["now_playing"] == "Lullaby (YouTube)"
    assert order == ["speaker", 8, "cast"]
    yield cast
    yh._current = None


def test_now_and_controls(hub):
    assert yh.is_playing() and yh.now()["title"] == "Lullaby"
    assert yh.control("toggle")["state"] == "paused" and not yh.is_playing()
    assert yh.control("toggle")["state"] == "playing"
    assert yh.control("vol_up")["volume"] == 50 and yh.control("volume", 7)["volume"] == 7
    assert not yh.control("volume", "x")["ok"] and not yh.control("next")["ok"]
    assert yh.control("stop")["state"] == "stopped" and hub.log == [VID, "quit", "close"]
    assert yh.now() is None and yh.control("stop") is None


def test_failed_start_and_bad_link(monkeypatch):
    monkeypatch.setattr(yh.spotify_hub, "load_settings", lambda: dict(SET))
    monkeypatch.setattr(yh, "tuya_on", lambda *a: True)
    bad = Cast(fail=True)
    r = yh.play(f"https://youtu.be/{VID}", sleep=lambda s: None, connect=lambda ip: bad)
    assert not r["ok"] and bad.log == ["close"] and yh._current is None
    assert not yh.play("https://www.youtube.com/@RMDonesa")["ok"]


@pytest.mark.parametrize("verdict,want", [("ended", ["quit", "close", "spotify"]),
                                          ("lost", ["close"])])
def test_watch_hands_over_only_at_the_end(monkeypatch, tmp_path, verdict, want):
    monkeypatch.setattr(yh, "STATE_FILE", str(tmp_path / "yt.json"))
    monkeypatch.setattr(yh, "WATCH_S", 0)
    cast = Cast()
    monkeypatch.setattr(yh.youtube_after, "hand_over", lambda: cast.log.append("spotify"))
    s = yh.Session(cast, VID, "x")
    s.watch.step = lambda *a: verdict
    monkeypatch.setattr(yh, "_current", s)
    yh._watch(s)
    assert cast.log == want and yh._current is None and not yh.is_playing()


def test_pick_up_after_restart(hub):
    yh._current = None
    yh.WATCH_S, keep = 0, yh.WATCH_S
    try:
        assert yh._pick_up(connect=lambda ip: Cast()) and yh._current.title == "Lullaby"
    finally:
        yh.WATCH_S = keep


def test_idle_leaves_speaker_on_during_video(hub, monkeypatch, tmp_path):
    monkeypatch.setattr(spotify_idle, "STATE_FILE", str(tmp_path / "idle.json"))
    monkeypatch.setattr(spotify_idle.spotify_hub, "access_token", lambda: "t")
    offs = []
    off = lambda *a: offs.append(a) or True  # noqa: E731
    spotify_idle.arm(now=0)
    http = FakeHttp({"is_playing": False, "device": {"name": "Hub"}})
    assert spotify_idle.check(now=3600, http=http, switch_off=off) == "active" and not offs
    # Spotify taking over is not a new start: a plug switched off by hand stays off
    yh.release()
    on = FakeHttp({"is_playing": True, "device": {"name": "Hub"}})
    assert spotify_idle.check(now=3610, http=on, switch_on=off) == "active" and not offs


def after(monkeypatch, choice, player):
    monkeypatch.setattr(youtube_after.spotify_hub, "load_settings", lambda: dict(
        SET, after_youtube=choice, quick_commands=[{"title": "Jazz", "command": "soft jazz"}]))
    monkeypatch.setattr(youtube_after.spotify_hub, "access_token", lambda: "t")
    monkeypatch.setattr(youtube_after.spotify_hub, "hub_device", lambda *a: "hub1")
    played = []
    monkeypatch.setattr(youtube_after.spotify_hub, "play",
                        lambda q, **kw: played.append((q, kw["title"], kw["speaker"])) or {"ok": True})
    http = FakeHttp(player)
    return youtube_after.hand_over(http=http, sleep=lambda s: None), http.calls, played


def test_after_choices(monkeypatch):
    assert after(monkeypatch, "off", None) == ("off", [], [])
    assert after(monkeypatch, "resume", None) == (
        "playing", [("PUT", "play", {"device_id": "hub1"})], [])
    assert after(monkeypatch, "soft jazz", None) == ("playing", [], [("soft jazz", "Jazz", False)])
    phone = {"is_playing": True, "device": {"name": "Phone"}}
    assert after(monkeypatch, "resume", phone) == ("busy", [], [])


def test_after_setting_saved_and_reset(monkeypatch, tmp_path):
    sh = yh.spotify_hub
    monkeypatch.setattr(sh, "SETTINGS_FILE", str(tmp_path / "s.json"))
    cmds = [{"title": "Jazz", "command": "soft jazz"}]
    assert sh.load_settings()["after_youtube"] == "resume"
    assert sh.save_settings({"quick_commands": cmds, "after_youtube": "soft jazz"})["after_youtube"] == "soft jazz"
    assert sh.save_settings({"quick_commands": []})["after_youtube"] == "resume"
