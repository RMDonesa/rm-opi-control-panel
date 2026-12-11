# Session Handoff
- **Date:** 2026-12-11
- **Current branch:** `main` (pushed through `3387e87`; Pi `opi` deployed at `3387e87`)
- **Last AI used:** Claude Code (Opus 5.5)
- **Completed & verified:**
  - CCTV Telegram alerts arrived without the snapshot. Cause: Pi → Telegram upload is ~20 KB/s; the
    300–550 KB `_high` frame hit the 12 s `sendPhoto` timeout (`ConnectionError` in `logs/error.logs`),
    so it fell back to text. Not caused by the cctv-auth change.
  - Fix in `app.py`: new `_shrink_snapshot_for_telegram` (≤1280px, JPEG q75/q60, aim ≤200 KB) and
    `sendPhoto` timeout `(5, 25)`; added `import numpy as np`.
  - Verified in container on live frames: cam_49 530→119 KB, cam_54 315→112 KB, cam_79 339→235 KB,
    cam_91 18 KB unchanged; dummy upload to Telegram `getMe` took 1.9 s (was ~30 s for full frame).
  - `tests/test_cctv_alarm.py` 17/17 pass. Merged `fix/cctv-telegram-snapshot` → main, pushed, Pi
    pulled + `docker restart rm_opi_dashboard`; container up, HTTP 200.
- **Files modified:** `app.py`, `docs/CODEMAP.md`, `docs/CODEMAP.generated.md`, `HANDOFF.md`
- **Not verified / risks:**
  - No real alarm or Test alert with photo has been sent since deploy.
  - cam_79 still ~235 KB (~12 s at current uplink), inside the 25 s window but slow.
  - Slow Pi → Telegram uplink itself not investigated (MikroTik queue / WAN route?).
- **Current bug / blocker:** none.
- **Exact next step:** In the CCTV alarm drawer press Test → Telegram for a camera and confirm the
  photo arrives; if not, grep only `[TELEGRAM]`/`[CCTV-SNAP]` lines from `logs/error.logs` on the Pi
  (user approved this narrow grep).
- **Suggested model for next step:** Sonnet 5.5 (routine check); Opus 5.5 if investigating the uplink.
