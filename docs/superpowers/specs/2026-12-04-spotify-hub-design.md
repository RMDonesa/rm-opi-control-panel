# Spotify on the Nest Hub from the Home tab: design

## Intent
Start music in the house from the dashboard with one action. Type what you want, press ▶, and the main speaker powers on and plays it from Spotify.
Today this needs a voice command plus switching the speaker on by hand.

## How the house works (facts from the user)
- Google Nest Hub at `10.0.100.69` (static IP), signed in to the user's own Google account.
- The main speaker is powered by a Tuya smart switch. Which switch powers it changes when the speaker moves.
- When the speaker powers on, the Hub connects to it over Bluetooth on its own. When the speaker is off, the Hub plays through its built-in speaker.
- The user has Spotify Premium. They have no Spotify developer app yet.

## Goals
- Home tab (`member-panel-tab`): a text box with a ▶ button to its right.
- ▶ does three things in order:
  1. Switch the chosen Tuya device ON.
  2. Wait for the Bluetooth speaker to connect (~8 s, configurable).
  3. Play the best Spotify match on the Hub.
- Settings tab: a dropdown to pick the Tuya switch (device + DP). It reuses the `/load_devices` list of Boolean DPs, like `populateTuyaSelector`.
- Show progress and the result under the box, e.g. "Speaker on…", "Waking Hub…", "Now playing: <name> (<artist / playlist>)". Show a clear error when a step fails.

## Non-goals
- Pause, skip, volume, or a "now playing" view with live updates. The Spotify app and the Hub already do these.
- Turning the speaker off. Existing Home Tuya toggles cover it.
- Other speakers, cast groups or music services.

## Anti-goals (a failure even if it works)
- Secrets in code, git, logs, or API responses sent to the browser.
- ▶ looks like it worked when nothing plays.
- Hammering the Hub or Spotify with retries.

## Approaches considered
- **A. Spotify Web API only.** Official and simple, but it plays only on a Hub Spotify saw recently. After a few idle hours ▶ fails with "Hub asleep".
- **B. Web API, with a wake trick as backup (chosen).** Try the Web API first. If the Hub isn't in `/me/player/devices`, open the Spotify app on the Hub over the LAN with `pychromecast` and register it using a web-player token made from the user's `sp_dc` cookie. This is the "spotcast" method. Then play through the Web API. Trade-offs: the cookie expires about yearly, and the method is unofficial, so it can break until patched. If the wake fails, ▶ shows A's message.
- **C. Text command to Google Assistant (SDK).** Unreliable for media, and Google is replacing Assistant with Gemini on Hubs. Rejected.

The user picked **B**.

## Search: what ▶ plays (decided with the user)
People type an exact song title, an artist name, or a loose phrase ("christmas medley").
Run one Spotify search across `track,artist,playlist` (limit ~5 each), then:
1. **Artist match:** the top artist's name equals the query, ignoring case, accents and punctuation → play the artist (`context_uri`).
2. **Song match:** a top track's name equals the query (same normalising; ignore " - Remastered" and similar suffixes) → play that track, then that artist's top tracks (`uris` list) so it doesn't stop after one song.
3. **Otherwise:** play the top playlist (`context_uri`). If there's no playlist, play the top track.

The result line always says what was picked, so a wrong guess is obvious.

## Who can use it (my call)
- ▶ is for any signed-in user (admin or member), because the Home tab is the member tab.
- Choosing the device, Spotify setup and the Hub IP are admin-only, in Settings.

## Secrets and config (my calls)
- `.env` (with placeholders in `.env.example`): `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `SPOTIFY_SP_DC`.
- Spotify sign-in, done once by the admin: a "Connect Spotify" button in Settings starts OAuth, and the callback route saves the refresh token to `data/spotify_token.json` (gitignored, Pi only).
  - The redirect URI must be HTTPS, so use the public domain: `https://opi.rmdonesa.com/spotify/callback`. Spotify no longer accepts plain-HTTP LAN addresses.
  - Scopes: `user-read-playback-state user-modify-playback-state`.
- Feature settings go in their own file, `config/spotify_hub.json`: `{tuya_device_id, tuya_dp, hub_ip, hub_name, bt_wait_s}`. They are saved through their own admin-only route.
  - Not `app_settings.json`: its POST replaces the whole file, so a separate file can't clobber other settings.
- The Tuya device's IP and key are looked up server-side from the devices file, never sent to the browser.

## Code shape (my calls)
- New module `spotify_hub.py` (<250 lines), covering: token refresh, search and pick, device lookup, wake, play.
  - Add it to the compose `volumes`.
  - Add `spotipy` and `pychromecast` to `docker/requirements.txt` → rebuild the container.
  - The container uses `network_mode: host`, so the Pi can reach the Hub's cast port 8009 directly.
- Routes in `app.py` stay thin:
  - `POST /api/spotify/play {query}`, for any signed-in user.
  - `GET/POST /api/spotify/settings`, admin only.
  - `GET /spotify/login` and `GET /spotify/callback`, admin only.
- Tuya ON reuses the existing tinytuya logic (version fallback as in `/command`) in a server-side helper.
- UI goes in `templates/index.html` and `static/js/scripts.js` (or a small new JS file if scripts.js grows too much).
  - Mobile-first at 375 px, dark mode with CSS variables.
  - Loading, error and done states; the button is disabled while a request runs.
- The play request runs synchronously, takes about 10–20 s with the wait, and has a timeout. The UI shows step text from a simple sequence; streaming is a non-goal.

## Error cases ▶ must report
- Tuya device unreachable (continue anyway; the Hub's own speaker still plays).
- Spotify not connected, or token refresh failed (→ "Connect Spotify in Settings").
- No search results.
- Hub not found and the wake failed (→ "say 'Hey Google, play Spotify' once").
- `sp_dc` missing or expired.

## Risks and what's left to the builder
- **Spike first:** prove the wake trick works against the real Hub before building the UI. Pick the library or code for the web-player token; Spotify changed that endpoint in 2025, so check what currently works, e.g. spotcast's approach.
- Find the Hub's Spotify Connect name and match it by name, not ID (IDs change).
- Confirm ~8 s is enough for Bluetooth to reconnect. It's adjustable in Settings.
- Hardware rule: Tuya only switches ON here. No GPIO relays or smoke/earthquake code are touched.
- Wording, layout details and exact normalising rules are the builder's call.
