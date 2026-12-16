# Handoff

- **Date:** 2026-12-16
- **Current branch:** `main` (feat/cctv-ptz and feat/cctv-audio merged, pushed, deployed)
- **Last AI used:** Claude Code desktop, Opus 5.5

## Completed & verified
- **PTZ joystick (admin only):** `cctv_ptz.py` `/api/cctv_ptz/<cam>` (each call = move then stop), `/api/cctv_ptz/cams`. iCSee via DVRIP 1400, Tapo via ONVIF (asked via GetCapabilities; cam_91 C100 has no PTZ, so no pad). Pad hidden behind a round toggle button on the fullscreen cam. Verified on Pi: frame-diff showed cams 49/54/79 really move; 375px mock preview checked.
- **Listen + hold-to-talk (all members):** `cctv_audio.py` proxies go2rtc AAC of `<cam>_audio`; talk uploads a clip that go2rtc fetches from `/api/cctv_audio/clip/<token>` (PUBLIC, LAN only, 2 min) and plays on `<cam>_talk`. Listen verified on all 4 cams. Talk proven on 49 and 54 (beep heard by the camera's own mic); cam_91 Tapo heard by user.
- **NAS go2rtc.yaml:** added `cam_{49,54,79,91}_audio` (ffmpeg AAC), `cam_{49,54,79}_talk` (dvrip backchannel), and the user added `cam_91_talk` (tapo:// with the Tapo account password). Backup: `go2rtc.yaml.bak-20261216-audio`. No ports changed.
- Access policy lists all new routes; tests: `test_cctv_ptz.py`, `test_cctv_audio.py`, `test_access_control.py` pass (44 + subtests).

## Files modified
`cctv_ptz.py`, `cctv_audio.py` (new), `static/js/cctv_ptz.js`, `static/js/cctv_audio.js`, `static/css/cctv_ptz.css`, `static/css/cctv_audio.css` (new), `app.py`, `access_control.py`, `docker/docker-compose.yml`, `templates/index.html`, `static/js/scripts.js` (removed dead `sendPtzCmd`), tests, `docs/CODEMAP.md`.

## Not verified / risks
- cam_79 talk: go2rtc delivers audio but its mic didn't hear the beep; speaker unconfirmed (user away).
- Buttons not tried in a real phone browser by Claude (needs admin login); iOS MediaRecorder (audio/mp4) path untested live.
- Listen through NPM relies on `X-Accel-Buffering: no`; untested from outside the LAN.
- PTZ moves may not return cameras to the exact start view.

## Current bug / blocker
None.

## Exact next step
User: hold the mic on cam_79 while near it; if silent, check its speaker volume in the iCSee app.

## Suggested model for next step
Sonnet 5.5 (routine checks / small UI tweaks).
