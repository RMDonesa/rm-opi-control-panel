# Handoff

- **Date:** 2026-12-17
- **Current branch:** `main` (`c7ad346` merged from `feat/light-mode-polish`, pushed and deployed; this handoff commit is local)
- **Last AI used:** Claude Code desktop, Opus 5.5

## Completed & verified
- **Light-mode contrast fix (live):** new `static/css/theme_light.css` (loaded last). In light mode: pale Tailwind text shades (yellow/amber/red/green/blue/purple 200-400, gray-300) map to dark equivalents; filled buttons keep white text (`--color-white` was mapped to ink); fills/borders missing from the prebuilt `tailwind.min.css` (bg-yellow-600, bg-emerald-*, border-amber-500/40 ...) get theme colours; CCTV console keeps the dark palette. New token `--tint-toward` (white in dark, black in light) used by `.chip`, `.dial__label` and the red/amber `.pg` buttons. `powerline.js` now syncs `<meta name="theme-color">` with the toggle.
- How verified: local mock server (Jinja stripped, every API returns `{}`, `/login` answers success) + Playwright scripts: WCAG contrast audit of every text node on all 18 tabs (light: ~80 failures → 0 light-only ones), screenshots at 1280 and 375 px. Dark-mode values unchanged by design. On the Pi: container up, new CSS/JS return 200 on port 5000, no errors in logs.

## Files modified
`static/css/theme_light.css` (new), `static/css/theme.css`, `static/css/home.css`, `static/css/pages.css`, `static/js/powerline.js`, `templates/index.html` (cache keys), `docs/CODEMAP.md`, `docs/CODEMAP.generated.md`.

## Not verified / risks
- Not checked by eye on the live dashboard with real data (states filled by JS with real values, e.g. Tuya, solar graphs, printers).
- Chart.js graphs (solar, BMS, power) not checked in light mode.
- Pre-existing, left as is (same in dark): white on bright green/amber START buttons (~3.2:1), faint "No device mapped" on CCTV, missing Tailwind classes also leave some dark-mode buttons without fill.

## Current bug / blocker
None.

## Exact next step
Hard-refresh the live dashboard, switch to light mode (☀), and click through Solar, Power and JWatt with real data; note any chart or card that still looks off.

## Suggested model for next step
Sonnet 5.5 (routine UI check / CSS tweaks).
