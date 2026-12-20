# HANDOFF

- **Date:** 2026-12-20
- **Current branch:** main (in sync with origin/main; Pi deployed at 7e06e78)
- **Last AI used:** Claude Code desktop, Claude Opus 5.5

## Completed & verified
- CCTV PTZ lag diagnosed: camera control is fast (TCP 2-26 ms, DVRIP login 9-306 ms); the lag was HLS video delay (cam_54/cam_79 had 4.17 s chunks, ~10-13 s behind).
- NAS `/mnt/cache_drive/appdata/go2rtc/go2rtc.yaml`: added `ffmpeg: h264` template with 1 s keyframes (`-g 12 ... -force_key_frames`). Backup `go2rtc.yaml.bak-20261220`. go2rtc restarted; verified MediaMTX now serves 1.0 s chunks for cam_49/54/79 (cam_91 still ~2.6 s, untouched).
- `static/js/cctv-player.js` (d00395f): hls.js liveSyncDuration 3 -> 2.5, liveMaxLatencyDuration 12 -> 7, catch-up rate 1.2 -> 1.5. Deployed.
- PTZ step picker (7e06e78): Fine/Small/Med/Big under the joystick (secs 0.12/0.2/0.3/0.45, speed 1/3/4/5, default Small, saved in localStorage `cctvPtzStep`). Backend `cctv_ptz.py` takes optional `speed` 1-8 (DVRIP Step, ONVIF velocity). 26 PTZ tests pass (scratch venv; Flask is not installed on the Mac). Deployed; container healthy.

## Files modified
- cctv_ptz.py, tests/test_cctv_ptz.py, static/js/cctv_ptz.js, static/css/cctv_ptz.css, static/js/cctv-player.js, docs/CODEMAP*.md
- NAS only (not in repo): go2rtc.yaml

## Not verified / risks
- Real end-to-end lag on a phone not timed (expected ~2.5-3.5 s).
- Step picker not tried on a real camera or in a browser (mock page froze: instant mock fetch made the hold loop spin). Only 375px layout + Fine selection checked.
- Slow DVRIP Step values may behave the same on some iCSee models.
- cam_91 (2.6 s chunks) may micro-stall with 2.5 s liveSync.
- `.claude/launch.json` has uncommitted local preview configs (left out on purpose).

## Current bug / blocker
- None known.

## Exact next step
- Ask the user how Fine/Small feel on cam_49/54/79; if Fine still moves too far, lower its secs (min 0.1 server clamp) in `STEPS` in `static/js/cctv_ptz.js`.

## Suggested model for next step
- Sonnet 5.5 (small UI/tuning tweak). WebRTC PTZ view (<0.5 s) would be Opus 5.5.
