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


def test_wake_stub_raises_wake_error():
    import pytest
    from hub_wake import wake_hub, WakeError
    with pytest.raises(WakeError):
        wake_hub("10.0.100.69", "")
