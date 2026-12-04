# Christmas Theme Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans.

**Goal:** Seasonal snow, flying Santa, lights, hat and greeting on the panel.
**Architecture:** self-contained `christmas.js` + `christmas.css`; a fixed, tap-through overlay.
**Tech Stack:** vanilla JS, canvas, inline SVG, `node --test`.
**Spec:** docs/superpowers/specs/2026-12-04-christmas-theme-design.md

## Global Constraints
Dec 1 – Jan 6 (device date). Santa every 45 s, 8 s flight. No backend/relay changes,
no libraries or image files. New files under 250 lines. Works at 375px.

## Review Focus
- Taps on relay/alarm buttons under decorations must reach the button (overlay `pointer-events: none`).
- Alarm running (`#emergency-text` starts "ACTIVE"): decorations hide, return on "IDLE / STANDBY".
- localStorage blocked: theme still shows, toggle works for the session.
- Rotate/resize: canvas refits, no stretched flakes.
- Switched off or reduced motion: no animation loop or Santa timer left running.

### Task 1: Season logic
Files: `static/js/christmas.js`, `tests/christmas.test.js`.
Produces: `inSeason(date: Date): boolean`, `flakeCount(width: number): number` (35 under 640px,
else 80), `isAlarmText(text: string): boolean`.
- [ ] Failing test, run `node --test tests/christmas.test.js`, implement, pass.

### Task 2: Decorations
Files: `static/js/christmas.js`, `static/css/christmas.css`, `templates/index.html` (2 include lines).
- [ ] Overlay (canvas snow, light string, SVG sleigh), hat, greeting after `.alarm-stop`,
  ❄ toggle (`localStorage.xmasOff`), alarm observer, reduced motion, visibility pause.
- [ ] Verify in static preview at 375px and desktop; commit.
