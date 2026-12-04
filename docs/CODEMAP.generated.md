# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (5669 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 42-113 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 115-375 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 377-533 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 535-968 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 970-1125 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1127-1552 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1554-2435 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2437-2535 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2537-2751 | 9. POWER MONITORING GLOBALS |
| 2753-2832 | 10. OTHERS |
| 2834-2868 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 2870-4013 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4015-4106 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4108-4267 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4269-4281 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4283-4297 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4299-4419 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 4421-4465 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 4467-4564 | 14. JELLYFIN/immich login |
| 4566-4751 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 4753-5369 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 5371-5669 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 538 | `/` | GET | `home` |
| 547 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 556 | `/restart` | POST | `restart` |
| 579 | `/system_resources` | GET | `system_resources` |
| 589 | `/load_devices` | GET | `load_devices` |
| 598 | `/run_wizard` | GET | `run_wizard` |
| 616 | `/send_tuya_command` | POST | `send_tuya_command` |
| 634 | `/command` | GET | `handle_command` |
| 683 | `/toggle_relay` | POST | `relay_control` |
| 716 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 726 | `/control_relay` | GET | `control_relay` |
| 767 | `/relay_status` | GET | `relay_status` |
| 778 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 785 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 792 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 804 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 813 | `/get_fan_settings` | GET | `get_fan_settings` |
| 829 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 836 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 845 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 872 | `/battery_settings` | GET | `get_all_battery_settings` |
| 876 | `/battery_settings` | POST | `update_all_battery_settings` |
| 889 | `/login` | POST | `google_oauth_login` |
| 932 | `/logout` | POST | `backend_logout` |
| 954 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 978 | `/nas/control` | POST | `nas_control` |
| 1004 | `/nas/health` | GET | `nas_health_check` |
| 1027 | `/nas_status` | GET | `nas_status` |
| 1032 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1060 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1079 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1108 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1114 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1121 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1130 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1175 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1285 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1297 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1396 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1417 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1445 | `/mikrotik_backups` | GET | `list_backups` |
| 1458 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1462 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1508 | `/rclone_status` | GET | `get_rclone_status` |
| 1515 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1525 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1535 | `/restart_flask` | POST | `restart_flask` |
| 1702 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1709 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 1724 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 1803 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 1833 | `/bms/history` | GET | `get_bms_history` |
| 1862 | `/jw/control` | POST | `jw_control` |
| 1882 | `/jw/discharge` | POST | `jw_discharge_control` |
| 1914 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 1928 | `/static/<path:filename>` | GET | `custom_static` |
| 2366 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2372 | `/solar/live` | GET | `get_solar_live_data` |
| 2376 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2468 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2490 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2506 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2528 | `/api/speak` | POST | `manual_speak` |
| 2732 | `/power/live` | GET | `power_live` |
| 2736 | `/power/rescan` | POST | `power_rescan` |
| 2741 | `/power/graph` | GET | `power_graph` |
| 2762 | `/api/isp_status` | GET | `update_isp` |
| 2824 | `/api/get_isp_status` | GET | `get_isp` |
| 2836 | `/api/glance` | GET | `get_dashboard_glance` |
| 3020 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3036 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3159 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3388 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3434 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3502 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3513 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 3657 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 3765 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 3832 | `/api/alerts` | GET,POST | `handle_alerts` |
| 3842 | `/api/alerts/test` | POST | `test_alert` |
| 3922 | `/api/phone_speak` | POST | `phone_speak` |
| 3947 | `/api/list_sfx` | GET | `list_sfx` |
| 3963 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4005 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4036 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4046 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4057 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4205 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4263 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4271 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4287 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4321 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 4380 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 4411 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 4423 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 4485 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 4557 | `/launch/immich` | GET | `launch_immich_seamless` |
| 4561 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 4591 | `/api/camera/stream` | GET | `camera_stream` |
| 4595 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 4634 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 4692 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 4731 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 4737 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5197 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5212 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5245 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5297 | `/api/printers/status` | GET | `api_printers_status` |
| 5336 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5347 | `/api/printers/settings` | POST | `api_printers_settings` |
| 5373 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 5411 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 5643 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 78 `get_api()`
- 105 `cleanup_gpio()`
- 126 `add_cors_headers()`
- 150 `enforce_auth_session()`
- 163 `enforce_proxy_host_fallback()`
- 193 `load_inv_fan_settings()`
- 213 `save_inv_fan_settings()`
- 219 `monitor_inverter_fan()`
- 250 `trigger_inv_tuya_device()`
- 279 `load_fan_settings()`
- 310 `save_fan_settings()`
- 319 `monitor_fan()`
- 382 `get_nas_work_mode()`
- 391 `set_nas_work_mode()`
- 398 `get_cached_cpu_temp()`
- 405 `get_system_resources()`
- 436 `save_battery_settings()`
- 448 `load_battery_settings()`
- 465 `log_event()`
- 468 `start_charger()`
- 478 `stop_charger()`
- 484 `timer_thread()`
- 505 `wake_on_lan()`
- 521 `load_app_settings()`
- 530 `save_app_settings()`
- 1216 `get_hotspot_user_for_client()`
- 1270 `is_pldt_active()`
- 1485 `check_sync_log()`
- 1590 `_save_jw_settings()`
- 1602 `load_jw_config()`
- 1631 `jw_timer_thread()`
- 1652 `_jw_relay_on()`
- 1655 `_jw_mark_stopped()`
- 1664 `_jw_telemetry_fresh()`
- 1668 `_jw_apply_charge_control()`
- 1695 `_jw_periodic_charge_check()`
- 1973 `flush_solar_pending()`
- 1993 `solar_watchdog_thread()`
- 2007 `clean_pf_val()`
- 2015 `solar_polling_thread()`
- 2442 `load_cctv_mappings()`
- 2449 `save_cctv_mappings()`
- 2455 `execute_trickle_pulse()`
- 2549 `scan_for_power_meters()`
- 2582 `power_polling_thread()`
- 2881 `load_dito_settings()`
- 2894 `save_dito_settings()`
- 2903 `get_dito_yearly_file()`
- 2908 `load_dito_history()`
- 2918 `append_dito_hourly_delta()`
- 2942 `get_dito_hw_bytes()`
- 2977 `sync_dito_usage_delta()`
- 3006 `dito_hourly_sync_daemon()`
- 3096 `dito_reminder_thread()`
- 3268 `_normalize_mac()`
- 3271 `_is_globally_unique_mac()`
- 3277 `_classify_iot_vendor()`
- 3288 `_ros_time_to_seconds()`
- 3300 `_save_enroll_disk_state()`
- 3316 `_load_enroll_disk_state()`
- 3333 `_sync_mt_enroll_globals()`
- 3371 `_read_mt_enroll_globals()`
- 3793 `send_pushover_notification()`
- 3812 `load_alert_settings()`
- 3848 `say()`
- 4023 `load_eq_settings()`
- 4032 `save_eq_settings()`
- 4126 `run_fire_sequence()`
- 4177 `smoke_alarm_local_thread()`
- 4303 `load_boarder_vouchers()`
- 4313 `save_boarder_vouchers()`
- 4579 `gen_tapo_stream()`
- 4610 `is_ffmpeg_running()`
- 4628 `scheduled_timelapse_stop()`
- 4802 `save_printer_settings()`
- 4813 `_fmt_duration_hms()`
- 4822 `_fmt_est_finish()`
- 4831 `_trigger_tuya_poweroff()`
- 4844 `_elegoo_mqtt_worker()`
- 5037 `_printer_monitor_worker()`
- 5451 `_flush_ram_on_exit()`
- 5470 `_flush_jw_ram_on_exit()`
- 5479 `_sigterm_handler()`
- 5487 `_sync_jw_breaker_hardware_state()`
- 5517 `_seed_jw_from_log_and_start_watchdog()`
- 5576 `load_nas_lifepo4_shutdown()`
- 5595 `save_nas_lifepo4_shutdown()`
- 5600 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 476 thread `timer_thread`
- 574 thread `do_reboot`
- 702 thread `jw_timer_thread`
- 744 thread `jw_timer_thread`
- 1549 thread `do_exit`
- 1693 thread `jw_timer_thread`
- 1876 thread `jw_timer_thread`
- 2005 thread `solar_watchdog_thread`
- 2364 thread `solar_polling_thread`
- 2520 thread `execute_trickle_pulse`
- 2729 thread `power_polling_thread`
- 3018 thread `dito_hourly_sync_daemon`
- 3369 thread `_bg_ssh_sync`
- 3919 thread `run_tts`
- 3994 thread `run_sfx_player`
- 4104 thread `run_siren_sequence`
- 4199 thread `run_fire_sequence`
- 4260 thread `hybrid_verify_and_trigger`
- 5194 thread `_printer_monitor_worker`
- 5195 thread `_elegoo_mqtt_worker`
- 5568 thread `_jw_stale_watchdog`
- 5658 thread `monitor_fan`
- 5665 thread `monitor_fan`


## auth_sessions.py (94 lines)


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


## jw_charge.py (88 lines)

**Other top-level functions**

- 27 `parse_hhmm()`
- 37 `in_window()`
- 44 `_num()`
- 51 `is_locked_today()`
- 57 `decide()`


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
| `app.py` | 5669 |  |
| `auth_sessions.py` | 94 |  |
| `backup_to_nas.sh` | 49 |  |
| `generate_daily_codes.py` | 100 |  |
| `hotspot_sync.py` | 357 |  |
| `jw_charge.py` | 88 |  |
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
| `static/sw.js` | 29 |  |
| `static/css/christmas.css` | 65 |  |
| `static/css/custom.css` | 64 |  |
| `static/css/home.css` | 190 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 82 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/theme.css` | 222 |  |
| `static/js/cctv-player.js` | 250 |  |
| `static/js/christmas.js` | 163 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/powerline.js` | 83 |  |
| `static/js/scripts.js` | 5700 |  |
| `templates/index.html` | 2037 | RM OPi Control Panel |
| `tests/christmas.test.js` | 22 |  |


## templates/index.html (2037 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 124 | `member-panel-tab` |
| 332 | `relay-control-tab` |
| 341 | `james-watt-tab` |
| 468 | `solar-tab` |
| 601 | `alerts-tab` |
| 742 | `tts-tab` |
| 807 | `nas-tab` |
| 978 | `cctv-tab` |
| 1007 | `printers-tab` |
| 1372 | `mikrotik-tab` |
| 1420 | `backup-tab` |
| 1429 | `unraid-tab` |
| 1446 | `settings-tab` |
| 1542 | `info-tab` |
| 1573 | `enroll-devices-tab` |
| 1648 | `wifi-codes-tab` |
| 1667 | `hotlines-tab` |

**Landmark comments**

- 24 <!-- PWA Settings -->
- 122 <!-- 1. MEMBER TAB -->
- 231 <!-- 2. SYSTEM RESOURCES TAB -->
- 235 <!-- 3. TUYA DEVICES TAB -->
- 248 <!-- 4. FAN SETTINGS TAB -->
- 251 <!-- 1. CPU FAN BOX -->
- 285 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 331 <!-- 5. MANUAL RELAY TAB -->
- 335 <!-- Empty container for JavaScript to populate safely -->
- 339 <!-- 6. JAMES WATT TAB -->
- 375 <!-- NEW: AUTO CHARGE SETTINGS -->
- 406 <!-- DISCHARGE CONTROL SECTION -->
- 466 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 505 <!-- Expanded 8-Card Detailed Telemetry -->
- 553 <!-- Chart Toggle Checkboxes -->
- 587 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 599 <!-- 8. ALERTS TAB -->
- 605 <!-- Alert Toggles -->
- 649 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 668 <!-- Added Column Header -->
- 673 <!-- Dynamic schedule rows load here -->
- 689 <!-- NEW LED STATUS INDICATOR -->
- 736 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 740 <!-- 10. SPEAKER TAB -->
- 750 <!-- Hidden Native HTML5 Audio Player Element -->
- 753 <!-- Dedicated TTS Tab Volume Control Slider -->
- 762 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 775 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 781 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 797 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 805 <!-- 11. NAS TAB -->
- 976 <!-- 12. CCTV TAB -->
- 1006 <!-- 12.5 3D PRINTER CAM TAB -->
- 1020 <!-- Snapmaker U1 Card -->
- 1150 <!-- Elegoo Centauri Carbon 2 Card -->
- 1277 <!-- Recording Indicator Badge -->
- 1285 <!-- Live Stream Screen -->
- 1294 <!-- Action Controls with Auto-Stop Timer -->
- 1301 <!-- Live Timer Countdown Display -->
- 1307 <!-- Duration Inputs (Slicer + Offset) -->
- 1332 <!-- Saved Recordings & Timelapses Explorer -->
- 1368 <!-- 13. MIKROTIK TAB -->
- 1370 <!-- 13. MIKROTIK TAB -->
- 1375 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1385 <!-- Priority Scripts Box -->
- 1393 <!-- Other Scripts Box -->
- 1401 <!-- System Telemetry -->
- 1409 <!-- Backups Section -->
- 1418 <!-- 14. BACKUP TAB -->
- 1427 <!-- 15. UNRAID TAB -->
- 1444 <!-- 16. SETTINGS TAB -->
- 1482 <!-- DITO Mobile Data Budget Config -->
- 1540 <!-- 17. ENERGY MONITOR TAB -->
- 1571 <!-- 18. ENROLL DEVICE TAB -->
- 1598 <!-- Primary Detected New IoT Devices Table -->
- 1618 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 1647 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 1666 <!-- 20. EMERGENCY HOTLINES TAB -->
- 1717 <!-- VIEW 2: In-Page Detail View -->
- 1767 <!-- QR Code & Link Modal -->
- 1775 <!-- QR Code Container -->
- 1778 <!-- Action Buttons Row -->
- 1799 <!-- Clean App Setup Guide Modal -->
- 1809 <!-- Immich Setup Card -->
- 1831 <!-- Jellyfin Setup Card -->
- 1857 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 1868 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 1748 modal `safety-modal`
- 1752 modal `modal-filename`
- 1768 modal `qr-modal`
- 1793 modal `modal-toast-msg`
- 1800 modal `instructions-modal`
- 1813 modal `modal-immich-store`
- 1835 modal `modal-jellyfin-store`


## static/js/cctv-player.js (250 lines)

**Functions**

- 17 `now()`
- 18 `useNative()`
- 20 `buildOverlay()`
- 33 `show()`
- 48 `hide()`
- 54 `progress()`
- 59 `teardown()`
- 68 `start()`
- 107 `retry()`
- 121 `bindVideo()`
- 139 `tick()`
- 164 `pauseAll()`
- 177 `resumeAll()`
- 190 `resumeGrid()`
- 211 `warmAllowed()`
- 217 `warm()`
- 232 `scheduleWarm()`
- 242 `kick()`


## static/js/christmas.js (163 lines)

**Functions**

- 4 `inSeason()`
- 5 `flakeCount()`
- 6 `isAlarmText()`
- 18 `deer()`
- 57 `rand()`
- 58 `flake()`
- 60 `resize()`
- 68 `draw()`
- 87 `fly()`
- 92 `at()`
- 98 `stop()`
- 107 `sync()`
- 132 `label()`


## static/js/motion.js (93 lines)

**Functions**

- 10 `tint()`
- 18 `ring()`
- 36 `num()`
- 38 `tick()`
- 51 `flash()`
- 74 `on()`


## static/js/nav.js (49 lines)

**Functions**

- 6 `links()`
- 11 `place()`
- 39 `schedule()`


## static/js/powerline.js (83 lines)

**Functions**

- 7 `syncLine()`
- 17 `tickClock()`
- 27 `num()`
- 34 `syncLine1()`
- 68 `syncPower()`


## static/js/scripts.js (5700 lines)

**Sections**

- 29 section: 1. AUTHENTICATION
- 31 section: List of all tabs in your system
- 183 section: 2. TABS LOGIC
- 224 section: 3. SYSTEM RESOURCES
- 274 section: 4. FAN SETTINGS
- 421 section: 5. TUYA DEVICES
- 485 section: 6. RESTART
- 516 section: 7. RELAY CONTROL
- 551 section: 8. NAS CONTROL & HEALTH
- 754 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 927 section: 10. BATTERY TIMERS
- 968 section: 11. BACKUP MONITORING
- 1049 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1073 section: 13. UNRAID SCRIPTS
- 1132 section: 14. HDD SPIN STATUS LOGIC
- 1201 section: 15. JAMES WATT / BMS
- 1673 section: 17. CONSOLIDATED MASTER INIT
- 1676 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 1959 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2090 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2178 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 2811 section: UNIFIED GLANCE TELEMETRY WORKER
- 3269 section: 20. GOODWE SOLAR GRAPH
- 3912 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4140 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 4609 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 4753 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 4929 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5214 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5494 section: URL Hash Tab Router & Refresh Persistence
- 5517 section: James Watt Ideal Diode Discharge Control
- 5636 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

**Functions**

- 2 `getLocalLANIP()`
- 62 `logout()`
- 93 `populateSettingsMenu()`
- 122 `saveAppSettings()`
- 176 `showControlPanel()`
- 185 `showTab()`
- 226 `refreshSystemResources()`
- 239 `setTxt()`
- 265 `formatBytes()`
- 276 `loadFanSettings()`
- 289 `setCpuFanLed()`
- 297 `populateFanSettings()`
- 328 `fetchCpuTemp()`
- 357 `loadInvFanSettings()`
- 423 `runWizard()`
- 437 `loadDevices()`
- 475 `sendTuyaCommand()`
- 488 `restartOrangePi()`
- 495 `restartFlaskServer()`
- 518 `toggleRelay()`
- 531 `updateRelayIndicators()`
- 553 `sendNasCommand()`
- 582 `confirmNasAction()`
- 588 `updateNasStatus()`
- 632 `toggleSafetyMode()`
- 649 `updateServiceHealth()`
- 702 `toggleWorkMode()`
- 733 `fetchWorkModeStatus()`
- 762 `toggleMikrotikRouter()`
- 783 `updateMTInfo()`
- 795 `loadMikroTikScripts()`
- 842 `runMikroTikScript()`
- 862 `loadBackups()`
- 882 `openUploadModal()`
- 906 `closeModal()`
- 911 `executeUpload()`
- 929 `saveTime()`
- 937 `updateBattery()`
- 970 `updateBackupStatus()`
- 1051 `triggerManualBackup()`
- 1075 `loadUnraidScripts()`
- 1103 `runUnraidScript()`
- 1134 `updateDiskStatus()`
- 1168 `wakeDisk()`
- 1189 `setDiskWakingUI()`
- 1207 `getChartConfig()`
- 1258 `loadBMSGraph()`
- 1295 `switchJwUi()`
- 1301 `saveJwConfig()`
- 1349 `jwAction()`
- 1357 `pollJw()`
- 1413 `sendTTS()`
- 1447 `adjustTtsTabVolume()`
- 1463 `dispatchTtsAnnouncement()`
- 1473 `toggleSfxOutputRoute()`
- 1503 `loadDynamicSoundboardButtons()`
- 1525 `renderSoundboardGrid()`
- 1552 `sendPhoneTTS()`
- 1613 `triggerSoundEffect()`
- 1658 `stopAllActiveAudio()`
- 1752 `initDashboardUI()`
- 1839 `runDashboardInitialization()`
- 1964 `loadDashWifiCodes()`
- 1987 `copyDashCode()`
- 2026 `copyModalLinkOnly()`
- 2036 `legacyCopyFallback()`
- 2050 `triggerWebShare()`
- 2063 `showModalToast()`
- 2078 `closeQrModal()`
- 2092 `saveNetworkConfig()`
- 2112 `loadNetworkSettings()`
- 2133 `populateTuyaSelector()`
- 2183 `addCctvMappingRow()`
- 2228 `prebuildTuyaDropdownCache()`
- 2329 `fireCctvOverlayAction()`
- 2440 `renderMemberTuyaGrid()`
- 2464 `toggleMemberTuya()`
- 2475 `launchApp()`
- 2517 `rescanPowerMeters()`
- 2527 `pollPowerData()`
- 2589 `loadPowerGraph()`
- 2701 `updatePldtIcmp()`
- 2739 `updateDitoTelemetry()`
- 2771 `loadDitoSettings()`
- 2786 `updateIspStatus()`
- 2813 `updateDashboardGlance()`
- 2881 `loadHotspotProfileStatus()`
- 2922 `toggleHotspotProfile()`
- 2949 `setEnrollButtonsUi()`
- 2969 `updateEnrollTimerDisplay()`
- 2984 `startLocalEnrollCountdown()`
- 2996 `stopLocalEnrollCountdown()`
- 3004 `toggleFilteredDevicesDrawer()`
- 3024 `syncEnrollmentStateFromRouter()`
- 3051 `startHotspotEnrollScan()`
- 3090 `stopHotspotEnrollScan()`
- 3118 `renderEnrollRow()`
- 3158 `pollHotspotEnrollCandidates()`
- 3206 `confirmHotspotEnroll()`
- 3275 `solarTimeTick()`
- 3280 `loadSolarGraph()`
- 3406 `toggleSolarDataset()`
- 3414 `applySolarPayloadToUI()`
- 3417 `setTxt()`
- 3498 `updateSolarDashboard()`
- 3504 `setTxt()`
- 3590 `updateSolarLiveCards()`
- 3594 `loadAlertSettings()`
- 3629 `saveAlertSettings()`
- 3667 `testAlertAudio()`
- 3674 `addMuteScheduleRow()`
- 3708 `sendPtzCmd()`
- 3718 `initRelayGrid()`
- 3739 `loadAutomatedCctvGrid()`
- 3770 `renderCctvFrames()`
- 3856 `launchICSeeApp()`
- 3894 `toggleCctvStreamQuality()`
- 3916 `destroyAllCctvStreams()`
- 3940 `parkCctvStreams()`
- 3946 `closeCctvModal()`
- 3954 `openCctvConsoleWithTimeout()`
- 3989 `setLoginState()`
- 4001 `handleGoogleAuthResponse()`
- 4052 `loadEarthquakeSettings()`
- 4078 `saveEarthquakeSettings()`
- 4095 `stopEarthquakeAlarm()`
- 4102 `testEarthquakeTrigger()`
- 4108 `testFireTrigger()`
- 4118 `pollEmergencyStatus()`
- 4378 `showHotlineDetails()`
- 4454 `backToHotlineCategories()`
- 4462 `confirmDial()`
- 4468 `triggerMenuNudge()`
- 4476 `setupMenuNudgeCancellation()`
- 4482 `killAnimation()`
- 4497 `setupSwipeTabNavigation()`
- 4507 `navigateTabs()`
- 4611 `copyModalUrl()`
- 4613 `finish()`
- 4630 `updateInstructionsButtonState()`
- 4641 `openInstructionsModal()`
- 4667 `closeInstructionsModal()`
- 4673 `submitTvQuickConnect()`
- 4712 `initSwipeHint()`
- 4734 `dismissSwipeHint()`
- 4758 `initCam3dTab()`
- 4783 `teardownCam3dTab()`
- 4796 `checkCam3dStatus()`
- 4843 `triggerCam3dTimelapse()`
- 4873 `renderVideoList()`
- 4899 `toggleSelectAllVideos()`
- 4903 `deleteSelectedVideos()`
- 4933 `initPrinterTelemetry()`
- 4940 `fetchPrinterStatus()`
- 5075 `togglePrinterMonitoring()`
- 5089 `powerOffPrinter()`
- 5118 `powerOnPrinter()`
- 5157 `savePrinterRule()`
- 5216 `populatePrinterDropdownsFromCctvCache()`
- 5251 `fetchPrinterStatus()`
- 5420 `savePrinterRule()`
- 5496 `initHashTabRouter()`
- 5519 `updateJwDischargeBadge()`
- 5531 `initJwDischargeUI()`
- 5553 `saveJwDischargeConfig()`
- 5563 `jwDischargeAction()`
- 5597 `changeCctvStreamMode()`
- 5607 `forceAutoplayCctvIframe()`
- 5611 `kickVideo()`
- 5640 `togglePrinterCamera()`
- 5663 `pullFrame()`
- 5692 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`, `fetchPrinterStatus`, `savePrinterRule`


## tests/christmas.test.js (22 lines)

