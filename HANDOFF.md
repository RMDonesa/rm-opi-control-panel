# Session Handoff
- **Date:** 2026-12-14 (second session)
- **Current branch:** `chore/handoff-2026-12-14` (this file and code map only). All code is merged to `main`, pushed and live: Pi at `6bd4128`.
- **Last AI used:** Claude Code desktop (Opus 5.5)
- **Completed & verified:**
  - HostedScan report for `opi.rmdonesa.com` reviewed; no urgent hole. Leave these, they will show again: CSP warnings (about 160 inline
    handlers), "NextcloudPi" and "Fronius" (false), open ports, TCP timestamps and `cf_clearance` (Cloudflare's).
  - Enroll tab: device names are escaped (a hotspot guest's DHCP name could run script). Checked in Edge, old code against new.
  - Enroll tab: created the missing `hotspotScanInterval`; Start and Stop were failing. Tested with a fake router only.
  - New headers `Cross-Origin-Opener-Policy: same-origin-allow-popups` and `Permissions-Policy`, seen live.
  - No home IPs left in the public page and scripts. `/nas/health` sends `smb_url`, `/api/get_daily_wifi_codes` sends `login_url` (login needed).
  - Cloudflare cache for `rmdonesa.com` cleared; 30 static files now have the right headers.
  - Tests: 21 JS pass; Python 161 pass on the Mac, 4 files skip there (no Flask). Those 4 ran in a throwaway container on the Pi: pass.
- **Files modified:** `access_control.py`, `app.py`, `static/js/scripts.js`, `templates/index.html`, `docs/CODEMAP*.md`,
  `tests/{enroll_escaping,enroll_scan}.test.js`, `tests/test_no_private_ips.py`, `tests/test_access_control.py`.
- **Not verified / risks:**
  - Google sign-in with the new opener header. If it fails, remove that header in `add_security_headers` first.
  - A real enrollment scan, and the Wi-Fi QR code scanned with a phone.
  - Tuya device names and video file names are still shown unescaped (low risk: not set by guests).
  - The app's built-in browser could not register `/static/sw.js`; the file loads fine from outside. Cause unknown.
  - Earlier items: no real detector-to-siren test; MacroDroid token or public address unknown; internet router `/command` lines untested;
    `DEVICE_TOKEN_GRACE=EARTHQUAKE,SYNC` still on; inverter alerts not heard on the speaker; camera zoom and drag not tried on a phone.
  - `spool` and `redtop` sign-in not seen from outside: home's address skips Cloudflare Access. If it is not static, remove the skip rule.
  - ESP32 source is only in Rey's Arduino folder (has the Wi-Fi password and token; do not commit). Rey chose not to replace the old Tuya keys.
- **Current bug / blocker:** `bms-monitor.service` on the Pi keeps failing and restarting. It is a Bluetooth test script that competes with
  the ESP32 for the battery; probably safe to disable (ask Rey).
- **Exact next step:** get Rey's results for Google sign-in (private window), Enroll Start/Stop and the Wi-Fi QR code; fix whatever fails.
- **Then:** ask about disabling `bms-monitor.service`; Rey opens `spool` and `redtop` on mobile data; remove unused `printer` (502) and
  `player` sites; give the Redtop router its own token when it is reinstalled (`docs/device-tokens.md`).
- **Suggested model for next step:** Sonnet 5.5 for the checks; Opus 5.5 if sign-in or enrollment fails.
