"""Who may call which route. Everything not listed here needs an admin login.

Levels: PUBLIC (no login), MEMBER (any signed-in user), ADMIN, DEVICE (secret token in the
X-Device-Token header, or an admin login). A plain string covers every method of the route.
Full list with callers: docs/route-access.md. tests/test_access_control.py fails if a new
route is missing here or answers without a login.
.env settings
  DEVICE_TOKEN_<GROUP>   one secret per device group (GROUPS below), at least 24 characters
  DEVICE_TOKEN_GRACE     comma list of groups that may still call WITHOUT a token while the
                         devices are being updated. Only direct calls count: anything that came
                         through the proxy (so, from the internet) always needs the token.
"""
import hmac
import ipaddress
import logging
import os
import time
from urllib.parse import urlsplit

from flask import g, jsonify, request, session

PUBLIC, MEMBER, ADMIN, DEVICE = "public", "member", "admin", "device"
DEVICE_HEADER = "X-Device-Token"
MIN_TOKEN_LENGTH = 24
SAFE_METHODS = ("GET", "HEAD", "OPTIONS")

_READ_MEMBER = {"GET": MEMBER, "POST": ADMIN}

POLICY = {
    # --- no login ---
    "/": PUBLIC,
    "/login": PUBLIC,
    "/robots.txt": PUBLIC,
    "/tv": PUBLIC,  # light TV page; sends signed-out visitors to the login on /
    "/logout": PUBLIC,
    "/static/<path:filename>": PUBLIC,
    "/static/bundle/<name>": PUBLIC,  # the same files, combined (asset_bundle.py)
    "/api/cctv_auth": PUBLIC,  # answers 204 or 401 itself, for nginx auth_request
    "/api/movies_auth": PUBLIC,  # same, for movies.rmdonesa.com (movies_gate.py)
    "/movies/go": PUBLIC,  # signed in: ticket to movies; else the "not allowed" page
    "/api/movies_gate/enter": PUBLIC,  # checks a signed 2-minute ticket itself
    "/billing/go": PUBLIC,  # redtop.rmdonesa.com (billing_gate.py): ticket, or the sign-in page
    "/api/billing_gate/enter": PUBLIC,  # checks a signed 2-minute ticket itself
    "/api/billing_auth": PUBLIC,  # answers 204 or 401 itself, for nginx auth_request
    "/api/cctv_audio/clip/<token>": PUBLIC,  # go2rtc fetches talk clips; random token, LAN only, 2 min
    # --- devices ---
    "/bms/update": DEVICE,
    "/command": DEVICE,  # MikroTik router reboot plugs
    "/api/isp_status": DEVICE,
    "/api/vouchers/consume": DEVICE,
    "/api/vouchers/generate": DEVICE,
    "/api/sync/local_users": DEVICE,
    "/api/guestvoucher": DEVICE,
    "/api/get_guest_codes": DEVICE,
    "/api/mikrotik/redtop_active_codes": DEVICE,
    "/api/mikrotik/init_globals": DEVICE,
    "/api/webhook/earthquake": DEVICE,
    "/api/webhook/smoke_alarm": DEVICE,
    # --- members read, admins change ---
    "/api/app_settings": _READ_MEMBER,
    "/jw/settings": _READ_MEMBER,
    "/api/solar/cleanings": _READ_MEMBER,
    "/api/solar/rates": _READ_MEMBER,
    "/api/cctv_tuya/config": _READ_MEMBER,
    "/api/cctv_cameras": _READ_MEMBER,
    "/api/alerts": _READ_MEMBER,
    "/api/tts/cache": _READ_MEMBER,
    "/api/tts/phrases": _READ_MEMBER,
}

POLICY.update(dict.fromkeys((
    "/system_resources",  # footer on every screen
    "/api/glance", "/api/get_isp_status", "/api/pldt_icmp", "/api/dito/telemetry",
    "/api/hotspot/profile", "/send_tuya_command", "/api/quick_controls", "/api/get_daily_wifi_codes",
    "/api/spotify/play", "/api/spotify/commands", "/api/spotify/control", "/api/spotify/now",
    "/bms/graph_data", "/bms/history", "/solar/live", "/solar/graph_data",
    "/api/solar/health", "/api/solar/alarms", "/api/solar/trend", "/api/solar/ledger", "/power/live", "/power/graph",
    "/cctv/<path:subpath>", "/api/cctv_frame/<cam_id>", "/api/cctv_tuya/action",
    "/api/cctv_alarm/status", "/api/emergency_status", "/api/stop_earthquake",
    "/api/speak", "/api/phone_speak", "/api/list_sfx", "/api/play_sfx", "/api/stop_audio",
    "/api/tts/phrases/<phrase_id>/play", "/api/jellyfin/quick_connect",
    "/launch/immich", "/launch/jellyfin",
    "/api/camera/stream", "/api/camera/snapshot", "/api/camera/timelapse",
    "/api/camera/timelapse_status", "/api/camera/download/<path:filename>",
    "/api/printers/status", "/api/printers/camera/<printer_key>", "/api/printer_videos/status",
    "/api/cctv_audio/caps", "/api/cctv_audio/<cam_id>/listen", "/api/cctv_audio/<cam_id>/talk",
    "/api/view_as",  # back to admin only if the login started as admin (view_as.py)
    "/api/cctv_ptz/<cam_id>", "/api/cctv_ptz/cams",
    "/api/cctv_record/status", "/api/cctv_record/<cam_id>/<action>",
    "/api/cctv_ptz/<cam_id>/home",  # members: "go" only, the handler checks
), MEMBER))

POLICY.update(dict.fromkeys((
    "/restart", "/restart_flask", "/get_cpu_temp",
    "/load_devices", "/run_wizard", "/get_tuya_gui_devices", "/save_tuya_gui_devices",
    "/toggle_relay", "/control_relay", "/relay_status", "/battery/<int:bid>/start",
    "/battery/<int:bid>/stop", "/battery/<int:bid>/status", "/battery/<int:bid>/set",
    "/battery_settings", "/get_fan_settings", "/save_fan_settings", "/get_inv_fan_settings",
    "/save_inv_fan_settings", "/api/inv_fan_state", "/jw/control", "/jw/discharge", "/jw/flush",
    "/jw/network_settings", "/api/toggle_solar", "/api/solar/alarms/test",
    "/api/solar/cleanings/<int:event_id>", "/api/solar/rates/<month>", "/api/solar/rates/sync",
    "/api/solar/cloud/sync", "/api/solar/roi", "/power/rescan",
    "/nas/control", "/nas/overview", "/nas_status", "/nas/disk_status", "/nas/wake_disk",
    "/nas/work_mode", "/nas/work_mode/status", "/nas/lifepo4_shutdown",
    "/nas/onedrive_backup/status", "/nas/onedrive_backup/log", "/nas/onedrive_backup/run",
    "/rclone_status", "/unraid/scripts", "/unraid/run_script",
    "/mikrotik_scripts", "/mikrotik_run_script", "/mikrotik_info", "/mikrotik_command", "/ruijie/overview",
    "/ruijie/action", "/api/redtop",
    "/mikrotik_backups", "/download_backup/<path:filename>", "/upload_backup_to_mt",
    "/api/stamp_lan_ip", "/api/hotspot/status", "/api/hotspot/enroll/start",
    "/api/hotspot/enroll/stop", "/api/hotspot/enroll/candidates", "/api/hotspot/enroll/confirm",
    "/api/dito/settings", "/api/earthquake/settings", "/api/alerts/test", "/api/ntfy", "/api/ntfy/test",
    "/api/alert_routes", "/api/alert_routes/test",
    "/api/tts/phrases/<phrase_id>", "/api/cctv_alarm/arm", "/api/cctv_alarm/config",
    "/api/cctv_alarm/test", "/api/camera/delete", "/api/printers/obico-mode",
    "/api/printers/power-on", "/api/printers/power-off", "/api/printers/toggle-monitoring",
    "/api/printers/settings", "/api/printers/rules", "/api/spotify/settings",
    "/api/spotify/wake_login", "/api/spotify/wake_connect", "/spotify/login", "/spotify/callback",
    "/billing/devices", "/billing/devices/remove",
    "/api/cctv_ptz/settings", "/api/cctv_audio/levels",
    "/api/cctv_cameras/order", "/api/cctv_cameras/tapo", "/api/cctv_cameras/<cam_id>",
    "/api/printer_videos/sync", "/api/printer_videos/delete",
), ADMIN))

# Which device groups may call each DEVICE route. Any other route here keeps its login level too.
GROUPS = {
    "/api/printers/status": ("PRINTERS",),  # Obico bridge on the Pi, every half second
    "/bms/update": ("BMS",),
    "/jw/network_settings": ("BMS",),  # the handler allows only GET with a real token
    "/command": ("MIKROTIK",),
    "/api/isp_status": ("MIKROTIK",),
    "/api/mikrotik/init_globals": ("MIKROTIK",),
    "/api/vouchers/consume": ("MIKROTIK", "NAS_WEB"),
    "/api/vouchers/generate": ("NAS_WEB",),
    "/api/guestvoucher": ("NAS_WEB",),
    "/api/get_guest_codes": ("NAS_WEB",),
    "/api/mikrotik/redtop_active_codes": ("NAS_WEB",),
    "/api/sync/local_users": ("SYNC",),
    "/api/webhook/earthquake": ("EARTHQUAKE",),
    "/api/webhook/smoke_alarm": ("SMOKE",),
}
# These change something, so GET is only accepted from devices still in the grace period.
POST_ONLY = ("/command", "/api/isp_status", "/api/vouchers/consume", "/api/mikrotik/init_globals")
# The Redtop voucher page still calls these from the browser; allowed during NAS_WEB grace only.
BROWSER_DEVICE_ROUTES = ("/api/vouchers/consume", "/api/vouchers/generate")

_PROXY_HEADERS = ("X-Forwarded-For", "X-Forwarded-Proto", "X-Forwarded-Host", "X-Forwarded-Scheme",
                  "X-Real-IP", "Forwarded", "Via", "CF-Connecting-IP", "CF-Ray")
_grace_logged = {}
log = logging.getLogger(__name__)

def level_for(rule, method):
    entry = POLICY.get(rule, ADMIN)
    if isinstance(entry, dict):
        return entry.get("GET" if method in SAFE_METHODS else method, ADMIN)
    return entry


def same_origin():
    """True if a browser says this request comes from our own page (CSRF check)."""
    site = request.headers.get("Sec-Fetch-Site")
    origin = request.headers.get("Origin")
    if site and site != "same-origin":
        return False
    if origin:
        return urlsplit(origin).netloc.lower() == request.environ.get("HTTP_HOST", "").lower()
    return bool(site)


def _token_ok(groups):
    given = request.headers.get(DEVICE_HEADER, "").encode()
    ok = False
    for group in groups:
        want = os.environ.get("DEVICE_TOKEN_" + group, "").strip().encode()
        if len(want) >= MIN_TOKEN_LENGTH and hmac.compare_digest(given, want):
            ok = True
    return ok


def _grace_group(groups):
    """A group still allowed in without a token, or None. Never for proxied (internet) calls."""
    if any(h in request.headers for h in _PROXY_HEADERS):
        return None
    allowed = {g.strip().upper() for g in os.environ.get("DEVICE_TOKEN_GRACE", "").split(",")}
    return next((g for g in groups if g in allowed), None)


def _home_page_origin():
    """The caller's Origin if it is one of our own pages on the LAN or rmdonesa.com."""
    origin = request.headers.get("Origin", "")
    host = urlsplit(origin).hostname or ""
    if host.endswith(".rmdonesa.com"):
        return origin
    try:
        return origin if ipaddress.ip_address(host) in ipaddress.ip_network("10.0.100.0/24") else None
    except ValueError:
        return None


def _log_grace(rule):
    key = (rule, request.remote_addr)
    now = time.time()
    if now - _grace_logged.get(key, 0) > 3600:  # once an hour per caller
        _grace_logged[key] = now
        log.warning("[ACCESS] no token yet: %s %s from %s", request.method, rule, request.remote_addr)


def _deny(code, message):
    return jsonify({"status": "error", "message": message}), code


def _check_device(rule):
    groups = GROUPS.get(rule, ())
    grace = _grace_group(groups)
    if request.method == "OPTIONS":
        return None if grace and rule in BROWSER_DEVICE_ROUTES else _deny(401, "Unauthorized")
    if _token_ok(groups): pass
    elif session.get("user_role") == "admin" and (rule not in POST_ONLY or request.method == "POST"):
        if request.method not in SAFE_METHODS and not same_origin():
            return _deny(403, "Cross-site request blocked")
    elif grace:
        if request.headers.get("Origin") and not (rule in BROWSER_DEVICE_ROUTES and _home_page_origin()):
            return _deny(403, "Cross-site request blocked")
        g.no_token = True
        _log_grace(rule)
    else:
        return _deny(401, "Unauthorized")
    if rule in POST_ONLY and request.method != "POST" and not grace:
        return _deny(405, "Use POST")
    return None


def check_access():
    if request.url_rule is None:
        return None  # no such route: Flask answers 404 or 405
    rule = request.url_rule.rule
    level = level_for(rule, request.method)
    if level == DEVICE or (rule in GROUPS and not session.get("user_role")):
        return _check_device(rule)
    if level != PUBLIC:
        role = session.get("user_role")
        if role not in ("admin", "member"):
            reply, code = _deny(401, "Unauthorized")
            reply.headers["X-Login-Required"] = "1"  # tells the page to show the login screen
            return reply, code
        if level == ADMIN and role != "admin":
            return _deny(403, "Admin only")
    if request.method not in SAFE_METHODS and not same_origin():
        return _deny(403, "Cross-site request blocked")
    return None


def add_security_headers(response):
    h = response.headers
    h.setdefault("X-Content-Type-Options", "nosniff")
    # Private site: no search engine or AI crawler may index, follow or cache any page.
    h.setdefault("X-Robots-Tag", "noindex, nofollow, noarchive")
    h.setdefault("X-Frame-Options", "SAMEORIGIN")
    h.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    h.setdefault("Content-Security-Policy",
                 "frame-ancestors 'self'; object-src 'none'; base-uri 'self'; form-action 'self'")
    # Google sign-in opens a popup that must still be able to answer this page.
    h.setdefault("Cross-Origin-Opener-Policy", "same-origin-allow-popups")
    # The Spotify voice search needs the microphone; nothing uses the rest.
    h.setdefault("Permissions-Policy",
                 "microphone=(self), camera=(), geolocation=(), payment=(), usb=()")
    if request.is_secure:
        h.setdefault("Strict-Transport-Security", "max-age=31536000")
    rule = request.url_rule.rule if request.url_rule else ""
    if level_for(rule, request.method) != PUBLIC:
        h.setdefault("Cache-Control", "no-store")
    if rule in BROWSER_DEVICE_ROUTES and _grace_group(GROUPS[rule]) and _home_page_origin():
        h["Access-Control-Allow-Origin"] = _home_page_origin()
        h["Access-Control-Allow-Headers"] = "Content-Type"
        h.add("Vary", "Origin")
    return response


def init_app(app):
    app.before_request(check_access)
    app.after_request(add_security_headers)
