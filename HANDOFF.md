# HANDOFF

**Date:** 2026-12-17

**Current branch:** main (all work merged and pushed)

**Last AI used:** Claude Code desktop, Claude Opus 5.5

**Completed & verified**
- New page background: overlapping concentric-circle "scales" (each disc hides the rings behind it, so no lines cross), tinted by the tab's `--line` colour, very slow diagonal drift, still for reduced motion.
- Built as a luminance-mask SVG tile on `body::before` (body made transparent; html keeps `--ground`).
- Replaced earlier attempts (ring tile, then JS raindrop ripples; `bg_rain.js` deleted).
- Strength now `--bg-scales-opacity` .03 dark / .04 light.
- Checked in a local static preview (dark and light, sign-in overlay hidden).
- Deployed: merged to main, pushed, Pi pulled, `rm_opi_dashboard` restarted; Pi serves `bg_pattern.css?v=10`, no log errors.

**Files modified**
- `static/css/bg_pattern.css` (new), `templates/index.html` (link, `?v=10`), `static/js/bg_rain.js` (deleted)
- `docs/CODEMAP.md` (+ regenerated `CODEMAP.generated.md`)

**Not verified / risks**
- Not seen on a real phone or the live signed-in dashboard; only the static preview.
- At .03 the pattern may be invisible on some phone screens (raindrops vanished at .05).
- Browsers without `mask-mode: luminance` get no pattern (gated by `@supports`).
- Sign-in screen has its own solid background, so no pattern there.

**Current bug / blocker:** none.

**Exact next step:** Have the user look at the live dashboard on their phone; if invisible, raise `--bg-scales-opacity` in `static/css/bg_pattern.css` (try .045) and bump `?v=` in `templates/index.html`.

**Suggested model for next step:** Sonnet 5.5 (routine CSS tweak).
