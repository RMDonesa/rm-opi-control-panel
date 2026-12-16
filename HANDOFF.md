# Handoff

- **Date:** 2026-12-17
- **Current branch:** `main` (`2375677` pushed and deployed; handoff commits are local)
- **Last AI used:** Claude Code desktop, Opus 5.5 (main session + side session for the clip gallery)

## Completed & verified
- **Emergency recording (live):** earthquake, fire and Test Fire start `cctv_emergency.py` → NAS `cctv_emergency.sh`: one continuous `<cam>_high` file per camera (cam_49/54/79/91) in `/mnt/cache_drive/cctv_clips/<day>/`, stopped 180 s after `IS_EARTHQUAKE_RUNNING` ends (new alarm in the tail extends), NAS cap 30 min. Telegram short clips (90 s H.264 each) only if Telegram is ticked for Fire/Earthquake on the Alerts tab (both currently off). Verified: 20 s fake alarm in the Pi container gave 4 files of about 50 s (ffprobe: 49/91 H.264, 54/79 HEVC), stop on time; NAS scripts match the repo.
- **CCTV clip gallery (live):** "🎞 Clips" in `cctv-tab`, by day → event, kind chips, player with HD/SD + Download. Video comes from the NAS via NPM `/cctv/clips/` (behind `/_cctv_auth`), never through the Pi; NAS container `cctv-clips` (nginx, `127.0.0.1:8092`, read-only SSD + HDD). NAS saves `<name>_sd.mp4` next to each clip. Telegram captions end with `▶ https://opi.rmdonesa.com/?clip={clip}#cctv-tab` (env `CCTV_CLIPS_LINK_BASE`). Verified: signed out 401; signed in, `?clip=` deep link played a 90 s clip; 375 px + desktop mock; tests pass.

## Files modified
`cctv_clip.py`, `cctv_emergency.py` (new), `app.py`, `nas/cctv_clip.sh`, `nas/cctv_emergency.sh` (new), `nas/cctv_clips_web.conf/.md` (new), `docs/npm/opi-host8-advanced.conf`, `static/js/cctv_clips*.js`, `static/css/cctv_clips.css`, `templates/index.html`, `docker/docker-compose.yml`, tests, `docs/CODEMAP*.md`, `.env.example`.

## Not verified / risks
- The Test Fire button path (real siren) has not been pressed since deploy; the app hook is unit-tested only.
- Emergency Telegram clips not seen yet (Telegram unticked for Fire/Earthquake). 4 parallel H.264 transcodes may load the NAS.
- iPhone playback from a real Telegram link; HEVC→SD fallback on a real Android/Chrome device.
- Today's 00:23 firetest files have no `_sd` copy (old script).
- Gallery listing may spin up the HDD. Still open: first 03:35 move to HDD, auto-home cycle, cam_79 talk speaker.
- No pre-alarm footage; fire recording starts after smoke verification (up to 14 s).

## Current bug / blocker
None.

## Exact next step
Tick Telegram for "Fire and smoke" on the Alerts tab, press Test Fire, then check the 4 short clips in Telegram, the `*_firetest.mp4` + `_sd.mp4` files via `ssh nas ls /mnt/cache_drive/cctv_clips/$(date +%F)/`, and that the ▶ link opens the clip on the iPhone.

## Suggested model for next step
Sonnet 5.5 (routine checks).
