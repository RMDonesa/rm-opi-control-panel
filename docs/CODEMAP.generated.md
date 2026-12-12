# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (6418 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 50-120 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 122-481 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 483-639 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 641-1195 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1197-1362 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1364-1889 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1891-2772 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2774-3009 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3011-3225 | 9. POWER MONITORING GLOBALS |
| 3227-3306 | 10. OTHERS |
| 3308-3343 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3345-4760 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4762-4853 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4855-5014 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5016-5028 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5030-5044 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5046-5166 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5168-5212 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5214-5308 | 14. JELLYFIN/immich login |
| 5310-5495 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5497-6113 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6115-6418 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 644 | `/` | GET | `home` |
| 653 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 662 | `/restart` | POST | `restart` |
| 685 | `/system_resources` | GET | `system_resources` |
| 695 | `/load_devices` | GET | `load_devices` |
| 704 | `/run_wizard` | GET | `run_wizard` |
| 722 | `/send_tuya_command` | POST | `send_tuya_command` |
| 740 | `/command` | GET | `handle_command` |
| 789 | `/toggle_relay` | POST | `relay_control` |
| 822 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 832 | `/control_relay` | GET | `control_relay` |
| 873 | `/relay_status` | GET | `relay_status` |
| 884 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 891 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 898 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 910 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 919 | `/get_fan_settings` | GET | `get_fan_settings` |
| 935 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 942 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 951 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 982 | `/battery_settings` | GET | `get_all_battery_settings` |
| 986 | `/battery_settings` | POST | `update_all_battery_settings` |
| 999 | `/login` | POST | `google_oauth_login` |
| 1042 | `/logout` | POST | `backend_logout` |
| 1064 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1087 | `/api/spotify/play` | POST | `spotify_play` |
| 1106 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1112 | `/api/spotify/control` | POST | `spotify_control` |
| 1125 | `/api/spotify/now` | GET | `spotify_now` |
| 1134 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1158 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1165 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1175 | `/spotify/login` | GET | `spotify_login` |
| 1184 | `/spotify/callback` | GET | `spotify_callback` |
| 1205 | `/nas/control` | POST | `nas_control` |
| 1231 | `/nas/health` | GET | `nas_health_check` |
| 1257 | `/nas_status` | GET | `nas_status` |
| 1266 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1297 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1316 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1345 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1351 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1358 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1367 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1412 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1522 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1534 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1642 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1668 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1696 | `/mikrotik_backups` | GET | `list_backups` |
| 1709 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1713 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1792 | `/rclone_status` | GET | `get_rclone_status` |
| 1804 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1817 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1828 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1836 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1852 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1872 | `/restart_flask` | POST | `restart_flask` |
| 2039 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 2046 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2061 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2140 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2170 | `/bms/history` | GET | `get_bms_history` |
| 2199 | `/jw/control` | POST | `jw_control` |
| 2219 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2251 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2265 | `/static/<path:filename>` | GET | `custom_static` |
| 2703 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2709 | `/solar/live` | GET | `get_solar_live_data` |
| 2713 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2815 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2824 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2864 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2880 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2928 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 2948 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 2957 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 2969 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 2979 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 2999 | `/api/speak` | POST | `manual_speak` |
| 3206 | `/power/live` | GET | `power_live` |
| 3210 | `/power/rescan` | POST | `power_rescan` |
| 3215 | `/power/graph` | GET | `power_graph` |
| 3236 | `/api/isp_status` | GET | `update_isp` |
| 3298 | `/api/get_isp_status` | GET | `get_isp` |
| 3310 | `/api/glance` | GET | `get_dashboard_glance` |
| 3495 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3512 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3639 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3872 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3918 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3986 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3997 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4141 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4249 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4496 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4518 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4531 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4551 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4576 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4583 | `/api/alerts/test` | POST | `test_alert` |
| 4666 | `/api/phone_speak` | POST | `phone_speak` |
| 4694 | `/api/list_sfx` | GET | `list_sfx` |
| 4710 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4752 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4783 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4793 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4804 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4952 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5010 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5018 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5034 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5068 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5127 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5158 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5170 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5229 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5301 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5305 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5335 | `/api/camera/stream` | GET | `camera_stream` |
| 5339 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5378 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5436 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5475 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5481 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5941 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5956 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5989 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6041 | `/api/printers/status` | GET | `api_printers_status` |
| 6080 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6091 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6117 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6155 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 6387 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 74 `_parse_pairs()`
- 85 `get_api()`
- 112 `cleanup_gpio()`
- 144 `_gzip_static_file()`
- 167 `add_cors_headers()`
- 218 `_cache_get()`
- 227 `_cache_set()`
- 233 `_cache_invalidate()`
- 256 `enforce_auth_session()`
- 269 `enforce_proxy_host_fallback()`
- 299 `load_inv_fan_settings()`
- 319 `save_inv_fan_settings()`
- 325 `monitor_inverter_fan()`
- 356 `trigger_inv_tuya_device()`
- 385 `load_fan_settings()`
- 416 `save_fan_settings()`
- 425 `monitor_fan()`
- 488 `get_nas_work_mode()`
- 497 `set_nas_work_mode()`
- 504 `get_cached_cpu_temp()`
- 511 `get_system_resources()`
- 542 `save_battery_settings()`
- 554 `load_battery_settings()`
- 571 `log_event()`
- 574 `start_charger()`
- 584 `stop_charger()`
- 590 `timer_thread()`
- 611 `wake_on_lan()`
- 627 `load_app_settings()`
- 636 `save_app_settings()`
- 1453 `get_hotspot_user_for_client()`
- 1507 `is_pldt_active()`
- 1736 `_legacy_sync_blocked()`
- 1746 `_scripts_needing_missing_mount()`
- 1769 `check_sync_log()`
- 1927 `_save_jw_settings()`
- 1939 `load_jw_config()`
- 1968 `jw_timer_thread()`
- 1989 `_jw_relay_on()`
- 1992 `_jw_mark_stopped()`
- 2001 `_jw_telemetry_fresh()`
- 2005 `_jw_apply_charge_control()`
- 2032 `_jw_periodic_charge_check()`
- 2310 `flush_solar_pending()`
- 2330 `solar_watchdog_thread()`
- 2344 `clean_pf_val()`
- 2352 `solar_polling_thread()`
- 2779 `load_cctv_mappings()`
- 2786 `save_cctv_mappings()`
- 2792 `execute_trickle_pulse()`
- 2811 `_cctv_signed_in()`
- 2906 `prewarm_cctv_tts_phrases()`
- 2913 `get_cctv_alarm_manager()`
- 3023 `scan_for_power_meters()`
- 3056 `power_polling_thread()`
- 3356 `load_dito_settings()`
- 3369 `save_dito_settings()`
- 3378 `get_dito_yearly_file()`
- 3383 `load_dito_history()`
- 3393 `append_dito_hourly_delta()`
- 3417 `get_dito_hw_bytes()`
- 3452 `sync_dito_usage_delta()`
- 3481 `dito_hourly_sync_daemon()`
- 3576 `dito_reminder_thread()`
- 3752 `_normalize_mac()`
- 3755 `_is_globally_unique_mac()`
- 3761 `_classify_iot_vendor()`
- 3772 `_ros_time_to_seconds()`
- 3784 `_save_enroll_disk_state()`
- 3800 `_load_enroll_disk_state()`
- 3817 `_sync_mt_enroll_globals()`
- 3855 `_read_mt_enroll_globals()`
- 4277 `_is_env_configured()`
- 4281 `send_pushover_notification()`
- 4302 `send_cctv_pushover()`
- 4305 `get_cctv_telegram_config()`
- 4310 `get_cctv_channel_status()`
- 4320 `fetch_cctv_snapshot()`
- 4366 `_shrink_snapshot_for_telegram()`
- 4388 `_tg_extract_migrated_id()`
- 4393 `send_telegram_notification()`
- 4468 `load_alert_settings()`
- 4589 `say()`
- 4770 `load_eq_settings()`
- 4779 `save_eq_settings()`
- 4873 `run_fire_sequence()`
- 4924 `smoke_alarm_local_thread()`
- 5050 `load_boarder_vouchers()`
- 5060 `save_boarder_vouchers()`
- 5323 `gen_tapo_stream()`
- 5354 `is_ffmpeg_running()`
- 5372 `scheduled_timelapse_stop()`
- 5546 `save_printer_settings()`
- 5557 `_fmt_duration_hms()`
- 5566 `_fmt_est_finish()`
- 5575 `_trigger_tuya_poweroff()`
- 5588 `_elegoo_mqtt_worker()`
- 5781 `_printer_monitor_worker()`
- 6195 `_flush_ram_on_exit()`
- 6214 `_flush_jw_ram_on_exit()`
- 6223 `_sigterm_handler()`
- 6231 `_sync_jw_breaker_hardware_state()`
- 6261 `_seed_jw_from_log_and_start_watchdog()`
- 6320 `load_nas_lifepo4_shutdown()`
- 6339 `save_nas_lifepo4_shutdown()`
- 6344 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 582 thread `timer_thread`
- 680 thread `do_reboot`
- 808 thread `jw_timer_thread`
- 850 thread `jw_timer_thread`
- 1886 thread `do_exit`
- 2030 thread `jw_timer_thread`
- 2213 thread `jw_timer_thread`
- 2342 thread `solar_watchdog_thread`
- 2701 thread `solar_polling_thread`
- 2894 thread `execute_trickle_pulse`
- 3203 thread `power_polling_thread`
- 3493 thread `dito_hourly_sync_daemon`
- 3853 thread `_bg_ssh_sync`
- 4663 thread `run_tts`
- 4741 thread `run_sfx_player`
- 4851 thread `run_siren_sequence`
- 4946 thread `run_fire_sequence`
- 5007 thread `hybrid_verify_and_trigger`
- 5938 thread `_printer_monitor_worker`
- 5939 thread `_elegoo_mqtt_worker`
- 6312 thread `_jw_stale_watchdog`
- 6402 thread `monitor_fan`
- 6414 thread `monitor_fan`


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


## tests/test_solar_watchdog.py (98 lines)

**Other top-level functions**

- 18 `_load_code()`
- 46 `run()`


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
| `app.py` | 6418 |  |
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
| `static/css/printers.css` | 230 |  |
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
| `templates/index.html` | 2320 | RM OPi Control Panel |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/test_cctv_alarm.py` | 343 |  |
| `tests/test_solar_watchdog.py` | 98 |  |
| `tests/test_spotify_controls.py` | 116 |  |
| `tests/test_spotify_hub.py` | 314 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 143 |  |


## templates/index.html (2320 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 142 | `member-panel-tab` |
| 417 | `relay-control-tab` |
| 429 | `james-watt-tab` |
| 556 | `solar-tab` |
| 689 | `alerts-tab` |
| 867 | `tts-tab` |
| 1026 | `nas-tab` |
| 1218 | `cctv-tab` |
| 1327 | `printers-tab` |
| 1679 | `mikrotik-tab` |
| 1728 | `backup-tab` |
| 1738 | `unraid-tab` |
| 1755 | `settings-tab` |
| 1908 | `info-tab` |
| 1939 | `enroll-devices-tab` |
| 2014 | `wifi-codes-tab` |
| 2033 | `hotlines-tab` |

**Landmark comments**

- 40 <!-- PWA Settings -->
- 140 <!-- 1. MEMBER TAB -->
- 316 <!-- 2. SYSTEM RESOURCES TAB -->
- 320 <!-- 3. TUYA DEVICES TAB -->
- 333 <!-- 4. FAN SETTINGS TAB -->
- 336 <!-- 1. CPU FAN BOX -->
- 370 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 416 <!-- 5. MANUAL RELAY TAB -->
- 423 <!-- Empty container for JavaScript to populate safely -->
- 427 <!-- 6. JAMES WATT TAB -->
- 463 <!-- NEW: AUTO CHARGE SETTINGS -->
- 494 <!-- DISCHARGE CONTROL SECTION -->
- 554 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 593 <!-- Expanded 8-Card Detailed Telemetry -->
- 641 <!-- Chart Toggle Chips -->
- 675 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 687 <!-- 8. ALERTS TAB -->
- 693 <!-- Alert Toggles -->
- 774 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 793 <!-- Added Column Header -->
- 798 <!-- Dynamic schedule rows load here -->
- 814 <!-- NEW LED STATUS INDICATOR -->
- 861 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 865 <!-- 10. SPEAKER TAB -->
- 875 <!-- Hidden Native HTML5 Audio Player Element -->
- 878 <!-- Voice Selector (Multilingual English/Taglish + Filipino) -->
- 910 <!-- Dedicated TTS Tab Volume Control Slider -->
- 919 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 932 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 948 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 954 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 970 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 978 <!-- ADD SAVED PHRASE MODAL -->
- 1024 <!-- 11. NAS TAB -->
- 1050 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1216 <!-- 12. CCTV TAB -->
- 1326 <!-- 12.5 3D PRINTER CAM TAB -->
- 1337 <!-- Snapmaker U1 Card -->
- 1462 <!-- Elegoo Centauri Carbon 2 Card -->
- 1572 <!-- Tapo C100 Stream & Timelapse -->
- 1580 <!-- Recording Indicator Badge -->
- 1589 <!-- Live Stream Screen -->
- 1600 <!-- Action Controls with Auto-Stop Timer -->
- 1642 <!-- Saved Recordings & Timelapses Explorer -->
- 1675 <!-- 13. MIKROTIK TAB -->
- 1677 <!-- 13. MIKROTIK TAB -->
- 1682 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1692 <!-- Priority Scripts Box -->
- 1700 <!-- Other Scripts Box -->
- 1708 <!-- System Telemetry -->
- 1716 <!-- Backups Section -->
- 1725 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1736 <!-- 15. UNRAID TAB -->
- 1753 <!-- 16. SETTINGS TAB -->
- 1791 <!-- Spotify on the Nest Hub -->
- 1848 <!-- DITO Mobile Data Budget Config -->
- 1906 <!-- 17. ENERGY MONITOR TAB -->
- 1937 <!-- 18. ENROLL DEVICE TAB -->
- 1964 <!-- Primary Detected New IoT Devices Table -->
- 1984 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2013 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2032 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2083 <!-- VIEW 2: In-Page Detail View -->
- 2133 <!-- QR Code & Link Modal -->
- 2141 <!-- QR Code Container -->
- 2144 <!-- Action Buttons Row -->
- 2165 <!-- Clean App Setup Guide Modal -->
- 2175 <!-- Immich Setup Card -->
- 2197 <!-- Jellyfin Setup Card -->
- 2223 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2234 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 979 modal `tts-phrase-modal`
- 2114 modal `safety-modal`
- 2118 modal `modal-filename`
- 2134 modal `qr-modal`
- 2159 modal `modal-toast-msg`
- 2166 modal `instructions-modal`
- 2179 modal `modal-immich-store`
- 2201 modal `modal-jellyfin-store`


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

