# ntfy phone alerts: design and plan

**Approved by Rey 2026-12-14** ("Yes, build it", with the public address).

## Why
Earthquake and fire alerts from the panel reach no phone; ISP and most battery alerts are voice only.
ntfy gives one topic per category, so each person can be allowed only some of them.

## Approaches
- **Self-hosted ntfy, one topic per category (picked):** real per-person permissions. Needs a public address.
- Public ntfy.sh: nothing to host, but topics are readable by anyone who guesses the name.
- One topic with tags: simpler, but permissions work per topic, so no control over who receives what.

## Design
- NAS container `ntfy`, port 8095, data in `/mnt/cache_drive/appdata/ntfy`, `auth-default-access: deny-all`, sign-up off.
- Public: `https://ntfy.rmdonesa.com` through the existing Cloudflare tunnel. The panel sends over the LAN.
- iPhone wake-up through `upstream-base-url: https://ntfy.sh` (no alert text leaves).
- Topics: `isp`, `solar`, `earthquake`, `fire`, `other`, `cctv`.
- Users: `rey` (admin), `family` (read `earthquake`, `fire`, `cctv`), `opi-panel` (write only, token in `.env`).
  Rey types the passwords by running `scripts/ntfy_setup.sh`; Claude never sees them.
- Panel module `ntfy_alerts.py`: `Ntfy.send(category, title, message, priority, ...)` always runs in the background,
  never raises, and checks the saved switch. Settings in `config/ntfy_settings.json`, all categories on by default.
- ntfy switches are independent of the voice switches. Mute schedules affect only the speaker.
- Earthquake and fire send priority 5 from their own background thread, so the siren never waits; triggers are not
  changed. Siren tests do not notify.
- Pushover, Telegram and voice are unchanged. CCTV gets `ntfy` as a fourth method, with a snapshot.

## Limits
No internet at all: phones away from home get nothing until a line returns. NAS off: no ntfy.

## Review focus
ntfy down or slow (alarm must not wait); emoji in titles (HTTP headers are latin-1, so title and text go as query parameters);
missing token; a corrupt settings file; an unknown category in a save request.

## Steps
1. NAS container. 2. Tunnel address. 3. Sender module and tests. 4. Alert hooks. 5. UI. 6. Full tests, code map, deploy prep.
