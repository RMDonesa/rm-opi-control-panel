# CCTV Record Button Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** Members start/stop a NAS recording of one camera from its tile.
**Architecture:** `nas/cctv_record.sh` records and is the source of truth; `cctv_record.py` calls it over SSH and caches the state; `cctv_record.js` draws the button and polls while the tab is open.
**Tech Stack:** bash, Flask blueprint, vanilla JS.
**Spec:** `docs/superpowers/specs/2026-12-24-cctv-record-button-design.md`

## Global Constraints
- Cap 600 s. Clip kind `manual`. Files under 250 lines. 375 px wide. No go2rtc config change.

## Review Focus
1. Double tap / two members at once → one recording, second start reports it as running.
2. Camera offline → error within seconds, no empty file.
3. Panel restarts mid-recording → state read back from the NAS.
4. NAS unreachable → error or stale mark, never a silent "recording".
5. Same camera recorded twice within 2 minutes → two rows in Clips, not one.

### Task 1: NAS script
**Files:** Create `nas/cctv_record.sh`; Test `tests/test_cctv_record_script.py`
**Produces:** `start <cam> <cap>` → `started <day>/<file>` | `busy <rel>` (exit 3) | `failed <rel>` (exit 4);
`stop <cam>` → `saved|failed <rel>` | `not recording`; `status` → lines `active <cam> <elapsed> <rel>`, `last <cam> saved|failed <rel>`.
- [ ] Tests with fake curl (start/status/busy/stop/saved, cap, offline camera, two cameras) → implement → commit.

### Task 2: Pi module
**Files:** Create `cctv_record.py`; Modify `app.py`, `access_control.py`, `docker/docker-compose.yml`, `docs/route-access.md`; Test `tests/test_cctv_record.py`
**Produces:** `GET /api/cctv_record/status` → `{ok, cap, cams: {id: {elapsed, file}}, last: {id: {ok, file, ago}}}`; `POST /api/cctv_record/<cam_id>/start|stop`.
- [ ] Tests (roles, unknown camera, start/stop, busy adopts, NAS down, resync, early end) → implement → commit.

### Task 3: Panel
**Files:** Create `static/js/cctv_record.js`, `static/css/cctv_record.css`; Modify `templates/index.html`, `static/js/cctv_clips_model.js`, `static/js/cctv_clips.js`, `static/css/cctv_clips.css`; Test `tests/cctv_record.test.js`, `tests/cctv_clips_model.test.js`
- [ ] Model tests → implement → browser check at 375 px and desktop, light, dark, lite → codemap → commit.
