# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## access_control.py (271 lines)

**Other top-level functions**

- 141 `level_for()`
- 148 `same_origin()`
- 159 `_token_ok()`
- 169 `_grace_group()`
- 177 `_home_page_origin()`
- 189 `_log_grace()`
- 197 `_deny()`
- 201 `_check_device()`
- 222 `check_access()`
- 242 `add_security_headers()`
- 268 `init_app()`


## alert_routes.py (221 lines)

**Other top-level functions**

- 165 `_run_all()`
- 175 `setup()`
- 183 `_admin_only()`
- 189 `alert_routes()`
- 202 `alert_routes_test()`

**Background threads started**

- 160 thread `_run_all`


## app.py (6658 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 69-139 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 141-501 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 503-659 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 661-1244 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1246-1424 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1426-1951 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1953-2932 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2934-3193 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3195-3410 | 9. POWER MONITORING GLOBALS |
| 3412-3496 | 10. OTHERS |
| 3498-3541 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3543-4914 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4916-5013 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 5015-5182 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5184-5196 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5198-5212 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5214-5336 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5338-5382 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5384-5481 | 14. JELLYFIN/immich login |
| 5483-5668 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5670-6353 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6355-6658 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 664 | `/robots.txt` | GET | `robots_txt` |
| 671 | `/` | GET | `home` |
| 680 | `/tv` | GET | `tv_page` |
| 689 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 698 | `/restart` | POST | `restart` |
| 721 | `/system_resources` | GET | `system_resources` |
| 731 | `/load_devices` | GET | `load_devices` |
| 740 | `/run_wizard` | POST | `run_wizard` |
| 759 | `/send_tuya_command` | POST | `send_tuya_command` |
| 779 | `/command` | GET,POST | `handle_command` |
| 834 | `/toggle_relay` | POST | `relay_control` |
| 868 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 878 | `/control_relay` | POST | `control_relay` |
| 920 | `/relay_status` | GET | `relay_status` |
| 931 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 938 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 945 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 957 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 966 | `/get_fan_settings` | GET | `get_fan_settings` |
| 982 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 989 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 998 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 1029 | `/battery_settings` | GET | `get_all_battery_settings` |
| 1033 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1046 | `/login` | POST | `google_oauth_login` |
| 1089 | `/logout` | POST | `backend_logout` |
| 1111 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1136 | `/api/spotify/play` | POST | `spotify_play` |
| 1155 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1161 | `/api/spotify/control` | POST | `spotify_control` |
| 1174 | `/api/spotify/now` | GET | `spotify_now` |
| 1183 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1207 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1214 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1224 | `/spotify/login` | GET | `spotify_login` |
| 1233 | `/spotify/callback` | GET | `spotify_callback` |
| 1254 | `/nas/control` | POST | `nas_control` |
| 1280 | `/nas/health` | GET | `nas_health_check` |
| 1306 | `/nas_status` | GET | `nas_status` |
| 1319 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1351 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1372 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1401 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1407 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1414 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1429 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1474 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1584 | `/api/stamp_lan_ip` | POST | `api_stamp_lan_ip` |
| 1596 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1704 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1730 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1758 | `/mikrotik_backups` | GET | `list_backups` |
| 1771 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1775 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1854 | `/rclone_status` | GET | `get_rclone_status` |
| 1866 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1879 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1890 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1898 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1914 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1934 | `/restart_flask` | POST | `restart_flask` |
| 2119 | `/jw/flush` | POST | `jw_flush_ram` |
| 2124 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2139 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2218 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2248 | `/bms/history` | GET | `get_bms_history` |
| 2277 | `/jw/control` | POST | `jw_control` |
| 2300 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2332 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2354 | `/static/<path:filename>` | GET | `custom_static` |
| 2863 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2869 | `/solar/live` | GET | `get_solar_live_data` |
| 2873 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2975 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2984 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 3024 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 3040 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 3112 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 3132 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 3141 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 3153 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 3163 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3183 | `/api/speak` | POST | `manual_speak` |
| 3390 | `/power/live` | GET | `power_live` |
| 3395 | `/power/rescan` | POST | `power_rescan` |
| 3400 | `/power/graph` | GET | `power_graph` |
| 3421 | `/api/isp_status` | GET,POST | `update_isp` |
| 3488 | `/api/get_isp_status` | GET | `get_isp` |
| 3500 | `/api/glance` | GET | `get_dashboard_glance` |
| 3693 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3710 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3837 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 4070 | `/api/hotspot/status` | GET | `hotspot_status` |
| 4116 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 4184 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 4195 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4339 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4385 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4645 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4668 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4681 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4703 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4728 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4737 | `/api/alerts/test` | POST | `test_alert` |
| 4820 | `/api/phone_speak` | POST | `phone_speak` |
| 4848 | `/api/list_sfx` | GET | `list_sfx` |
| 4864 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4906 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4938 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4948 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4960 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 5144 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5178 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5186 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5202 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5236 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5297 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5328 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5340 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5399 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5474 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5478 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5508 | `/api/camera/stream` | GET | `camera_stream` |
| 5512 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5551 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5609 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5648 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5654 | `/api/camera/delete` | POST | `delete_3drecords` |
| 6148 | `/api/printer_videos/status` | GET | `api_printer_videos_status` |
| 6154 | `/api/printer_videos/sync` | POST | `api_printer_videos_sync` |
| 6159 | `/api/printer_videos/delete` | POST | `api_printer_videos_delete` |
| 6168 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 6179 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6195 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6228 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6280 | `/api/printers/status` | GET | `api_printers_status` |
| 6320 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6331 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6357 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6395 | `/api/mikrotik/init_globals` | GET,POST | `api_mikrotik_init_globals` |
| 6626 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 93 `_parse_pairs()`
- 104 `get_api()`
- 131 `cleanup_gpio()`
- 163 `_gzip_static_file()`
- 186 `compress_response()`
- 234 `_cache_get()`
- 243 `_cache_set()`
- 249 `_cache_invalidate()`
- 272 `enforce_auth_session()`
- 289 `enforce_proxy_host_fallback()`
- 319 `load_inv_fan_settings()`
- 339 `save_inv_fan_settings()`
- 345 `monitor_inverter_fan()`
- 376 `trigger_inv_tuya_device()`
- 405 `load_fan_settings()`
- 436 `save_fan_settings()`
- 445 `monitor_fan()`
- 508 `get_nas_work_mode()`
- 517 `set_nas_work_mode()`
- 524 `get_cached_cpu_temp()`
- 531 `get_system_resources()`
- 562 `save_battery_settings()`
- 574 `load_battery_settings()`
- 591 `log_event()`
- 594 `start_charger()`
- 604 `stop_charger()`
- 610 `timer_thread()`
- 631 `wake_on_lan()`
- 647 `load_app_settings()`
- 656 `save_app_settings()`
- 1515 `get_hotspot_user_for_client()`
- 1569 `is_pldt_active()`
- 1798 `_legacy_sync_blocked()`
- 1808 `_scripts_needing_missing_mount()`
- 1831 `check_sync_log()`
- 1989 `_save_jw_settings()`
- 2001 `load_jw_config()`
- 2030 `jw_timer_thread()`
- 2051 `_jw_relay_on()`
- 2054 `_jw_mark_stopped()`
- 2067 `_jw_event()`
- 2082 `_jw_telemetry_fresh()`
- 2086 `_jw_apply_charge_control()`
- 2112 `_jw_periodic_charge_check()`
- 2399 `flush_solar_pending()`
- 2420 `solar_watchdog_thread()`
- 2464 `solar_notice()`
- 2469 `temperature_push()`
- 2473 `_solar_alarm_channels()`
- 2488 `clean_pf_val()`
- 2498 `should_alert_solar_insufficient()`
- 2503 `solar_polling_thread()`
- 2939 `load_cctv_mappings()`
- 2946 `save_cctv_mappings()`
- 2952 `execute_trickle_pulse()`
- 2971 `_cctv_signed_in()`
- 3064 `_cctv_clip_telegram()`
- 3076 `_cctv_emergency_telegram()`
- 3088 `prewarm_cctv_tts_phrases()`
- 3095 `get_cctv_alarm_manager()`
- 3207 `scan_for_power_meters()`
- 3240 `power_polling_thread()`
- 3554 `load_dito_settings()`
- 3567 `save_dito_settings()`
- 3576 `get_dito_yearly_file()`
- 3581 `load_dito_history()`
- 3591 `append_dito_hourly_delta()`
- 3615 `get_dito_hw_bytes()`
- 3650 `sync_dito_usage_delta()`
- 3679 `dito_hourly_sync_daemon()`
- 3774 `dito_reminder_thread()`
- 3950 `_normalize_mac()`
- 3953 `_is_globally_unique_mac()`
- 3959 `_classify_iot_vendor()`
- 3970 `_ros_time_to_seconds()`
- 3982 `_save_enroll_disk_state()`
- 3998 `_load_enroll_disk_state()`
- 4015 `_sync_mt_enroll_globals()`
- 4053 `_read_mt_enroll_globals()`
- 4413 `_is_env_configured()`
- 4417 `send_pushover_notification()`
- 4438 `send_cctv_pushover()`
- 4441 `get_cctv_telegram_config()`
- 4446 `get_cctv_channel_status()`
- 4457 `fetch_cctv_snapshot()`
- 4503 `_shrink_snapshot_for_telegram()`
- 4525 `_tg_extract_migrated_id()`
- 4530 `send_ntfy_cctv()`
- 4540 `send_telegram_notification()`
- 4617 `load_alert_settings()`
- 4743 `say()`
- 4925 `load_eq_settings()`
- 4934 `save_eq_settings()`
- 5033 `run_fire_sequence()`
- 5086 `smoke_alarm_local_thread()`
- 5114 `smoke_alert_is_real()`
- 5218 `load_boarder_vouchers()`
- 5228 `save_boarder_vouchers()`
- 5496 `gen_tapo_stream()`
- 5527 `is_ffmpeg_running()`
- 5545 `scheduled_timelapse_stop()`
- 5719 `save_printer_settings()`
- 5730 `_fmt_duration_hms()`
- 5739 `_fmt_est_finish()`
- 5748 `_trigger_tuya_poweroff()`
- 5761 `_elegoo_mqtt_worker()`
- 5967 `_printer_monitor_worker()`
- 6128 `_obico_alert()`
- 6435 `_flush_ram_on_exit()`
- 6454 `_flush_jw_ram_on_exit()`
- 6463 `_sigterm_handler()`
- 6471 `_sync_jw_breaker_hardware_state()`
- 6501 `_seed_jw_from_log_and_start_watchdog()`
- 6559 `load_nas_lifepo4_shutdown()`
- 6578 `save_nas_lifepo4_shutdown()`
- 6583 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 602 thread `timer_thread`
- 716 thread `do_reboot`
- 854 thread `jw_timer_thread`
- 897 thread `jw_timer_thread`
- 1948 thread `do_exit`
- 2110 thread `jw_timer_thread`
- 2293 thread `jw_timer_thread`
- 2432 thread `solar_watchdog_thread`
- 2861 thread `solar_polling_thread`
- 3054 thread `execute_trickle_pulse`
- 3387 thread `power_polling_thread`
- 3691 thread `dito_hourly_sync_daemon`
- 4051 thread `_bg_ssh_sync`
- 4817 thread `run_tts`
- 4895 thread `run_sfx_player`
- 5008 thread `run_siren_sequence`
- 5108 thread `run_fire_sequence`
- 5152 thread `lambda`
- 5175 thread `hybrid_verify_and_trigger`
- 6124 thread `_printer_monitor_worker`
- 6125 thread `_elegoo_mqtt_worker`
- 6551 thread `_jw_stale_watchdog`
- 6641 thread `monitor_fan`
- 6654 thread `monitor_fan`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## cctv_alarm.py (578 lines)

**Other top-level functions**

- 49 `_parse_hhmm()`
- 58 `_valid_hhmm()`
- 69 `_normalize_methods()`
- 80 `is_time_in_window()`
- 88 `_effective_schedules()`
- 102 `get_active_methods()`
- 128 `is_armed_now()`
- 152 `format_announcement()`
- 159 `effective_camera_filter()`
- 168 `build_cache_phrases()`
- 189 `_normalize_schedules()`
- 216 `_normalize_config()`
- 555 `status_for_role()`


## cctv_audio.py (205 lines)

**Other top-level functions**

- 42 `_member()`
- 46 `stream_names()`
- 61 `caps_for()`
- 66 `api_caps()`
- 72 `_known()`
- 76 `_listen_adjusted()`
- 102 `api_listen()`
- 134 `_clean_clips()`
- 143 `play_on_camera()`
- 152 `api_talk()`
- 185 `api_clip()`
- 200 `setup()`


## cctv_audio_levels.py (131 lines)

**Other top-level functions**

- 26 `_valid()`
- 31 `_load()`
- 40 `_save()`
- 48 `level()`
- 52 `_ffmpeg()`
- 57 `_filter()`
- 61 `open_listen()`
- 71 `close_listen()`
- 78 `adjust_clip()`
- 96 `api_levels()`
- 125 `setup()`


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


## cctv_clip.py (181 lines)

**Other top-level functions**

- 34 `_env_flag()`
- 41 `_env_seconds()`
- 49 `build_ssh_command()`
- 61 `nas_ssh_argv()`
- 78 `clip_link_suffix()`
- 88 `_one_line()`
- 92 `telegram_stdin()`
- 97 `_default_runner()`

**Background threads started**

- 150 thread `self`


## cctv_emergency.py (199 lines)

**Other top-level functions**

- 39 `_env_cams()`
- 45 `build_command()`
- 68 `caption_for()`
- 73 `_default_runner()`

**Background threads started**

- 113 thread `self`


## cctv_ptz.py (225 lines)

**Other top-level functions**

- 49 `_cam_lock()`
- 54 `_dvrip_param()`
- 63 `dvrip_session()`
- 97 `nudge_dvrip()`
- 109 `_onvif_post()`
- 117 `nudge_onvif()`
- 132 `_tapo_has_ptz()`
- 144 `has_ptz()`
- 160 `nudge()`
- 174 `api_cctv_ptz()`
- 211 `api_cctv_ptz_cams()`
- 221 `setup()`


## cctv_ptz_home.py (219 lines)

**Other top-level functions**

- 37 `_load()`
- 46 `_write_json()`
- 54 `_save()`
- 59 `_settings_path()`
- 64 `_valid_minutes()`
- 71 `_load_idle_min()`
- 79 `idle_minutes()`
- 83 `idle_secs()`
- 87 `note_move()`
- 92 `home_ids()`
- 96 `run_preset()`
- 109 `tick()`
- 132 `_loop()`
- 142 `api_cctv_ptz_home()`
- 184 `api_cctv_ptz_settings()`
- 203 `setup()`

**Background threads started**

- 218 thread `_loop`


## generate_daily_codes.py (102 lines)

**Other top-level functions**

- 35 `generate_code()`
- 38 `update_home_mikrotik_via_ssh()`
- 64 `push_to_redtop()`
- 76 `main()`


## goodwe_local.py (210 lines)

**Other top-level functions**

- 33 `crc16()`
- 42 `build_request()`
- 47 `payload()`
- 57 `battery_watts()`
- 62 `status_text()`
- 67 `parse()`
- 104 `discover()`


## hotspot_enroll.py (100 lines)

**Other top-level functions**

- 18 `norm_mac()`
- 22 `run()`
- 27 `used_ips()`
- 39 `pick_ip()`
- 50 `_leases_of()`
- 54 `_save_lease()`
- 71 `_save_binding()`
- 83 `enroll_device()`


## hotspot_sync.py (359 lines)

**Other top-level functions**

- 65 `run_ssh_commands()`
- 96 `normalize_mac()`
- 100 `get_user_identity()`
- 107 `merge_user_records()`
- 123 `get_api()`
- 130 `stage_fetch()`
- 185 `stage_consolidate()`
- 246 `stage_provision()`


## hub_wake.py (123 lines)

**Other top-level functions**

- 26 `device_auth()`
- 73 `wake_hub()`


## jw_charge.py (98 lines)

**Other top-level functions**

- 30 `parse_hhmm()`
- 40 `in_window()`
- 47 `_num()`
- 54 `is_locked_today()`
- 60 `window_open()`
- 69 `decide()`


## movies_gate.py (86 lines)

**Other top-level functions**

- 31 `safe_next()`
- 40 `setup()`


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


## ntfy_alerts.py (183 lines)

**Other top-level functions**

- 149 `setup()`
- 157 `_admin_only()`
- 163 `ntfy_settings()`
- 176 `ntfy_test()`

**Background threads started**

- 119 thread `self`
- 138 thread `run`


## obico_power.py (179 lines)

**Other top-level functions**

- 28 `make_ssh()`
- 41 `make_http_ready()`

**Background threads started**

- 95 thread `self`


## patch_goodwe.py (23 lines)


## patch_worker.py (1 lines)


## printer_video_sources.py (152 lines)

**Other top-level functions**

- 31 `safe_part()`
- 38 `snapmaker_name()`
- 48 `elegoo_name()`
- 57 `_http_json()`
- 63 `snapmaker_items()`
- 85 `elegoo_items()`
- 101 `elegoo_history()`


## printer_videos.py (198 lines)

**Other top-level functions**

- 37 `_flag()`
- 42 `_run()`
- 48 `_http_delete()`

**Background threads started**

- 197 thread `loop`


## probe_endpoints.py (55 lines)


## safe_fields.py (68 lines)

**Other top-level functions**

- 9 `without_keys()`
- 15 `with_saved_keys()`
- 24 `settings_without_keys()`
- 31 `member_may_switch()`
- 39 `network_for_browser()`
- 45 `network_to_save()`
- 52 `voucher_text()`
- 60 `file_inside()`


## sems_client.py (264 lines)

**Other top-level functions**

- 10 `energy_kwh()`


## sniff.py (24 lines)

**Other top-level functions**

- 6 `on_connect()`
- 9 `on_message()`


## sniff_elegoo.py (23 lines)

**Other top-level functions**

- 4 `on_connect()`
- 7 `on_message()`


## solar_advisor.py (161 lines)

**Other top-level functions**

- 17 `percentile()`
- 22 `_clear()`
- 27 `_shift()`
- 31 `after_cleaning()`
- 35 `baseline()`
- 49 `cleaning_effects()`
- 62 `_cat()`
- 66 `string_check()`
- 84 `_hardware()`
- 119 `ageing_check()`
- 129 `build_health()`


## solar_alarms.py (191 lines)

**Other top-level functions**

- 61 `active_alarms()`
- 80 `is_warning()`
- 85 `kind()`
- 90 `describe()`
- 95 `_clock()`
- 99 `_ended()`
- 167 `send_all()`
- 186 `background_alert()`

**Background threads started**

- 189 thread `lambda`


## solar_daily.py (89 lines)

**Other top-level functions**

- 15 `_present()`
- 19 `energy_kwh()`
- 28 `clear_index()`
- 47 `_shares()`
- 54 `_outside()`
- 58 `summarise_day()`


## solar_health.py (217 lines)

**Other top-level functions**

- 27 `setup()`
- 44 `flush()`
- 50 `get_store()`
- 55 `_poll_loop()`
- 69 `_upkeep_loop()`
- 99 `_signed_in()`
- 103 `_forecast_kwh()`
- 111 `solar_health()`
- 131 `solar_alarm_list()`
- 143 `solar_alarm_test()`
- 160 `solar_trend()`
- 178 `_trend_row()`
- 191 `solar_cleanings()`
- 211 `delete_solar_cleaning()`

**Background threads started**

- 39 thread `_poll_loop`
- 40 thread `_upkeep_loop`


## solar_load_advisor.py (319 lines)

**Other top-level functions**

- 28 `_num()`
- 32 `_fmt_dur()`
- 37 `_fmt_watts()`
- 41 `_hours_to_6am()`
- 46 `_load_profile()`
- 81 `_slot_model_w()`
- 89 `_today_signals()`
- 115 `_remaining_curve()`
- 156 `_safe_spare_w()`
- 169 `_simulate()`
- 187 `_runtime_from_soc()`
- 196 `_rate_day_loads()`
- 219 `_rate_night_loads()`
- 235 `build_load_advice()`


## solar_model.py (48 lines)

**Other top-level functions**

- 15 `clear_sky_poa()`
- 38 `expected_w()`
- 43 `is_throttled()`


## solar_recorder.py (126 lines)

**Other top-level functions**

- 17 `average()`
- 32 `parse_csv()`
- 47 `curve_samples()`


## solar_source.py (100 lines)

**Other top-level functions**

- 14 `_watts()`
- 18 `from_station()`


## solar_store.py (157 lines)


## solar_weather.py (117 lines)

**Other top-level functions**

- 21 `parse_weather()`
- 40 `fetch_recent()`
- 47 `fetch_history()`
- 51 `_get()`
- 57 `_sky()`
- 70 `_rain()`
- 76 `_kwh_left()`
- 84 `forecast_note()`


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


## tts_engine.py (388 lines)

**Other top-level functions**

- 71 `resolve_voice()`
- 78 `resolve_rate()`
- 94 `split_segments()`
- 124 `_cache_path()`
- 132 `_prune_cache()`
- 151 `_write_atomic()`
- 159 `_edge_tts_bytes_async()`
- 170 `_run_edge_tts()`
- 181 `_run_gtts()`
- 190 `synthesize_mp3_bytes()`
- 228 `get_or_synthesize_file()`
- 268 `synthesize_to_file()`
- 275 `cache_status()`
- 288 `prewarm_sync()`
- 310 `prewarm_common_alerts()`
- 343 `prewarm_phrases_async()`

**Background threads started**

- 337 thread `_worker`
- 387 thread `_worker`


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


## view_as.py (39 lines)

**Other top-level functions**

- 16 `api_view_as()`
- 35 `setup()`


## docker/patch_pwa.py (84 lines)


## med_reminder/__init__.py (1 lines)


## med_reminder/app.py (226 lines)

**Other top-level functions**

- 20 `create_app()`


## med_reminder/db.py (104 lines)

**Other top-level functions**

- 65 `connect()`
- 82 `init()`
- 94 `now_iso()`
- 99 `log_event()`


## med_reminder/engine.py (210 lines)

**Other top-level functions**

- 24 `iso()`
- 28 `plan_day()`
- 66 `tick()`
- 82 `_advance()`
- 100 `_send()`
- 127 `group_meds()`
- 134 `_clear()`
- 140 `act()`
- 169 `act_dose()`
- 180 `mark_dose()`
- 193 `close_if_done()`
- 208 `local_now()`


## med_reminder/meds.py (149 lines)

**Other top-level functions**

- 21 `_num()`
- 37 `_iso()`
- 50 `parse_form()`
- 91 `save()`
- 114 `set_active()`
- 119 `load_all()`
- 129 `display_name()`
- 136 `form_values()`


## med_reminder/notify.py (104 lines)

**Other top-level functions**

- 49 `new_token()`
- 56 `use_token()`
- 65 `dose_line()`
- 72 `build_message()`


## med_reminder/now.py (121 lines)

**Other top-level functions**

- 17 `_conn()`
- 21 `_notifier()`
- 25 `_now()`
- 30 `_patient_or_403()`
- 42 `api_act()`
- 54 `page()`
- 75 `group_action()`
- 83 `dose_action()`
- 90 `_prn_status()`
- 106 `prn_log()`


## med_reminder/schedule.py (148 lines)

**Other top-level functions**

- 43 `parse_hhmm()`
- 51 `at()`
- 56 `preset_schedules()`
- 81 `_active_on()`
- 89 `expand_day()`
- 107 `_times()`
- 122 `group_slots()`
- 137 `doses_per_day()`
- 144 `default_cutoff_min()`


## med_reminder/worker.py (56 lines)

**Other top-level functions**

- 18 `now_link()`
- 24 `_now()`
- 29 `run_once()`
- 34 `replan()`
- 42 `start()`

**Background threads started**

- 53 thread `loop`


## py/make_backup.py (185 lines)

**Other top-level functions**

- 117 `main()`


## tests/app_harness.py (62 lines)

**Other top-level functions**

- 23 `_blocked()`
- 27 `load()`


## tests/test_access_control.py (205 lines)

**Other top-level functions**

- 26 `routes()`


## tests/test_cctv_alarm.py (357 lines)


## tests/test_cctv_audio.py (136 lines)


## tests/test_cctv_audio_levels.py (149 lines)

**Other top-level functions**

- 31 `rms()`

**Background threads started**

- 121 thread `srv`


## tests/test_cctv_clip.py (188 lines)


## tests/test_cctv_emergency.py (167 lines)

**Other top-level functions**

- 36 `make()`
- 42 `run_sync()`


## tests/test_cctv_nas_scripts.py (123 lines)


## tests/test_cctv_ptz.py (155 lines)

**Other top-level functions**

- 16 `make_client()`


## tests/test_cctv_ptz_home.py (180 lines)


## tests/test_elegoo_mqtt.py (115 lines)

**Other top-level functions**

- 18 `_load_code()`
- 77 `run()`


## tests/test_goodwe_local.py (68 lines)


## tests/test_hotspot_enroll.py (86 lines)

**Other top-level functions**

- 40 `lease()`


## tests/test_jw_charge.py (58 lines)

**Other top-level functions**

- 17 `st()`
- 21 `test_starts_only_at_or_below_trigger()`
- 26 `test_no_resume_after_restart_above_trigger()`
- 32 `test_never_starts_outside_window_or_with_stale_data()`
- 37 `test_stops_at_target_soc_and_voltage()`
- 42 `test_stale_or_zero_telemetry_stops_running_charge()`
- 48 `test_window_end_stops_auto_and_in_window_manual_charges()`
- 55 `test_locked_day_blocks_auto_start()`


## tests/test_med_admin.py (100 lines)


## tests/test_med_engine.py (215 lines)

**Other top-level functions**

- 39 `at()`


## tests/test_med_schedule.py (100 lines)

**Other top-level functions**

- 14 `med()`


## tests/test_movies_gate.py (99 lines)

**Other top-level functions**

- 19 `make_app()`


## tests/test_no_private_ips.py (19 lines)


## tests/test_ntfy_alerts.py (139 lines)


## tests/test_ntfy_hooks.py (180 lines)


## tests/test_obico_power.py (153 lines)


## tests/test_printer_video_script.py (70 lines)


## tests/test_printer_videos.py (142 lines)

**Other top-level functions**

- 62 `item()`


## tests/test_secret_fields.py (183 lines)

**Other top-level functions**

- 24 `write()`
- 29 `read()`


## tests/test_smoke_alarm.py (92 lines)

**Other top-level functions**

- 20 `status()`


## tests/test_solar_alarms.py (143 lines)


## tests/test_solar_api.py (69 lines)


## tests/test_solar_forecast.py (89 lines)

**Other top-level functions**

- 23 `weather()`
- 31 `note()`


## tests/test_solar_health.py (114 lines)

**Other top-level functions**

- 15 `day_samples()`
- 25 `rows()`


## tests/test_solar_load_advisor.py (240 lines)

**Other top-level functions**

- 13 `_seed_history()`


## tests/test_solar_recorder.py (65 lines)


## tests/test_solar_source.py (96 lines)


## tests/test_solar_watchdog.py (123 lines)

**Other top-level functions**

- 19 `_load_code()`
- 51 `run()`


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


## tests/test_tts_engine.py (167 lines)


## tests/test_tv_route.py (42 lines)


## tests/test_view_as.py (57 lines)


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `access_control.py` | 271 |  |
| `alert_routes.py` | 221 |  |
| `app.py` | 6658 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 578 |  |
| `cctv_audio.py` | 205 |  |
| `cctv_audio_levels.py` | 131 |  |
| `cctv_clients.py` | 352 |  |
| `cctv_clip.py` | 181 |  |
| `cctv_emergency.py` | 199 |  |
| `cctv_ptz.py` | 225 |  |
| `cctv_ptz_home.py` | 219 |  |
| `generate_daily_codes.py` | 102 |  |
| `goodwe_local.py` | 210 |  |
| `hotspot_enroll.py` | 100 |  |
| `hotspot_sync.py` | 359 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 98 |  |
| `make_system_backup.sh` | 90 |  |
| `movies_gate.py` | 86 |  |
| `nas_backup_status.py` | 118 |  |
| `net_monitor.py` | 106 |  |
| `ntfy_alerts.py` | 183 |  |
| `obico_power.py` | 179 |  |
| `patch_goodwe.py` | 23 |  |
| `patch_worker.py` | 1 |  |
| `printer_video_sources.py` | 152 |  |
| `printer_videos.py` | 198 |  |
| `probe_endpoints.py` | 55 |  |
| `run_with_env.sh` | 7 |  |
| `safe_fields.py` | 68 |  |
| `sems_client.py` | 264 |  |
| `sniff.py` | 24 |  |
| `sniff_elegoo.py` | 23 |  |
| `solar_advisor.py` | 161 |  |
| `solar_alarms.py` | 191 |  |
| `solar_daily.py` | 89 |  |
| `solar_health.py` | 217 |  |
| `solar_load_advisor.py` | 319 |  |
| `solar_model.py` | 48 |  |
| `solar_recorder.py` | 126 |  |
| `solar_source.py` | 100 |  |
| `solar_store.py` | 157 |  |
| `solar_weather.py` | 117 |  |
| `spotify_controls.py` | 93 |  |
| `spotify_desktop.py` | 152 |  |
| `spotify_hub.py` | 327 |  |
| `spotify_idle.py` | 119 |  |
| `test_hk_gw.py` | 32 |  |
| `test_sems.py` | 22 |  |
| `test_sems_live.py` | 65 |  |
| `tts_engine.py` | 388 |  |
| `tts_phrases.py` | 115 |  |
| `tuya_power.py` | 36 |  |
| `view_as.py` | 39 |  |
| `docker/get-docker.sh` | 817 |  |
| `docker/patch_pwa.py` | 84 |  |
| `med_reminder/__init__.py` | 1 |  |
| `med_reminder/app.py` | 226 |  |
| `med_reminder/db.py` | 104 |  |
| `med_reminder/engine.py` | 210 |  |
| `med_reminder/meds.py` | 149 |  |
| `med_reminder/notify.py` | 104 |  |
| `med_reminder/now.py` | 121 |  |
| `med_reminder/schedule.py` | 148 |  |
| `med_reminder/worker.py` | 56 |  |
| `med_reminder/static/med.css` | 107 |  |
| `med_reminder/templates/admin.html` | 63 |  |
| `med_reminder/templates/base.html` | 27 | {% block title %}Medicines{% endblock %} |
| `med_reminder/templates/login.html` | 11 |  |
| `med_reminder/templates/med_form.html` | 99 |  |
| `med_reminder/templates/med_review.html` | 34 |  |
| `med_reminder/templates/now.html` | 75 |  |
| `med_reminder/templates/settings.html` | 31 |  |
| `nas/cctv_camera.sh` | 79 |  |
| `nas/cctv_clip.sh` | 86 |  |
| `nas/cctv_clips_mover.sh` | 34 |  |
| `nas/cctv_emergency.sh` | 125 |  |
| `nas/printer_video.sh` | 57 |  |
| `py/make_backup.py` | 185 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 43 |  |
| `static/css/alert_routes.css` | 35 |  |
| `static/css/app_setup.css` | 74 |  |
| `static/css/bg_pattern.css` | 40 |  |
| `static/css/cctv_audio.css` | 63 |  |
| `static/css/cctv_clips.css` | 94 |  |
| `static/css/cctv_ptz.css` | 102 |  |
| `static/css/christmas.css` | 57 |  |
| `static/css/custom.css` | 265 |  |
| `static/css/home.css` | 427 |  |
| `static/css/lite.css` | 31 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 114 |  |
| `static/css/ntfy_alerts.css` | 16 |  |
| `static/css/pages.css` | 143 |  |
| `static/css/power_advice.css` | 178 |  |
| `static/css/printer_videos.css` | 89 |  |
| `static/css/printers.css` | 257 |  |
| `static/css/settings_subtabs.css` | 29 |  |
| `static/css/solar_health.css` | 55 |  |
| `static/css/theme.css` | 292 |  |
| `static/css/theme_light.css` | 103 |  |
| `static/css/tts_speak.css` | 122 |  |
| `static/css/tuya_tab.css` | 90 |  |
| `static/css/tv.css` | 117 |  |
| `static/css/unraid.css` | 79 |  |
| `static/css/view_as.css` | 9 |  |
| `static/js/alert_routes.js` | 163 |  |
| `static/js/app_setup.js` | 88 |  |
| `static/js/cctv-mse.js` | 284 |  |
| `static/js/cctv-player.js` | 349 |  |
| `static/js/cctv-preview.js` | 74 |  |
| `static/js/cctv_alarm.js` | 466 |  |
| `static/js/cctv_audio.js` | 188 |  |
| `static/js/cctv_audio_levels.js` | 102 |  |
| `static/js/cctv_clips.js` | 193 |  |
| `static/js/cctv_clips_model.js` | 99 |  |
| `static/js/cctv_clips_player.js` | 107 |  |
| `static/js/cctv_ptz.js` | 234 |  |
| `static/js/cctv_ptz_settings.js` | 77 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/lite_mode.js` | 62 |  |
| `static/js/motion.js` | 95 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/ntfy_alerts.js` | 79 |  |
| `static/js/obico_power.js` | 77 |  |
| `static/js/power_advice.js` | 177 |  |
| `static/js/powerline.js` | 134 |  |
| `static/js/printer_videos.js` | 245 |  |
| `static/js/printer_videos_model.js` | 87 |  |
| `static/js/reveal.js` | 9 |  |
| `static/js/scripts.js` | 6184 |  |
| `static/js/settings_subtabs.js` | 61 |  |
| `static/js/solar_alarms.js` | 96 |  |
| `static/js/solar_health.js` | 238 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `static/js/tab_groups.js` | 34 |  |
| `static/js/tts_mic.js` | 117 |  |
| `static/js/tts_speak.js` | 106 |  |
| `static/js/tuya_tab.js` | 173 |  |
| `static/js/tv.js` | 184 |  |
| `static/js/tv_idle.js` | 113 |  |
| `static/js/tv_redirect.js` | 31 |  |
| `static/js/view_as.js` | 41 |  |
| `templates/index.html` | 2508 | RM OPi Control Panel |
| `templates/movies_denied.html` | 72 | Not allowed · RM Movies |
| `templates/tv.html` | 92 | RM OPi · TV |
| `tests/app_harness.py` | 62 |  |
| `tests/app_setup.test.js` | 31 |  |
| `tests/cctv_clips_model.test.js` | 74 |  |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/enroll_escaping.test.js` | 70 |  |
| `tests/enroll_scan.test.js` | 59 |  |
| `tests/lite_mode.test.js` | 33 |  |
| `tests/power_advice.test.js` | 26 |  |
| `tests/printer_videos_model.test.js` | 54 |  |
| `tests/printers_tab.test.js` | 43 |  |
| `tests/tab_groups.test.js` | 24 |  |
| `tests/test_access_control.py` | 205 |  |
| `tests/test_cctv_alarm.py` | 357 |  |
| `tests/test_cctv_audio.py` | 136 |  |
| `tests/test_cctv_audio_levels.py` | 149 |  |
| `tests/test_cctv_clip.py` | 188 |  |
| `tests/test_cctv_emergency.py` | 167 |  |
| `tests/test_cctv_nas_scripts.py` | 123 |  |
| `tests/test_cctv_ptz.py` | 155 |  |
| `tests/test_cctv_ptz_home.py` | 180 |  |
| `tests/test_elegoo_mqtt.py` | 115 |  |
| `tests/test_goodwe_local.py` | 68 |  |
| `tests/test_hotspot_enroll.py` | 86 |  |
| `tests/test_jw_charge.py` | 58 |  |
| `tests/test_med_admin.py` | 100 |  |
| `tests/test_med_engine.py` | 215 |  |
| `tests/test_med_schedule.py` | 100 |  |
| `tests/test_movies_gate.py` | 99 |  |
| `tests/test_no_private_ips.py` | 19 |  |
| `tests/test_ntfy_alerts.py` | 139 |  |
| `tests/test_ntfy_hooks.py` | 180 |  |
| `tests/test_obico_power.py` | 153 |  |
| `tests/test_printer_video_script.py` | 70 |  |
| `tests/test_printer_videos.py` | 142 |  |
| `tests/test_secret_fields.py` | 183 |  |
| `tests/test_smoke_alarm.py` | 92 |  |
| `tests/test_solar_alarms.py` | 143 |  |
| `tests/test_solar_api.py` | 69 |  |
| `tests/test_solar_forecast.py` | 89 |  |
| `tests/test_solar_health.py` | 114 |  |
| `tests/test_solar_load_advisor.py` | 240 |  |
| `tests/test_solar_recorder.py` | 65 |  |
| `tests/test_solar_source.py` | 96 |  |
| `tests/test_solar_watchdog.py` | 123 |  |
| `tests/test_spotify_controls.py` | 116 |  |
| `tests/test_spotify_hub.py` | 314 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 167 |  |
| `tests/test_tv_route.py` | 42 |  |
| `tests/test_view_as.py` | 57 |  |
| `tests/tv.test.js` | 49 |  |
| `tests/tv_idle.test.js` | 20 |  |
| `tests/tv_redirect.test.js` | 31 |  |


## med_reminder/templates/admin.html (63 lines)


## med_reminder/templates/med_form.html (99 lines)


## med_reminder/templates/now.html (75 lines)


## templates/index.html (2508 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 192 | `member-panel-tab` |
| 394 | `relay-control-tab` |
| 428 | `solar-tab` |
| 624 | `tts-tab` |
| 764 | `nas-tab` |
| 972 | `cctv-tab` |
| 1017 | `printers-tab` |
| 1381 | `mikrotik-tab` |
| 1430 | `backup-tab` |
| 1440 | `unraid-tab` |
| 1466 | `settings-tab` |
| 1633 | `alerts-tab` |
| 1975 | `james-watt-tab` |
| 2117 | `info-tab` |
| 2148 | `enroll-devices-tab` |
| 2223 | `wifi-codes-tab` |
| 2242 | `hotlines-tab` |

**Landmark comments**

- 92 <!-- PWA Settings -->
- 190 <!-- 1. MEMBER TAB -->
- 389 <!-- 2. SYSTEM RESOURCES TAB -->
- 393 <!-- 5. MANUAL RELAY TAB -->
- 400 <!-- Empty container for JavaScript to populate safely -->
- 404 <!-- 3. TUYA DEVICES TAB -->
- 426 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 465 <!-- Solar health: cleaning, strings, inverter, grid, battery (solar_health -->
- 509 <!-- Inverter and battery alarms (solar_alarms.js) -->
- 524 <!-- Expanded 8-Card Detailed Telemetry -->
- 572 <!-- Chart Toggle Chips -->
- 606 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 618 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 622 <!-- 10. SPEAKER TAB -->
- 628 <!-- Message box: type, or talk with the mic (tts_mic.js; mic stays hidden  -->
- 645 <!-- Output (also used by saved phrases and sounds). The checkbox is what s -->
- 669 <!-- Voice settings (collapsed by default; tts_speak.js) -->
- 725 <!-- ADD SAVED PHRASE MODAL -->
- 762 <!-- 11. NAS TAB -->
- 788 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 893 <!-- Disk 2 removed (failed drive). Set DISK2_INSTALLED = True in app.py wh -->
- 970 <!-- 12. CCTV TAB -->
- 1016 <!-- 12.5 3D PRINTER CAM TAB -->
- 1027 <!-- Snapmaker U1 Card -->
- 1152 <!-- Elegoo Centauri Carbon 2 Card -->
- 1262 <!-- Tapo C100 Stream & Timelapse -->
- 1282 <!-- Recording Indicator Badge -->
- 1291 <!-- Live Stream Screen -->
- 1302 <!-- Action Controls with Auto-Stop Timer -->
- 1344 <!-- Saved Recordings & Timelapses Explorer -->
- 1377 <!-- 13. MIKROTIK TAB -->
- 1379 <!-- 13. MIKROTIK TAB -->
- 1384 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1394 <!-- Priority Scripts Box -->
- 1402 <!-- Other Scripts Box -->
- 1410 <!-- System Telemetry -->
- 1418 <!-- Backups Section -->
- 1427 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1438 <!-- 15. UNRAID TAB -->
- 1464 <!-- 16. SETTINGS TAB -->
- 1512 <!-- Spotify on the Nest Hub -->
- 1569 <!-- DITO Mobile Data Budget Config -->
- 1630 <!-- Restart: one button, then a dialog asks what to restart (admin only) -->
- 1631 <!-- 8. ALERTS (Settings → Alerts sub-tab; group in tab_groups.js) -->
- 1635 <!-- Where each alert goes (alert_routes.js) -->
- 1687 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 1706 <!-- Added Column Header -->
- 1711 <!-- Dynamic schedule rows load here -->
- 1722 <!-- Phone notifications (ntfy_alerts.js) -->
- 1734 <!-- NEW LED STATUS INDICATOR -->
- 1781 <!-- CCTV alarm settings (Settings → Camera alarm sub-tab; cctv_alarm.js).  -->
- 1784 <!-- Joystick return-home time (cctv_ptz_settings.js). Outside the alarm fo -->
- 1864 <!-- 4. FAN SETTINGS TAB -->
- 1867 <!-- 1. CPU FAN BOX -->
- 1901 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 1973 <!-- 6. JAMES WATT TAB (shown inside the Power group, see tab_groups.js) -->
- 2009 <!-- Settings: hidden until the ⚙ Settings button is pressed -->
- 2115 <!-- 17. ENERGY MONITOR TAB -->
- 2146 <!-- 18. ENROLL DEVICE TAB -->
- 2173 <!-- Primary Detected New IoT Devices Table -->
- 2193 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2222 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2241 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2292 <!-- VIEW 2: In-Page Detail View -->
- 2328 <!-- QR Code & Link Modal -->
- 2336 <!-- QR Code Container -->
- 2339 <!-- Action Buttons Row -->
- 2360 <!-- App setup window (app_setup.js sets the download links for the device) -->
- 2409 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2420 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 726 modal `tts-phrase-modal`
- 2309 modal `safety-modal`
- 2313 modal `modal-filename`
- 2329 modal `qr-modal`
- 2354 modal `modal-toast-msg`


## templates/movies_denied.html (72 lines)


## templates/tv.html (92 lines)


## static/js/alert_routes.js (163 lines)

**Functions**

- 9 `call()`
- 18 `say()`
- 24 `el()`
- 31 `box()`
- 45 `audience()`
- 65 `row()`
- 83 `render()`
- 96 `load()`
- 109 `save()`
- 135 `test()`
- 154 `check()`


## static/js/app_setup.js (88 lines)

**Functions**

- 21 `detectDevice()`
- 30 `showDevice()`
- 42 `openAppSetup()`
- 51 `copyAddress()`
- 66 `init()`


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


## static/js/cctv-player.js (349 lines)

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
- 221 `retry()`
- 235 `bindVideo()`
- 265 `tick()`
- 293 `destroyTile()`
- 300 `pauseTile()`
- 312 `pauseAll()`
- 314 `pauseExcept()`
- 318 `resumeAll()`
- 333 `resumeGrid()`


## static/js/cctv-preview.js (74 lines)

**Functions**

- 12 `camIdFromUrl()`
- 17 `start()`
- 39 `next()`
- 61 `stop()`


## static/js/cctv_alarm.js (466 lines)

**Functions**

- 14 `esc()`
- 20 `setFeedback()`
- 27 `setStatusPill()`
- 35 `currentCameraOptions()`
- 52 `camsTapoLast()`
- 56 `buildCamOptionsHtml()`
- 62 `syncScheduleCamLabels()`
- 70 `createScheduleRowEl()`
- 95 `updateEmptyScheduleNotice()`
- 110 `addCctvScheduleRow()`
- 119 `removeCctvScheduleRow()`
- 128 `isAdminUser()`
- 134 `syncAdminVisibility()`
- 155 `renderBar()`
- 193 `renderForm()`
- 273 `renderEvents()`
- 292 `apiJson()`
- 305 `fetchStatus()`
- 318 `setCctvAlarmMode()`
- 332 `saveCctvAlarmConfig()`
- 381 `testCctvAlarmChannel()`
- 401 `openCctvAlarmSettings()`
- 406 `toggleCctvAlarmDrawer()`
- 410 `watchSettingsPage()`
- 414 `check()`
- 430 `startCctvAlarmPolling()`
- 442 `stopCctvAlarmPolling()`


## static/js/cctv_audio.js (188 lines)

**Functions**

- 13 `signedIn()`
- 17 `loadCaps()`
- 27 `pickMime()`
- 32 `makeBtn()`
- 42 `buildListen()`
- 46 `stop()`
- 65 `buildTalk()`
- 69 `send()`
- 80 `finish()`
- 86 `start()`
- 119 `end()`
- 128 `buildBar()`
- 134 `say()`
- 147 `teardown()`
- 157 `sync()`
- 159 `full()`
- 169 `init()`


## static/js/cctv_audio_levels.js (102 lines)

**Functions**

- 7 `request()`
- 14 `slider()`
- 24 `paint()`
- 55 `init()`
- 61 `say()`
- 66 `load()`
- 89 `check()`


## static/js/cctv_clips.js (193 lines)

**Functions**

- 15 `el()`
- 22 `getJson()`
- 30 `build()`
- 68 `stateLine()`
- 79 `dayLabel()`
- 88 `render()`
- 118 `loadMore()`
- 136 `reload()`
- 171 `tryPending()`


## static/js/cctv_clips_model.js (99 lines)

**Functions**

- 19 `parseClipName()`
- 30 `parseListing()`
- 38 `mergeDays()`
- 48 `camNum()`
- 49 `fullName()`
- 52 `buildIndex()`
- 74 `filterEvents()`
- 80 `parseClipParam()`
- 87 `clipUrl()`
- 88 `sdName()`
- 89 `listUrl()`
- 90 `kindLabel()`


## static/js/cctv_clips_player.js (107 lines)

**Functions**

- 7 `create()`
- 8 `el()`
- 41 `setMode()`
- 58 `failed()`


## static/js/cctv_ptz.js (234 lines)

**Functions**

- 17 `currentStep()`
- 22 `addStepPicker()`
- 27 `paint()`
- 52 `isAdmin()`
- 56 `isSignedIn()`
- 60 `setStatus()`
- 66 `nudge()`
- 78 `homeAction()`
- 89 `addHomeButtons()`
- 97 `run()`
- 131 `bindButton()`
- 133 `run()`
- 141 `start()`
- 149 `stop()`
- 157 `buildPad()`
- 197 `loadPtzCams()`
- 207 `sync()`
- 218 `init()`

**Warning, defined more than once (the last one wins):** `run`


## static/js/cctv_ptz_settings.js (77 lines)

**Functions**

- 6 `init()`
- 14 `say()`
- 18 `lock()`
- 20 `request()`
- 27 `load()`
- 65 `check()`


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


## static/js/lite_mode.js (62 lines)

**Functions**

- 10 `autoLite()`
- 18 `decide()`
- 27 `modernSyntax()`
- 31 `showTooOld()`
- 43 `apply()`


## static/js/motion.js (95 lines)

**Functions**

- 12 `tint()`
- 20 `ring()`
- 38 `num()`
- 40 `tick()`
- 53 `flash()`
- 76 `on()`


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


## static/js/ntfy_alerts.js (79 lines)

**Functions**

- 5 `boxes()`
- 7 `call()`
- 16 `state()`
- 20 `say()`
- 21 `enable()`
- 24 `load()`
- 39 `save()`
- 52 `test()`
- 70 `check()`


## static/js/obico_power.js (77 lines)

**Functions**

- 15 `detail()`
- 37 `set()`


## static/js/power_advice.js (177 lines)

**Functions**

- 6 `formatMeta()`
- 26 `formatFootnote()`
- 33 `makeChip()`
- 42 `makeRow()`
- 72 `renderForecast()`
- 87 `renderPowerAdvice()`
- 140 `setPowerAdviceState()`
- 158 `bindStaleObserver()`


## static/js/powerline.js (134 lines)

**Functions**

- 7 `syncLine()`
- 21 `tickClock()`
- 31 `num()`
- 39 `describeFlow()`
- 49 `syncLine1()`
- 97 `syncPower()`
- 114 `applyTheme()`


## static/js/printer_videos.js (245 lines)

**Functions**

- 10 `el()`
- 16 `btn()`
- 23 `getJson()`
- 31 `build()`
- 62 `stateMsg()`
- 74 `tile()`
- 98 `render()`
- 111 `watchPreviews()`
- 127 `play()`
- 155 `stopPlayer()`
- 164 `removeVideo()`
- 182 `loadStatus()`
- 193 `load()`
- 206 `checkNow()`
- 220 `openPrinterVideos()`
- 234 `closeSheet()`


## static/js/printer_videos_model.js (87 lines)

**Functions**

- 11 `listUrl()`
- 12 `fileUrl()`
- 15 `splitTitle()`
- 28 `parseName()`
- 42 `parseListing()`
- 57 `fmtSize()`
- 64 `fmtAgo()`
- 74 `syncLine()`


## static/js/reveal.js (9 lines)

**Functions**

- 3 `toggleReveal()`


## static/js/scripts.js (6184 lines)

**Sections**

- 57 section: 1. AUTHENTICATION
- 59 section: List of all tabs in your system
- 211 section: 2. TABS LOGIC
- 261 section: 3. SYSTEM RESOURCES & VISIBILITY HELPERS
- 355 section: 4. FAN SETTINGS
- 523 section: 6. RESTART
- 561 section: 7. RELAY CONTROL
- 625 section: 8. NAS CONTROL & HEALTH
- 832 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 1005 section: 10. BATTERY TIMERS
- 1046 section: 11. BACKUP MONITORING
- 1128 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1152 section: 13. UNRAID SCRIPTS
- 1269 section: 14. HDD SPIN STATUS LOGIC
- 1337 section: 15. JAMES WATT / BMS
- 2141 section: 17. CONSOLIDATED MASTER INIT
- 2144 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2500 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2635 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2727 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3463 section: UNIFIED GLANCE TELEMETRY WORKER
- 3963 section: 20. GOODWE SOLAR GRAPH
- 4606 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4854 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5420 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5597 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5692 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5978 section: URL Hash Tab Router & Refresh Persistence
- 5999 section: James Watt Ideal Diode Discharge Control
- 6120 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

**Functions**

- 4 `returnToLogin()`
- 30 `getLocalLANIP()`
- 91 `logout()`
- 122 `populateSettingsMenu()`
- 151 `saveAppSettings()`
- 204 `showControlPanel()`
- 213 `showTab()`
- 263 `isPanelActive()`
- 270 `canSeeTab()`
- 277 `isTabVisible()`
- 284 `loadScriptOnce()`
- 295 `ensureChartJs()`
- 297 `ensureQrCodeJs()`
- 301 `ensureHlsJs()`
- 308 `refreshSystemResources()`
- 321 `setTxt()`
- 346 `formatBytes()`
- 357 `loadFanSettings()`
- 370 `setCpuFanLed()`
- 378 `populateFanSettings()`
- 409 `fetchCpuTemp()`
- 443 `getTuyaDevices()`
- 457 `loadInvFanSettings()`
- 527 `openRestartDialog()`
- 531 `confirmRestart()`
- 537 `restartOrangePi()`
- 542 `restartFlaskServer()`
- 563 `toggleRelay()`
- 576 `updateRelayIndicators()`
- 627 `sendNasCommand()`
- 656 `confirmNasAction()`
- 662 `updateNasStatus()`
- 708 `toggleSafetyMode()`
- 725 `updateServiceHealth()`
- 780 `toggleWorkMode()`
- 811 `fetchWorkModeStatus()`
- 840 `toggleMikrotikRouter()`
- 861 `updateMTInfo()`
- 873 `loadMikroTikScripts()`
- 920 `runMikroTikScript()`
- 940 `loadBackups()`
- 960 `openUploadModal()`
- 984 `closeModal()`
- 989 `executeUpload()`
- 1007 `saveTime()`
- 1015 `updateBattery()`
- 1048 `updateBackupStatus()`
- 1130 `triggerManualBackup()`
- 1154 `_urEl()`
- 1161 `_urStatus()`
- 1169 `_urMessage()`
- 1181 `_urHidden()`
- 1190 `loadUnraidScripts()`
- 1233 `runUnraidScript()`
- 1238 `done()`
- 1271 `updateDiskStatus()`
- 1304 `wakeDisk()`
- 1325 `setDiskWakingUI()`
- 1343 `getChartConfig()`
- 1394 `loadBMSGraph()`
- 1433 `switchJwUi()`
- 1439 `saveJwConfig()`
- 1487 `jwAction()`
- 1495 `pollJw()`
- 1551 `sendTTS()`
- 1581 `parseRateNum()`
- 1587 `formatRateParam()`
- 1592 `updateRateLabel()`
- 1601 `syncRateSliders()`
- 1615 `changeTtsRate()`
- 1624 `syncVoiceDropdowns()`
- 1635 `changeTtsVoice()`
- 1644 `saveVoiceSetting()`
- 1682 `loadAlertCacheStatus()`
- 1705 `cacheAlertPhrasesNow()`
- 1748 `loadSavedTtsPhrases()`
- 1757 `renderSavedTtsPhrases()`
- 1808 `openAddPhraseModal()`
- 1827 `closeAddPhraseModal()`
- 1832 `saveNewTtsPhrase()`
- 1870 `playSavedTtsPhrase()`
- 1914 `deleteSavedTtsPhrase()`
- 1922 `adjustTtsTabVolume()`
- 1938 `dispatchTtsAnnouncement()`
- 1949 `renderSpeakButton()`
- 1960 `pickSpeakOutput()`
- 1966 `loadDynamicSoundboardButtons()`
- 1988 `renderSoundboardGrid()`
- 2010 `speechKey()`
- 2014 `playSpeechUrl()`
- 2022 `sendPhoneTTS()`
- 2081 `triggerSoundEffect()`
- 2126 `stopAllActiveAudio()`
- 2146 `_parseHashAndCam()`
- 2159 `getRequestedHashTab()`
- 2257 `initDashboardUI()`
- 2358 `runDashboardInitialization()`
- 2368 `scheduleIdlePrefetch()`
- 2369 `runPrefetch()`
- 2506 `loadDashWifiCodes()`
- 2529 `copyDashCode()`
- 2571 `copyModalLinkOnly()`
- 2581 `legacyCopyFallback()`
- 2595 `triggerWebShare()`
- 2608 `showModalToast()`
- 2623 `closeQrModal()`
- 2637 `saveNetworkConfig()`
- 2659 `loadNetworkSettings()`
- 2684 `populateTuyaSelector()`
- 2732 `addCctvMappingRow()`
- 2777 `prebuildTuyaDropdownCache()`
- 2877 `fireCctvOverlayAction()`
- 2889 `hydrateCctvOverlayButtons()`
- 2913 `fetchCctvMappings()`
- 2914 `hydrateCctvOnly()`
- 3024 `enterFullscreen()`
- 3085 `renderMemberTuyaGrid()`
- 3109 `toggleMemberTuya()`
- 3120 `launchApp()`
- 3164 `rescanPowerMeters()`
- 3174 `pollPowerData()`
- 3236 `loadPowerGraph()`
- 3353 `updatePldtIcmp()`
- 3391 `updateDitoTelemetry()`
- 3423 `loadDitoSettings()`
- 3438 `updateIspStatus()`
- 3465 `updateDashboardGlance()`
- 3555 `loadHotspotProfileStatus()`
- 3607 `toggleHotspotProfile()`
- 3635 `setEnrollButtonsUi()`
- 3655 `updateEnrollTimerDisplay()`
- 3670 `startLocalEnrollCountdown()`
- 3682 `stopLocalEnrollCountdown()`
- 3690 `toggleFilteredDevicesDrawer()`
- 3710 `syncEnrollmentStateFromRouter()`
- 3737 `startHotspotEnrollScan()`
- 3776 `stopHotspotEnrollScan()`
- 3805 `escapeHtml()`
- 3811 `renderEnrollRow()`
- 3851 `pollHotspotEnrollCandidates()`
- 3899 `confirmHotspotEnroll()`
- 3969 `solarTimeTick()`
- 3974 `loadSolarGraph()`
- 4103 `toggleSolarDataset()`
- 4111 `applySolarPayloadToUI()`
- 4114 `setTxt()`
- 4190 `setSolarStatusBadges()`
- 4225 `updateSolarDashboard()`
- 4231 `setTxt()`
- 4313 `updateSolarLiveCards()`
- 4317 `loadAlertSettings()`
- 4356 `saveAlertSettings()`
- 4391 `testAlertAudio()`
- 4398 `addMuteScheduleRow()`
- 4436 `initRelayGrid()`
- 4440 `renderRow()`
- 4470 `loadAutomatedCctvGrid()`
- 4502 `renderCctvFrames()`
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
- 4833 `pollEmergencyStatus()`
- 5092 `showHotlineDetails()`
- 5168 `backToHotlineCategories()`
- 5176 `confirmDial()`
- 5182 `triggerMenuNudge()`
- 5190 `setupMenuNudgeCancellation()`
- 5196 `killAnimation()`
- 5211 `setupSwipeTabNavigation()`
- 5221 `navigateTabs()`
- 5269 `isZoomed()`
- 5270 `swipeBlocked()`
- 5340 `submitTvQuickConnect()`
- 5379 `initSwipeHint()`
- 5401 `dismissSwipeHint()`
- 5425 `initCam3dTab()`
- 5450 `teardownCam3dTab()`
- 5463 `checkCam3dStatus()`
- 5511 `triggerCam3dTimelapse()`
- 5541 `renderVideoList()`
- 5567 `toggleSelectAllVideos()`
- 5571 `deleteSelectedVideos()`
- 5601 `initPrinterTelemetry()`
- 5608 `togglePrinterMonitoring()`
- 5622 `powerOffPrinter()`
- 5651 `powerOnPrinter()`
- 5694 `populatePrinterDropdownsFromCctvCache()`
- 5728 `fetchPrinterStatus()`
- 5904 `savePrinterRule()`
- 5980 `initHashTabRouter()`
- 6001 `updateJwDischargeBadge()`
- 6013 `initJwDischargeUI()`
- 6035 `saveJwDischargeConfig()`
- 6045 `jwDischargeAction()`
- 6081 `changeCctvStreamMode()`
- 6091 `forceAutoplayCctvIframe()`
- 6095 `kickVideo()`
- 6124 `togglePrinterCamera()`
- 6147 `pullFrame()`
- 6176 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`


## static/js/settings_subtabs.js (61 lines)

**Functions**

- 12 `root()`
- 14 `select()`
- 40 `onShow()`


## static/js/solar_alarms.js (96 lines)

**Functions**

- 8 `visible()`
- 9 `parse()`
- 10 `time()`
- 11 `stamp()`
- 13 `duration()`
- 19 `item()`
- 36 `render()`
- 55 `call()`
- 62 `load()`
- 72 `test()`


## static/js/solar_health.js (238 lines)

**Functions**

- 14 `visible()`
- 15 `css()`
- 16 `fmtDate()`
- 18 `api()`
- 25 `el()`
- 32 `sourceLine()`
- 39 `renderHealth()`
- 75 `renderLog()`
- 94 `draw()`
- 127 `renderTrend()`
- 134 `cleaned()`
- 147 `loadTrend()`
- 160 `loadHealth()`
- 175 `open()`
- 180 `save()`
- 200 `remove()`
- 212 `toggleForm()`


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


## static/js/tab_groups.js (34 lines)

**Functions**

- 19 `resolve()`
- 20 `members()`
- 23 `visibleMembers()`
- 27 `anyAllowed()`


## static/js/tts_mic.js (117 lines)

**Functions**

- 24 `say()`
- 37 `pickedLang()`
- 47 `setListening()`
- 54 `cancel()`
- 63 `start()`


## static/js/tts_speak.js (106 lines)

**Functions**

- 8 `isAdmin()`
- 10 `rateText()`
- 16 `voiceName()`
- 22 `updateSummary()`
- 31 `setRate()`
- 37 `applyRole()`
- 44 `applyDefaults()`
- 80 `silentClip()`
- 86 `unlockSound()`


## static/js/tuya_tab.js (173 lines)

**Functions**

- 5 `_ttEl()`
- 12 `_ttSwitchLabel()`
- 21 `_ttStatus()`
- 26 `_ttCount()`
- 32 `filterTuyaDevices()`
- 40 `_ttMessage()`
- 53 `_ttSwitchRow()`
- 71 `_ttCard()`
- 104 `loadDevices()`
- 135 `runWizard()`
- 150 `sendTuyaCommand()`
- 155 `finish()`


## static/js/tv.js (184 lines)

**Functions**

- 9 `moveFocus()`
- 20 `solarView()`
- 37 `ispView()`
- 53 `setTile()`
- 58 `renderClock()`
- 64 `renderGlance()`
- 90 `pollGlance()`
- 101 `loadFrame()`
- 120 `switchCam()`
- 127 `startTimers()`
- 135 `stopTimers()`
- 140 `tiles()`
- 141 `cols()`
- 144 `openCamera()`
- 149 `closeCamera()`
- 154 `onKey()`
- 170 `init()`


## static/js/tv_idle.js (113 lines)

**Functions**

- 12 `shouldIdle()`
- 16 `driftPosition()`
- 34 `copy()`
- 36 `refresh()`
- 54 `drift()`
- 62 `enter()`
- 76 `exit()`
- 86 `onInput()`
- 103 `init()`


## static/js/tv_redirect.js (31 lines)

**Functions**

- 7 `isTvAgent()`
- 11 `decide()`
- 19 `maybeGo()`


## static/js/view_as.js (41 lines)

**Functions**

- 4 `setView()`
- 24 `init()`


## tests/app_setup.test.js (31 lines)


## tests/cctv_clips_model.test.js (74 lines)

**Functions**

- 5 `f()`


## tests/cctv_mse.test.js (49 lines)


## tests/christmas.test.js (22 lines)


## tests/enroll_escaping.test.js (70 lines)

**Functions**

- 9 `fn()`
- 14 `setup()`
- 16 `el()`
- 34 `device()`
- 35 `unescape()`
- 40 `shape()`


## tests/enroll_scan.test.js (59 lines)

**Functions**

- 11 `settle()`
- 13 `setup()`
- 16 `el()`


## tests/lite_mode.test.js (33 lines)


## tests/power_advice.test.js (26 lines)


## tests/printer_videos_model.test.js (54 lines)

**Functions**

- 5 `f()`


## tests/printers_tab.test.js (43 lines)

**Functions**

- 11 `openPrintersTab()`


## tests/tab_groups.test.js (24 lines)


## tests/tv.test.js (49 lines)


## tests/tv_idle.test.js (20 lines)


## tests/tv_redirect.test.js (31 lines)

