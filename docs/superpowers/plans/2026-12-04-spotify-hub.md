# Spotify on the Nest Hub Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Home tab search box + ▶ that powers the speaker via a chosen Tuya switch, waits for Bluetooth, and plays the best Spotify match on the Nest Hub.

**Architecture:** The pure logic lives in `spotify_hub.py`: picking a match, token handling, the Web API calls and the Tuya-on helper.
The cast wake trick is isolated in `hub_wake.py`, so it can be swapped when Spotify changes it.
`app.py` only gets thin routes. The UI goes in a new `static/js/spotify_hub.js` plus markup in `templates/index.html`.

**Tech Stack:** Flask, `requests` (already installed; used for the Spotify Web API instead of spotipy, so there is one dependency fewer), `pychromecast` (new), tinytuya, vanilla JS, pytest.

**Spec:** `docs/superpowers/specs/2026-12-04-spotify-hub-design.md`

## Global Constraints
- Secrets only from env: `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `SPOTIFY_SP_DC`. Add placeholders to `.env.example`. Never read or print `.env`.
- The refresh token goes in `data/spotify_token.json`; settings go in `config/spotify_hub.json`. Both are gitignored. Never send keys, tokens or the Tuya local key to the browser.
- Settings defaults: `{"tuya_device_id": "", "tuya_dp": 1, "hub_ip": "10.0.100.69", "hub_name": "", "bt_wait_s": 8}`.
- Redirect URI: `https://opi.rmdonesa.com/spotify/callback`. Scopes: `user-read-playback-state user-modify-playback-state`.
- ▶ is allowed for `user_role in ['admin','member']`; settings, login and callback are admin only.
- Tuya: only switch ON. Do not touch GPIO, MikroTik, or smoke/earthquake code.
- New `.py` files must be added to the compose `volumes`. New Python files must stay under 250 lines.
- UI: works at 375 px, dark mode via CSS variables, loading/error/done states, ▶ disabled while a request runs.
- Work on branch `feat/spotify-hub`. Deploy only with `/deploy-opi`. Ask before any ssh that restarts services.

## Review Focus
1. Query with accents/punctuation/case ("Beyoncé", "AC/DC") must still match the artist → test in Task 1.
2. A title with a suffix ("Song - Remastered 2011") must still match the typed song → test in Task 1.
3. Search returns `null` items inside the playlist list (Spotify does this) → no crash, skip the nulls → test in Task 1.
4. Tuya device unreachable → play still continues, the result says "speaker switch offline" → test in Task 3.
5. Empty or whitespace-only query → 400 with a message; no Tuya or Spotify calls → test in Task 3.

---

### Task 1: Match picking (pure logic)

**Files:**
- Create: `spotify_hub.py`
- Test: `tests/test_spotify_hub.py`

**Interfaces:**
- Produces:
  - `normalize(s: str) -> str`: lowercase, strip accents (unicodedata NFKD), drop punctuation, collapse spaces; also drops a trailing `" - ..."` or `"(...)"` suffix.
  - `pick_match(query: str, results: dict) -> dict | None`
    - `results` is the raw `/v1/search?type=track,artist,playlist` JSON.
    - It returns `{"kind": "artist"|"track"|"playlist", "name": str, "subtitle": str, "context_uri": str|None, "track_uri": str|None, "artist_id": str|None}`.

- [ ] **Step 1: Write failing tests**
```python
from spotify_hub import normalize, pick_match
def R(tracks=(), artists=(), playlists=()):
    return {"tracks":{"items":list(tracks)},"artists":{"items":list(artists)},"playlists":{"items":list(playlists)}}
A = {"name":"Beyoncé","uri":"spotify:artist:a1","id":"a1"}
T = {"name":"Halo - Remastered 2011","uri":"spotify:track:t1","artists":[{"name":"Beyoncé","id":"a1"}]}
P = {"name":"Christmas Medley Hits","uri":"spotify:playlist:p1","owner":{"display_name":"Spotify"}}
def test_normalize(): assert normalize("  AC/DC ") == "acdc" and normalize("Beyoncé") == "beyonce"
def test_artist_exact(): assert pick_match("beyonce", R([T],[A],[P]))["kind"] == "artist"
def test_track_suffix(): m = pick_match("Halo", R([T],[A],[P])); assert m["kind"]=="track" and m["track_uri"]=="spotify:track:t1" and m["artist_id"]=="a1"
def test_playlist_fallback(): assert pick_match("christmas medley", R([T],[A],[None,P]))["context_uri"] == "spotify:playlist:p1"
def test_track_when_no_playlist(): assert pick_match("xyz", R([T],[],[None]))["kind"] == "track"
def test_nothing(): assert pick_match("xyz", R()) is None
```
- [ ] **Step 2:** `python3 -m pytest tests/test_spotify_hub.py -v` → FAIL (module missing).
- [ ] **Step 3:** Implement both functions. The order is the artist rule, then the track rule, then the playlist rule, then the top track; checks use only the top 5 of each list. `subtitle` is the artist's name, or the playlist owner's name.
- [ ] **Step 4:** Rerun → PASS.
- [ ] **Step 5:** Commit `feat(spotify): pick best search match`.

### Task 2: Spike: wake the Hub (real hardware, throwaway script first)

**Files:**
- Create: `hub_wake.py`
- Create: `scripts/spotify_wake_spike.py` (not deployed)
- Modify: `docker/requirements.txt` (+ `pychromecast`, pinned to the version that works)

**Interfaces:**
- Produces: `wake_hub(hub_ip: str, sp_dc: str, timeout: float = 15) -> str`
  - It returns the Spotify Connect device ID it registered, or raises `WakeError(msg)`.

- [ ] **Step 1:** Research the current working way to get a web-player access token from `sp_dc`. Spotify changed this in 2025 (TOTP); check spotcast's current code. Write the result as a 3-line comment at the top of `hub_wake.py`.
- [ ] **Step 2:** Write the spike script.
  - It calls `pychromecast.get_chromecast_from_host((hub_ip, 8009, None, None, None))`, then `SpotifyController(access_token, expires)`, then `launch_app()`, and prints `device_id`.
  - It reads `SPOTIFY_SP_DC` from the env and never prints it.
- [ ] **Step 3:** The user runs it on the Pi inside the container (`docker exec`), with the Hub idle. Expected: it prints a device ID, and the Spotify app appears on the Hub. **Stop and report to the user if this fails.** The fallback is design option A (the error message only).
- [ ] **Step 4:** Move the working code into `wake_hub()`, under 120 lines. Delete the spike script or keep it out of the deploy.
- [ ] **Step 5:** Commit `feat(spotify): wake nest hub via cast`.

### Task 3: Spotify client, Tuya-on and the play flow

**Files:**
- Modify: `spotify_hub.py`
- Test: `tests/test_spotify_hub.py`

**Interfaces:**
- Consumes: `pick_match`, `wake_hub`, `WakeError`.
- Produces:
  - `load_settings() -> dict` and `save_settings(d: dict) -> dict` (merges with the defaults and keeps only known keys).
  - `exchange_code(code: str) -> None` and `access_token() -> str`. The latter refreshes when expired and raises `NotConnected`.
  - `find_device(token: str, hub_name: str) -> str | None` matches by case-insensitive name from `/v1/me/player/devices`.
  - `tuya_on(devices_file: str, device_id: str, dp: int) -> bool` tries versions 3.5, 3.4, 3.3 and 3.1, with a 0.4 s timeout, and returns False when offline.
  - `play(query: str, sleep=time.sleep, http=requests) -> dict`
    - Success: `{"ok": True, "now_playing": str, "notes": [str]}`.
    - Error: `{"ok": False, "error": str}`.

- [ ] **Step 1: Write failing tests**, with `sleep`, `http`, `tuya_on` and `wake_hub` monkeypatched; there are no real network calls.
  - `test_play_blank_query`: `play("  ")` → `ok False`. `tuya_on` is not called.
  - `test_play_tuya_offline_continues`: `tuya_on` returns False → `ok True` and `"speaker switch offline" in notes`.
  - `test_play_waits_bt`: `sleep` is called with `8` (from the default settings).
  - `test_play_wakes_when_missing`: device not found → `wake_hub` is called once, then play goes to the returned ID.
  - `test_play_wake_fails`: `WakeError` → `error` contains `"Hey Google, play Spotify"`.
  - `test_play_not_connected`: `NotConnected` → `error` contains `"Connect Spotify in Settings"`.
  - `test_track_plays_uris`: a track match sends a PUT body whose `uris[0]` is the track and whose rest are the artist's top tracks, without duplicates.
- [ ] **Step 2:** Run → FAIL.
- [ ] **Step 3:** Implement.
  - Order: validate the query → `tuya_on` → `sleep(bt_wait_s)` → token → search → pick → find the device or wake it → `PUT /v1/me/player/play?device_id=`.
  - Every HTTP call gets `timeout=10`.
  - Error texts for each case listed in the spec.
- [ ] **Step 4:** Run → PASS. Check that `wc -l spotify_hub.py` is under 250.
- [ ] **Step 5:** Commit `feat(spotify): play flow with tuya and wake`.

### Task 4: Routes, compose and env

**Files:**
- Modify: `app.py` (new block near `/api/app_settings`, ~line 954)
- Modify: `docker/docker-compose.yml` (mount `spotify_hub.py` and `hub_wake.py`)
- Modify: `.env.example`

**Interfaces:**
- Consumes: Task 3's functions.
- Produces (JSON):
  - `POST /api/spotify/play {query}` returns `play()`'s result; 401 when not signed in.
  - `GET/POST /api/spotify/settings` is admin only. GET adds `connected: bool` and `devices: [{id, name, dp}]` (Boolean DPs from `DEVICES_FILE`, with IP and key removed).
  - `GET /spotify/login` (admin) redirects to Spotify's authorize URL with a `state` saved in the session.
  - `GET /spotify/callback` checks `state`, calls `exchange_code`, and redirects to `/`.

- [ ] **Step 1:** Add the routes using the existing `session.get('user_role')` checks.
- [ ] **Step 2:** `python3 -m py_compile app.py spotify_hub.py hub_wake.py` → no output.
- [ ] **Step 3:** Commit `feat(spotify): routes and deploy wiring`.

### Task 5: UI (Home box + Settings card)

**Files:**
- Create: `static/js/spotify_hub.js`
- Modify: `templates/index.html`: a Home section near the top of `member-panel-tab`, a Settings card after "Member Tuya Devices" (~line 1480), and the script tag.
- Modify: `static/css/home.css` if it needs styles (only CSS variables).

**Interfaces:**
- Consumes: Task 4's routes.
- Produces:
  - `spotifyPlay()`, bound to ▶ and to Enter in the box.
  - `loadSpotifySettings()`, called when the Settings tab opens.
  - `saveSpotifySettings()`.

- [ ] **Step 1:** Home: an `<input id="sp-query">` and `<button id="sp-play" aria-label="Play">▶</button>` in one row, plus a `<p id="sp-status" aria-live="polite">`.
  - The status shows "Turning on speaker… then playing" while waiting (button disabled), then "Now playing: …" plus any notes, or the error in the error style.
  - The request has a 45 s client timeout and shows "No reply from the dashboard" on timeout.
- [ ] **Step 2:** Settings card:
  - Tuya switch `<select>` (`name (Switch dp)`), Hub IP, Hub name (as shown in Spotify), BT wait in seconds.
  - Save button.
  - "Spotify: connected / not connected" with a "Connect Spotify" link to `/spotify/login`.
- [ ] **Step 3:** Check in the browser preview at 375 px and on desktop, in dark mode: no overflow, button states work, and an error shows when the server is unreachable.
- [ ] **Step 4:** Commit `feat(spotify): home play box and settings`.

### Task 6: One-time setup + deploy + live test (with the user)

- [ ] **Step 1:** Guide the user to create the app at developer.spotify.com.
  - Redirect URI: `https://opi.rmdonesa.com/spotify/callback`.
  - API: Web API.
  - The user puts the client ID and secret in the Pi's `.env`, plus `SPOTIFY_SP_DC` copied from the browser cookie on open.spotify.com.
- [ ] **Step 2:** `/deploy-opi`, then rebuild (requirements changed), after asking the user.
- [ ] **Step 3:** The user, as admin: Settings → Connect Spotify → choose the switch and set the Hub name → Save.
- [ ] **Step 4:** Live: with the Hub idle and the speaker off, type an artist name and press ▶. The speaker turns on, music plays through the speaker, and the status names the artist. Repeat with "christmas medley" and a song title.
- [ ] **Step 5:** Update `docs/CODEMAP.md` (feature row) and run `/handoff`.
