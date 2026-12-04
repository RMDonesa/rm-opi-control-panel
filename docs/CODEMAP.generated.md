# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (5750 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 42-113 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 115-375 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 377-533 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 535-1049 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1051-1206 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1208-1633 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1635-2516 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2518-2616 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2618-2832 | 9. POWER MONITORING GLOBALS |
| 2834-2913 | 10. OTHERS |
| 2915-2949 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 2951-4094 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4096-4187 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4189-4348 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4350-4362 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4364-4378 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4380-4500 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 4502-4546 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 4548-4645 | 14. JELLYFIN/immich login |
| 4647-4832 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 4834-5450 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 5452-5750 | 3D PRINTERS SAFETY RULES API |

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
| 974 | `/api/spotify/play` | POST | `spotify_play` |
| 988 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1012 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1019 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1029 | `/spotify/login` | GET | `spotify_login` |
| 1038 | `/spotify/callback` | GET | `spotify_callback` |
| 1059 | `/nas/control` | POST | `nas_control` |
| 1085 | `/nas/health` | GET | `nas_health_check` |
| 1108 | `/nas_status` | GET | `nas_status` |
| 1113 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1141 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1160 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1189 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1195 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1202 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1211 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1256 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1366 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1378 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1477 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1498 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1526 | `/mikrotik_backups` | GET | `list_backups` |
| 1539 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1543 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1589 | `/rclone_status` | GET | `get_rclone_status` |
| 1596 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1606 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1616 | `/restart_flask` | POST | `restart_flask` |
| 1783 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1790 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 1805 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 1884 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 1914 | `/bms/history` | GET | `get_bms_history` |
| 1943 | `/jw/control` | POST | `jw_control` |
| 1963 | `/jw/discharge` | POST | `jw_discharge_control` |
| 1995 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2009 | `/static/<path:filename>` | GET | `custom_static` |
| 2447 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2453 | `/solar/live` | GET | `get_solar_live_data` |
| 2457 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2549 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2571 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2587 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2609 | `/api/speak` | POST | `manual_speak` |
| 2813 | `/power/live` | GET | `power_live` |
| 2817 | `/power/rescan` | POST | `power_rescan` |
| 2822 | `/power/graph` | GET | `power_graph` |
| 2843 | `/api/isp_status` | GET | `update_isp` |
| 2905 | `/api/get_isp_status` | GET | `get_isp` |
| 2917 | `/api/glance` | GET | `get_dashboard_glance` |
| 3101 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3117 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3240 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3469 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3515 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3583 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3594 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 3738 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 3846 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 3913 | `/api/alerts` | GET,POST | `handle_alerts` |
| 3923 | `/api/alerts/test` | POST | `test_alert` |
| 4003 | `/api/phone_speak` | POST | `phone_speak` |
| 4028 | `/api/list_sfx` | GET | `list_sfx` |
| 4044 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4086 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4117 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4127 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4138 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4286 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4344 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4352 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4368 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4402 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 4461 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 4492 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 4504 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 4566 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 4638 | `/launch/immich` | GET | `launch_immich_seamless` |
| 4642 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 4672 | `/api/camera/stream` | GET | `camera_stream` |
| 4676 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 4715 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 4773 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 4812 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 4818 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5278 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5293 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5326 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5378 | `/api/printers/status` | GET | `api_printers_status` |
| 5417 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5428 | `/api/printers/settings` | POST | `api_printers_settings` |
| 5454 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 5492 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 5724 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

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
- 1297 `get_hotspot_user_for_client()`
- 1351 `is_pldt_active()`
- 1566 `check_sync_log()`
- 1671 `_save_jw_settings()`
- 1683 `load_jw_config()`
- 1712 `jw_timer_thread()`
- 1733 `_jw_relay_on()`
- 1736 `_jw_mark_stopped()`
- 1745 `_jw_telemetry_fresh()`
- 1749 `_jw_apply_charge_control()`
- 1776 `_jw_periodic_charge_check()`
- 2054 `flush_solar_pending()`
- 2074 `solar_watchdog_thread()`
- 2088 `clean_pf_val()`
- 2096 `solar_polling_thread()`
- 2523 `load_cctv_mappings()`
- 2530 `save_cctv_mappings()`
- 2536 `execute_trickle_pulse()`
- 2630 `scan_for_power_meters()`
- 2663 `power_polling_thread()`
- 2962 `load_dito_settings()`
- 2975 `save_dito_settings()`
- 2984 `get_dito_yearly_file()`
- 2989 `load_dito_history()`
- 2999 `append_dito_hourly_delta()`
- 3023 `get_dito_hw_bytes()`
- 3058 `sync_dito_usage_delta()`
- 3087 `dito_hourly_sync_daemon()`
- 3177 `dito_reminder_thread()`
- 3349 `_normalize_mac()`
- 3352 `_is_globally_unique_mac()`
- 3358 `_classify_iot_vendor()`
- 3369 `_ros_time_to_seconds()`
- 3381 `_save_enroll_disk_state()`
- 3397 `_load_enroll_disk_state()`
- 3414 `_sync_mt_enroll_globals()`
- 3452 `_read_mt_enroll_globals()`
- 3874 `send_pushover_notification()`
- 3893 `load_alert_settings()`
- 3929 `say()`
- 4104 `load_eq_settings()`
- 4113 `save_eq_settings()`
- 4207 `run_fire_sequence()`
- 4258 `smoke_alarm_local_thread()`
- 4384 `load_boarder_vouchers()`
- 4394 `save_boarder_vouchers()`
- 4660 `gen_tapo_stream()`
- 4691 `is_ffmpeg_running()`
- 4709 `scheduled_timelapse_stop()`
- 4883 `save_printer_settings()`
- 4894 `_fmt_duration_hms()`
- 4903 `_fmt_est_finish()`
- 4912 `_trigger_tuya_poweroff()`
- 4925 `_elegoo_mqtt_worker()`
- 5118 `_printer_monitor_worker()`
- 5532 `_flush_ram_on_exit()`
- 5551 `_flush_jw_ram_on_exit()`
- 5560 `_sigterm_handler()`
- 5568 `_sync_jw_breaker_hardware_state()`
- 5598 `_seed_jw_from_log_and_start_watchdog()`
- 5657 `load_nas_lifepo4_shutdown()`
- 5676 `save_nas_lifepo4_shutdown()`
- 5681 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 476 thread `timer_thread`
- 574 thread `do_reboot`
- 702 thread `jw_timer_thread`
- 744 thread `jw_timer_thread`
- 1630 thread `do_exit`
- 1774 thread `jw_timer_thread`
- 1957 thread `jw_timer_thread`
- 2086 thread `solar_watchdog_thread`
- 2445 thread `solar_polling_thread`
- 2601 thread `execute_trickle_pulse`
- 2810 thread `power_polling_thread`
- 3099 thread `dito_hourly_sync_daemon`
- 3450 thread `_bg_ssh_sync`
- 4000 thread `run_tts`
- 4075 thread `run_sfx_player`
- 4185 thread `run_siren_sequence`
- 4280 thread `run_fire_sequence`
- 4341 thread `hybrid_verify_and_trigger`
- 5275 thread `_printer_monitor_worker`
- 5276 thread `_elegoo_mqtt_worker`
- 5649 thread `_jw_stale_watchdog`
- 5739 thread `monitor_fan`
- 5746 thread `monitor_fan`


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


## hub_wake.py (123 lines)

**Other top-level functions**

- 26 `device_auth()`
- 73 `wake_hub()`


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


## spotify_desktop.py (152 lines)

**Other top-level functions**

- 36 `login_url()`
- 47 `parse_pasted_url()`
- 60 `_save()`
- 72 `_post()`
- 83 `exchange()`
- 88 `is_connected()`
- 92 `access_token()`
- 106 `_pending_load()`
- 116 `_pending_write()`
- 123 `pending_save()`
- 130 `pending_pop()`
- 140 `start_login()`
- 146 `finish_login()`


## spotify_hub.py (248 lines)

**Other top-level functions**

- 33 `normalize()`
- 43 `_items()`
- 48 `_track_match()`
- 54 `pick_match()`
- 77 `load_settings()`
- 87 `save_settings()`
- 107 `_client()`
- 114 `authorize_url()`
- 121 `start_auth()`
- 131 `check_auth_state()`
- 136 `_save_token()`
- 147 `_token_request()`
- 154 `exchange_code()`
- 159 `is_connected()`
- 163 `access_token()`
- 177 `find_device()`
- 186 `_h()`
- 190 `_body()`
- 203 `play()`


## test_hk_gw.py (32 lines)


## test_sems.py (22 lines)


## test_sems_live.py (65 lines)


## tuya_power.py (27 lines)

**Other top-level functions**

- 5 `tuya_on()`


## docker/patch_pwa.py (84 lines)


## py/make_backup.py (173 lines)

**Other top-level functions**

- 111 `main()`


## tests/test_spotify_hub.py (238 lines)

**Other top-level functions**

- 9 `R()`
- 22 `test_normalize()`
- 27 `test_artist_exact()`
- 31 `test_track_suffix()`
- 38 `test_playlist_fallback_skips_nulls()`
- 43 `test_track_when_no_playlist()`
- 47 `test_nothing()`
- 51 `test_wake_not_connected_raises_wake_error()`
- 96 `env()`
- 118 `test_play_blank_query()`
- 123 `test_play_tuya_offline_continues()`
- 129 `test_play_waits_bt()`
- 134 `test_play_found_device_no_wake()`
- 142 `test_play_wakes_when_missing()`
- 148 `test_play_wake_fails()`
- 154 `test_play_not_connected()`
- 162 `test_play_no_results()`
- 167 `test_track_plays_uris()`
- 175 `test_tuya_on_single_retry()`
- 195 `test_play_no_hub_name()`
- 201 `test_bt_wait_capped()`
- 206 `test_not_connected_message_clean()`
- 214 `test_play_after_wake_uses_listed_device()`
- 227 `test_oauth_state_saved_server_side()`


## tests/test_spotify_wake.py (183 lines)

**Other top-level functions**

- 17 `test_login_url_has_pkce_s256()`
- 28 `test_parse_pasted_url_ok()`
- 37 `test_parse_pasted_url_errors()`
- 50 `test_refresh_rotates_and_saves()`
- 67 `test_access_token_missing()`
- 74 `test_handshake_flow()`
- 95 `test_handshake_add_user_error()`
- 101 `test_handshake_refresh_failure()`
- 109 `test_wake_hub_glue_with_fake_cast()`
- 153 `pending()`
- 158 `test_pending_roundtrip_single_use()`
- 164 `test_pending_expires()`
- 171 `test_finish_login_uses_saved_verifier()`
- 180 `test_finish_login_unknown_state()`


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `app.py` | 5750 |  |
| `auth_sessions.py` | 94 |  |
| `backup_to_nas.sh` | 49 |  |
| `generate_daily_codes.py` | 100 |  |
| `hotspot_sync.py` | 357 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 88 |  |
| `net_monitor.py` | 106 |  |
| `patch_goodwe.py` | 23 |  |
| `patch_worker.py` | 1 |  |
| `probe_endpoints.py` | 55 |  |
| `run_with_env.sh` | 7 |  |
| `sems_client.py` | 232 |  |
| `sniff.py` | 24 |  |
| `sniff_elegoo.py` | 23 |  |
| `spotify_desktop.py` | 152 |  |
| `spotify_hub.py` | 248 |  |
| `test_hk_gw.py` | 32 |  |
| `test_sems.py` | 22 |  |
| `test_sems_live.py` | 65 |  |
| `tuya_power.py` | 27 |  |
| `docker/get-docker.sh` | 817 |  |
| `docker/patch_pwa.py` | 84 |  |
| `py/make_backup.py` | 173 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 29 |  |
| `static/css/christmas.css` | 65 |  |
| `static/css/custom.css` | 64 |  |
| `static/css/home.css` | 205 |  |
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
| `static/js/spotify_hub.js` | 136 |  |
| `templates/index.html` | 2092 | RM OPi Control Panel |
| `tests/christmas.test.js` | 22 |  |
| `tests/test_spotify_hub.py` | 238 |  |
| `tests/test_spotify_wake.py` | 183 |  |


## templates/index.html (2092 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 125 | `member-panel-tab` |
| 348 | `relay-control-tab` |
| 357 | `james-watt-tab` |
| 484 | `solar-tab` |
| 617 | `alerts-tab` |
| 758 | `tts-tab` |
| 823 | `nas-tab` |
| 994 | `cctv-tab` |
| 1023 | `printers-tab` |
| 1388 | `mikrotik-tab` |
| 1436 | `backup-tab` |
| 1445 | `unraid-tab` |
| 1462 | `settings-tab` |
| 1597 | `info-tab` |
| 1628 | `enroll-devices-tab` |
| 1703 | `wifi-codes-tab` |
| 1722 | `hotlines-tab` |

**Landmark comments**

- 25 <!-- PWA Settings -->
- 123 <!-- 1. MEMBER TAB -->
- 247 <!-- 2. SYSTEM RESOURCES TAB -->
- 251 <!-- 3. TUYA DEVICES TAB -->
- 264 <!-- 4. FAN SETTINGS TAB -->
- 267 <!-- 1. CPU FAN BOX -->
- 301 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 347 <!-- 5. MANUAL RELAY TAB -->
- 351 <!-- Empty container for JavaScript to populate safely -->
- 355 <!-- 6. JAMES WATT TAB -->
- 391 <!-- NEW: AUTO CHARGE SETTINGS -->
- 422 <!-- DISCHARGE CONTROL SECTION -->
- 482 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 521 <!-- Expanded 8-Card Detailed Telemetry -->
- 569 <!-- Chart Toggle Checkboxes -->
- 603 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 615 <!-- 8. ALERTS TAB -->
- 621 <!-- Alert Toggles -->
- 665 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 684 <!-- Added Column Header -->
- 689 <!-- Dynamic schedule rows load here -->
- 705 <!-- NEW LED STATUS INDICATOR -->
- 752 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 756 <!-- 10. SPEAKER TAB -->
- 766 <!-- Hidden Native HTML5 Audio Player Element -->
- 769 <!-- Dedicated TTS Tab Volume Control Slider -->
- 778 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 791 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 797 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 813 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 821 <!-- 11. NAS TAB -->
- 992 <!-- 12. CCTV TAB -->
- 1022 <!-- 12.5 3D PRINTER CAM TAB -->
- 1036 <!-- Snapmaker U1 Card -->
- 1166 <!-- Elegoo Centauri Carbon 2 Card -->
- 1293 <!-- Recording Indicator Badge -->
- 1301 <!-- Live Stream Screen -->
- 1310 <!-- Action Controls with Auto-Stop Timer -->
- 1317 <!-- Live Timer Countdown Display -->
- 1323 <!-- Duration Inputs (Slicer + Offset) -->
- 1348 <!-- Saved Recordings & Timelapses Explorer -->
- 1384 <!-- 13. MIKROTIK TAB -->
- 1386 <!-- 13. MIKROTIK TAB -->
- 1391 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1401 <!-- Priority Scripts Box -->
- 1409 <!-- Other Scripts Box -->
- 1417 <!-- System Telemetry -->
- 1425 <!-- Backups Section -->
- 1434 <!-- 14. BACKUP TAB -->
- 1443 <!-- 15. UNRAID TAB -->
- 1460 <!-- 16. SETTINGS TAB -->
- 1498 <!-- Spotify on the Nest Hub -->
- 1537 <!-- DITO Mobile Data Budget Config -->
- 1595 <!-- 17. ENERGY MONITOR TAB -->
- 1626 <!-- 18. ENROLL DEVICE TAB -->
- 1653 <!-- Primary Detected New IoT Devices Table -->
- 1673 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 1702 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 1721 <!-- 20. EMERGENCY HOTLINES TAB -->
- 1772 <!-- VIEW 2: In-Page Detail View -->
- 1822 <!-- QR Code & Link Modal -->
- 1830 <!-- QR Code Container -->
- 1833 <!-- Action Buttons Row -->
- 1854 <!-- Clean App Setup Guide Modal -->
- 1864 <!-- Immich Setup Card -->
- 1886 <!-- Jellyfin Setup Card -->
- 1912 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 1923 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 1803 modal `safety-modal`
- 1807 modal `modal-filename`
- 1823 modal `qr-modal`
- 1848 modal `modal-toast-msg`
- 1855 modal `instructions-modal`
- 1868 modal `modal-immich-store`
- 1890 modal `modal-jellyfin-store`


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


## static/js/spotify_hub.js (136 lines)

**Functions**

- 6 `setStatus()`
- 13 `spotifyPlay()`
- 40 `loadSpotifySettings()`
- 71 `saveSpotifySettings()`
- 90 `startSpotifyWake()`
- 106 `finishSpotifyWake()`


## tests/christmas.test.js (22 lines)

