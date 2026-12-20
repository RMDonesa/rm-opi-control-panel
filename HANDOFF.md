# HANDOFF

**Date:** 2026-12-20

**Current branch:** main (merged, pushed, deployed to Pi at `367086e`)

**Last AI used:** Claude Code (desktop) — Claude Opus 5.5

**Completed & verified**
- 3D printer timelapse gallery ("🎞 Videos" on each printer card) is live. Videos are copied printer → NAS `/mnt/main_data/Backup/printer_videos/<printer>/` and served by the `cctv-clips` container at `/cctv/clips/printers/`.
- First sync checked on the Pi state file, the NAS folders and the printers: 47/47 Snapmaker videos (with thumbnails) and 9/9 Elegoo videos saved. The Snapmaker copies were deleted from the printer after each copy's size was confirmed; its 2 `.zip` files were left alone.
- NAS: `printer_video.sh` installed, nginx config tested with `nginx -t`, container recreated with the new mount. Real Snapmaker and Elegoo downloads were tested by hand.
- Elegoo MQTT: only its own topics, full status every 10 s (was 4 s), `ELEGOO_SN` / `ELEGOO_ACCESS_CODE` read from `.env`.
- Tests: `tests/test_printer_videos.py`, `test_printer_video_script.py`, `test_elegoo_mqtt.py`, `printer_videos_model.test.js`, plus the access-control test, all pass. Gallery UI checked on a mock page at 375px and desktop, in dark, light and lite mode, including the error state.
- Fix `367086e`: video names with brackets are now quoted for the NAS shell.

**Files modified**
- New: `printer_videos.py`, `printer_video_sources.py`, `nas/printer_video.sh`, `static/js/printer_videos*.js`, `static/css/printer_videos.css`, 4 tests.
- Changed: `app.py` (Elegoo worker + 3 `/api/printer_videos/*` routes), `access_control.py`, `docker-compose.yml`, `templates/index.html`, `nas/cctv_clips_web.conf/.md`, docs, `.env.example`.

**Not verified / risks**
- Live gallery not yet opened while signed in. The NAS listing and files are served correctly.
- The dashboard log is in `logs/`, which is off-limits, so the `[PRINTER-VIDEOS]` log lines have not been seen.
- The Elegoo keeps only its last 50 prints. A video must be copied before it drops out.
- The full pytest run shows 9 failures in the shell-script tests (`test_cctv_nas_scripts.py`, `test_printer_video_script.py`). The app harness blocks subprocess for every test that runs after it. This predates this work, and those tests pass when run alone.

**Current bug / blocker:** none.

**Exact next step:** Open https://opi.rmdonesa.com → Printers → "🎞 Videos" on both cards and play one video on a phone.

**Suggested model for next step:** Sonnet 5.5 for the check. Opus 5.5 if adding Elegoo rendering (MQTT method 1051, untested; 33 prints have only raw photos).
