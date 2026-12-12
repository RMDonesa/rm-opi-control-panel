# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (6465 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 51-121 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 123-482 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 484-640 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 642-1196 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1198-1363 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1365-1890 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1892-2773 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2775-3010 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3012-3226 | 9. POWER MONITORING GLOBALS |
| 3228-3307 | 10. OTHERS |
| 3309-3344 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3346-4761 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4763-4854 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4856-5015 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5017-5029 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5031-5045 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5047-5167 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5169-5213 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5215-5309 | 14. JELLYFIN/immich login |
| 5311-5496 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5498-6160 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6162-6465 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 645 | `/` | GET | `home` |
| 654 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 663 | `/restart` | POST | `restart` |
| 686 | `/system_resources` | GET | `system_resources` |
| 696 | `/load_devices` | GET | `load_devices` |
| 705 | `/run_wizard` | GET | `run_wizard` |
| 723 | `/send_tuya_command` | POST | `send_tuya_command` |
| 741 | `/command` | GET | `handle_command` |
| 790 | `/toggle_relay` | POST | `relay_control` |
| 823 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 833 | `/control_relay` | GET | `control_relay` |
| 874 | `/relay_status` | GET | `relay_status` |
| 885 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 892 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 899 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 911 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 920 | `/get_fan_settings` | GET | `get_fan_settings` |
| 936 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 943 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 952 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 983 | `/battery_settings` | GET | `get_all_battery_settings` |
| 987 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1000 | `/login` | POST | `google_oauth_login` |
| 1043 | `/logout` | POST | `backend_logout` |
| 1065 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1088 | `/api/spotify/play` | POST | `spotify_play` |
| 1107 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1113 | `/api/spotify/control` | POST | `spotify_control` |
| 1126 | `/api/spotify/now` | GET | `spotify_now` |
| 1135 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1159 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1166 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1176 | `/spotify/login` | GET | `spotify_login` |
| 1185 | `/spotify/callback` | GET | `spotify_callback` |
| 1206 | `/nas/control` | POST | `nas_control` |
| 1232 | `/nas/health` | GET | `nas_health_check` |
| 1258 | `/nas_status` | GET | `nas_status` |
| 1267 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1298 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1317 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1346 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1352 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1359 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1368 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1413 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1523 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1535 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1643 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1669 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1697 | `/mikrotik_backups` | GET | `list_backups` |
| 1710 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1714 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1793 | `/rclone_status` | GET | `get_rclone_status` |
| 1805 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1818 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1829 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1837 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1853 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1873 | `/restart_flask` | POST | `restart_flask` |
| 2040 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 2047 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2062 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2141 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2171 | `/bms/history` | GET | `get_bms_history` |
| 2200 | `/jw/control` | POST | `jw_control` |
| 2220 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2252 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2266 | `/static/<path:filename>` | GET | `custom_static` |
| 2704 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2710 | `/solar/live` | GET | `get_solar_live_data` |
| 2714 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2816 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2825 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2865 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2881 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2929 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 2949 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 2958 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 2970 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 2980 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3000 | `/api/speak` | POST | `manual_speak` |
| 3207 | `/power/live` | GET | `power_live` |
| 3211 | `/power/rescan` | POST | `power_rescan` |
| 3216 | `/power/graph` | GET | `power_graph` |
| 3237 | `/api/isp_status` | GET | `update_isp` |
| 3299 | `/api/get_isp_status` | GET | `get_isp` |
| 3311 | `/api/glance` | GET | `get_dashboard_glance` |
| 3496 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3513 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3640 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3873 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3919 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3987 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3998 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4142 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4250 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4497 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4519 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4532 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4552 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4577 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4584 | `/api/alerts/test` | POST | `test_alert` |
| 4667 | `/api/phone_speak` | POST | `phone_speak` |
| 4695 | `/api/list_sfx` | GET | `list_sfx` |
| 4711 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4753 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4784 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4794 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4805 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4953 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5011 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5019 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5035 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5069 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5128 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5159 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5171 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5230 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5302 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5306 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5336 | `/api/camera/stream` | GET | `camera_stream` |
| 5340 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5379 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5437 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5476 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5482 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5975 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 5986 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6002 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6035 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6087 | `/api/printers/status` | GET | `api_printers_status` |
| 6127 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6138 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6164 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6202 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 6434 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 75 `_parse_pairs()`
- 86 `get_api()`
- 113 `cleanup_gpio()`
- 145 `_gzip_static_file()`
- 168 `add_cors_headers()`
- 219 `_cache_get()`
- 228 `_cache_set()`
- 234 `_cache_invalidate()`
- 257 `enforce_auth_session()`
- 270 `enforce_proxy_host_fallback()`
- 300 `load_inv_fan_settings()`
- 320 `save_inv_fan_settings()`
- 326 `monitor_inverter_fan()`
- 357 `trigger_inv_tuya_device()`
- 386 `load_fan_settings()`
- 417 `save_fan_settings()`
- 426 `monitor_fan()`
- 489 `get_nas_work_mode()`
- 498 `set_nas_work_mode()`
- 505 `get_cached_cpu_temp()`
- 512 `get_system_resources()`
- 543 `save_battery_settings()`
- 555 `load_battery_settings()`
- 572 `log_event()`
- 575 `start_charger()`
- 585 `stop_charger()`
- 591 `timer_thread()`
- 612 `wake_on_lan()`
- 628 `load_app_settings()`
- 637 `save_app_settings()`
- 1454 `get_hotspot_user_for_client()`
- 1508 `is_pldt_active()`
- 1737 `_legacy_sync_blocked()`
- 1747 `_scripts_needing_missing_mount()`
- 1770 `check_sync_log()`
- 1928 `_save_jw_settings()`
- 1940 `load_jw_config()`
- 1969 `jw_timer_thread()`
- 1990 `_jw_relay_on()`
- 1993 `_jw_mark_stopped()`
- 2002 `_jw_telemetry_fresh()`
- 2006 `_jw_apply_charge_control()`
- 2033 `_jw_periodic_charge_check()`
- 2311 `flush_solar_pending()`
- 2331 `solar_watchdog_thread()`
- 2345 `clean_pf_val()`
- 2353 `solar_polling_thread()`
- 2780 `load_cctv_mappings()`
- 2787 `save_cctv_mappings()`
- 2793 `execute_trickle_pulse()`
- 2812 `_cctv_signed_in()`
- 2907 `prewarm_cctv_tts_phrases()`
- 2914 `get_cctv_alarm_manager()`
- 3024 `scan_for_power_meters()`
- 3057 `power_polling_thread()`
- 3357 `load_dito_settings()`
- 3370 `save_dito_settings()`
- 3379 `get_dito_yearly_file()`
- 3384 `load_dito_history()`
- 3394 `append_dito_hourly_delta()`
- 3418 `get_dito_hw_bytes()`
- 3453 `sync_dito_usage_delta()`
- 3482 `dito_hourly_sync_daemon()`
- 3577 `dito_reminder_thread()`
- 3753 `_normalize_mac()`
- 3756 `_is_globally_unique_mac()`
- 3762 `_classify_iot_vendor()`
- 3773 `_ros_time_to_seconds()`
- 3785 `_save_enroll_disk_state()`
- 3801 `_load_enroll_disk_state()`
- 3818 `_sync_mt_enroll_globals()`
- 3856 `_read_mt_enroll_globals()`
- 4278 `_is_env_configured()`
- 4282 `send_pushover_notification()`
- 4303 `send_cctv_pushover()`
- 4306 `get_cctv_telegram_config()`
- 4311 `get_cctv_channel_status()`
- 4321 `fetch_cctv_snapshot()`
- 4367 `_shrink_snapshot_for_telegram()`
- 4389 `_tg_extract_migrated_id()`
- 4394 `send_telegram_notification()`
- 4469 `load_alert_settings()`
- 4590 `say()`
- 4771 `load_eq_settings()`
- 4780 `save_eq_settings()`
- 4874 `run_fire_sequence()`
- 4925 `smoke_alarm_local_thread()`
- 5051 `load_boarder_vouchers()`
- 5061 `save_boarder_vouchers()`
- 5324 `gen_tapo_stream()`
- 5355 `is_ffmpeg_running()`
- 5373 `scheduled_timelapse_stop()`
- 5547 `save_printer_settings()`
- 5558 `_fmt_duration_hms()`
- 5567 `_fmt_est_finish()`
- 5576 `_trigger_tuya_poweroff()`
- 5589 `_elegoo_mqtt_worker()`
- 5790 `_printer_monitor_worker()`
- 5951 `_obico_alert()`
- 6242 `_flush_ram_on_exit()`
- 6261 `_flush_jw_ram_on_exit()`
- 6270 `_sigterm_handler()`
- 6278 `_sync_jw_breaker_hardware_state()`
- 6308 `_seed_jw_from_log_and_start_watchdog()`
- 6367 `load_nas_lifepo4_shutdown()`
- 6386 `save_nas_lifepo4_shutdown()`
- 6391 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 583 thread `timer_thread`
- 681 thread `do_reboot`
- 809 thread `jw_timer_thread`
- 851 thread `jw_timer_thread`
- 1887 thread `do_exit`
- 2031 thread `jw_timer_thread`
- 2214 thread `jw_timer_thread`
- 2343 thread `solar_watchdog_thread`
- 2702 thread `solar_polling_thread`
- 2895 thread `execute_trickle_pulse`
- 3204 thread `power_polling_thread`
- 3494 thread `dito_hourly_sync_daemon`
- 3854 thread `_bg_ssh_sync`
- 4664 thread `run_tts`
- 4742 thread `run_sfx_player`
- 4852 thread `run_siren_sequence`
- 4947 thread `run_fire_sequence`
- 5008 thread `hybrid_verify_and_trigger`
- 5947 thread `_printer_monitor_worker`
- 5948 thread `_elegoo_mqtt_worker`
- 6359 thread `_jw_stale_watchdog`
- 6449 thread `monitor_fan`
- 6461 thread `monitor_fan`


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


## obico_power.py (179 lines)

**Other top-level functions**

- 28 `make_ssh()`
- 41 `make_http_ready()`

**Background threads started**

- 95 thread `self`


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


## tests/test_elegoo_mqtt.py (109 lines)

**Other top-level functions**

- 18 `_load_code()`
- 77 `run()`


## tests/test_obico_power.py (153 lines)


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
| `app.py` | 6465 |  |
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
| `obico_power.py` | 179 |  |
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
| `static/css/printers.css` | 253 |  |
| `static/css/theme.css` | 292 |  |
| `static/js/cctv-mse.js` | 284 |  |
| `static/js/cctv-player.js` | 347 |  |
| `static/js/cctv-preview.js` | 74 |  |
| `static/js/cctv_alarm.js` | 438 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/obico_power.js` | 77 |  |
| `static/js/powerline.js` | 132 |  |
| `static/js/scripts.js` | 6226 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2333 | RM OPi Control Panel |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/printers_tab.test.js` | 43 |  |
| `tests/test_cctv_alarm.py` | 343 |  |
| `tests/test_elegoo_mqtt.py` | 109 |  |
| `tests/test_obico_power.py` | 153 |  |
| `tests/test_solar_watchdog.py` | 98 |  |
| `tests/test_spotify_controls.py` | 116 |  |
| `tests/test_spotify_hub.py` | 314 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 143 |  |


## templates/index.html (2333 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 143 | `member-panel-tab` |
| 418 | `relay-control-tab` |
| 430 | `james-watt-tab` |
| 557 | `solar-tab` |
| 690 | `alerts-tab` |
| 868 | `tts-tab` |
| 1027 | `nas-tab` |
| 1219 | `cctv-tab` |
| 1328 | `printers-tab` |
| 1692 | `mikrotik-tab` |
| 1741 | `backup-tab` |
| 1751 | `unraid-tab` |
| 1768 | `settings-tab` |
| 1921 | `info-tab` |
| 1952 | `enroll-devices-tab` |
| 2027 | `wifi-codes-tab` |
| 2046 | `hotlines-tab` |

**Landmark comments**

- 41 <!-- PWA Settings -->
- 141 <!-- 1. MEMBER TAB -->
- 317 <!-- 2. SYSTEM RESOURCES TAB -->
- 321 <!-- 3. TUYA DEVICES TAB -->
- 334 <!-- 4. FAN SETTINGS TAB -->
- 337 <!-- 1. CPU FAN BOX -->
- 371 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 417 <!-- 5. MANUAL RELAY TAB -->
- 424 <!-- Empty container for JavaScript to populate safely -->
- 428 <!-- 6. JAMES WATT TAB -->
- 464 <!-- NEW: AUTO CHARGE SETTINGS -->
- 495 <!-- DISCHARGE CONTROL SECTION -->
- 555 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 594 <!-- Expanded 8-Card Detailed Telemetry -->
- 642 <!-- Chart Toggle Chips -->
- 676 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 688 <!-- 8. ALERTS TAB -->
- 694 <!-- Alert Toggles -->
- 775 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 794 <!-- Added Column Header -->
- 799 <!-- Dynamic schedule rows load here -->
- 815 <!-- NEW LED STATUS INDICATOR -->
- 862 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 866 <!-- 10. SPEAKER TAB -->
- 876 <!-- Hidden Native HTML5 Audio Player Element -->
- 879 <!-- Voice Selector (Multilingual English/Taglish + Filipino) -->
- 911 <!-- Dedicated TTS Tab Volume Control Slider -->
- 920 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 933 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 949 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 955 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 971 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 979 <!-- ADD SAVED PHRASE MODAL -->
- 1025 <!-- 11. NAS TAB -->
- 1051 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1217 <!-- 12. CCTV TAB -->
- 1327 <!-- 12.5 3D PRINTER CAM TAB -->
- 1338 <!-- Snapmaker U1 Card -->
- 1463 <!-- Elegoo Centauri Carbon 2 Card -->
- 1573 <!-- Tapo C100 Stream & Timelapse -->
- 1593 <!-- Recording Indicator Badge -->
- 1602 <!-- Live Stream Screen -->
- 1613 <!-- Action Controls with Auto-Stop Timer -->
- 1655 <!-- Saved Recordings & Timelapses Explorer -->
- 1688 <!-- 13. MIKROTIK TAB -->
- 1690 <!-- 13. MIKROTIK TAB -->
- 1695 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1705 <!-- Priority Scripts Box -->
- 1713 <!-- Other Scripts Box -->
- 1721 <!-- System Telemetry -->
- 1729 <!-- Backups Section -->
- 1738 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1749 <!-- 15. UNRAID TAB -->
- 1766 <!-- 16. SETTINGS TAB -->
- 1804 <!-- Spotify on the Nest Hub -->
- 1861 <!-- DITO Mobile Data Budget Config -->
- 1919 <!-- 17. ENERGY MONITOR TAB -->
- 1950 <!-- 18. ENROLL DEVICE TAB -->
- 1977 <!-- Primary Detected New IoT Devices Table -->
- 1997 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2026 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2045 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2096 <!-- VIEW 2: In-Page Detail View -->
- 2146 <!-- QR Code & Link Modal -->
- 2154 <!-- QR Code Container -->
- 2157 <!-- Action Buttons Row -->
- 2178 <!-- Clean App Setup Guide Modal -->
- 2188 <!-- Immich Setup Card -->
- 2210 <!-- Jellyfin Setup Card -->
- 2236 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2247 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 980 modal `tts-phrase-modal`
- 2127 modal `safety-modal`
- 2131 modal `modal-filename`
- 2147 modal `qr-modal`
- 2172 modal `modal-toast-msg`
- 2179 modal `instructions-modal`
- 2192 modal `modal-immich-store`
- 2214 modal `modal-jellyfin-store`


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


## static/js/obico_power.js (77 lines)

**Functions**

- 15 `detail()`
- 37 `set()`


## static/js/powerline.js (132 lines)

**Functions**

- 7 `syncLine()`
- 21 `tickClock()`
- 31 `num()`
- 39 `describeFlow()`
- 49 `syncLine1()`
- 97 `syncPower()`
- 114 `applyTheme()`


## static/js/scripts.js (6226 lines)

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
- 6020 section: URL Hash Tab Router & Refresh Persistence
- 6041 section: James Watt Ideal Diode Discharge Control
- 6162 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 5774 `fetchPrinterStatus()`
- 5946 `savePrinterRule()`
- 6022 `initHashTabRouter()`
- 6043 `updateJwDischargeBadge()`
- 6055 `initJwDischargeUI()`
- 6077 `saveJwDischargeConfig()`
- 6087 `jwDischargeAction()`
- 6123 `changeCctvStreamMode()`
- 6133 `forceAutoplayCctvIframe()`
- 6137 `kickVideo()`
- 6166 `togglePrinterCamera()`
- 6189 `pullFrame()`
- 6218 `switchElegooCamSource()`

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


## tests/printers_tab.test.js (43 lines)

**Functions**

- 11 `openPrintersTab()`

