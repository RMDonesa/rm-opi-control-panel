# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (6397 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 49-119 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 121-480 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 482-638 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 640-1194 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1196-1361 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1363-1888 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1890-2771 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2773-3008 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3010-3224 | 9. POWER MONITORING GLOBALS |
| 3226-3305 | 10. OTHERS |
| 3307-3342 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3344-4739 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4741-4832 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4834-4993 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4995-5007 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5009-5023 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5025-5145 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5147-5191 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5193-5287 | 14. JELLYFIN/immich login |
| 5289-5474 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5476-6092 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6094-6397 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 643 | `/` | GET | `home` |
| 652 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 661 | `/restart` | POST | `restart` |
| 684 | `/system_resources` | GET | `system_resources` |
| 694 | `/load_devices` | GET | `load_devices` |
| 703 | `/run_wizard` | GET | `run_wizard` |
| 721 | `/send_tuya_command` | POST | `send_tuya_command` |
| 739 | `/command` | GET | `handle_command` |
| 788 | `/toggle_relay` | POST | `relay_control` |
| 821 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 831 | `/control_relay` | GET | `control_relay` |
| 872 | `/relay_status` | GET | `relay_status` |
| 883 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 890 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 897 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 909 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 918 | `/get_fan_settings` | GET | `get_fan_settings` |
| 934 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 941 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 950 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 981 | `/battery_settings` | GET | `get_all_battery_settings` |
| 985 | `/battery_settings` | POST | `update_all_battery_settings` |
| 998 | `/login` | POST | `google_oauth_login` |
| 1041 | `/logout` | POST | `backend_logout` |
| 1063 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1086 | `/api/spotify/play` | POST | `spotify_play` |
| 1105 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1111 | `/api/spotify/control` | POST | `spotify_control` |
| 1124 | `/api/spotify/now` | GET | `spotify_now` |
| 1133 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1157 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1164 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1174 | `/spotify/login` | GET | `spotify_login` |
| 1183 | `/spotify/callback` | GET | `spotify_callback` |
| 1204 | `/nas/control` | POST | `nas_control` |
| 1230 | `/nas/health` | GET | `nas_health_check` |
| 1256 | `/nas_status` | GET | `nas_status` |
| 1265 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1296 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1315 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1344 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1350 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1357 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1366 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1411 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1521 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1533 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1641 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1667 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1695 | `/mikrotik_backups` | GET | `list_backups` |
| 1708 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1712 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1791 | `/rclone_status` | GET | `get_rclone_status` |
| 1803 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1816 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1827 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1835 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1851 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1871 | `/restart_flask` | POST | `restart_flask` |
| 2038 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 2045 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2060 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2139 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2169 | `/bms/history` | GET | `get_bms_history` |
| 2198 | `/jw/control` | POST | `jw_control` |
| 2218 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2250 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2264 | `/static/<path:filename>` | GET | `custom_static` |
| 2702 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2708 | `/solar/live` | GET | `get_solar_live_data` |
| 2712 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2814 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2823 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2863 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2879 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2927 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 2947 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 2956 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 2968 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 2978 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 2998 | `/api/speak` | POST | `manual_speak` |
| 3205 | `/power/live` | GET | `power_live` |
| 3209 | `/power/rescan` | POST | `power_rescan` |
| 3214 | `/power/graph` | GET | `power_graph` |
| 3235 | `/api/isp_status` | GET | `update_isp` |
| 3297 | `/api/get_isp_status` | GET | `get_isp` |
| 3309 | `/api/glance` | GET | `get_dashboard_glance` |
| 3494 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3511 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3638 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3871 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3917 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3985 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3996 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4140 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4248 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4475 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4497 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4510 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4530 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4555 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4562 | `/api/alerts/test` | POST | `test_alert` |
| 4645 | `/api/phone_speak` | POST | `phone_speak` |
| 4673 | `/api/list_sfx` | GET | `list_sfx` |
| 4689 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4731 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4762 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4772 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4783 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4931 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4989 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4997 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5013 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5047 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5106 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5137 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5149 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5208 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5280 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5284 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5314 | `/api/camera/stream` | GET | `camera_stream` |
| 5318 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5357 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5415 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5454 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5460 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5920 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5935 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5968 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6020 | `/api/printers/status` | GET | `api_printers_status` |
| 6059 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6070 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6096 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6134 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 6366 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 73 `_parse_pairs()`
- 84 `get_api()`
- 111 `cleanup_gpio()`
- 143 `_gzip_static_file()`
- 166 `add_cors_headers()`
- 217 `_cache_get()`
- 226 `_cache_set()`
- 232 `_cache_invalidate()`
- 255 `enforce_auth_session()`
- 268 `enforce_proxy_host_fallback()`
- 298 `load_inv_fan_settings()`
- 318 `save_inv_fan_settings()`
- 324 `monitor_inverter_fan()`
- 355 `trigger_inv_tuya_device()`
- 384 `load_fan_settings()`
- 415 `save_fan_settings()`
- 424 `monitor_fan()`
- 487 `get_nas_work_mode()`
- 496 `set_nas_work_mode()`
- 503 `get_cached_cpu_temp()`
- 510 `get_system_resources()`
- 541 `save_battery_settings()`
- 553 `load_battery_settings()`
- 570 `log_event()`
- 573 `start_charger()`
- 583 `stop_charger()`
- 589 `timer_thread()`
- 610 `wake_on_lan()`
- 626 `load_app_settings()`
- 635 `save_app_settings()`
- 1452 `get_hotspot_user_for_client()`
- 1506 `is_pldt_active()`
- 1735 `_legacy_sync_blocked()`
- 1745 `_scripts_needing_missing_mount()`
- 1768 `check_sync_log()`
- 1926 `_save_jw_settings()`
- 1938 `load_jw_config()`
- 1967 `jw_timer_thread()`
- 1988 `_jw_relay_on()`
- 1991 `_jw_mark_stopped()`
- 2000 `_jw_telemetry_fresh()`
- 2004 `_jw_apply_charge_control()`
- 2031 `_jw_periodic_charge_check()`
- 2309 `flush_solar_pending()`
- 2329 `solar_watchdog_thread()`
- 2343 `clean_pf_val()`
- 2351 `solar_polling_thread()`
- 2778 `load_cctv_mappings()`
- 2785 `save_cctv_mappings()`
- 2791 `execute_trickle_pulse()`
- 2810 `_cctv_signed_in()`
- 2905 `prewarm_cctv_tts_phrases()`
- 2912 `get_cctv_alarm_manager()`
- 3022 `scan_for_power_meters()`
- 3055 `power_polling_thread()`
- 3355 `load_dito_settings()`
- 3368 `save_dito_settings()`
- 3377 `get_dito_yearly_file()`
- 3382 `load_dito_history()`
- 3392 `append_dito_hourly_delta()`
- 3416 `get_dito_hw_bytes()`
- 3451 `sync_dito_usage_delta()`
- 3480 `dito_hourly_sync_daemon()`
- 3575 `dito_reminder_thread()`
- 3751 `_normalize_mac()`
- 3754 `_is_globally_unique_mac()`
- 3760 `_classify_iot_vendor()`
- 3771 `_ros_time_to_seconds()`
- 3783 `_save_enroll_disk_state()`
- 3799 `_load_enroll_disk_state()`
- 3816 `_sync_mt_enroll_globals()`
- 3854 `_read_mt_enroll_globals()`
- 4276 `_is_env_configured()`
- 4280 `send_pushover_notification()`
- 4301 `send_cctv_pushover()`
- 4304 `get_cctv_telegram_config()`
- 4309 `get_cctv_channel_status()`
- 4319 `fetch_cctv_snapshot()`
- 4367 `_tg_extract_migrated_id()`
- 4372 `send_telegram_notification()`
- 4447 `load_alert_settings()`
- 4568 `say()`
- 4749 `load_eq_settings()`
- 4758 `save_eq_settings()`
- 4852 `run_fire_sequence()`
- 4903 `smoke_alarm_local_thread()`
- 5029 `load_boarder_vouchers()`
- 5039 `save_boarder_vouchers()`
- 5302 `gen_tapo_stream()`
- 5333 `is_ffmpeg_running()`
- 5351 `scheduled_timelapse_stop()`
- 5525 `save_printer_settings()`
- 5536 `_fmt_duration_hms()`
- 5545 `_fmt_est_finish()`
- 5554 `_trigger_tuya_poweroff()`
- 5567 `_elegoo_mqtt_worker()`
- 5760 `_printer_monitor_worker()`
- 6174 `_flush_ram_on_exit()`
- 6193 `_flush_jw_ram_on_exit()`
- 6202 `_sigterm_handler()`
- 6210 `_sync_jw_breaker_hardware_state()`
- 6240 `_seed_jw_from_log_and_start_watchdog()`
- 6299 `load_nas_lifepo4_shutdown()`
- 6318 `save_nas_lifepo4_shutdown()`
- 6323 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 581 thread `timer_thread`
- 679 thread `do_reboot`
- 807 thread `jw_timer_thread`
- 849 thread `jw_timer_thread`
- 1885 thread `do_exit`
- 2029 thread `jw_timer_thread`
- 2212 thread `jw_timer_thread`
- 2341 thread `solar_watchdog_thread`
- 2700 thread `solar_polling_thread`
- 2893 thread `execute_trickle_pulse`
- 3202 thread `power_polling_thread`
- 3492 thread `dito_hourly_sync_daemon`
- 3852 thread `_bg_ssh_sync`
- 4642 thread `run_tts`
- 4720 thread `run_sfx_player`
- 4830 thread `run_siren_sequence`
- 4925 thread `run_fire_sequence`
- 4986 thread `hybrid_verify_and_trigger`
- 5917 thread `_printer_monitor_worker`
- 5918 thread `_elegoo_mqtt_worker`
- 6291 thread `_jw_stale_watchdog`
- 6381 thread `monitor_fan`
- 6393 thread `monitor_fan`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## cctv_alarm.py (557 lines)

**Other top-level functions**

- 48 `_parse_hhmm()`
- 57 `_valid_hhmm()`
- 68 `_normalize_methods()`
- 79 `is_time_in_window()`
- 87 `_effective_schedules()`
- 101 `get_active_methods()`
- 127 `is_armed_now()`
- 151 `format_announcement()`
- 158 `effective_camera_filter()`
- 167 `build_cache_phrases()`
- 188 `_normalize_schedules()`
- 215 `_normalize_config()`
- 534 `status_for_role()`


## cctv_clients.py (352 lines)

**Other top-level functions**

- 33 `sofia_hash()`
- 40 `classify_dvrip_event()`
- 53 `_local_tag()`
- 57 `_classify_onvif_item()`
- 70 `parse_onvif_events()`
- 123 `_parse_go2rtc_streams()`
- 143 `_fetch_go2rtc_creds_cached()`
- 163 `resolve_camera_creds()`
- 182 `_dvrip_send()`
- 187 `_dvrip_recv()`
- 206 `_dvrip_login()`
- 215 `run_dvrip_session()`
- 269 `_soap_envelope()`
- 292 `run_onvif_session()`


## generate_daily_codes.py (101 lines)

**Other top-level functions**

- 35 `generate_code()`
- 38 `update_home_mikrotik_via_ssh()`
- 64 `push_to_redtop()`
- 75 `main()`


## hotspot_sync.py (358 lines)

**Other top-level functions**

- 65 `run_ssh_commands()`
- 96 `normalize_mac()`
- 100 `get_user_identity()`
- 107 `merge_user_records()`
- 123 `get_api()`
- 130 `stage_fetch()`
- 185 `stage_consolidate()`
- 245 `stage_provision()`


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


## nas_backup_status.py (118 lines)

**Other top-level functions**

- 21 `_ssh()`
- 35 `upload_status()`
- 66 `_int()`
- 73 `backup_sizes()`
- 93 `upload_log()`
- 98 `run_upload_now()`
- 111 `opi_push_status()`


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


## sems_client.py (233 lines)


## sniff.py (24 lines)

**Other top-level functions**

- 6 `on_connect()`
- 9 `on_message()`


## sniff_elegoo.py (23 lines)

**Other top-level functions**

- 4 `on_connect()`
- 7 `on_message()`


## spotify_controls.py (93 lines)

**Other top-level functions**

- 13 `_player()`
- 18 `now_playing()`
- 39 `control()`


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


## spotify_hub.py (327 lines)

**Other top-level functions**

- 41 `normalize()`
- 51 `_items()`
- 56 `_track_match()`
- 62 `pick_match()`
- 85 `_clean_commands()`
- 106 `_direct_match()`
- 120 `load_settings()`
- 132 `save_settings()`
- 156 `_client()`
- 163 `authorize_url()`
- 170 `start_auth()`
- 180 `check_auth_state()`
- 185 `_save_token()`
- 196 `_token_request()`
- 203 `exchange_code()`
- 208 `is_connected()`
- 212 `access_token()`
- 226 `find_device()`
- 235 `_h()`
- 239 `_body()`
- 258 `_ensure_shuffle()`
- 273 `play()`


## spotify_idle.py (119 lines)

**Other top-level functions**

- 29 `_read()`
- 37 `_write()`
- 43 `arm()`
- 51 `_on_hub()`
- 57 `check()`
- 108 `_loop()`
- 117 `start()`

**Background threads started**

- 118 thread `_loop`


## test_hk_gw.py (32 lines)


## test_sems.py (22 lines)


## test_sems_live.py (65 lines)


## tts_engine.py (359 lines)

**Other top-level functions**

- 53 `resolve_voice()`
- 60 `resolve_rate()`
- 76 `split_segments()`
- 106 `_cache_path()`
- 111 `_prune_cache()`
- 130 `_write_atomic()`
- 138 `_edge_tts_bytes_async()`
- 149 `_run_edge_tts()`
- 160 `_run_gtts()`
- 169 `synthesize_mp3_bytes()`
- 207 `get_or_synthesize_file()`
- 247 `synthesize_to_file()`
- 254 `cache_status()`
- 267 `prewarm_sync()`
- 289 `prewarm_common_alerts()`
- 322 `prewarm_phrases_async()`

**Background threads started**

- 316 thread `_worker`
- 358 thread `_worker`


## tts_phrases.py (115 lines)

**Other top-level functions**

- 13 `_load_list()`
- 24 `_save_list()`
- 32 `phrase_audio_path()`
- 37 `list_phrases()`
- 51 `add_phrase()`
- 80 `get_phrase()`
- 89 `ensure_phrase_audio()`
- 100 `delete_phrase()`


## tuya_power.py (36 lines)

**Other top-level functions**

- 5 `tuya_on()`
- 10 `tuya_off()`
- 15 `tuya_set()`


## docker/patch_pwa.py (84 lines)


## py/make_backup.py (185 lines)

**Other top-level functions**

- 117 `main()`


## tests/test_cctv_alarm.py (343 lines)


## tests/test_spotify_controls.py (116 lines)

**Other top-level functions**

- 33 `run()`
- 42 `test_toggle_pauses_when_playing()`
- 47 `test_toggle_resumes_when_paused()`
- 52 `test_stop_pauses_and_rewinds()`
- 57 `test_next_previous()`
- 63 `test_volume_clamped()`
- 70 `test_nothing_playing()`
- 75 `test_unknown_action()`
- 79 `test_set_exact_volume()`
- 87 `test_now_playing()`
- 100 `test_shuffle_toggle()`
- 110 `test_shuffle_explicit_value()`


## tests/test_spotify_hub.py (314 lines)

**Other top-level functions**

- 9 `R()`
- 22 `test_normalize()`
- 27 `test_artist_exact()`
- 31 `test_track_suffix()`
- 38 `test_playlist_fallback_skips_nulls()`
- 43 `test_track_when_no_playlist()`
- 47 `test_nothing()`
- 51 `test_wake_not_connected_raises_wake_error()`
- 104 `env()`
- 126 `test_play_blank_query()`
- 131 `test_play_tuya_offline_continues()`
- 137 `test_play_waits_bt()`
- 142 `test_play_found_device_no_wake()`
- 150 `test_play_wakes_when_missing()`
- 156 `test_play_wake_fails()`
- 162 `test_play_not_connected()`
- 170 `test_play_no_results()`
- 175 `test_track_plays_uris()`
- 188 `test_tuya_on_single_retry()`
- 208 `test_play_no_hub_name()`
- 214 `test_bt_wait_capped()`
- 219 `test_not_connected_message_clean()`
- 227 `test_play_after_wake_uses_listed_device()`
- 240 `test_oauth_state_saved_server_side()`
- 253 `test_quick_commands_save_and_load()`
- 269 `test_play_direct_spotify_url_and_uri()`
- 288 `test_auto_shuffle_on_playlist_and_quick_button()`


## tests/test_spotify_idle.py (102 lines)

**Other top-level functions**

- 12 `setup()`
- 23 `test_not_armed_does_nothing()`
- 29 `test_playing_keeps_it_on()`
- 36 `test_waits_until_timeout()`
- 43 `test_idle_pauses_then_switches_off_once()`
- 53 `test_zero_minutes_means_never()`
- 64 `setup_on()`
- 70 `test_voice_start_on_hub_switches_speaker_on_once()`
- 78 `test_manual_off_while_playing_stays_off()`
- 87 `test_resume_after_pause_switches_on_again()`
- 95 `test_other_device_or_no_hub_name_leaves_plug()`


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


## tests/test_tts_engine.py (143 lines)


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `app.py` | 6397 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 557 |  |
| `cctv_clients.py` | 352 |  |
| `generate_daily_codes.py` | 101 |  |
| `hotspot_sync.py` | 358 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 88 |  |
| `make_system_backup.sh` | 90 |  |
| `nas_backup_status.py` | 118 |  |
| `net_monitor.py` | 106 |  |
| `patch_goodwe.py` | 23 |  |
| `patch_worker.py` | 1 |  |
| `probe_endpoints.py` | 55 |  |
| `run_with_env.sh` | 7 |  |
| `sems_client.py` | 233 |  |
| `sniff.py` | 24 |  |
| `sniff_elegoo.py` | 23 |  |
| `spotify_controls.py` | 93 |  |
| `spotify_desktop.py` | 152 |  |
| `spotify_hub.py` | 327 |  |
| `spotify_idle.py` | 119 |  |
| `test_hk_gw.py` | 32 |  |
| `test_sems.py` | 22 |  |
| `test_sems_live.py` | 65 |  |
| `tts_engine.py` | 359 |  |
| `tts_phrases.py` | 115 |  |
| `tuya_power.py` | 36 |  |
| `docker/get-docker.sh` | 817 |  |
| `docker/patch_pwa.py` | 84 |  |
| `py/make_backup.py` | 185 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 43 |  |
| `static/css/christmas.css` | 57 |  |
| `static/css/custom.css` | 265 |  |
| `static/css/home.css` | 416 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 103 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/theme.css` | 292 |  |
| `static/js/cctv-mse.js` | 284 |  |
| `static/js/cctv-player.js` | 347 |  |
| `static/js/cctv-preview.js` | 74 |  |
| `static/js/cctv_alarm.js` | 438 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/powerline.js` | 132 |  |
| `static/js/scripts.js` | 6223 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2332 | RM OPi Control Panel |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/test_cctv_alarm.py` | 343 |  |
| `tests/test_spotify_controls.py` | 116 |  |
| `tests/test_spotify_hub.py` | 314 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 143 |  |


## templates/index.html (2332 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 141 | `member-panel-tab` |
| 416 | `relay-control-tab` |
| 428 | `james-watt-tab` |
| 555 | `solar-tab` |
| 688 | `alerts-tab` |
| 866 | `tts-tab` |
| 1025 | `nas-tab` |
| 1217 | `cctv-tab` |
| 1326 | `printers-tab` |
| 1691 | `mikrotik-tab` |
| 1740 | `backup-tab` |
| 1750 | `unraid-tab` |
| 1767 | `settings-tab` |
| 1920 | `info-tab` |
| 1951 | `enroll-devices-tab` |
| 2026 | `wifi-codes-tab` |
| 2045 | `hotlines-tab` |

**Landmark comments**

- 39 <!-- PWA Settings -->
- 139 <!-- 1. MEMBER TAB -->
- 315 <!-- 2. SYSTEM RESOURCES TAB -->
- 319 <!-- 3. TUYA DEVICES TAB -->
- 332 <!-- 4. FAN SETTINGS TAB -->
- 335 <!-- 1. CPU FAN BOX -->
- 369 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 415 <!-- 5. MANUAL RELAY TAB -->
- 422 <!-- Empty container for JavaScript to populate safely -->
- 426 <!-- 6. JAMES WATT TAB -->
- 462 <!-- NEW: AUTO CHARGE SETTINGS -->
- 493 <!-- DISCHARGE CONTROL SECTION -->
- 553 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 592 <!-- Expanded 8-Card Detailed Telemetry -->
- 640 <!-- Chart Toggle Chips -->
- 674 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 686 <!-- 8. ALERTS TAB -->
- 692 <!-- Alert Toggles -->
- 773 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 792 <!-- Added Column Header -->
- 797 <!-- Dynamic schedule rows load here -->
- 813 <!-- NEW LED STATUS INDICATOR -->
- 860 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 864 <!-- 10. SPEAKER TAB -->
- 874 <!-- Hidden Native HTML5 Audio Player Element -->
- 877 <!-- Voice Selector (Multilingual English/Taglish + Filipino) -->
- 909 <!-- Dedicated TTS Tab Volume Control Slider -->
- 918 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 931 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 947 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 953 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 969 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 977 <!-- ADD SAVED PHRASE MODAL -->
- 1023 <!-- 11. NAS TAB -->
- 1049 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1215 <!-- 12. CCTV TAB -->
- 1325 <!-- 12.5 3D PRINTER CAM TAB -->
- 1339 <!-- Snapmaker U1 Card -->
- 1469 <!-- Elegoo Centauri Carbon 2 Card -->
- 1596 <!-- Recording Indicator Badge -->
- 1604 <!-- Live Stream Screen -->
- 1613 <!-- Action Controls with Auto-Stop Timer -->
- 1620 <!-- Live Timer Countdown Display -->
- 1626 <!-- Duration Inputs (Slicer + Offset) -->
- 1651 <!-- Saved Recordings & Timelapses Explorer -->
- 1687 <!-- 13. MIKROTIK TAB -->
- 1689 <!-- 13. MIKROTIK TAB -->
- 1694 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1704 <!-- Priority Scripts Box -->
- 1712 <!-- Other Scripts Box -->
- 1720 <!-- System Telemetry -->
- 1728 <!-- Backups Section -->
- 1737 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1748 <!-- 15. UNRAID TAB -->
- 1765 <!-- 16. SETTINGS TAB -->
- 1803 <!-- Spotify on the Nest Hub -->
- 1860 <!-- DITO Mobile Data Budget Config -->
- 1918 <!-- 17. ENERGY MONITOR TAB -->
- 1949 <!-- 18. ENROLL DEVICE TAB -->
- 1976 <!-- Primary Detected New IoT Devices Table -->
- 1996 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2025 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2044 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2095 <!-- VIEW 2: In-Page Detail View -->
- 2145 <!-- QR Code & Link Modal -->
- 2153 <!-- QR Code Container -->
- 2156 <!-- Action Buttons Row -->
- 2177 <!-- Clean App Setup Guide Modal -->
- 2187 <!-- Immich Setup Card -->
- 2209 <!-- Jellyfin Setup Card -->
- 2235 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2246 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 978 modal `tts-phrase-modal`
- 2126 modal `safety-modal`
- 2130 modal `modal-filename`
- 2146 modal `qr-modal`
- 2171 modal `modal-toast-msg`
- 2178 modal `instructions-modal`
- 2191 modal `modal-immich-store`
- 2213 modal `modal-jellyfin-store`


## static/js/cctv-mse.js (284 lines)

**Functions**

- 29 `getMediaSourceCtor()`
- 35 `extractStreamName()`
- 41 `buildSupportedCodecs()`
- 52 `buildWsUrl()`
- 58 `isSupported()`
- 65 `attach()`
- 85 `clearFirstTimer()`
- 89 `destroy()`
- 115 `fail()`
- 127 `mergeQueue()`
- 145 `maintainBuffer()`
- 162 `flush()`
- 183 `startWs()`


## static/js/cctv-player.js (347 lines)

**Functions**

- 16 `now()`
- 17 `cctvOpen()`
- 21 `useNative()`
- 23 `prepVideo()`
- 33 `armGestureUnlock()`
- 36 `unlock()`
- 52 `kickPlay()`
- 64 `buildOverlay()`
- 77 `show()`
- 91 `hide()`
- 97 `progress()`
- 106 `stopPreview()`
- 108 `teardown()`
- 130 `start()`
- 171 `attachHls()`
- 219 `retry()`
- 233 `bindVideo()`
- 263 `tick()`
- 291 `destroyTile()`
- 298 `pauseTile()`
- 310 `pauseAll()`
- 312 `pauseExcept()`
- 316 `resumeAll()`
- 331 `resumeGrid()`


## static/js/cctv-preview.js (74 lines)

**Functions**

- 12 `camIdFromUrl()`
- 17 `start()`
- 39 `next()`
- 61 `stop()`


## static/js/cctv_alarm.js (438 lines)

**Functions**

- 13 `esc()`
- 19 `setFeedback()`
- 26 `setStatusPill()`
- 34 `currentCameraOptions()`
- 50 `buildCamOptionsHtml()`
- 56 `syncScheduleCamLabels()`
- 64 `createScheduleRowEl()`
- 89 `updateEmptyScheduleNotice()`
- 104 `addCctvScheduleRow()`
- 113 `removeCctvScheduleRow()`
- 122 `isAdminUser()`
- 128 `syncAdminVisibility()`
- 151 `renderBar()`
- 187 `renderForm()`
- 264 `renderEvents()`
- 283 `apiJson()`
- 296 `fetchStatus()`
- 309 `setCctvAlarmMode()`
- 323 `saveCctvAlarmConfig()`
- 372 `testCctvAlarmChannel()`
- 390 `toggleCctvAlarmDrawer()`
- 403 `startCctvAlarmPolling()`
- 415 `stopCctvAlarmPolling()`


## static/js/christmas.js (158 lines)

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
- 127 `label()`


## static/js/motion.js (93 lines)

**Functions**

- 10 `tint()`
- 18 `ring()`
- 36 `num()`
- 38 `tick()`
- 51 `flash()`
- 74 `on()`


## static/js/nas_backup.js (180 lines)

**Functions**

- 13 `parseTime()`
- 19 `relTime()`
- 29 `setTime()`
- 36 `fmtBytes()`
- 44 `badgeFor()`
- 54 `el()`
- 61 `renderSizes()`
- 85 `renderPush()`
- 100 `render()`
- 123 `loadOneDriveBackupCard()`
- 136 `toggleOneDriveLog()`
- 158 `runOneDriveUploadNow()`


## static/js/nav.js (49 lines)

**Functions**

- 6 `links()`
- 11 `place()`
- 39 `schedule()`


## static/js/powerline.js (132 lines)

**Functions**

- 7 `syncLine()`
- 21 `tickClock()`
- 31 `num()`
- 39 `describeFlow()`
- 49 `syncLine1()`
- 97 `syncPower()`
- 114 `applyTheme()`


## static/js/scripts.js (6223 lines)

**Sections**

- 29 section: 1. AUTHENTICATION
- 31 section: List of all tabs in your system
- 183 section: 2. TABS LOGIC
- 224 section: 3. SYSTEM RESOURCES & VISIBILITY HELPERS
- 309 section: 4. FAN SETTINGS
- 474 section: 5. TUYA DEVICES
- 537 section: 6. RESTART
- 568 section: 7. RELAY CONTROL
- 632 section: 8. NAS CONTROL & HEALTH
- 839 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 1012 section: 10. BATTERY TIMERS
- 1053 section: 11. BACKUP MONITORING
- 1135 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1159 section: 13. UNRAID SCRIPTS
- 1224 section: 14. HDD SPIN STATUS LOGIC
- 1292 section: 15. JAMES WATT / BMS
- 2106 section: 17. CONSOLIDATED MASTER INIT
- 2109 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2472 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2605 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2692 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3427 section: UNIFIED GLANCE TELEMETRY WORKER
- 3906 section: 20. GOODWE SOLAR GRAPH
- 4606 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4852 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5322 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 5466 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5643 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5738 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 6017 section: URL Hash Tab Router & Refresh Persistence
- 6038 section: James Watt Ideal Diode Discharge Control
- 6159 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

**Functions**

- 2 `getLocalLANIP()`
- 62 `logout()`
- 93 `populateSettingsMenu()`
- 122 `saveAppSettings()`
- 176 `showControlPanel()`
- 185 `showTab()`
- 226 `isPanelActive()`
- 232 `isTabVisible()`
- 239 `loadScriptOnce()`
- 250 `ensureChartJs()`
- 251 `ensureQrCodeJs()`
- 255 `ensureHlsJs()`
- 262 `refreshSystemResources()`
- 275 `setTxt()`
- 300 `formatBytes()`
- 311 `loadFanSettings()`
- 324 `setCpuFanLed()`
- 332 `populateFanSettings()`
- 363 `fetchCpuTemp()`
- 397 `getTuyaDevices()`
- 410 `loadInvFanSettings()`
- 476 `runWizard()`
- 490 `loadDevices()`
- 527 `sendTuyaCommand()`
- 540 `restartOrangePi()`
- 547 `restartFlaskServer()`
- 570 `toggleRelay()`
- 583 `updateRelayIndicators()`
- 634 `sendNasCommand()`
- 663 `confirmNasAction()`
- 669 `updateNasStatus()`
- 715 `toggleSafetyMode()`
- 732 `updateServiceHealth()`
- 787 `toggleWorkMode()`
- 818 `fetchWorkModeStatus()`
- 847 `toggleMikrotikRouter()`
- 868 `updateMTInfo()`
- 880 `loadMikroTikScripts()`
- 927 `runMikroTikScript()`
- 947 `loadBackups()`
- 967 `openUploadModal()`
- 991 `closeModal()`
- 996 `executeUpload()`
- 1014 `saveTime()`
- 1022 `updateBattery()`
- 1055 `updateBackupStatus()`
- 1137 `triggerManualBackup()`
- 1161 `loadUnraidScripts()`
- 1195 `runUnraidScript()`
- 1226 `updateDiskStatus()`
- 1259 `wakeDisk()`
- 1280 `setDiskWakingUI()`
- 1298 `getChartConfig()`
- 1349 `loadBMSGraph()`
- 1388 `switchJwUi()`
- 1394 `saveJwConfig()`
- 1442 `jwAction()`
- 1450 `pollJw()`
- 1506 `sendTTS()`
- 1544 `parseRateNum()`
- 1550 `formatRateParam()`
- 1555 `updateRateLabel()`
- 1564 `syncRateSliders()`
- 1578 `changeTtsRate()`
- 1587 `syncVoiceDropdowns()`
- 1598 `changeTtsVoice()`
- 1607 `saveVoiceSetting()`
- 1643 `loadAlertCacheStatus()`
- 1666 `cacheAlertPhrasesNow()`
- 1709 `loadSavedTtsPhrases()`
- 1718 `renderSavedTtsPhrases()`
- 1762 `openAddPhraseModal()`
- 1781 `closeAddPhraseModal()`
- 1786 `saveNewTtsPhrase()`
- 1824 `playSavedTtsPhrase()`
- 1868 `deleteSavedTtsPhrase()`
- 1876 `adjustTtsTabVolume()`
- 1892 `dispatchTtsAnnouncement()`
- 1902 `toggleSfxOutputRoute()`
- 1932 `loadDynamicSoundboardButtons()`
- 1954 `renderSoundboardGrid()`
- 1981 `sendPhoneTTS()`
- 2046 `triggerSoundEffect()`
- 2091 `stopAllActiveAudio()`
- 2111 `_parseHashAndCam()`
- 2124 `getRequestedHashTab()`
- 2224 `initDashboardUI()`
- 2332 `runDashboardInitialization()`
- 2341 `scheduleIdlePrefetch()`
- 2342 `runPrefetch()`
- 2477 `loadDashWifiCodes()`
- 2499 `copyDashCode()`
- 2541 `copyModalLinkOnly()`
- 2551 `legacyCopyFallback()`
- 2565 `triggerWebShare()`
- 2578 `showModalToast()`
- 2593 `closeQrModal()`
- 2607 `saveNetworkConfig()`
- 2627 `loadNetworkSettings()`
- 2648 `populateTuyaSelector()`
- 2697 `addCctvMappingRow()`
- 2742 `prebuildTuyaDropdownCache()`
- 2843 `fireCctvOverlayAction()`
- 2855 `hydrateCctvOverlayButtons()`
- 2879 `fetchCctvMappings()`
- 2880 `hydrateCctvOnly()`
- 2990 `enterFullscreen()`
- 3051 `renderMemberTuyaGrid()`
- 3075 `toggleMemberTuya()`
- 3086 `launchApp()`
- 3128 `rescanPowerMeters()`
- 3138 `pollPowerData()`
- 3200 `loadPowerGraph()`
- 3317 `updatePldtIcmp()`
- 3355 `updateDitoTelemetry()`
- 3387 `loadDitoSettings()`
- 3402 `updateIspStatus()`
- 3429 `updateDashboardGlance()`
- 3513 `loadHotspotProfileStatus()`
- 3559 `toggleHotspotProfile()`
- 3586 `setEnrollButtonsUi()`
- 3606 `updateEnrollTimerDisplay()`
- 3621 `startLocalEnrollCountdown()`
- 3633 `stopLocalEnrollCountdown()`
- 3641 `toggleFilteredDevicesDrawer()`
- 3661 `syncEnrollmentStateFromRouter()`
- 3688 `startHotspotEnrollScan()`
- 3727 `stopHotspotEnrollScan()`
- 3755 `renderEnrollRow()`
- 3795 `pollHotspotEnrollCandidates()`
- 3843 `confirmHotspotEnroll()`
- 3912 `solarTimeTick()`
- 3917 `loadSolarGraph()`
- 4046 `toggleSolarDataset()`
- 4054 `applySolarPayloadToUI()`
- 4057 `setTxt()`
- 4133 `setSolarStatusBadges()`
- 4168 `updateSolarDashboard()`
- 4174 `setTxt()`
- 4256 `updateSolarLiveCards()`
- 4260 `loadAlertSettings()`
- 4306 `saveAlertSettings()`
- 4348 `testAlertAudio()`
- 4355 `addMuteScheduleRow()`
- 4389 `sendPtzCmd()`
- 4399 `initRelayGrid()`
- 4403 `renderRow()`
- 4433 `loadAutomatedCctvGrid()`
- 4464 `renderCctvFrames()`
- 4550 `launchICSeeApp()`
- 4588 `toggleCctvStreamQuality()`
- 4610 `destroyAllCctvStreams()`
- 4638 `parkCctvStreams()`
- 4644 `closeCctvModal()`
- 4657 `openCctvConsoleWithTimeout()`
- 4702 `setLoginState()`
- 4714 `handleGoogleAuthResponse()`
- 4765 `loadEarthquakeSettings()`
- 4791 `saveEarthquakeSettings()`
- 4808 `stopEarthquakeAlarm()`
- 4815 `testEarthquakeTrigger()`
- 4821 `testFireTrigger()`
- 4831 `pollEmergencyStatus()`
- 5090 `showHotlineDetails()`
- 5166 `backToHotlineCategories()`
- 5174 `confirmDial()`
- 5180 `triggerMenuNudge()`
- 5188 `setupMenuNudgeCancellation()`
- 5194 `killAnimation()`
- 5209 `setupSwipeTabNavigation()`
- 5219 `navigateTabs()`
- 5324 `copyModalUrl()`
- 5326 `finish()`
- 5343 `updateInstructionsButtonState()`
- 5354 `openInstructionsModal()`
- 5380 `closeInstructionsModal()`
- 5386 `submitTvQuickConnect()`
- 5425 `initSwipeHint()`
- 5447 `dismissSwipeHint()`
- 5471 `initCam3dTab()`
- 5496 `teardownCam3dTab()`
- 5509 `checkCam3dStatus()`
- 5557 `triggerCam3dTimelapse()`
- 5587 `renderVideoList()`
- 5613 `toggleSelectAllVideos()`
- 5617 `deleteSelectedVideos()`
- 5647 `initPrinterTelemetry()`
- 5654 `togglePrinterMonitoring()`
- 5668 `powerOffPrinter()`
- 5697 `powerOnPrinter()`
- 5740 `populatePrinterDropdownsFromCctvCache()`
- 5775 `fetchPrinterStatus()`
- 5943 `savePrinterRule()`
- 6019 `initHashTabRouter()`
- 6040 `updateJwDischargeBadge()`
- 6052 `initJwDischargeUI()`
- 6074 `saveJwDischargeConfig()`
- 6084 `jwDischargeAction()`
- 6120 `changeCctvStreamMode()`
- 6130 `forceAutoplayCctvIframe()`
- 6134 `kickVideo()`
- 6163 `togglePrinterCamera()`
- 6186 `pullFrame()`
- 6215 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`


## static/js/spotify_hub.js (270 lines)

**Functions**

- 6 `setStatus()`
- 13 `setCommandsDisabled()`
- 17 `renderSpotifyCommands()`
- 37 `loadSpotifyCommands()`
- 47 `spotifyPlay()`
- 83 `syncCmdsEmptyState()`
- 91 `addSpotifyCommandRow()`
- 127 `renderSettingsCommands()`
- 135 `collectSpotifyCommands()`
- 155 `loadSpotifySettings()`
- 189 `saveSpotifySettings()`
- 216 `startSpotifyWake()`
- 232 `finishSpotifyWake()`


## static/js/spotify_player.js (154 lines)

**Functions**

- 11 `recent()`
- 13 `setOpen()`
- 20 `status()`
- 22 `showPlaying()`
- 29 `showShuffle()`
- 42 `showVolume()`
- 52 `showNow()`
- 80 `refresh()`
- 94 `control()`
- 121 `onHome()`
- 123 `tick()`
- 126 `wake()`


## static/js/spotify_voice.js (60 lines)

**Functions**

- 6 `status()`
- 23 `setListening()`
- 28 `start()`


## tests/cctv_mse.test.js (49 lines)


## tests/christmas.test.js (22 lines)

