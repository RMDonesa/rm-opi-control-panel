# CCTV Clip Gallery Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Browse/play saved NAS clips in `cctv-tab` and open one from a Telegram caption link.
**Architecture:** Read-only `nginx:alpine` on the NAS (127.0.0.1:8092) serves listings (autoindex JSON) and files; NPM `/cctv/clips/` proxies it behind `auth_request`. NAS scripts keep a `_sd.mp4` H.264 copy and fill a `{clip}` placeholder in the Telegram caption the Pi sends.
**Tech Stack:** bash (NAS), nginx, Python 3 (Flask app modules, pytest), vanilla JS (node:test), Tailwind/CSS.
**Spec:** `docs/superpowers/specs/2026-12-17-cctv-gallery-design.md`

## Global Constraints
- Never modify go2rtc ports; never read `.env`/`config/` values; never put a token on argv/disk.
- Files under 250 lines; mobile-first 375 px; dark (CCTV overlay is always dark).
- Clip name regex (shared everywhere): `^\d{4}-\d{2}-\d{2}/cam_\d{1,4}_\d{6}_[a-z]{1,12}(_sd)?\.mp4$`.
- Caption cap 400 chars (py `telegram_stdin`, sh `TG_CAPTION`).

## Review Focus
1. `?clip=` with `../` or other junk → ignored, no request made (model test `parseClipParam`).
2. Clip still recording (`.part`) or `.locks` dir in listing → never shown (model test `parseListing`).
3. HDD folder missing (404 listing) → gallery still shows SSD clips (model test `mergeDays` with one side empty; UI treats 404 as empty).
4. Old clips without `_sd` copy → SD toggle hidden (model `buildIndex` sets `sd:false`).
5. Caption without `{clip}` (old Pi) → NAS sends caption unchanged (bash test).

---

### Task 1: Caption link from the Pi
**Files:** Modify `cctv_clip.py`, `cctv_emergency.py`; Test `tests/test_cctv_clip.py`, `tests/test_cctv_emergency.py`
**Produces:** `cctv_clip.clip_link_suffix(env=None) -> str` = `" · ▶ " + base + "/?clip={clip}#cctv-tab"`, base = `CCTV_CLIPS_LINK_BASE` or `https://opi.rmdonesa.com`, trailing `/` stripped; `""` if base is `off`.
- [ ] Tests: suffix default/override/off; `ClipRecorder` stdin caption ends with suffix; `telegram_stdin` caps caption at 400; emergency `caption_for` stdin includes suffix.
- [ ] Implement, run `pytest tests/test_cctv_clip.py tests/test_cctv_emergency.py`, commit.

### Task 2: NAS scripts — `_sd` copy and `{clip}` fill
**Files:** Modify `nas/cctv_clip.sh`, `nas/cctv_emergency.sh`; Test `tests/test_cctv_nas_scripts.py` (runs bash with a fake `curl` + `logger` + `setsid` on PATH, `CCTV_CLIP_ROOT` in tmp)
- clip.sh: always pull `<cam>_low&video=h264` into `${OUT%.mp4}_sd.part` → `_sd.mp4` if >20 KB; Telegram uploads that file; caption `${TG_CAPTION//\{clip\}/<day>/<file>}`.
- emergency.sh: per cam also pull `_low` for the whole recording (pid in PIDS so `stop` ends it) → `_sd.mp4`; per-cam caption fills `{clip}` with that cam's full file.
- [ ] Tests: run mode writes `X.mp4` + `X_sd.mp4`; fake Telegram curl receives caption with `2026-..../cam_49_..._human.mp4`; caption without `{clip}` unchanged.
- [ ] Implement, run, commit.

### Task 3: NAS clip web server + NPM snippet
**Files:** Create `nas/cctv_clips_web.conf`, `nas/cctv_clips_web.md` (docker run line); Modify `docs/npm/opi-host8-advanced.conf`
- `/ssd/` `/hdd/` autoindex json, `no-store`; deny dot-paths; `/f/` regex location → `try_files /ssd/$p /hdd/$p =404`, `Cache-Control: private, max-age=3600`.
- NPM: `location /cctv/clips/ { auth_request /_cctv_auth; proxy_pass http://127.0.0.1:8092/; proxy_buffering off; proxy_set_header Range $http_range; proxy_set_header If-Range $http_if_range; }`.
- [ ] Verify `nginx -t` + curl listing/Range/404 in a local `nginx:alpine` container with fake folders. Commit.

### Task 4: Gallery model (pure JS)
**Files:** Create `static/js/cctv_clips_model.js` (UMD like `cctv-mse.js`); Test `tests/cctv_clips_model.test.js`
**Produces:** `parseClipName(day, name) -> {day,name,cam,time,kind,sd}|null`; `parseListing(day, json) -> clip[]`; `mergeDays(ssdJson, hddJson) -> string[]` (newest first); `buildIndex(clips) -> events[]` (`{day,time,kind,cams:[{cam,name,sd}]}`, grouped same day+kind within 120 s, newest first); `filterEvents(events, chip)` chips `all|human|motion|earthquake|fire` (fire includes firetest); `parseClipParam(str) -> {day,name}|null`; `clipUrl(day,name)` → `/cctv/clips/f/<day>/<name>`; `sdName(name)`.
- [ ] Tests incl. Review Focus 1–4. Implement. `node --test tests/cctv_clips_model.test.js`. Commit.

### Task 5: Gallery UI + deep link
**Files:** Create `static/js/cctv_clips.js`, `static/css/cctv_clips.css`; Modify `templates/index.html` (button, sheet markup, script/css tags), `static/js/scripts.js` (keep `clip` across `returnToLogin`).
- Button "🎞 Clips" in cctv-tab header → `openCctvClips()`. Sheet: chips, list, "Older days", states. Player: HD/SD, download, HEVC fallback.
- On load with `?clip=` (or sessionStorage `pendingClip`) once signed in and cctv-tab shown → open gallery + player.
- [ ] Verify in browser preview against a mock server at 375 px and desktop. Commit.

### Task 6: Docs + deploy notes
- [ ] Update `docs/CODEMAP.md` row, `HANDOFF.md`; commit. Ask user before NAS container / NPM paste / Pi deploy.
