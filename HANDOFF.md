# Handoff

- **Date:** 2026-12-17
- **Current branch:** `main` (`2375677` merge of `feat/cctv-gallery`, pushed and deployed; this handoff commit is local)
- **Last AI used:** Claude Code desktop, Opus 5.5 (side session for the CCTV clip gallery)

## Completed & verified
- **CCTV clip gallery (live):** a "🎞 Clips" button in `cctv-tab` opens saved NAS clips (last 30 days), grouped by day → event. Kind chips; player with HD/SD and Download. Video comes from the NAS through NPM `/cctv/clips/` (behind `auth_request /_cctv_auth`), never through the Pi. NAS container `cctv-clips` (nginx:alpine, `127.0.0.1:8092`, read-only mounts of SSD + HDD, `nas/cctv_clips_web.conf`).
- NAS scripts now also save `<name>_sd.mp4` (H.264 `<cam>_low`) next to each clip/emergency recording, so HEVC cams (54/79) play on any browser. Telegram captions end with `▶ https://opi.rmdonesa.com/?clip={clip}#cctv-tab`, and the NAS fills in `{clip}`/`{cam}` (env `CCTV_CLIPS_LINK_BASE`; "off" disables).
- Verified:
  - nginx conf: serves from SSD/HDD, seeking works, `.part`/`.locks`/traversal refused, LAN can't reach 8092.
  - Through the real site: signed out → 401; signed in, the `?clip=` deep link played the 90 s cam_49 test clip through NPM.
  - Browser mock: 375 px + desktop, HEVC→SD fallback, loading/error/empty states.
  - Tests: 52 CCTV py tests + 37 node tests pass (3 other test files need flask, not installed on the Mac).

## Files modified
`cctv_clip.py`, `cctv_emergency.py`, `nas/cctv_clip.sh`, `nas/cctv_emergency.sh`, `nas/cctv_clips_web.conf` + `.md` (new), `docs/npm/opi-host8-advanced.conf` (saved in NPM), `static/js/cctv_clips*.js`, `static/css/cctv_clips.css` (new), `templates/index.html`, tests, `docs/CODEMAP*.md`, `.env.example`, spec/plan in `docs/superpowers/`.

## Not verified / risks
- iPhone playback and a real Telegram caption link: the first alarm after 00:24 on 2026-12-17 is the first with link + `_sd` copy.
- Today's 00:23 firetest clips have no `_sd` copy (old script), so cam_54/79 from that test need an HEVC browser.
- A browser without HEVC (Android, some Chrome) has not been seen falling back on a real device.
- Opening the gallery lists the HDD archive, which may spin up that disk.
- Still open from before: first 03:35 move to the HDD, auto-home cycle, cam_79 talk speaker.

## Current bug / blocker
None.

## Exact next step
After the next alarm, tap the "▶" link in the Telegram caption on the iPhone: it should open the gallery after login and play that clip. Then run `ssh nas ls /mnt/cache_drive/cctv_clips/$(date +%F)/` and check there's a `_sd.mp4` next to it.

## Suggested model for next step
Sonnet 5.5 (routine checks).
