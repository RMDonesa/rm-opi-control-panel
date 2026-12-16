# CCTV clip gallery + Telegram deep links — design (2026-12-17)

## Why
Alarm clips (90 s) and emergency recordings are saved on the NAS, but the only way to see
them is the small Telegram copy. The user wants to tap a Telegram alert and watch the full
clip, and to browse the last 30 days in the panel.

## Goals / non-goals / anti-goals
- Goals: gallery in `cctv-tab` (by day → event, kind filter chips, player, download); plays on
  iPhone and desktop; Telegram caption link opens that clip after login; behind login.
- Non-goals: thumbnails, deleting clips, pre-alarm footage, audio.
- Anti-goals: video bytes through the Pi (≈20 KB/s uplink); anything reachable without login;
  touching go2rtc ports; restarting NPM.

## Facts found (2026-12-17)
- NPM container (host network) mounts only its own appdata: it cannot read the clip folders.
- cam_54/79 `_high` are HEVC (go2rtc receivers), cam_49/91 H.264. A 90 s cam_49 clip ≈ 25 MB,
  fMP4 with a full 90 s duration (seeks fine).
- Clips live in `/mnt/cache_drive/cctv_clips/<day>/` and move to
  `/mnt/main_data/Backup/cctv_clips/<day>/` at 03:35 (archive dir not created yet).

## Approaches
1. **Small read-only nginx container on the NAS (picked).** `nginx:alpine`, both clip folders
   mounted `:ro`, published on `127.0.0.1:8092` only (NPM is host-network, so it can reach it; the
   LAN can't). NPM adds `location /cctv/clips/` with the existing `auth_request /_cctv_auth`.
   Isolated, no NPM restart, nginx handles Range requests.
2. Add the clip folders as mounts on the NPM container — needs an NPM container restart, and
   NPM fronts every site. Rejected.
3. Flask lists clips over SSH and redirects to a signed URL — more moving parts, the Pi still
   in the listing path. Rejected.

## Design
**NAS clip server** (`nas/cctv_clips_web.conf`, container `cctv-clips`):
- `/ssd/` and `/hdd/` → `autoindex on; autoindex_format json;` (listings, `no-store`).
- `/f/<day>/<file>` → `try_files /ssd/… /hdd/…` so a link works before and after the 03:35 move.
  Only names matching `YYYY-MM-DD/cam_N_HHMMSS_kind[_sd].mp4` are served; `.locks`/`.part` never.
- Through NPM: `https://<panel>/cctv/clips/ssd/`, `/cctv/clips/f/<day>/<file>`.

**Small H.264 copy (`_sd.mp4`)**, so HEVC cams play everywhere and phones on data load fast:
- `cctv_clip.sh`: always records `<cam>_low&video=h264` next to the full clip as
  `cam_XX_HHMMSS_kind_sd.mp4`; when Telegram is on, that same file is uploaded (no second pull).
- `cctv_emergency.sh`: records a `_sd` copy per camera for the whole recording too; the 90 s
  Telegram copy stays as it is.
- The mover already moves every `*.mp4`, so `_sd` files follow.

**Deep link**: the Pi appends ` · ▶ <base>/?clip={clip}#cctv-tab` to the caption it sends on SSH
stdin (base from env `CCTV_CLIPS_LINK_BASE`, default the panel's public URL that app.py already
uses). The NAS replaces `{clip}` with `<day>/<file>` of that camera's full clip. Caption limit
raised to 400 chars. No `{clip}` → caption unchanged (old behaviour).

**Gallery UI** (`static/js/cctv_clips_model.js` pure logic + `static/js/cctv_clips.js` DOM +
`static/css/cctv_clips.css`):
- "🎞 Clips" button in the cctv-tab header opens a full-height sheet inside the dark overlay.
- Loads the day lists from SSD and HDD, merges, newest first; shows the 3 newest days, "Older
  days" loads 3 more. Events = same day + same kind + start within 120 s; each event shows time,
  kind badge and one button per camera.
- Chips: All · Human · Motion · Quake · Fire (fire + firetest).
- Player sheet: `<video controls playsinline>`, HD/SD toggle, Download (`<a download>`).
  Plays HD; on `error` or `videoWidth==0` falls back to SD with a one-line notice; if neither
  plays, shows error + Download.
- States: loading, error (with Retry), empty ("No clips in the last 30 days").
- `?clip=<day>/<file>` (kept in sessionStorage across login) opens the gallery and that clip.
- 375 px first; uses the existing dark CCTV palette via CSS variables.

## Tests
- Node: filename parsing, merge of SSD/HDD listings, event grouping, filter, `?clip` validation.
- Python: caption gets the `{clip}` link (clip + emergency), length cap, env base override.
- Bash: run `cctv_clip.sh` with a fake `curl` on PATH to check `_sd` file + `{clip}` substitution.
- nginx conf: `nginx -t` in a throwaway `nginx:alpine` container (local Docker if available).

## Left to the builder / needs approval
- Creating the `cctv-clips` container on the NAS and copying the updated NAS scripts (ask first).
- Pasting the new `location /cctv/clips/` into NPM's Advanced tab (ask first).
