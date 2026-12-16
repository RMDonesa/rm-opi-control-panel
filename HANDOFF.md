# Handoff

- **Date:** 2026-12-16
- **Current branch:** `main` (`ca20528` pushed and deployed; this handoff commit is local)
- **Last AI used:** Claude Code desktop, Opus 5.5

## Completed & verified
- **PTZ home position (live):** `cctv_ptz_home.py`, `/api/cctv_ptz/<cam>/home` {save,go,clear}, admin only. 📌 saves DVRIP preset 10, 🏠 goes there. A loop sends cams with a saved home back after 5 min without joystick use, then every 5 min (also undoes iCSee app/tracking moves). List in `data/cctv_ptz_home.json`. Verified: preset save/go on cam_49/54/79 by frame diff (back within ~2× noise); `tests/test_cctv_ptz_home.py` (55 tests with ptz/audio/access); 375px mock preview; Pi rebuilt, no errors, route 401 without login. No home saved yet, so nothing auto-returns until an admin taps 📌.
- **CCTV alarm clips (live, built in a side session):** after the snapshot alerts, `cctv_clip.py` SSHes to the NAS `cctv_clip.sh`, which records 90 s of `<cam>_high` from go2rtc into `/mnt/cache_drive/cctv_clips/<day>/`, one clip per cam at a time. If the alarm uses Telegram, a ~3 MB H.264 copy from `<cam>_low` is sent with `sendVideo` (token passed on SSH stdin, never on disk). Unraid User Script `CCTV_Clips_Mover` at 03:35 moves clips to `/mnt/main_data/Backup/cctv_clips` and keeps 30 days. Verified: a real 90 s clip was saved and the Telegram API returned ok; 191 tests pass.
- Earlier today: PTZ joystick and listen/hold-to-talk (see git log `1dc9fb8`, `30e5d77`).

## Files modified
`cctv_ptz.py` (shared `dvrip_session`), `cctv_ptz_home.py` (new), `cctv_clip.py` (new), `nas/cctv_clip.sh`, `nas/cctv_clips_mover.sh`, `cctv_alarm.py`, `app.py`, `access_control.py`, `docker/docker-compose.yml`, `static/js/cctv_ptz.js`, `static/css/cctv_ptz.css`, `templates/index.html`, tests, `docs/CODEMAP*.md`.

## Not verified / risks
- The first 03:35 move to the HDD hasn't run yet.
- Auto-home hasn't been watched on a real 5-minute cycle (unit-tested only).
- The user hasn't confirmed the small Telegram clip appears in the chat.
- cam_79 talk speaker still unconfirmed by ear.
- Clips have no pre-alarm footage and no audio; the full HEVC clips from cam_54/79 may not play in Chrome.
- The Pi uses the full-access backup SSH key for clip starts.
- The side session's handoff commit `fff1b6b` sits only on local `feat/cctv-clips` (worktree in `.claude/worktrees/`); this file supersedes it.

## Current bug / blocker
None.

## Exact next step
After 03:35 on 2026-12-17: `ssh nas ls /mnt/main_data/Backup/cctv_clips/2026-12-16/` should list `cam_49_234153_test.mp4`, and the SSD folder should be empty.

## Suggested model for next step
Sonnet 5.5 (routine checks).
