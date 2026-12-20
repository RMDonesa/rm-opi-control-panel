# HANDOFF

- **Date:** 2026-12-21
- **Current branch:** main (in sync with origin/main; Pi deployed at 0d614e1)
- **Last AI used:** Antigravity, Gemini
- **Completed & verified:**
  - Fixed morning `Solar insufficient` (`high_discharge`) false alerts at sunrise (`0d614e1`): added `SOLAR_INSUFFICIENT_START_HOUR = 8` and `should_alert_solar_insufficient()` in `app.py`, updated hint in `alert_routes.py`, and regenerated `docs/CODEMAP.generated.md`.
  - Verified cutoff against 223 days (63,569 rows) + 30 days of real `solar_metrics.db` history on `opi`: sunrise triggered 77–86% of mornings at 05:45; crossover to net charging is 06:18 median (06:35 Dec, 06:44 p90); 08:00 hits the 0.2% baseline floor (0.0% last 30d, median 3.3–3.4 kW PV, no east-side shading). Late afternoon left unchanged per user request.
  - Added 3 unit tests in `tests/test_solar_watchdog.py` (18/18 solar tests pass), merged to `main`, pushed, pulled on `opi`, and restarted `rm_opi_dashboard` (`Up 19 seconds`, clean logs).
- **Files modified:**
  - `app.py`, `alert_routes.py`, `tests/test_solar_watchdog.py`, `docs/CODEMAP.generated.md`
- **Not verified / risks:**
  - Confirm tomorrow morning (05:30–08:00) that `Solar insufficient` stays silent during sunrise and still fires if battery drains >100 W at/after 8:00 AM.
  - Prior session items still pending live check: daytime (3–5 PM) / nighttime load advisor tuning (`solar_load_advisor.py`) and PTZ step picker (`Fine`/`Small`) on real cameras; `.claude/launch.json` left uncommitted on purpose.
- **Current bug / blocker:** None known.
- **Exact next step:** Observe the 8 AM alert behavior and Home tab load advisor copy through a full daytime cycle, then tune thresholds or wording if needed.
- **Suggested model for next step:** Sonnet 5.5 or fast Gemini (small threshold/copy tweaks).
