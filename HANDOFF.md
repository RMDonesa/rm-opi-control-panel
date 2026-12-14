# Session Handoff
- **Date:** 2026-12-14
- **Current branch:** `chore/handoff-2026-12-14` (this file and code map only). All code is merged to `main`, pushed and live: Pi at `79ebc2e`.
- **Last AI used:** Claude Code desktop (Opus 5.5)
- **Completed & verified:**
  - Every route needs a login or device token (`access_control.py`). Public check without a login: 79 addresses gave 401; only `/` and static files open.
    198 Python tests and 15 JS tests pass. Rey confirmed Google sign-in and CCTV work.
  - Tokens required and seen correct live: MikroTik (`/command`, ISP, init_globals, smoke), battery ESP32, Obico bridge, NAS voucher pages.
    `DEVICE_TOKEN_GRACE=EARTHQUAKE,SYNC` in the Pi's `.env`: those two may still call without a token, from the home network only.
  - Smoke alarm: a Tuya error no longer counts as "no smoke"; Test Fire plays the siren (admins). Home stop button shows only during a siren (Rey's choice).
  - ESP32-C3 has new firmware: real current and temperature, checksum check, settings synced from the dashboard by token.
  - `rmdonesa-website` repo: Redtop pages call the Pi through `lib/opi.php`; deployed at `9254500`. `/wifi_api/` removed from NPM.
  - Cloudflare Access login added to `spool.rmdonesa.com` (same rules as nas).
- **Files modified:** `app.py`, `access_control.py`, `safe_fields.py` (new), `hotspot_sync.py`, `generate_daily_codes.py`, `static/js/scripts.js`,
  `static/css/home.css`, `templates/index.html`, `docker/docker-compose.yml`, `.env.example`, `tests/*`, `docs/{route-access,device-tokens,CODEMAP}.md`, `docs/npm/`.
  On the Pi, outside git: `/opt/obico-cc2/elegoo_moonraker_bridge.py` (backup `.bak-20261214`) and its systemd drop-in.
- **Not verified / risks:**
  - No real detector-to-siren test. If it stays silent, suspect Tuya being asked before the detector has reported the smoke.
  - Whether MacroDroid sends its token or uses the public address (public calls are refused without it).
  - The internet router's `/command` lines (only S2S was tested); its plug must be in the Tuya list.
  - `spool` and `redtop` sign-in page not seen from outside: home's address skips Cloudflare Access. If that address is not static, remove the skip rule.
  - ESP32 source is only in Rey's Arduino folder (it holds the Wi-Fi password and token, so do not commit it as is).
  - Rey decided not to replace the Tuya keys and passwords that were public before 2026-12-14.
  - Older items still open: inverter alerts not heard on the speaker; camera zoom and drag not tried on a real phone.
- **Current bug / blocker:** `bms-monitor.service` on the Pi keeps failing and restarting. It is only a Bluetooth test script and competes with
  the ESP32 for the battery's connection; probably safe to disable (ask Rey).
- **Exact next step:** go through the HostedScan report for `opi.rmdonesa.com` (started 2026-12-14) and sort real findings from Cloudflare's.
- **Then:** Rey opens `spool` and `redtop` on mobile data; remove unused `printer` (502) and `player` sites; give the Redtop router its own token
  when it is reinstalled (`docs/device-tokens.md`).
- **Suggested model for next step:** Opus 5.5 for the report; Sonnet 5.5 for the small checks.
