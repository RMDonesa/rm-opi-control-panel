# TV mode (`/tv`): design

Approved by the user by voice, 2026-12-16.

## Why
The user wants the dashboard on a 2026 LG webOS TV (60"+) and quick access to movies.
The full dashboard works but is built for touch: small buttons, hover states, a live
multi-camera HLS grid. A TV is driven by a remote, and that grid is the heaviest part.

## Goals
- A separate light page at `opi.rmdonesa.com/tv`, same sign-in, same domain.
- TV browsers that open `/` are sent to `/tv` automatically (after sign-in).
- Big tiles, moved between with the remote's arrow keys, OK to open.
- Tiles: solar now, battery %, grid/ISP status, time/date, earthquake alarm banner,
  one camera at a time (still JPEG every 2 s, left/right to switch), Movies.
- Live tiles show loading, error and stale states.

## Non-goals / anti-goals
- No relay, Tuya, NAS or any other control on the TV page (view only). A wrong remote
  press must not move real hardware.
- No charts, no hls.js, no live-video grid. No change to phone/desktop behaviour.
- Movies playback itself is not changed: the tile goes to the existing `/movies/go` gate.
  (Recommend the Jellyfin webOS app for playback; the tile is the browser fallback.)

## Approaches
1. **Separate `/tv` page with its own small template + JS (chosen).** Loads only what
   it needs, cannot break the main dashboard, easy to reason about on weak hardware.
2. TV class on the existing page that hides tabs: still downloads ~1.3 MB of JS/HTML
   and runs all polling loops; remote focus would have to be retrofitted everywhere.
3. Server-side UA redirect in `home()`: sign-in is JS-only (no reload), so a TV that
   signs in would stay on the full page. Detection is done in the page instead.

## How
- `app.py`: `GET /tv` renders `templates/tv.html`; not signed in → redirect to `/`.
  `access_control.py`: `/tv` is PUBLIC (handler does its own redirect, like `/`).
- Data (all existing MEMBER routes): `/api/glance` (solar + ISP + emergency) every 10 s,
  `/api/cctv_frame/<cam_id>` every 2 s for the shown camera. Camera ids: the same fixed
  list the CCTV tab uses (cam_49, cam_54, cam_79, cam_91).
- `static/js/tv_redirect.js`: TV user-agent check (Web0S/webOS, SmartTV, SMART-TV,
  Tizen, HbbTV, BRAVIA, AFT*); called at the start of `runDashboardInitialization()`.
  `/?full=1` sets cookie `tv_mode=off` (stay on full dashboard); `/?tv=1` forces TV
  mode on any device and clears the cookie.
- `static/js/tv.js` + `static/css/tv.css`: tile focus with arrow keys, OK = Enter,
  data polling paused while the page is hidden. Uses theme.css variables (dark).
- Builder's calls: tile order, refresh rates above, polling pause on `visibilitychange`.
