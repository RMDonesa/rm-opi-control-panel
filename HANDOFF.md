# Session Handoff
- **Date:** 2026-12-12
- **Current branch:** `main` (code pushed and deployed to the Pi with plain restarts; Pi is at `f8300e2`)
- **Last AI used:** Claude Code (Opus 5.5)
- **Completed & verified:**
  - Inverter alerts: grid codes are grouped into one "Brownout" alert and one "back to normal" message, with plain
    spoken wording per fault type (`VOICE` in `solar_alarms.py`). Telegram/Pushover add time, battery % and length.
  - Alert audio is cached at startup so it plays offline, is protected from cache cleanup, and failed downloads
    are retried (10 rounds, 2 min apart).
  - Solar and TTS tests pass (simulated faults). On the Pi: page HTTP 200, all 8 alert sentences cached.
  - Battery checked from history: usable capacity about 29.6 kWh (May) to 29.1 kWh (December), healthy.
- **Files modified:** `solar_alarms.py`, `solar_health.py`, `tts_engine.py`, `app.py`, `tests/test_solar_alarms.py`,
  `tests/test_tts_engine.py`, `docs/CODEMAP.md`, `docs/CODEMAP.generated.md`.
- **Not verified / risks:**
  - New alerts not heard on the speaker, and no real brownout has been recorded yet.
  - The retry was only unit-tested; on the Pi the audio was already cached (7 of 8 files were saved by hand).
  - Each dashboard restart sets the Pi's own GPIO relays to off; tonight's restarts did too. Not checked since.
  - `test_spotify_hub.py` and `test_spotify_wake.py` not run on the Mac (`pytest` missing).
  - Restart and Logout buttons not checked signed in on the Pi; neither restart choice used for real.
  - Weekly OneDrive copy of `solar/` (the NAS copy was seen; OneDrive was not).
  - CC2 re-registration after a real power-on is only unit-tested. Obico camera uploads stopped 5 min before the
    2026-12-12 morning print ended, cause unknown. Pausing the Elegoo from Obico is untested.
  - Printer auto-shutdown is OFF for both printers (Rey's choice).
- **Current bug / blocker:** `bms-monitor.service` on the Pi was restarting every ~50 s ("Final Link Failure: Device
  with address ... was not found"). Not investigated, not rechecked this session.
- **Exact next step:** signed in, open the Solar tab and press "Send test alert": expect Telegram, Pushover and
  "This is only a test. Brownout..." on the speaker. Confirm the history import includes Nov to Dec 3.
- **Then:** in daylight, check battery shows positive while charging and MPPT1/MPPT2 values look right. At the next
  CC2 power-on, confirm Printers goes online by itself. Optional idea: monthly measured battery capacity line.
- **Suggested model for next step:** Sonnet 5.5 for the checks; Opus 5.5 for `bms-monitor`.
