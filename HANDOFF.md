# Session Handoff
- **Date:** 2026-12-12
- **Current branch:** `feature/solar-health` (local only: not pushed, not merged, not deployed)
- **Last AI used:** Claude Code (Opus 5.5)
- **Completed & verified:** solar health and cleaning advisor, local inverter reading, metrics database.
  - 147 tests pass. The local read (DTLS, 1.3 s) and discovery work from a temporary container on the Pi.
  - Seven months of real history imported on the Mac: 121 clear days, no false cleaning alarms.
- **Design:** `docs/superpowers/specs/2026-12-12-solar-health-design.md`. Map: `docs/CODEMAP.md`, "Solar health" row.
- **Exact next step:** with the user's yes, push, merge to `main`, then `/deploy-opi` as a REBUILD (pyOpenSSL is new).
  A restart sets the Pi's GPIO relays to off. GoodWe's cloud keeps about 7 weeks: the gap of
  early November to Dec 3 can only be filled if this is deployed before late December.
- **After deploy, check in daylight:** battery shows positive while charging; MPPT1 and MPPT2 volts, amps and watts
  look right (only checked at night on this unit); log shows "Imported ... days, filled ...".
- **Not verified / risks:**
  - Weekly OneDrive copy of `solar/` (the NAS copy was seen; OneDrive was not).
  - Re-registration after a real CC2 power-on (only unit-tested; why the printer dropped it is unknown).
  - CC2 auto-shutdown after this print (rule: 40C, then 20 min) was still pending at 18:21.
  - Snapmaker U1 unreachable at 10.0.100.85 since about 18:04, before the restart. Not investigated.
  - A dashboard restart sets the Pi's own GPIO relays to off.
  - From the 2026-12-12 morning print: Obico camera uploads stopped 5 min before the print ended, cause
    unknown. Pausing the Elegoo from Obico is untested.
- **Current bug / blocker:** `bms-monitor.service` on the Pi restarts every ~50 s; journal shows "Final Link
  Failure: Device with address ... was not found". Not investigated.
- **Exact next step:** At the next CC2 power-on, open Printers and confirm it goes online by itself and
  Obico shows Running.
- **Suggested model for next step:** Sonnet 5.5 for the deploy and daylight check; Opus 5.5 for `bms-monitor`.
