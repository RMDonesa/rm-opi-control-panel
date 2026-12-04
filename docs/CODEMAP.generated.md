# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (5638 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 41-112 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 114-355 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 357-513 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 515-937 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 939-1094 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1096-1521 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1523-2404 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2406-2504 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2506-2720 | 9. POWER MONITORING GLOBALS |
| 2722-2801 | 10. OTHERS |
| 2803-2837 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 2839-3982 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 3984-4075 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4077-4236 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4238-4250 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4252-4266 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4268-4388 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 4390-4434 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 4436-4533 | 14. JELLYFIN/immich login |
| 4535-4720 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 4722-5338 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 5340-5638 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 518 | `/` | GET | `home` |
| 524 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 533 | `/restart` | POST | `restart` |
| 556 | `/system_resources` | GET | `system_resources` |
| 566 | `/load_devices` | GET | `load_devices` |
| 575 | `/run_wizard` | GET | `run_wizard` |
| 593 | `/send_tuya_command` | POST | `send_tuya_command` |
| 611 | `/command` | GET | `handle_command` |
| 660 | `/toggle_relay` | POST | `relay_control` |
| 693 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 703 | `/control_relay` | GET | `control_relay` |
| 744 | `/relay_status` | GET | `relay_status` |
| 755 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 762 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 769 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 781 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 790 | `/get_fan_settings` | GET | `get_fan_settings` |
| 806 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 813 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 822 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 849 | `/battery_settings` | GET | `get_all_battery_settings` |
| 853 | `/battery_settings` | POST | `update_all_battery_settings` |
| 866 | `/login` | POST | `google_oauth_login` |
| 907 | `/logout` | POST | `backend_logout` |
| 923 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 947 | `/nas/control` | POST | `nas_control` |
| 973 | `/nas/health` | GET | `nas_health_check` |
| 996 | `/nas_status` | GET | `nas_status` |
| 1001 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1029 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1048 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1077 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1083 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1090 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1099 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1144 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1254 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1266 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1365 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1386 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1414 | `/mikrotik_backups` | GET | `list_backups` |
| 1427 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1431 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1477 | `/rclone_status` | GET | `get_rclone_status` |
| 1484 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1494 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1504 | `/restart_flask` | POST | `restart_flask` |
| 1671 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1678 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 1693 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 1772 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 1802 | `/bms/history` | GET | `get_bms_history` |
| 1831 | `/jw/control` | POST | `jw_control` |
| 1851 | `/jw/discharge` | POST | `jw_discharge_control` |
| 1883 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 1897 | `/static/<path:filename>` | GET | `custom_static` |
| 2335 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2341 | `/solar/live` | GET | `get_solar_live_data` |
| 2345 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2437 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2459 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2475 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2497 | `/api/speak` | POST | `manual_speak` |
| 2701 | `/power/live` | GET | `power_live` |
| 2705 | `/power/rescan` | POST | `power_rescan` |
| 2710 | `/power/graph` | GET | `power_graph` |
| 2731 | `/api/isp_status` | GET | `update_isp` |
| 2793 | `/api/get_isp_status` | GET | `get_isp` |
| 2805 | `/api/glance` | GET | `get_dashboard_glance` |
| 2989 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3005 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3128 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3357 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3403 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3471 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3482 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 3626 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 3734 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 3801 | `/api/alerts` | GET,POST | `handle_alerts` |
| 3811 | `/api/alerts/test` | POST | `test_alert` |
| 3891 | `/api/phone_speak` | POST | `phone_speak` |
| 3916 | `/api/list_sfx` | GET | `list_sfx` |
| 3932 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 3974 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4005 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4015 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4026 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4174 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4232 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4240 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4256 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4290 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 4349 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 4380 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 4392 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 4454 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 4526 | `/launch/immich` | GET | `launch_immich_seamless` |
| 4530 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 4560 | `/api/camera/stream` | GET | `camera_stream` |
| 4564 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 4603 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 4661 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 4700 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 4706 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5166 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5181 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5214 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5266 | `/api/printers/status` | GET | `api_printers_status` |
| 5305 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5316 | `/api/printers/settings` | POST | `api_printers_settings` |
| 5342 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 5380 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 5612 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 77 `get_api()`
- 104 `cleanup_gpio()`
- 125 `add_cors_headers()`
- 143 `enforce_proxy_host_fallback()`
- 173 `load_inv_fan_settings()`
- 193 `save_inv_fan_settings()`
- 199 `monitor_inverter_fan()`
- 230 `trigger_inv_tuya_device()`
- 259 `load_fan_settings()`
- 290 `save_fan_settings()`
- 299 `monitor_fan()`
- 362 `get_nas_work_mode()`
- 371 `set_nas_work_mode()`
- 378 `get_cached_cpu_temp()`
- 385 `get_system_resources()`
- 416 `save_battery_settings()`
- 428 `load_battery_settings()`
- 445 `log_event()`
- 448 `start_charger()`
- 458 `stop_charger()`
- 464 `timer_thread()`
- 485 `wake_on_lan()`
- 501 `load_app_settings()`
- 510 `save_app_settings()`
- 1185 `get_hotspot_user_for_client()`
- 1239 `is_pldt_active()`
- 1454 `check_sync_log()`
- 1559 `_save_jw_settings()`
- 1571 `load_jw_config()`
- 1600 `jw_timer_thread()`
- 1621 `_jw_relay_on()`
- 1624 `_jw_mark_stopped()`
- 1633 `_jw_telemetry_fresh()`
- 1637 `_jw_apply_charge_control()`
- 1664 `_jw_periodic_charge_check()`
- 1942 `flush_solar_pending()`
- 1962 `solar_watchdog_thread()`
- 1976 `clean_pf_val()`
- 1984 `solar_polling_thread()`
- 2411 `load_cctv_mappings()`
- 2418 `save_cctv_mappings()`
- 2424 `execute_trickle_pulse()`
- 2518 `scan_for_power_meters()`
- 2551 `power_polling_thread()`
- 2850 `load_dito_settings()`
- 2863 `save_dito_settings()`
- 2872 `get_dito_yearly_file()`
- 2877 `load_dito_history()`
- 2887 `append_dito_hourly_delta()`
- 2911 `get_dito_hw_bytes()`
- 2946 `sync_dito_usage_delta()`
- 2975 `dito_hourly_sync_daemon()`
- 3065 `dito_reminder_thread()`
- 3237 `_normalize_mac()`
- 3240 `_is_globally_unique_mac()`
- 3246 `_classify_iot_vendor()`
- 3257 `_ros_time_to_seconds()`
- 3269 `_save_enroll_disk_state()`
- 3285 `_load_enroll_disk_state()`
- 3302 `_sync_mt_enroll_globals()`
- 3340 `_read_mt_enroll_globals()`
- 3762 `send_pushover_notification()`
- 3781 `load_alert_settings()`
- 3817 `say()`
- 3992 `load_eq_settings()`
- 4001 `save_eq_settings()`
- 4095 `run_fire_sequence()`
- 4146 `smoke_alarm_local_thread()`
- 4272 `load_boarder_vouchers()`
- 4282 `save_boarder_vouchers()`
- 4548 `gen_tapo_stream()`
- 4579 `is_ffmpeg_running()`
- 4597 `scheduled_timelapse_stop()`
- 4771 `save_printer_settings()`
- 4782 `_fmt_duration_hms()`
- 4791 `_fmt_est_finish()`
- 4800 `_trigger_tuya_poweroff()`
- 4813 `_elegoo_mqtt_worker()`
- 5006 `_printer_monitor_worker()`
- 5420 `_flush_ram_on_exit()`
- 5439 `_flush_jw_ram_on_exit()`
- 5448 `_sigterm_handler()`
- 5456 `_sync_jw_breaker_hardware_state()`
- 5486 `_seed_jw_from_log_and_start_watchdog()`
- 5545 `load_nas_lifepo4_shutdown()`
- 5564 `save_nas_lifepo4_shutdown()`
- 5569 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 456 thread `timer_thread`
- 551 thread `do_reboot`
- 679 thread `jw_timer_thread`
- 721 thread `jw_timer_thread`
- 1518 thread `do_exit`
- 1662 thread `jw_timer_thread`
- 1845 thread `jw_timer_thread`
- 1974 thread `solar_watchdog_thread`
- 2333 thread `solar_polling_thread`
- 2489 thread `execute_trickle_pulse`
- 2698 thread `power_polling_thread`
- 2987 thread `dito_hourly_sync_daemon`
- 3338 thread `_bg_ssh_sync`
- 3888 thread `run_tts`
- 3963 thread `run_sfx_player`
- 4073 thread `run_siren_sequence`
- 4168 thread `run_fire_sequence`
- 4229 thread `hybrid_verify_and_trigger`
- 5163 thread `_printer_monitor_worker`
- 5164 thread `_elegoo_mqtt_worker`
- 5537 thread `_jw_stale_watchdog`
- 5627 thread `monitor_fan`
- 5634 thread `monitor_fan`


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
| `app.py` | 5638 |  |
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
| `static/sw.js` | 13 |  |
| `static/css/christmas.css` | 65 |  |
| `static/css/custom.css` | 64 |  |
| `static/css/home.css` | 177 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 82 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/theme.css` | 222 |  |
| `static/js/cctv-player.js` | 250 |  |
| `static/js/christmas.js` | 163 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/powerline.js` | 83 |  |
| `static/js/scripts.js` | 5652 |  |
| `templates/index.html` | 2033 | RM OPi Control Panel |
| `tests/christmas.test.js` | 22 |  |


## templates/index.html (2033 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 120 | `member-panel-tab` |
| 328 | `relay-control-tab` |
| 337 | `james-watt-tab` |
| 464 | `solar-tab` |
| 597 | `alerts-tab` |
| 738 | `tts-tab` |
| 803 | `nas-tab` |
| 974 | `cctv-tab` |
| 1003 | `printers-tab` |
| 1368 | `mikrotik-tab` |
| 1416 | `backup-tab` |
| 1425 | `unraid-tab` |
| 1442 | `settings-tab` |
| 1538 | `info-tab` |
| 1569 | `enroll-devices-tab` |
| 1644 | `wifi-codes-tab` |
| 1663 | `hotlines-tab` |

**Landmark comments**

- 24 <!-- PWA Settings -->
- 118 <!-- 1. MEMBER TAB -->
- 227 <!-- 2. SYSTEM RESOURCES TAB -->
- 231 <!-- 3. TUYA DEVICES TAB -->
- 244 <!-- 4. FAN SETTINGS TAB -->
- 247 <!-- 1. CPU FAN BOX -->
- 281 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 327 <!-- 5. MANUAL RELAY TAB -->
- 331 <!-- Empty container for JavaScript to populate safely -->
- 335 <!-- 6. JAMES WATT TAB -->
- 371 <!-- NEW: AUTO CHARGE SETTINGS -->
- 402 <!-- DISCHARGE CONTROL SECTION -->
- 462 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 501 <!-- Expanded 8-Card Detailed Telemetry -->
- 549 <!-- Chart Toggle Checkboxes -->
- 583 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 595 <!-- 8. ALERTS TAB -->
- 601 <!-- Alert Toggles -->
- 645 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 664 <!-- Added Column Header -->
- 669 <!-- Dynamic schedule rows load here -->
- 685 <!-- NEW LED STATUS INDICATOR -->
- 732 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 736 <!-- 10. SPEAKER TAB -->
- 746 <!-- Hidden Native HTML5 Audio Player Element -->
- 749 <!-- Dedicated TTS Tab Volume Control Slider -->
- 758 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 771 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 777 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 793 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 801 <!-- 11. NAS TAB -->
- 972 <!-- 12. CCTV TAB -->
- 1002 <!-- 12.5 3D PRINTER CAM TAB -->
- 1016 <!-- Snapmaker U1 Card -->
- 1146 <!-- Elegoo Centauri Carbon 2 Card -->
- 1273 <!-- Recording Indicator Badge -->
- 1281 <!-- Live Stream Screen -->
- 1290 <!-- Action Controls with Auto-Stop Timer -->
- 1297 <!-- Live Timer Countdown Display -->
- 1303 <!-- Duration Inputs (Slicer + Offset) -->
- 1328 <!-- Saved Recordings & Timelapses Explorer -->
- 1364 <!-- 13. MIKROTIK TAB -->
- 1366 <!-- 13. MIKROTIK TAB -->
- 1371 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1381 <!-- Priority Scripts Box -->
- 1389 <!-- Other Scripts Box -->
- 1397 <!-- System Telemetry -->
- 1405 <!-- Backups Section -->
- 1414 <!-- 14. BACKUP TAB -->
- 1423 <!-- 15. UNRAID TAB -->
- 1440 <!-- 16. SETTINGS TAB -->
- 1478 <!-- DITO Mobile Data Budget Config -->
- 1536 <!-- 17. ENERGY MONITOR TAB -->
- 1567 <!-- 18. ENROLL DEVICE TAB -->
- 1594 <!-- Primary Detected New IoT Devices Table -->
- 1614 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 1643 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 1662 <!-- 20. EMERGENCY HOTLINES TAB -->
- 1713 <!-- VIEW 2: In-Page Detail View -->
- 1763 <!-- QR Code & Link Modal -->
- 1771 <!-- QR Code Container -->
- 1774 <!-- Action Buttons Row -->
- 1795 <!-- Clean App Setup Guide Modal -->
- 1805 <!-- Immich Setup Card -->
- 1827 <!-- Jellyfin Setup Card -->
- 1853 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 1864 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 1744 modal `safety-modal`
- 1748 modal `modal-filename`
- 1764 modal `qr-modal`
- 1789 modal `modal-toast-msg`
- 1796 modal `instructions-modal`
- 1809 modal `modal-immich-store`
- 1831 modal `modal-jellyfin-store`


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


## static/js/scripts.js (5652 lines)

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
- 1956 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2087 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2175 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 2808 section: UNIFIED GLANCE TELEMETRY WORKER
- 3266 section: 20. GOODWE SOLAR GRAPH
- 3909 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4092 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 4561 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 4705 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 4881 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5166 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5446 section: URL Hash Tab Router & Refresh Persistence
- 5469 section: James Watt Ideal Diode Discharge Control
- 5588 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 1749 `initDashboardUI()`
- 1836 `runDashboardInitialization()`
- 1961 `loadDashWifiCodes()`
- 1984 `copyDashCode()`
- 2023 `copyModalLinkOnly()`
- 2033 `legacyCopyFallback()`
- 2047 `triggerWebShare()`
- 2060 `showModalToast()`
- 2075 `closeQrModal()`
- 2089 `saveNetworkConfig()`
- 2109 `loadNetworkSettings()`
- 2130 `populateTuyaSelector()`
- 2180 `addCctvMappingRow()`
- 2225 `prebuildTuyaDropdownCache()`
- 2326 `fireCctvOverlayAction()`
- 2437 `renderMemberTuyaGrid()`
- 2461 `toggleMemberTuya()`
- 2472 `launchApp()`
- 2514 `rescanPowerMeters()`
- 2524 `pollPowerData()`
- 2586 `loadPowerGraph()`
- 2698 `updatePldtIcmp()`
- 2736 `updateDitoTelemetry()`
- 2768 `loadDitoSettings()`
- 2783 `updateIspStatus()`
- 2810 `updateDashboardGlance()`
- 2878 `loadHotspotProfileStatus()`
- 2919 `toggleHotspotProfile()`
- 2946 `setEnrollButtonsUi()`
- 2966 `updateEnrollTimerDisplay()`
- 2981 `startLocalEnrollCountdown()`
- 2993 `stopLocalEnrollCountdown()`
- 3001 `toggleFilteredDevicesDrawer()`
- 3021 `syncEnrollmentStateFromRouter()`
- 3048 `startHotspotEnrollScan()`
- 3087 `stopHotspotEnrollScan()`
- 3115 `renderEnrollRow()`
- 3155 `pollHotspotEnrollCandidates()`
- 3203 `confirmHotspotEnroll()`
- 3272 `solarTimeTick()`
- 3277 `loadSolarGraph()`
- 3403 `toggleSolarDataset()`
- 3411 `applySolarPayloadToUI()`
- 3414 `setTxt()`
- 3495 `updateSolarDashboard()`
- 3501 `setTxt()`
- 3587 `updateSolarLiveCards()`
- 3591 `loadAlertSettings()`
- 3626 `saveAlertSettings()`
- 3664 `testAlertAudio()`
- 3671 `addMuteScheduleRow()`
- 3705 `sendPtzCmd()`
- 3715 `initRelayGrid()`
- 3736 `loadAutomatedCctvGrid()`
- 3767 `renderCctvFrames()`
- 3853 `launchICSeeApp()`
- 3891 `toggleCctvStreamQuality()`
- 3913 `destroyAllCctvStreams()`
- 3937 `parkCctvStreams()`
- 3943 `closeCctvModal()`
- 3951 `openCctvConsoleWithTimeout()`
- 3980 `handleGoogleAuthResponse()`
- 4004 `loadEarthquakeSettings()`
- 4030 `saveEarthquakeSettings()`
- 4047 `stopEarthquakeAlarm()`
- 4054 `testEarthquakeTrigger()`
- 4060 `testFireTrigger()`
- 4070 `pollEmergencyStatus()`
- 4330 `showHotlineDetails()`
- 4406 `backToHotlineCategories()`
- 4414 `confirmDial()`
- 4420 `triggerMenuNudge()`
- 4428 `setupMenuNudgeCancellation()`
- 4434 `killAnimation()`
- 4449 `setupSwipeTabNavigation()`
- 4459 `navigateTabs()`
- 4563 `copyModalUrl()`
- 4565 `finish()`
- 4582 `updateInstructionsButtonState()`
- 4593 `openInstructionsModal()`
- 4619 `closeInstructionsModal()`
- 4625 `submitTvQuickConnect()`
- 4664 `initSwipeHint()`
- 4686 `dismissSwipeHint()`
- 4710 `initCam3dTab()`
- 4735 `teardownCam3dTab()`
- 4748 `checkCam3dStatus()`
- 4795 `triggerCam3dTimelapse()`
- 4825 `renderVideoList()`
- 4851 `toggleSelectAllVideos()`
- 4855 `deleteSelectedVideos()`
- 4885 `initPrinterTelemetry()`
- 4892 `fetchPrinterStatus()`
- 5027 `togglePrinterMonitoring()`
- 5041 `powerOffPrinter()`
- 5070 `powerOnPrinter()`
- 5109 `savePrinterRule()`
- 5168 `populatePrinterDropdownsFromCctvCache()`
- 5203 `fetchPrinterStatus()`
- 5372 `savePrinterRule()`
- 5448 `initHashTabRouter()`
- 5471 `updateJwDischargeBadge()`
- 5483 `initJwDischargeUI()`
- 5505 `saveJwDischargeConfig()`
- 5515 `jwDischargeAction()`
- 5549 `changeCctvStreamMode()`
- 5559 `forceAutoplayCctvIframe()`
- 5563 `kickVideo()`
- 5592 `togglePrinterCamera()`
- 5615 `pullFrame()`
- 5644 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`, `fetchPrinterStatus`, `savePrinterRule`


## tests/christmas.test.js (22 lines)

