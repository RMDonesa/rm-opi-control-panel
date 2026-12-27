# Route access list (2026-12-13)

Enforced by `access_control.py`; `tests/test_access_control.py` fails if a route is missing there or open.
The "Now" column is what each route did **before** that change.

**Access levels**
- **Public**: no login.
- **Member**: any signed-in user (admins included).
- **Admin**: admin only.
- **Device**: secret token from `.env`, sent as a header. No login needed.

**Callers**: UI = dashboard JavaScript. "None found" = nothing in this repo calls it.
"Now" = what the code does today: open = answers without login.

## Public
| Route | Method | Caller | Now |
| --- | --- | --- | --- |
| `/` | GET | Browser | open |
| `/login` | POST | UI | open |
| `/logout` | POST | UI | open |
| `/static/<path:filename>` | GET | Browser | open |
| `/static/bundle/<name>` | GET | Browser | open |
| `/api/cctv_auth` | GET, HEAD | nginx | own 204/401 check, unchanged |
| `/api/billing_auth` | GET, HEAD | nginx (redtop host) | added 2026-12-26: own 204/401 check |
| `/billing/go`, `/api/billing_gate/enter` | GET | Browser, nginx (redtop host) | added 2026-12-26: signed ticket |

The sign-in page and dashboard are one page, so sign-in needs all of `/static/`.

## Device token
| Route | Method | Caller | Now |
| --- | --- | --- | --- |
| `/bms/update` | GET, POST | Battery ESP32 (code comment) | open |
| `/command` | GET, change to POST | MikroTik router reboot scripts | open; key now looked up on the server |
| `/api/isp_status` | GET, change to POST | MikroTik (Rey) | open |
| `/api/vouchers/consume` | GET, POST; change to POST | MikroTik `/tool fetch` (code comment); NAS `redtop/generator/index.html` as a reachability check | open |
| `/api/vouchers/generate` | POST | NAS `redtop/generator/index.html`, from the browser | open; adds users to the Redtop router and puts unchecked text into router commands |
| `/api/sync/local_users` | GET | Redtop OPi (`hotspot_sync.py`) | open |
| `/api/guestvoucher` | GET | NAS `redtop/viewer/get_guest_voucher.php` | open; same data as `/api/get_daily_wifi_codes` |
| `/api/get_guest_codes` | GET | None found | open; reads the website's `router_data.json` from the NAS |
| `/api/mikrotik/redtop_active_codes` | GET | NAS `redtop/viewer/reconcile_vouchers.php` | open |
| `/api/mikrotik/init_globals` | GET, change to POST | None found; maybe a router startup script | open |
| `/api/webhook/earthquake` | POST | MacroDroid phone (Rey); UI test button | open |
| `/api/webhook/smoke_alarm` | POST | Probably MikroTik when a detector comes online (Rey, to confirm); UI test button | open |

Rey confirmed (2026-12-13): battery start/stop and printer controls are admin only.

The generator page calls Flask from the browser, so a token there would be visible to visitors. Move its
calls into a small PHP file on the NAS that holds the token. The viewer pages are already PHP.

The Redtop router and Redtop OPi are not installed now (2026-12-13). Give both OPis the same sync token
when they return, in `hotspot_sync.py` and on both `/api/sync/local_users` routes.

The two webhooks also accept an admin login, so the test buttons keep working.

## Member
| Route | Method | Caller | Now |
| --- | --- | --- | --- |
| `/api/app_settings` | GET (POST = Admin) | UI | login; may return Tuya keys, strip them |
| `/api/glance` | GET | UI | open |
| `/api/get_isp_status` | GET | UI | open |
| `/api/pldt_icmp` | GET | UI | open |
| `/api/dito/telemetry` | GET | UI | open |
| `/api/hotspot/profile` | GET, POST | UI | login |
| `/api/spotify/play` | POST | UI | login |
| `/api/spotify/commands` | GET | UI | login |
| `/api/spotify/control` | POST | UI | login |
| `/api/spotify/now` | GET | UI | login |
| `/send_tuya_command` | POST | UI | open; members limited to their assigned devices |
| `/jw/settings` | GET (POST = Admin) | UI | login |
| `/bms/graph_data` | GET | UI | open |
| `/bms/history` | GET | UI | open |
| `/solar/live` | GET | UI | open |
| `/solar/graph_data` | GET | UI | open |
| `/api/solar/health` | GET | UI | open |
| `/api/solar/alarms` | GET | UI | open |
| `/api/solar/trend` | GET | UI | open |
| `/api/solar/cleanings` | GET (POST = Admin) | UI | GET open |
| `/api/solar/ledger` | GET | UI | added 2026-12-27: member |
| `/api/solar/rates` | GET (POST = Admin) | UI | added 2026-12-27 |
| `/power/live` | GET | UI | open; sent Tuya keys |
| `/system_resources` | GET | UI footer, all roles | open |
| `/power/graph` | GET | UI | open |
| `/cctv/<path:subpath>` | GET, HEAD, OPTIONS | UI | login |
| `/api/cctv_frame/<cam_id>` | GET | UI | login |
| `/api/cctv_tuya/config` | GET (POST = Admin) | UI | GET open |
| `/api/cctv_tuya/action` | POST | UI | login |
| `/api/cctv_alarm/status` | GET | UI | login |
| `/api/cctv_record/status` | GET | UI | login |
| `/api/cctv_record/<cam_id>/<action>` | POST | UI | login |
| `/api/cctv_cameras` | GET (POST = Admin) | UI | login |
| `/api/emergency_status` | GET | UI | open |
| `/api/stop_earthquake` | POST | UI | open |
| `/api/alerts` | GET (POST = Admin) | UI | open |
| `/api/speak` | POST | UI | open |
| `/api/phone_speak` | POST | UI | open |
| `/api/list_sfx` | GET | UI | open |
| `/api/play_sfx` | POST | UI | open |
| `/api/stop_audio` | POST | UI | open |
| `/api/tts/cache` | GET (POST = Admin) | UI | open |
| `/api/tts/phrases` | GET (POST = Admin) | UI | open |
| `/api/tts/phrases/<phrase_id>/play` | POST | UI | open |
| `/api/get_daily_wifi_codes` | GET | UI | open |
| `/api/jellyfin/quick_connect` | POST | UI | open; use the session email, not the one sent |
| `/launch/immich` | GET | None found | open, redirect only |
| `/launch/jellyfin` | GET | None found | open, redirect only |
| `/api/camera/stream` | GET | UI | open |
| `/api/camera/snapshot` | GET | None found | open |
| `/api/camera/timelapse` | POST | UI | login |
| `/api/camera/timelapse_status` | GET | UI | open |
| `/api/camera/download/<path:filename>` | GET | UI | login |
| `/api/printers/status` | GET | UI; Obico bridge on the Pi (`PRINTERS` token) | open |
| `/api/printers/camera/<printer_key>` | GET | UI | open |

## Admin
| Route | Method | Caller | Now |
| --- | --- | --- | --- |
| `/billing/devices` | GET | UI (Settings, System) | added 2026-12-26 |
| `/billing/devices/remove` | POST | that page | added 2026-12-26 |
| `/restart` | POST | UI | open |
| `/restart_flask` | POST | UI | open |
| `/get_cpu_temp` | GET | UI | open |
| `/load_devices` | GET | UI | open; returns Tuya keys, strip them |
| `/run_wizard` | GET, change to POST | UI | admin |
| `/get_tuya_gui_devices` | GET | None found | open; strip keys |
| `/save_tuya_gui_devices` | POST | None found | open |
| `/toggle_relay` | POST | UI | admin |
| `/control_relay` | GET, change to POST | None found | admin |
| `/relay_status` | GET | UI | open |
| `/battery/<int:bid>/start` | POST | UI | open |
| `/battery/<int:bid>/stop` | POST | UI | open |
| `/battery/<int:bid>/status` | GET | UI | open |
| `/battery/<int:bid>/set` | POST | UI | open |
| `/battery_settings` | GET, POST | None found | open |
| `/get_fan_settings` | GET | UI | open |
| `/save_fan_settings` | POST | UI | open |
| `/get_inv_fan_settings` | GET | UI | open |
| `/save_inv_fan_settings` | POST | UI | open |
| `/api/inv_fan_state` | GET | UI | open |
| `/jw/control` | POST | UI | open |
| `/jw/discharge` | POST | UI | admin |
| `/jw/flush` | GET, POST; change to POST | None found | admin, or any request from localhost |
| `/jw/network_settings` | GET, POST | UI | open; returns the Wi-Fi password, strip it |
| `/api/toggle_solar` | POST | None found | open |
| `/api/solar/alarms/test` | POST | UI | admin |
| `/api/solar/cleanings/<int:event_id>` | DELETE | UI | admin |
| `/api/solar/rates/<month>` | DELETE | UI | added 2026-12-27: admin |
| `/api/solar/rates/sync` | POST | UI | added 2026-12-27: admin (fetches socoteco2.com) |
| `/api/solar/cloud/sync` | POST | UI | added 2026-12-27: admin (backfills SEMS+ alarms & cloud_daily) |
| `/api/solar/roi` | GET, POST | UI | added 2026-12-27: admin only (members get redacted % + yrs payback in `/api/solar/ledger`) |
| `/power/rescan` | POST | UI | open |
| `/nas/control` | POST | UI | open |
| `/nas/overview` | GET | UI | admin |
| `/nas_status` | GET | UI | open |
| `/nas/disk_status` | GET | UI | open |
| `/nas/wake_disk` | POST | UI | open |
| `/nas/work_mode` | POST | UI | open |
| `/nas/work_mode/status` | GET | UI | open |
| `/nas/lifepo4_shutdown` | GET, POST | UI | open; POST blocks members but allows no login |
| `/nas/onedrive_backup/status` | GET | UI | admin |
| `/nas/onedrive_backup/log` | GET | UI | admin |
| `/nas/onedrive_backup/run` | POST | UI | admin |
| `/rclone_status` | GET | UI | 404 while the old sync is off |
| `/unraid/scripts` | GET | UI | admin |
| `/unraid/run_script` | POST | UI | admin |
| `/mikrotik_scripts` | GET | UI | open; returns full script source |
| `/mikrotik_run_script` | POST | UI | admin |
| `/mikrotik_info` | GET | UI | open |
| `/mikrotik_command` | POST | None found | admin |
| `/mikrotik_backups` | GET | UI | open |
| `/download_backup/<path:filename>` | GET | UI | open |
| `/upload_backup_to_mt` | POST | UI | open; also accepts paths outside the backup folder |
| `/api/stamp_lan_ip` | GET, POST; change to POST | None found | open |
| `/api/hotspot/status` | GET | UI | open |
| `/api/hotspot/enroll/start` | POST | UI | open |
| `/api/hotspot/enroll/stop` | POST | UI | open |
| `/api/hotspot/enroll/candidates` | GET | UI | open |
| `/api/hotspot/enroll/confirm` | POST | UI | open |
| `/api/dito/settings` | GET, POST | UI | GET open |
| `/api/earthquake/settings` | GET, POST | UI | GET open |
| `/api/alerts/test` | POST | UI | open |
| `/api/ntfy` | GET, POST | UI | admin |
| `/api/ntfy/test` | POST | UI | admin |
| `/api/tts/phrases/<phrase_id>` | DELETE | UI | open |
| `/api/cctv_alarm/arm` | POST | UI | admin |
| `/api/cctv_alarm/config` | POST | UI | admin |
| `/api/cctv_alarm/test` | POST | UI | admin |
| `/api/cctv_cameras/order` | POST | UI | admin |
| `/api/cctv_cameras/<cam_id>` | DELETE | UI | admin |
| `/api/camera/delete` | POST | UI | admin |
| `/api/printers/obico-mode` | POST | UI | open |
| `/api/printers/power-on` | POST | UI | open |
| `/api/printers/power-off` | POST | UI | open |
| `/api/printers/toggle-monitoring` | POST | UI | open |
| `/api/printers/settings` | POST | None found | open |
| `/api/printers/rules` | GET, POST | UI | open |
| `/api/printer_videos/status` | GET | UI | member (new) |
| `/api/printer_videos/sync` | POST | UI | admin (new) |
| `/api/printer_videos/delete` | POST | UI | admin (new) |
| `/api/spotify/settings` | GET, POST | UI | admin |
| `/api/spotify/wake_login` | GET | UI | admin |
| `/api/spotify/wake_connect` | POST | UI | admin |
| `/spotify/login` | GET | Link in settings | admin |
| `/spotify/callback` | GET | Redirect from Spotify | admin |

## Rollout
See `docs/device-tokens.md`.
