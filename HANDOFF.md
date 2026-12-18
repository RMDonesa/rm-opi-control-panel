# HANDOFF

**Date:** 2026-12-18

**Current branch:** main (all work merged and pushed; branches `feat/lite-mode`, `chore/lite-check-in-deploy` merged)

**Last AI used:** Claude Code (desktop), Claude Opus 5.5

**Completed & verified**
- Lite mode for old/low-end phones on the full dashboard (`html.lite`). Auto when ≤2 GB RAM, ≤2 cores, or phone/tablet with ≤4 cores; `/?lite=1` / `/?lite=0` override via cookie `lite_mode`.
- Lite turns off: drifting bg pattern, topbar rail pulse, tab slide-ins, blur, tap rings/value ticks, Santa canvas, xmas twinkle. Keeps spinners, busy pulses, power-flow stripes.
- Browsers without `?.`/`??` support get `#old-browser-notice` linking `/tv` (scripts.js can't parse there).
- Tests: `node --test tests/lite_mode.test.js tests/christmas.test.js tests/tv_redirect.test.js` → 11 pass.
- Browser preview (rendered template, no backend): lite on/off, cookie persists, notice fits at 375px.
- Deployed to Pi (restart only); container up; `/static/js/lite_mode.js` served 200 on port 5000.
- `/deploy-opi` skill (`.agents/skills/deploy-opi/SKILL.md`) now has step 4: advise-only lite-mode check on UI diffs. Matching UI rule in `AGENTS.md` (CLAUDE.md is a symlink to it).

**Files modified**
- New: `static/js/lite_mode.js`, `static/css/lite.css`, `tests/lite_mode.test.js`
- Changed: `templates/index.html`, `static/js/motion.js`, `static/js/christmas.js`, `docs/CODEMAP.md` (Lite mode row), `docs/CODEMAP.generated.md`, `.agents/skills/deploy-opi/SKILL.md`, `AGENTS.md`

**Not verified / risks**
- Not tested on a real old phone. Auto thresholds may catch some mid-range 4-core phones (they can use `/?lite=0`).
- Polling intervals are unchanged in lite mode (~25 timers in scripts.js).
- `/tv` page reached via the notice needs sign-in; very old browsers may also fail Google sign-in.

**Current bug / blocker:** none.

**Exact next step:** Open the dashboard on an actual old phone, confirm lite mode turns on (or use `/?lite=1`) and that it feels smooth; if still slow, consider slowing polls when `window.liteMode.on`.

**Suggested model for next step:** Sonnet 5.5 (routine UI check/tweak).
