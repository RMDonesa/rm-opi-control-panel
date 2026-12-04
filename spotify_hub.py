"""Spotify on the Nest Hub: search, pick, Tuya power-on and playback.

See docs/superpowers/specs/2026-12-04-spotify-hub-design.md.
Secrets come only from env (SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET, SPOTIFY_SP_DC).
"""
import re
import unicodedata

TOP_N = 5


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
