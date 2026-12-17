# Handoff

- **Date:** 2026-12-17
- **Current branch:** `main` (`1b047da` pushed and deployed; this handoff commit is local)
- **Last AI used:** Claude Code desktop, Opus 5.5

## Completed & verified
- **Unraid tab restyle (live):** one row per script (readable name + raw id + Run), status line with idle/busy/ok/error dot (no more `alert()` on success), skeleton, error + Try again, collapsible "N scripts hidden". Old Unraid patch rules removed from `pages.css`. Same two routes, same function names in `scripts.js`.
- **Tuya tab restyle (live), 3 rounds after user feedback:** JS moved to `static/js/tuya_tab.js` (`loadDevices`, `runWizard`, `sendTuyaCommand`, `filterTuyaDevices`), styles in `static/css/tuya_tab.css` (v=3). Masonry columns, raised card with tinted header strip (name + IP), small On/Off pair per `switch`/`switch_N`; other booleans (child lock, leakage test, prepayment) fold under "N more settings". Filter box + count, per-button busy/ok/err feedback. Request body to `/send_tuya_command` unchanged.
- How verified: static mock pages in the browser pane with fake devices and mocked fetch (dark, light, 375 px, desktop, error and filter states); `node --check`; on the Pi: container up, no errors in logs, new JS/CSS served (200, new `?v=`).

## Files modified
`templates/index.html`, `static/js/scripts.js`, `static/js/tuya_tab.js` (new), `static/css/tuya_tab.css` (new), `static/css/unraid.css` (new), `static/css/pages.css`, `docs/CODEMAP.md`, `docs/CODEMAP.generated.md`.

## Not verified / risks
- Neither tab checked by me on the real dashboard; user saw Tuya v2 live and asked for more contrast (v3 deployed, not yet seen).
- No real Tuya switch pressed or Unraid script run from the new UI.
- The green/red highlight is the last command sent from the page, not live device state (no status endpoint).
- Earlier open items from the CCTV work still stand: Test Fire + Telegram clips, iPhone clip playback, HDD spin-up from the gallery.

## Current bug / blocker
None.

## Exact next step
Open the Tuya tab on the live dashboard (hard refresh), confirm the v3 cards look right, then press On/Off on one harmless device (e.g. Bubbles) and confirm it switches.

## Suggested model for next step
Sonnet 5.5 (routine UI check / tweaks).
