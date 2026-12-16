# Handoff

- **Date:** 2026-12-16
- **Current branch:** `feat/cctv-clips` (same code as `main` = `ca20528`, pushed and deployed; only this handoff commit is local)
- **Last AI used:** Claude Code desktop, Opus 5.5

## Completed & verified
- **CCTV alarm video clips (live):** on an alarm, after the snapshot alerts, `cctv_clip.ClipRecorder.request` (hooked in `cctv_alarm._fire_alarm` via `clip_fn`) SSHes to the NAS: `cctv_clip.sh start <cam> 90 <kind> [tg]`. The NAS detaches and pulls `<cam>_high` from go2rtc (`/api/stream.mp4?duration=90`, no ffmpeg) into `/mnt/cache_drive/cctv_clips/<day>/`. One clip per camera at a time (Pi guard + NAS `flock`).
- **Telegram copy:** if the alarm uses Telegram, the Pi passes the bot token, chat id and caption on SSH stdin (from `CCTV_TELEGRAM_BOT_TOKEN`/`TELEGRAM_BOT_TOKEN`, `CCTV_TELEGRAM_CHAT_ID`/`TELEGRAM_CHAT_ID`; never on disk or argv). The NAS records `<cam>_low&video=h264` (~3 MB) at the same time and sends it with `sendVideo`. A failed upload leaves the clip untouched.
- **Daily move:** Unraid User Script `CCTV_Clips_Mover` at 03:35 runs `cctv_clips_mover.sh` → `/mnt/main_data/Backup/cctv_clips`, keeps 30 days, and doesn't touch the HDD when there's nothing to move. Schedule backups: `schedule.json` and `customSchedule.cron` `.bak-20261216-cctvclips`.
- NAS scripts live in `/mnt/cache_drive/appdata/cctv_clips/` (sources in repo `nas/`).
- Verified: tests `tests/test_cctv_clip.py` + alarm tests (191 pass locally); short clips from all 4 cams (cam_54/79 = HEVC, 49/91 = H.264); busy and bad-input rejection; mover + prune on test folders; failed-upload path. Real clip `cam_49_234153_test.mp4` (90 s, 25.5 MB) saved and Telegram `sendVideo` ok. Pi rebuilt with `compose up -d --build`, healthy.

## Files modified
`cctv_clip.py` (new), `nas/cctv_clip.sh`, `nas/cctv_clips_mover.sh` (new), `cctv_alarm.py`, `app.py` (`_cctv_clip_telegram`, `CCTV_CLIPS`), `docker/docker-compose.yml`, `tests/test_cctv_clip.py`, `docs/CODEMAP.md`, `docs/CODEMAP.generated.md`.

## Not verified / risks
- The first real 03:35 move to the HDD hasn't run yet.
- No pre-alarm footage; no audio in clips; HEVC full clips (cam_54/79) may not play in Chrome.
- The Pi uses the full-access backup SSH key (not a forced command).
- Small Telegram copy not yet seen by the user in the chat (API said ok).
- Carried over: cam_79 talk speaker unconfirmed (check iCSee speaker volume).
- The shared checkout's local `main` is behind `origin/main`: `git pull` there.

## Current bug / blocker
None.

## Exact next step
After 03:35 on 2026-12-17: `ssh nas ls /mnt/main_data/Backup/cctv_clips/2026-12-16/` should list `cam_49_234153_test.mp4`, and the SSD folder should be empty.

## Suggested model for next step
Sonnet 5.5 (routine check).
