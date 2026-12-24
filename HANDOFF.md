# HANDOFF

- **Date:** 2026-12-24
- **Current branch:** claude/gracious-feynman-rtq2b2 (pushed, not merged, not deployed; Pi still on `3ccf266`)
- **Last AI used:** Claude Code, Opus 5.6
- **Completed & verified:**
  - Record button on every CCTV camera (grid and fullscreen, all members): tap = NAS records, tap = stop, 10 min limit, same state on every device, "Saved · View", "Manual" chip in Clips.
  - Checked in Chromium with the real page, Flask module and NAS script and a fake camera stream: start, stop, offline camera, NAS not answering, second device, clip opens; 375px, sideways phone (lite), desktop. Node 61 pass, Python all pass.
- **Files modified:** new `cctv_record.py`, `nas/cctv_record.sh`, `static/js/cctv_record.js`, `static/css/cctv_record.css`, tests; `app.py`, `access_control.py`, `docker/docker-compose.yml`, `templates/index.html`, `static/js/cctv_clips{,_model}.js`, `static/css/cctv_clips.css`, docs
- **Not verified / risks:**
  - Record button: no real camera, go2rtc or SSH yet. Several cameras at once = one H.264 conversion each on the NAS.
  - "Unable to play audio" on Speak > This device: fix deployed 2026-12-22, waiting for the user's phone test (plays / "Tap to play" / which error, plus phone and browser). Taglish accuracy unknown.
  - Carry-over CCTV: no real camera moved with the new joystick code; Talk volume not heard on a real camera; Listen volume not tried on an iPhone; cam_91 mic sends silence (check the Tapo app).
  - Carry-over solar: advisor live check at midday; `solar/jw_charge_events.log` after the next JW charge; 8 AM solar-insufficient alert.
  - Run `tests/test_cctv_nas_scripts.py`, `test_cctv_record_script.py`, `test_cctv_camera_script.py`, `test_printer_video_script.py` and `test_cctv_audio_levels.py` in their own pytest process (`app_harness` blocks subprocesses).
  - After an `.env` change use `docker compose up -d flask-dashboard`; `docker restart` does not reload it.
  - `.claude/launch.json`, `.claude/worktrees/` and `.playwright-cli/` are left uncommitted on purpose; do not `git add -A`.
- **Current bug / blocker:** none for the record button.
- **Exact next step:** merge to main, copy `nas/cctv_record.sh` to NAS `/mnt/cache_drive/appdata/cctv_clips/` (`chmod +x`), then `/deploy-opi` with a rebuild (new .py module in compose), then record ~10 s on one real camera and play it in Clips.
- **Suggested model for next step:** Sonnet 5.5
