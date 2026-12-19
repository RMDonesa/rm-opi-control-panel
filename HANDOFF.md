# HANDOFF

**Date:** 2026-12-20

**Current branch:** main (merged, pushed, deployed to Pi at `f06df4c`)

**Last AI used:** Claude Code (desktop) — Claude Opus 5.5

**Completed & verified**
- Immich/Jellyfin dashboard buttons now open straight into Google sign-in:
  - Immich → `photos.rmdonesa.com/auth/login?autoLaunch=1`
  - Jellyfin → `media.rmdonesa.com/sso/OID/start/google` (SSO plugin)
- Checked live servers: Immich has oauth + oauthAutoLaunch on, password login off; Jellyfin SSO start URL 302s to Google.
- Deployed with container restart; container up, no app errors in logs; new URL present in served `scripts.js`.

**Files modified**
- `static/js/scripts.js` (`launchApp` web + Android fallback URLs)
- `app.py` (`/launch/immich`, `/launch/jellyfin` redirects)

**Not verified / risks**
- No real button tap tested end to end (routes return 401 without a dashboard session).
- Browsers with several Google accounts may still show Google's account chooser (neither app forwards `login_hint`).
- Native apps (iOS scheme / Android intent) keep their own login; Jellyfin app doesn't handle the SSO plugin well, so Quick Connect stays the app path.
- Re-tapping Jellyfin while logged in re-runs SSO (adds a device entry).
- Pre-existing uncommitted items left alone: `.claude/launch.json`, `.claude/worktrees/`, `.playwright-cli/`.

**Current bug / blocker:** none.

**Exact next step:** Tap both buttons on a phone browser and a desktop while logged in to the dashboard and confirm they land logged in.

**Suggested model for next step:** Sonnet 5.5 (routine check).
