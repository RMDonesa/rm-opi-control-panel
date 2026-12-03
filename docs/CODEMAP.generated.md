# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (5592 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 40-111 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 113-354 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 356-512 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 514-932 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 934-1089 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1091-1516 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1518-2367 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2369-2467 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2469-2683 | 9. POWER MONITORING GLOBALS |
| 2685-2764 | 10. OTHERS |
| 2766-2800 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 2802-3945 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 3947-4038 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4040-4199 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4201-4213 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4215-4229 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4231-4351 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 4353-4397 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 4399-4496 | 14. JELLYFIN/immich login |
| 4498-4683 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 4685-5301 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 5303-5592 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 517 | `/` | GET | `home` |
| 523 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 532 | `/restart` | POST | `restart` |
| 555 | `/system_resources` | GET | `system_resources` |
| 565 | `/load_devices` | GET | `load_devices` |
| 574 | `/run_wizard` | GET | `run_wizard` |
| 592 | `/send_tuya_command` | POST | `send_tuya_command` |
| 610 | `/command` | GET | `handle_command` |
| 659 | `/toggle_relay` | POST | `relay_control` |
| 690 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 700 | `/control_relay` | GET | `control_relay` |
| 739 | `/relay_status` | GET | `relay_status` |
| 750 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 757 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 764 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 776 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 785 | `/get_fan_settings` | GET | `get_fan_settings` |
| 801 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 808 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 817 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 844 | `/battery_settings` | GET | `get_all_battery_settings` |
| 848 | `/battery_settings` | POST | `update_all_battery_settings` |
| 861 | `/login` | POST | `google_oauth_login` |
| 902 | `/logout` | POST | `backend_logout` |
| 918 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 942 | `/nas/control` | POST | `nas_control` |
| 968 | `/nas/health` | GET | `nas_health_check` |
| 991 | `/nas_status` | GET | `nas_status` |
| 996 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1024 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1043 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1072 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1078 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1085 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1094 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1139 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1249 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1261 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1360 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1381 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1409 | `/mikrotik_backups` | GET | `list_backups` |
| 1422 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1426 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1472 | `/rclone_status` | GET | `get_rclone_status` |
| 1479 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1489 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1499 | `/restart_flask` | POST | `restart_flask` |
| 1590 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1597 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 1611 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 1733 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 1763 | `/bms/history` | GET | `get_bms_history` |
| 1792 | `/jw/control` | POST | `jw_control` |
| 1812 | `/jw/discharge` | POST | `jw_discharge_control` |
| 1846 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 1860 | `/static/<path:filename>` | GET | `custom_static` |
| 2298 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2304 | `/solar/live` | GET | `get_solar_live_data` |
| 2308 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2400 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2422 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2438 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2460 | `/api/speak` | POST | `manual_speak` |
| 2664 | `/power/live` | GET | `power_live` |
| 2668 | `/power/rescan` | POST | `power_rescan` |
| 2673 | `/power/graph` | GET | `power_graph` |
| 2694 | `/api/isp_status` | GET | `update_isp` |
| 2756 | `/api/get_isp_status` | GET | `get_isp` |
| 2768 | `/api/glance` | GET | `get_dashboard_glance` |
| 2952 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 2968 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3091 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3320 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3366 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3434 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3445 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 3589 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 3697 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 3764 | `/api/alerts` | GET,POST | `handle_alerts` |
| 3774 | `/api/alerts/test` | POST | `test_alert` |
| 3854 | `/api/phone_speak` | POST | `phone_speak` |
| 3879 | `/api/list_sfx` | GET | `list_sfx` |
| 3895 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 3937 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 3968 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 3978 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 3989 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4137 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4195 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4203 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4219 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4253 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 4312 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 4343 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 4355 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 4417 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 4489 | `/launch/immich` | GET | `launch_immich_seamless` |
| 4493 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 4523 | `/api/camera/stream` | GET | `camera_stream` |
| 4527 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 4566 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 4624 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 4663 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 4669 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5129 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5144 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5177 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5229 | `/api/printers/status` | GET | `api_printers_status` |
| 5268 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5279 | `/api/printers/settings` | POST | `api_printers_settings` |
| 5305 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 5343 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 5566 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 76 `get_api()`
- 103 `cleanup_gpio()`
- 124 `add_cors_headers()`
- 142 `enforce_proxy_host_fallback()`
- 172 `load_inv_fan_settings()`
- 192 `save_inv_fan_settings()`
- 198 `monitor_inverter_fan()`
- 229 `trigger_inv_tuya_device()`
- 258 `load_fan_settings()`
- 289 `save_fan_settings()`
- 298 `monitor_fan()`
- 361 `get_nas_work_mode()`
- 370 `set_nas_work_mode()`
- 377 `get_cached_cpu_temp()`
- 384 `get_system_resources()`
- 415 `save_battery_settings()`
- 427 `load_battery_settings()`
- 444 `log_event()`
- 447 `start_charger()`
- 457 `stop_charger()`
- 463 `timer_thread()`
- 484 `wake_on_lan()`
- 500 `load_app_settings()`
- 509 `save_app_settings()`
- 1180 `get_hotspot_user_for_client()`
- 1234 `is_pldt_active()`
- 1449 `check_sync_log()`
- 1545 `load_jw_config()`
- 1574 `jw_timer_thread()`
- 1905 `flush_solar_pending()`
- 1925 `solar_watchdog_thread()`
- 1939 `clean_pf_val()`
- 1947 `solar_polling_thread()`
- 2374 `load_cctv_mappings()`
- 2381 `save_cctv_mappings()`
- 2387 `execute_trickle_pulse()`
- 2481 `scan_for_power_meters()`
- 2514 `power_polling_thread()`
- 2813 `load_dito_settings()`
- 2826 `save_dito_settings()`
- 2835 `get_dito_yearly_file()`
- 2840 `load_dito_history()`
- 2850 `append_dito_hourly_delta()`
- 2874 `get_dito_hw_bytes()`
- 2909 `sync_dito_usage_delta()`
- 2938 `dito_hourly_sync_daemon()`
- 3028 `dito_reminder_thread()`
- 3200 `_normalize_mac()`
- 3203 `_is_globally_unique_mac()`
- 3209 `_classify_iot_vendor()`
- 3220 `_ros_time_to_seconds()`
- 3232 `_save_enroll_disk_state()`
- 3248 `_load_enroll_disk_state()`
- 3265 `_sync_mt_enroll_globals()`
- 3303 `_read_mt_enroll_globals()`
- 3725 `send_pushover_notification()`
- 3744 `load_alert_settings()`
- 3780 `say()`
- 3955 `load_eq_settings()`
- 3964 `save_eq_settings()`
- 4058 `run_fire_sequence()`
- 4109 `smoke_alarm_local_thread()`
- 4235 `load_boarder_vouchers()`
- 4245 `save_boarder_vouchers()`
- 4511 `gen_tapo_stream()`
- 4542 `is_ffmpeg_running()`
- 4560 `scheduled_timelapse_stop()`
- 4734 `save_printer_settings()`
- 4745 `_fmt_duration_hms()`
- 4754 `_fmt_est_finish()`
- 4763 `_trigger_tuya_poweroff()`
- 4776 `_elegoo_mqtt_worker()`
- 4969 `_printer_monitor_worker()`
- 5383 `_flush_ram_on_exit()`
- 5402 `_flush_jw_ram_on_exit()`
- 5411 `_sigterm_handler()`
- 5419 `_sync_jw_breaker_hardware_state()`
- 5451 `_seed_jw_from_log_and_start_watchdog()`
- 5499 `load_nas_lifepo4_shutdown()`
- 5518 `save_nas_lifepo4_shutdown()`
- 5523 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 455 thread `timer_thread`
- 550 thread `do_reboot`
- 676 thread `jw_timer_thread`
- 716 thread `jw_timer_thread`
- 1513 thread `do_exit`
- 1699 thread `jw_timer_thread`
- 1802 thread `jw_timer_thread`
- 1937 thread `solar_watchdog_thread`
- 2296 thread `solar_polling_thread`
- 2452 thread `execute_trickle_pulse`
- 2661 thread `power_polling_thread`
- 2950 thread `dito_hourly_sync_daemon`
- 3301 thread `_bg_ssh_sync`
- 3851 thread `run_tts`
- 3926 thread `run_sfx_player`
- 4036 thread `run_siren_sequence`
- 4131 thread `run_fire_sequence`
- 4192 thread `hybrid_verify_and_trigger`
- 5126 thread `_printer_monitor_worker`
- 5127 thread `_elegoo_mqtt_worker`
- 5491 thread `_jw_stale_watchdog`
- 5581 thread `monitor_fan`
- 5588 thread `monitor_fan`


## generate_daily_codes.py (100 lines)

**Other top-level functions**

- 34 `generate_code()`
- 37 `update_home_mikrotik_via_ssh()`
- 63 `push_to_redtop()`
- 74 `main()`


## hotspot_sync.py (357 lines)

**Other top-level functions**

- 64 `run_ssh_commands()`
- 95 `normalize_mac()`
- 99 `get_user_identity()`
- 106 `merge_user_records()`
- 122 `get_api()`
- 129 `stage_fetch()`
- 184 `stage_consolidate()`
- 244 `stage_provision()`


## net_monitor.py (106 lines)

**Other top-level functions**

- 12 `save_ping_status()`
- 17 `load_net_monitor_config()`
- 33 `save_net_monitor_config()`
- 41 `is_connected()`
- 64 `monitor_internet()`
- 102 `start_net_monitor()`

**Background threads started**

- 104 thread `monitor_internet`


## patch_goodwe.py (23 lines)


## patch_worker.py (1 lines)


## probe_endpoints.py (55 lines)


## sems_client.py (232 lines)


## sniff.py (24 lines)

**Other top-level functions**

- 6 `on_connect()`
- 9 `on_message()`


## sniff_elegoo.py (23 lines)

**Other top-level functions**

- 4 `on_connect()`
- 7 `on_message()`


## test_hk_gw.py (32 lines)


## test_sems.py (22 lines)


## test_sems_live.py (65 lines)


## docker/patch_pwa.py (84 lines)


## py/make_backup.py (173 lines)

**Other top-level functions**

- 111 `main()`


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `app.py` | 5592 |  |
| `backup_to_nas.sh` | 49 |  |
| `generate_daily_codes.py` | 100 |  |
| `hotspot_sync.py` | 357 |  |
| `net_monitor.py` | 106 |  |
| `patch_goodwe.py` | 23 |  |
| `patch_worker.py` | 1 |  |
| `probe_endpoints.py` | 55 |  |
| `run_with_env.sh` | 7 |  |
| `sems_client.py` | 232 |  |
| `sniff.py` | 24 |  |
| `sniff_elegoo.py` | 23 |  |
| `test_hk_gw.py` | 32 |  |
| `test_sems.py` | 22 |  |
| `test_sems_live.py` | 65 |  |
| `docker/get-docker.sh` | 817 |  |
| `docker/patch_pwa.py` | 84 |  |
| `py/make_backup.py` | 173 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 13 |  |
| `static/css/custom.css` | 64 |  |
| `static/css/home.css` | 177 |  |
| `static/css/theme.css` | 236 |  |
| `static/js/powerline.js` | 83 |  |
| `static/js/scripts.js` | 5750 |  |
| `templates/index.html` | 2052 | RM OPi Control Panel |


## templates/index.html (2052 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 112 | `member-panel-tab` |
| 320 | `relay-control-tab` |
| 329 | `james-watt-tab` |
| 456 | `solar-tab` |
| 589 | `alerts-tab` |
| 730 | `tts-tab` |
| 795 | `nas-tab` |
| 966 | `cctv-tab` |
| 995 | `printers-tab` |
| 1360 | `mikrotik-tab` |
| 1408 | `backup-tab` |
| 1417 | `unraid-tab` |
| 1434 | `settings-tab` |
| 1530 | `info-tab` |
| 1561 | `enroll-devices-tab` |
| 1636 | `wifi-codes-tab` |
| 1655 | `hotlines-tab` |

**Landmark comments**

- 16 <!-- PWA Settings -->
- 110 <!-- 1. MEMBER TAB -->
- 219 <!-- 2. SYSTEM RESOURCES TAB -->
- 223 <!-- 3. TUYA DEVICES TAB -->
- 236 <!-- 4. FAN SETTINGS TAB -->
- 239 <!-- 1. CPU FAN BOX -->
- 273 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 319 <!-- 5. MANUAL RELAY TAB -->
- 323 <!-- Empty container for JavaScript to populate safely -->
- 327 <!-- 6. JAMES WATT TAB -->
- 363 <!-- NEW: AUTO CHARGE SETTINGS -->
- 394 <!-- DISCHARGE CONTROL SECTION -->
- 454 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 493 <!-- Expanded 8-Card Detailed Telemetry -->
- 541 <!-- Chart Toggle Checkboxes -->
- 575 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 587 <!-- 8. ALERTS TAB -->
- 593 <!-- Alert Toggles -->
- 637 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 656 <!-- Added Column Header -->
- 661 <!-- Dynamic schedule rows load here -->
- 677 <!-- NEW LED STATUS INDICATOR -->
- 724 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 728 <!-- 10. SPEAKER TAB -->
- 738 <!-- Hidden Native HTML5 Audio Player Element -->
- 741 <!-- Dedicated TTS Tab Volume Control Slider -->
- 750 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 763 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 769 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 785 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 793 <!-- 11. NAS TAB -->
- 964 <!-- 12. CCTV TAB -->
- 994 <!-- 12.5 3D PRINTER CAM TAB -->
- 1008 <!-- Snapmaker U1 Card -->
- 1138 <!-- Elegoo Centauri Carbon 2 Card -->
- 1265 <!-- Recording Indicator Badge -->
- 1273 <!-- Live Stream Screen -->
- 1282 <!-- Action Controls with Auto-Stop Timer -->
- 1289 <!-- Live Timer Countdown Display -->
- 1295 <!-- Duration Inputs (Slicer + Offset) -->
- 1320 <!-- Saved Recordings & Timelapses Explorer -->
- 1356 <!-- 13. MIKROTIK TAB -->
- 1358 <!-- 13. MIKROTIK TAB -->
- 1363 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1373 <!-- Priority Scripts Box -->
- 1381 <!-- Other Scripts Box -->
- 1389 <!-- System Telemetry -->
- 1397 <!-- Backups Section -->
- 1406 <!-- 14. BACKUP TAB -->
- 1415 <!-- 15. UNRAID TAB -->
- 1432 <!-- 16. SETTINGS TAB -->
- 1470 <!-- DITO Mobile Data Budget Config -->
- 1528 <!-- 17. ENERGY MONITOR TAB -->
- 1559 <!-- 18. ENROLL DEVICE TAB -->
- 1586 <!-- Primary Detected New IoT Devices Table -->
- 1606 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 1635 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 1654 <!-- 20. EMERGENCY HOTLINES TAB -->
- 1662 <!-- Top 4 Priority Quick-Dial Grid -->
- 1687 <!-- VIEW 1: Category Selection Grid (Using showHotlineDetails) -->
- 1726 <!-- VIEW 2: In-Page Detail View -->
- 1738 <!-- Active List of Numbers -->
- 1740 <!-- Dynamic list injects here -->
- 1782 <!-- QR Code & Link Modal -->
- 1790 <!-- QR Code Container -->
- 1793 <!-- Action Buttons Row -->
- 1814 <!-- Clean App Setup Guide Modal -->
- 1824 <!-- Immich Setup Card -->
- 1846 <!-- Jellyfin Setup Card -->
- 1872 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 1883 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 1763 modal `safety-modal`
- 1767 modal `modal-filename`
- 1783 modal `qr-modal`
- 1808 modal `modal-toast-msg`
- 1815 modal `instructions-modal`
- 1828 modal `modal-immich-store`
- 1850 modal `modal-jellyfin-store`


## static/js/powerline.js (83 lines)

**Functions**

- 7 `syncLine()`
- 17 `tickClock()`
- 27 `num()`
- 34 `syncLine1()`
- 68 `syncPower()`


## static/js/scripts.js (5750 lines)

**Sections**

- 29 section: 1. AUTHENTICATION
- 31 section: List of all tabs in your system
- 181 section: 2. TABS LOGIC
- 222 section: 3. SYSTEM RESOURCES
- 272 section: 4. FAN SETTINGS
- 419 section: 5. TUYA DEVICES
- 483 section: 6. RESTART
- 514 section: 7. RELAY CONTROL
- 549 section: 8. NAS CONTROL & HEALTH
- 752 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 925 section: 10. BATTERY TIMERS
- 966 section: 11. BACKUP MONITORING
- 1047 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1071 section: 13. UNRAID SCRIPTS
- 1130 section: 14. HDD SPIN STATUS LOGIC
- 1199 section: 15. JAMES WATT / BMS
- 1671 section: 17. CONSOLIDATED MASTER INIT
- 1674 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 1965 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2096 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2184 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 2817 section: UNIFIED GLANCE TELEMETRY WORKER
- 3275 section: 20. GOODWE SOLAR GRAPH
- 3918 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4094 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 4563 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 4707 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 4883 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5168 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5448 section: URL Hash Tab Router & Refresh Persistence
- 5471 section: James Watt Ideal Diode Discharge Control
- 5686 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

**Functions**

- 2 `getLocalLANIP()`
- 62 `logout()`
- 91 `populateSettingsMenu()`
- 120 `saveAppSettings()`
- 174 `showControlPanel()`
- 183 `showTab()`
- 224 `refreshSystemResources()`
- 237 `setTxt()`
- 263 `formatBytes()`
- 274 `loadFanSettings()`
- 287 `setCpuFanLed()`
- 295 `populateFanSettings()`
- 326 `fetchCpuTemp()`
- 355 `loadInvFanSettings()`
- 421 `runWizard()`
- 435 `loadDevices()`
- 473 `sendTuyaCommand()`
- 486 `restartOrangePi()`
- 493 `restartFlaskServer()`
- 516 `toggleRelay()`
- 529 `updateRelayIndicators()`
- 551 `sendNasCommand()`
- 580 `confirmNasAction()`
- 586 `updateNasStatus()`
- 630 `toggleSafetyMode()`
- 647 `updateServiceHealth()`
- 700 `toggleWorkMode()`
- 731 `fetchWorkModeStatus()`
- 760 `toggleMikrotikRouter()`
- 781 `updateMTInfo()`
- 793 `loadMikroTikScripts()`
- 840 `runMikroTikScript()`
- 860 `loadBackups()`
- 880 `openUploadModal()`
- 904 `closeModal()`
- 909 `executeUpload()`
- 927 `saveTime()`
- 935 `updateBattery()`
- 968 `updateBackupStatus()`
- 1049 `triggerManualBackup()`
- 1073 `loadUnraidScripts()`
- 1101 `runUnraidScript()`
- 1132 `updateDiskStatus()`
- 1166 `wakeDisk()`
- 1187 `setDiskWakingUI()`
- 1205 `getChartConfig()`
- 1256 `loadBMSGraph()`
- 1293 `switchJwUi()`
- 1299 `saveJwConfig()`
- 1347 `jwAction()`
- 1355 `pollJw()`
- 1411 `sendTTS()`
- 1445 `adjustTtsTabVolume()`
- 1461 `dispatchTtsAnnouncement()`
- 1471 `toggleSfxOutputRoute()`
- 1501 `loadDynamicSoundboardButtons()`
- 1523 `renderSoundboardGrid()`
- 1550 `sendPhoneTTS()`
- 1611 `triggerSoundEffect()`
- 1656 `stopAllActiveAudio()`
- 1758 `initDashboardUI()`
- 1845 `runDashboardInitialization()`
- 1970 `loadDashWifiCodes()`
- 1993 `copyDashCode()`
- 2032 `copyModalLinkOnly()`
- 2042 `legacyCopyFallback()`
- 2056 `triggerWebShare()`
- 2069 `showModalToast()`
- 2084 `closeQrModal()`
- 2098 `saveNetworkConfig()`
- 2118 `loadNetworkSettings()`
- 2139 `populateTuyaSelector()`
- 2189 `addCctvMappingRow()`
- 2234 `prebuildTuyaDropdownCache()`
- 2335 `fireCctvOverlayAction()`
- 2446 `renderMemberTuyaGrid()`
- 2470 `toggleMemberTuya()`
- 2481 `launchApp()`
- 2523 `rescanPowerMeters()`
- 2533 `pollPowerData()`
- 2595 `loadPowerGraph()`
- 2707 `updatePldtIcmp()`
- 2745 `updateDitoTelemetry()`
- 2777 `loadDitoSettings()`
- 2792 `updateIspStatus()`
- 2819 `updateDashboardGlance()`
- 2887 `loadHotspotProfileStatus()`
- 2928 `toggleHotspotProfile()`
- 2955 `setEnrollButtonsUi()`
- 2975 `updateEnrollTimerDisplay()`
- 2990 `startLocalEnrollCountdown()`
- 3002 `stopLocalEnrollCountdown()`
- 3010 `toggleFilteredDevicesDrawer()`
- 3030 `syncEnrollmentStateFromRouter()`
- 3057 `startHotspotEnrollScan()`
- 3096 `stopHotspotEnrollScan()`
- 3124 `renderEnrollRow()`
- 3164 `pollHotspotEnrollCandidates()`
- 3212 `confirmHotspotEnroll()`
- 3281 `solarTimeTick()`
- 3286 `loadSolarGraph()`
- 3412 `toggleSolarDataset()`
- 3420 `applySolarPayloadToUI()`
- 3423 `setTxt()`
- 3504 `updateSolarDashboard()`
- 3510 `setTxt()`
- 3596 `updateSolarLiveCards()`
- 3600 `loadAlertSettings()`
- 3635 `saveAlertSettings()`
- 3673 `testAlertAudio()`
- 3680 `addMuteScheduleRow()`
- 3714 `sendPtzCmd()`
- 3724 `initRelayGrid()`
- 3745 `loadAutomatedCctvGrid()`
- 3776 `renderCctvFrames()`
- 3862 `launchICSeeApp()`
- 3900 `toggleCctvStreamQuality()`
- 3922 `destroyAllCctvStreams()`
- 3945 `closeCctvModal()`
- 3953 `openCctvConsoleWithTimeout()`
- 3982 `handleGoogleAuthResponse()`
- 4006 `loadEarthquakeSettings()`
- 4032 `saveEarthquakeSettings()`
- 4049 `stopEarthquakeAlarm()`
- 4056 `testEarthquakeTrigger()`
- 4062 `testFireTrigger()`
- 4072 `pollEmergencyStatus()`
- 4332 `showHotlineDetails()`
- 4408 `backToHotlineCategories()`
- 4416 `confirmDial()`
- 4422 `triggerMenuNudge()`
- 4430 `setupMenuNudgeCancellation()`
- 4436 `killAnimation()`
- 4451 `setupSwipeTabNavigation()`
- 4461 `navigateTabs()`
- 4565 `copyModalUrl()`
- 4567 `finish()`
- 4584 `updateInstructionsButtonState()`
- 4595 `openInstructionsModal()`
- 4621 `closeInstructionsModal()`
- 4627 `submitTvQuickConnect()`
- 4666 `initSwipeHint()`
- 4688 `dismissSwipeHint()`
- 4712 `initCam3dTab()`
- 4737 `teardownCam3dTab()`
- 4750 `checkCam3dStatus()`
- 4797 `triggerCam3dTimelapse()`
- 4827 `renderVideoList()`
- 4853 `toggleSelectAllVideos()`
- 4857 `deleteSelectedVideos()`
- 4887 `initPrinterTelemetry()`
- 4894 `fetchPrinterStatus()`
- 5029 `togglePrinterMonitoring()`
- 5043 `powerOffPrinter()`
- 5072 `powerOnPrinter()`
- 5111 `savePrinterRule()`
- 5170 `populatePrinterDropdownsFromCctvCache()`
- 5205 `fetchPrinterStatus()`
- 5374 `savePrinterRule()`
- 5450 `initHashTabRouter()`
- 5473 `updateJwDischargeBadge()`
- 5485 `initJwDischargeUI()`
- 5507 `saveJwDischargeConfig()`
- 5517 `jwDischargeAction()`
- 5551 `changeCctvStreamMode()`
- 5561 `forceAutoplayCctvIframe()`
- 5565 `kickVideo()`
- 5586 `attachCctvHls()`
- 5607 `setPct()`
- 5622 `finishLoad()`
- 5690 `togglePrinterCamera()`
- 5713 `pullFrame()`
- 5742 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`, `fetchPrinterStatus`, `savePrinterRule`

