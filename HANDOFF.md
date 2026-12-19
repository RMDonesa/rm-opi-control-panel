# HANDOFF

**Date:** 2026-12-19

**Current branch:** main (all merged and pushed; deployed to Pi at `b47be23`)

**Last AI used:** Claude Code (desktop), Claude Opus 5.5

**Completed & verified**
- Declutter: Home internet-profile row only shows when switching is allowed (else read-only in Network details). JWatt settings behind ⚙ Settings. Off printers collapse to title + power buttons.
- Tab groups (`static/js/tab_groups.js`): Power = JWatt + meters; Power controls = relays + Tuya; Settings = settings + alerts + camera alarm + fan. Tab div ids unchanged; old hashes open their group.
- CCTV: edge arrows shown over the full-screen view (hidden for single-cam fullscreen and Clips); Open iCSee button removed.
- Settings sub-tabs (`settings_subtabs.js/.css`): General, Alerts, Fans, CCTV, Camera alarm, Internet, Spotify, System. Alerts top button removed.
- CCTV alarm settings moved to Settings → Camera alarm (loads/polls only while shown); CCTV bar keeps status + Off/Sched/Arm; ⚙ Alarm opens the sub-tab.
- Tests: `node --test tests/tab_groups.test.js tests/lite_mode.test.js` pass. Browser preview of rendered template (no backend) at 375px + desktop. Each deploy: container up, new static files 200, no Flask errors.

**Files modified**
- New: `static/js/tab_groups.js`, `static/js/reveal.js`, `static/js/settings_subtabs.js`, `static/css/settings_subtabs.css`, `tests/tab_groups.test.js`
- Changed: `templates/index.html`, `static/js/scripts.js`, `static/js/cctv_alarm.js`, `static/css/{home,printers,nav}.css`, `docs/CODEMAP.md`, `docs/CODEMAP.generated.md`

**Not verified / risks**
- Not checked on a real phone with live data (JWatt, printers on/off, alarm schedules).
- Members lost Alerts (now inside admin-only Settings).
- `saveJwConfig` (scripts.js) references undefined `startTimer` / `enrollStopPending`: likely shows "Could not reach the server" after a successful save. Not fixed (battery charger code, ask first).

**Current bug / blocker:** none.

**Exact next step:** Open the dashboard on your phone, hard-refresh, and check Power, Power controls, Printers, CCTV arrows and Settings → Camera alarm with live data.

**Suggested model for next step:** Sonnet 5.5 (routine UI check/tweak).
