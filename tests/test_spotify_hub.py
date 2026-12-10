import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from spotify_hub import normalize, pick_match  # noqa: E402


def R(tracks=(), artists=(), playlists=()):
    return {"tracks": {"items": list(tracks)},
            "artists": {"items": list(artists)},
            "playlists": {"items": list(playlists)}}


A = {"name": "Beyoncé", "uri": "spotify:artist:a1", "id": "a1"}
T = {"name": "Halo - Remastered 2011", "uri": "spotify:track:t1",
     "artists": [{"name": "Beyoncé", "id": "a1"}]}
P = {"name": "Christmas Medley Hits", "uri": "spotify:playlist:p1",
     "owner": {"display_name": "Spotify"}}


def test_normalize():
    assert normalize("  AC/DC ") == "acdc"
    assert normalize("Beyoncé") == "beyonce"


def test_artist_exact():
    assert pick_match("beyonce", R([T], [A], [P]))["kind"] == "artist"


def test_track_suffix():
    m = pick_match("Halo", R([T], [A], [P]))
    assert m["kind"] == "track"
    assert m["track_uri"] == "spotify:track:t1"
    assert m["artist_id"] == "a1"


def test_playlist_fallback_skips_nulls():
    m = pick_match("christmas medley", R([T], [A], [None, P]))
    assert m["context_uri"] == "spotify:playlist:p1"


def test_track_when_no_playlist():
    assert pick_match("xyz", R([T], [], [None]))["kind"] == "track"


def test_nothing():
    assert pick_match("xyz", R()) is None


def test_wake_not_connected_raises_wake_error(monkeypatch, tmp_path):
    import pytest
    import spotify_desktop
    from hub_wake import wake_hub, WakeError
    monkeypatch.setattr(spotify_desktop, "TOKEN_FILE", str(tmp_path / "none.json"))
    with pytest.raises(WakeError, match="not connected"):
        wake_hub("10.0.100.69")


# ---------- play flow (Task 3) ----------
import pytest  # noqa: E402
import spotify_hub as sh  # noqa: E402
from hub_wake import WakeError  # noqa: E402


class Resp:
    def __init__(self, data=None, status=200):
        self._d, self.status_code = data or {}, status

    def json(self):
        return self._d


class FakeHTTP:
    def __init__(self, results, devices=(), top=(), player=None):
        self.results, self.devices, self.top, self.player = results, list(devices), list(top), player
        self.puts, self.put_params = [], []

    def get(self, url, **kw):
        if url.endswith("/search"):
            q = (kw.get("params") or {}).get("q", "")
            if q.startswith("artist:"):  # queue fill: page of 5 by offset
                off = kw["params"].get("offset", 0)
                return Resp({"tracks": {"items": self.top[off:off + 5]}})
            return Resp(self.results)
        if url.endswith("/me/player"):
            return Resp(self.player) if self.player is not None else Resp(status=204)
        if url.endswith("/me/player/devices"):
            return Resp({"devices": self.devices})
        if "/top-tracks" in url:
            return Resp({"tracks": self.top})
        return Resp(status=404)

    def put(self, url, **kw):
        self.puts.append((url, kw.get("json")))
        self.put_params.append((url, kw.get("params")))
        return Resp(status=204)


HUB = {"id": "hub1", "name": "Living Room Display"}


@pytest.fixture
def env(monkeypatch):
    calls = {"tuya": 0, "wake": 0, "sleep": []}
    settings = dict(sh.DEFAULT_SETTINGS, tuya_device_id="dev1", hub_name="living room display")

    def tuya_on(*a):
        calls["tuya"] += 1
        return calls.get("tuya_ok", True)

    def wake(*a, **k):
        calls["wake"] += 1
        if calls.get("wake_fail"):
            raise WakeError("nope")
        return "hub1"

    monkeypatch.setattr(sh, "load_settings", lambda: settings)
    monkeypatch.setattr(sh, "tuya_on", tuya_on)
    monkeypatch.setattr(sh, "wake_hub", wake)
    monkeypatch.setattr(sh, "access_token", lambda: "tok")
    calls["sleep_fn"] = lambda s: calls["sleep"].append(s)
    return calls


def test_play_blank_query(env):
    r = sh.play("   ", sleep=env["sleep_fn"], http=FakeHTTP(R()))
    assert r["ok"] is False and env["tuya"] == 0


def test_play_tuya_offline_continues(env):
    env["tuya_ok"] = False
    r = sh.play("christmas medley", sleep=env["sleep_fn"], http=FakeHTTP(R([], [], [P]), [HUB]))
    assert r["ok"] is True and "speaker switch offline" in r["notes"]


def test_play_waits_bt(env):
    sh.play("christmas medley", sleep=env["sleep_fn"], http=FakeHTTP(R([], [], [P]), [HUB]))
    assert env["sleep"] == [8]


def test_play_found_device_no_wake(env):
    h = FakeHTTP(R([], [], [P]), [HUB])
    r = sh.play("christmas medley", sleep=env["sleep_fn"], http=h)
    assert env["wake"] == 0 and "device_id=hub1" in h.puts[0][0]
    assert h.puts[0][1] == {"context_uri": "spotify:playlist:p1"}
    assert "Christmas Medley Hits" in r["now_playing"]


def test_play_wakes_when_missing(env):
    h = FakeHTTP(R([], [], [P]), [])
    r = sh.play("christmas medley", sleep=env["sleep_fn"], http=h)
    assert r["ok"] is True and env["wake"] == 1 and "device_id=hub1" in h.puts[0][0]


def test_play_wake_fails(env):
    env["wake_fail"] = True
    r = sh.play("christmas medley", sleep=env["sleep_fn"], http=FakeHTTP(R([], [], [P]), []))
    assert r["ok"] is False and "Hey Google, play Spotify" in r["error"]


def test_play_not_connected(env, monkeypatch):
    def boom():
        raise sh.NotConnected()
    monkeypatch.setattr(sh, "access_token", boom)
    r = sh.play("christmas medley", sleep=env["sleep_fn"], http=FakeHTTP(R([], [], [P]), [HUB]))
    assert r["ok"] is False and "Connect Spotify in Settings" in r["error"]


def test_play_no_results(env):
    r = sh.play("zzzz", sleep=env["sleep_fn"], http=FakeHTTP(R(), [HUB]))
    assert r["ok"] is False and "No Spotify results" in r["error"]


def test_track_plays_uris(env):
    top = [{"uri": "spotify:track:t9", "name": "Halo - Live"},  # same song again: skipped
           {"uri": "spotify:track:t2", "name": "Crazy in Love"},
           {"uri": "spotify:track:t3", "name": "Single Ladies"}, None,
           {"uri": "spotify:track:t4", "name": "Crazy in Love (Remastered)"},  # dup: skipped
           {"uri": "spotify:track:t5", "name": "Irreplaceable"}]
    h = FakeHTTP(R([T], [A], [P]), [HUB], top)
    sh.play("Halo", sleep=env["sleep_fn"], http=h)
    assert h.puts[0][1] == {"uris": ["spotify:track:t1", "spotify:track:t2",
                                     "spotify:track:t3", "spotify:track:t5"]}


# ---------- final review fixes ----------
def test_tuya_on_single_retry(monkeypatch, tmp_path):
    import json as _j
    import types
    seen = {}

    class Dev:
        def __init__(self, *a, **k):
            seen.update(k)

        def set_socketTimeout(self, t): pass
        def set_version(self, v): pass
        def set_status(self, on, dp): return {"dps": {str(dp): on}}

    monkeypatch.setitem(sys.modules, "tinytuya", types.SimpleNamespace(OutletDevice=Dev))
    f = tmp_path / "devices.json"
    f.write_text(_j.dumps([{"id": "d1", "ip": "1.2.3.4", "key": "k"}]))
    assert sh.tuya_on(str(f), "d1", 1) is True
    assert seen.get("connection_retry_limit") == 1 and seen.get("connection_retry_delay") == 0


def test_play_no_hub_name(env, monkeypatch):
    monkeypatch.setattr(sh, "load_settings", lambda: dict(sh.DEFAULT_SETTINGS, tuya_device_id="dev1"))
    r = sh.play("christmas medley", sleep=env["sleep_fn"], http=FakeHTTP(R([], [], [P]), [HUB]))
    assert r["ok"] is False and "Hub name" in r["error"] and env["wake"] == 0


def test_bt_wait_capped(monkeypatch, tmp_path):
    monkeypatch.setattr(sh, "SETTINGS_FILE", str(tmp_path / "s.json"))
    assert sh.save_settings({"bt_wait_s": 30})["bt_wait_s"] == 15


def test_not_connected_message_clean(env, monkeypatch):
    def boom():
        raise sh.NotConnected()
    monkeypatch.setattr(sh, "access_token", boom)
    r = sh.play("christmas medley", sleep=env["sleep_fn"], http=FakeHTTP(R([], [], [P]), [HUB]))
    assert r["error"].startswith("Spotify not connected")


def test_play_after_wake_uses_listed_device(env, monkeypatch):
    h = FakeHTTP(R([], [], [P]), [])

    def wake(hub_ip, *a, **k):
        assert hub_ip == "10.0.100.69"
        h.devices = [HUB]
        return "md5-guess"

    monkeypatch.setattr(sh, "wake_hub", wake)
    r = sh.play("christmas medley", sleep=env["sleep_fn"], http=h)
    assert r["ok"] is True and "device_id=hub1" in h.puts[0][0]


def test_oauth_state_saved_server_side(monkeypatch, tmp_path):
    import spotify_desktop
    monkeypatch.setattr(spotify_desktop, "PENDING_FILE", str(tmp_path / "p.json"))
    monkeypatch.setenv("SPOTIFY_CLIENT_ID", "cid")
    monkeypatch.setenv("SPOTIFY_CLIENT_SECRET", "sec")
    url = sh.start_auth()
    from urllib.parse import parse_qs, urlparse
    state = parse_qs(urlparse(url).query)["state"][0]
    assert sh.check_auth_state(state) is True
    assert sh.check_auth_state(state) is False
    assert sh.check_auth_state("") is False


def test_quick_commands_save_and_load(monkeypatch, tmp_path):
    monkeypatch.setattr(sh, "SETTINGS_FILE", str(tmp_path / "s.json"))
    saved = sh.save_settings({"quick_commands": [
        {"title": " Morning Jazz ", "command": " acoustic morning "},
        {"title": "", "command": "lo-fi beats"},
        {"title": "", "command": ""},
    ]})
    assert saved["quick_commands"] == [
        {"title": "Morning Jazz", "command": "acoustic morning"},
        {"title": "lo-fi beats", "command": "lo-fi beats"},
    ]
    assert sh.load_settings()["quick_commands"] == saved["quick_commands"]
    with pytest.raises(ValueError):
        sh.save_settings({"quick_commands": [{"title": "Missing Cmd", "command": ""}]})


def test_play_direct_spotify_url_and_uri(env):
    h = FakeHTTP(R(), [HUB])
    r = sh.play("https://open.spotify.com/playlist/37i9dQZF1DXcBWIGoYBM5M?si=xyz",
                sleep=env["sleep_fn"], http=h, title="Top Hits")
    assert r["ok"] is True
    assert r["now_playing"] == "Top Hits (Playlist)"
    assert h.puts[0][1] == {"context_uri": "spotify:playlist:37i9dQZF1DXcBWIGoYBM5M"}

    h2 = FakeHTTP(R(), [HUB])
    r2 = sh.play("spotify:track:abc123", sleep=env["sleep_fn"], http=h2)
    assert r2["ok"] is True
    assert h2.puts[0][1] == {"uris": ["spotify:track:abc123"]}

    h3 = FakeHTTP(R(), [HUB])
    r3 = sh.play("https://open.spotify.com/intl-en/album/alb99", sleep=env["sleep_fn"], http=h3)
    assert r3["ok"] is True
    assert h3.puts[0][1] == {"context_uri": "spotify:album:alb99"}


def test_auto_shuffle_on_playlist_and_quick_button(env):
    # Playlist auto-enables shuffle even without explicit auto_shuffle flag
    h = FakeHTTP(R(), [HUB])
    r = sh.play("https://open.spotify.com/playlist/3WHpE1nMBfhrZYUKXnZdFi?si=fa1de8ba92954356",
                sleep=env["sleep_fn"], http=h, title="Chill")
    assert r["ok"] is True and r.get("shuffle") is True and r.get("smart_shuffle") is False
    assert h.put_params[1] == (f"{sh.API}/me/player/shuffle", {"state": "true", "device_id": "hub1"})

    # Quick-command button (auto_shuffle=True) enables shuffle on non-playlist too
    h2 = FakeHTTP(R([T], [A], []), [HUB])
    r2 = sh.play("beyonce", sleep=env["sleep_fn"], http=h2, auto_shuffle=True)
    assert r2["ok"] is True and r2.get("shuffle") is True
    assert len(h2.put_params) == 2 and h2.put_params[1][0].endswith("/me/player/shuffle")

    # Plain single-track search does NOT auto-shuffle
    h3 = FakeHTTP(R([T], [A], [P]), [HUB])
    r3 = sh.play("Halo", sleep=env["sleep_fn"], http=h3)
    assert r3["ok"] is True and "shuffle" not in r3
    assert len(h3.put_params) == 1

    # Existing Smart Shuffle is preserved without calling PUT /shuffle
    h4 = FakeHTTP(R(), [HUB], player={"shuffle_state": True, "smart_shuffle": True})
    r4 = sh.play("https://open.spotify.com/playlist/3WHpE1nMBfhrZYUKXnZdFi",
                 sleep=env["sleep_fn"], http=h4, auto_shuffle=True)
    assert r4["ok"] is True and r4.get("shuffle") is True and r4.get("smart_shuffle") is True
    assert len(h4.put_params) == 1
