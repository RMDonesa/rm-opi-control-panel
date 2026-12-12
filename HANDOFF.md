# Session Handoff
- **Date:** 2026-12-12
- **Current branch:** `main` (code pushed and deployed to the Pi 2026-12-12 20:00 with a plain restart)
- **Last AI used:** Claude Code (Opus 5.5)
- **Completed & verified:** one admin-only Restart button at the bottom of Settings (dialog: Dashboard only,
  Orange Pi, Cancel); Logout moved into the footer metrics line.
  - Checked in a static preview at 375px and 1280px, dialog in dark and light; each choice called the right route
    (requests stubbed). 9 JS tests pass; Python tests not run (no Python changed).
  - On the Pi: HTTP 200, new page served, no new errors about a minute after the restart.
- **Files modified:** `templates/index.html`, `static/js/scripts.js`, `static/css/home.css`, `docs/CODEMAP.md`,
  `docs/CODEMAP.generated.md`.
- **Not verified / risks:**
  - Restart and Logout not checked signed in on the Pi; neither restart choice used for real.
  - A dashboard restart sets the Pi's own GPIO relays to off. The dialog says a full reboot does too (assumed).
  - Inverter alarms were tested only with simulated faults.
  - Weekly OneDrive copy of `solar/` (the NAS copy was seen; OneDrive was not).
  - CC2 re-registration after a real power-on (only unit-tested; why the printer dropped it is unknown).
  - From the 2026-12-12 morning print: Obico camera uploads stopped 5 min before the print ended, cause
    unknown. Pausing the Elegoo from Obico is untested.
  - Printer auto-shutdown is OFF for both printers (Rey's choice), so they stay powered after printing.
- **Current bug / blocker:** `bms-monitor.service` on the Pi restarts every ~50 s; journal shows "Final Link
  Failure: Device with address ... was not found". Not investigated.
- **Exact next step:** signed in, open the Solar tab: press "Send test alert" (Telegram, Pushover, voice) and
  confirm the history import finished, including Nov to Dec 3. Glance at Settings and the footer too.
- **Then:** in daylight, check battery shows positive while charging and MPPT1/MPPT2 volts, amps and watts look
  right. At the next CC2 power-on, confirm Printers goes online by itself and Obico shows Running.
- **Reference:** solar design `docs/superpowers/specs/2026-12-12-solar-health-design.md`; rollback image on the Pi
  `docker-flask-dashboard:before-solar`.
- **Suggested model for next step:** Sonnet 5.5 for the checks; Opus 5.5 for `bms-monitor`.
