# Session Handoff
- **Date:** 2026-12-13
- **Current branch:** `main` (code pushed and deployed to the Pi with plain restarts; Pi is at `87f2dbc`)
- **Last AI used:** Claude Code (Opus 5.5)
- **Completed & verified:**
  - Home: Movies tile removed, heading is now "Photos and TV". The movies site itself is untouched.
  - New "Set up the apps" window: one Download button per app, matched to iPhone/iPad, Android or computer, with a
    picker to override. Checked in an emulated browser (5 device/theme setups) and by unit tests.
  - Side arrows are back on phones (`c50ed88` had hidden them under 768px; Rey wants them kept).
  - Swiping no longer changes tab while one camera is open or the page is pinch-zoomed. Old and new code compared
    with simulated touches on an emulated Android phone, using a stand-in camera card.
  - All 15 JavaScript tests pass. On the Pi: page loads and the new files are served.
- **Files modified:** `templates/index.html`, `static/js/app_setup.js` (new), `static/css/app_setup.css` (new),
  `static/js/scripts.js`, `static/css/{home,nav,theme}.css`, `tests/app_setup.test.js` (new), `docs/CODEMAP*.md`.
- **Not verified / risks:**
  - Nothing from this session was tried on a real phone or with live camera video.
  - Each dashboard restart sets the Pi's own GPIO relays to off; three restarts today. Not checked since.
  - "FATAL: exception not rethrown" in the container log: today's line came 9 s before the new container started, so
    it looks like the old process shutting down.
  - Still open from before: new inverter alerts not heard on the speaker and no real brownout recorded; Restart and
    Logout buttons not checked signed in; `test_spotify_hub.py` and `test_spotify_wake.py` not run (`pytest`
    missing on the Mac); OneDrive copy of `solar/` not seen; CC2 re-registration after a real power-on only
    unit-tested; Obico uploads stopped 5 min before the 2026-12-12 print ended, cause unknown; pausing the Elegoo
    from Obico untested. Printer auto-shutdown is OFF for both printers (Rey's choice).
- **Current bug / blocker:** `bms-monitor.service` on the Pi was restarting every ~50 s ("Final Link Failure: Device
  with address ... was not found"). Not investigated, not rechecked this session.
- **Exact next step:** on a real phone, refresh the dashboard, open a camera, pinch to zoom and drag sideways: the
  picture should move and the tab stay put. Also check the side arrows and "Set up the apps" > Download.
- **Then:** Solar tab > "Send test alert" (expect Telegram, Pushover and the speaker); confirm the history import
  includes Nov to Dec 3; in daylight check battery sign and MPPT1/MPPT2 values.
- **Suggested model for next step:** Sonnet 5.5 for the checks; Opus 5.5 for `bms-monitor`.
