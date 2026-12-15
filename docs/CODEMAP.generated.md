# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## access_control.py (263 lines)

**Other top-level functions**

- 133 `level_for()`
- 140 `same_origin()`
- 151 `_token_ok()`
- 161 `_grace_group()`
- 169 `_home_page_origin()`
- 181 `_log_grace()`
- 189 `_deny()`
- 193 `_check_device()`
- 214 `check_access()`
- 234 `add_security_headers()`
- 260 `init_app()`


## alert_routes.py (221 lines)

**Other top-level functions**

- 165 `_run_all()`
- 175 `setup()`
- 183 `_admin_only()`
- 189 `alert_routes()`
- 202 `alert_routes_test()`

**Background threads started**

- 160 thread `_run_all`


## app.py (6587 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 59-129 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 131-491 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 493-649 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 651-1223 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1225-1396 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1398-1923 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1925-2863 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2865-3101 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3103-3318 | 9. POWER MONITORING GLOBALS |
| 3320-3404 | 10. OTHERS |
| 3406-3441 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3443-4876 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4878-4974 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4976-5142 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5144-5156 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5158-5172 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5174-5296 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5298-5342 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5344-5441 | 14. JELLYFIN/immich login |
| 5443-5628 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5630-6281 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6283-6587 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 654 | `/robots.txt` | GET | `robots_txt` |
| 661 | `/` | GET | `home` |
| 670 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 679 | `/restart` | POST | `restart` |
| 702 | `/system_resources` | GET | `system_resources` |
| 712 | `/load_devices` | GET | `load_devices` |
| 721 | `/run_wizard` | POST | `run_wizard` |
| 740 | `/send_tuya_command` | POST | `send_tuya_command` |
| 760 | `/command` | GET,POST | `handle_command` |
| 815 | `/toggle_relay` | POST | `relay_control` |
| 848 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 858 | `/control_relay` | POST | `control_relay` |
| 899 | `/relay_status` | GET | `relay_status` |
| 910 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 917 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 924 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 936 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 945 | `/get_fan_settings` | GET | `get_fan_settings` |
| 961 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 968 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 977 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 1008 | `/battery_settings` | GET | `get_all_battery_settings` |
| 1012 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1025 | `/login` | POST | `google_oauth_login` |
| 1068 | `/logout` | POST | `backend_logout` |
| 1090 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1115 | `/api/spotify/play` | POST | `spotify_play` |
| 1134 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1140 | `/api/spotify/control` | POST | `spotify_control` |
| 1153 | `/api/spotify/now` | GET | `spotify_now` |
| 1162 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1186 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1193 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1203 | `/spotify/login` | GET | `spotify_login` |
| 1212 | `/spotify/callback` | GET | `spotify_callback` |
| 1233 | `/nas/control` | POST | `nas_control` |
| 1259 | `/nas/health` | GET | `nas_health_check` |
| 1285 | `/nas_status` | GET | `nas_status` |
| 1294 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1325 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1344 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1373 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1379 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1386 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1401 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1446 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1556 | `/api/stamp_lan_ip` | POST | `api_stamp_lan_ip` |
| 1568 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1676 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1702 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1730 | `/mikrotik_backups` | GET | `list_backups` |
| 1743 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1747 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1826 | `/rclone_status` | GET | `get_rclone_status` |
| 1838 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1851 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1862 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1870 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1886 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1906 | `/restart_flask` | POST | `restart_flask` |
| 2073 | `/jw/flush` | POST | `jw_flush_ram` |
| 2078 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2093 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2172 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2202 | `/bms/history` | GET | `get_bms_history` |
| 2231 | `/jw/control` | POST | `jw_control` |
| 2251 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2283 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2305 | `/static/<path:filename>` | GET | `custom_static` |
| 2794 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2800 | `/solar/live` | GET | `get_solar_live_data` |
| 2804 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2906 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2915 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2955 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2971 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 3020 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 3040 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 3049 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 3061 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 3071 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3091 | `/api/speak` | POST | `manual_speak` |
| 3298 | `/power/live` | GET | `power_live` |
| 3303 | `/power/rescan` | POST | `power_rescan` |
| 3308 | `/power/graph` | GET | `power_graph` |
| 3329 | `/api/isp_status` | GET,POST | `update_isp` |
| 3396 | `/api/get_isp_status` | GET | `get_isp` |
| 3408 | `/api/glance` | GET | `get_dashboard_glance` |
| 3593 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3610 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3737 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3970 | `/api/hotspot/status` | GET | `hotspot_status` |
| 4016 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 4084 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 4095 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4239 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4347 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4607 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4630 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4643 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4665 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4690 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4699 | `/api/alerts/test` | POST | `test_alert` |
| 4782 | `/api/phone_speak` | POST | `phone_speak` |
| 4810 | `/api/list_sfx` | GET | `list_sfx` |
| 4826 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4868 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4900 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4910 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4922 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 5104 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5138 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5146 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5162 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5196 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5257 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5288 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5300 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5359 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5434 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5438 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5468 | `/api/camera/stream` | GET | `camera_stream` |
| 5472 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5511 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5569 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5608 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5614 | `/api/camera/delete` | POST | `delete_3drecords` |
| 6096 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 6107 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6123 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6156 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6208 | `/api/printers/status` | GET | `api_printers_status` |
| 6248 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6259 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6285 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6323 | `/api/mikrotik/init_globals` | GET,POST | `api_mikrotik_init_globals` |
| 6555 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 83 `_parse_pairs()`
- 94 `get_api()`
- 121 `cleanup_gpio()`
- 153 `_gzip_static_file()`
- 176 `compress_response()`
- 224 `_cache_get()`
- 233 `_cache_set()`
- 239 `_cache_invalidate()`
- 262 `enforce_auth_session()`
- 279 `enforce_proxy_host_fallback()`
- 309 `load_inv_fan_settings()`
- 329 `save_inv_fan_settings()`
- 335 `monitor_inverter_fan()`
- 366 `trigger_inv_tuya_device()`
- 395 `load_fan_settings()`
- 426 `save_fan_settings()`
- 435 `monitor_fan()`
- 498 `get_nas_work_mode()`
- 507 `set_nas_work_mode()`
- 514 `get_cached_cpu_temp()`
- 521 `get_system_resources()`
- 552 `save_battery_settings()`
- 564 `load_battery_settings()`
- 581 `log_event()`
- 584 `start_charger()`
- 594 `stop_charger()`
- 600 `timer_thread()`
- 621 `wake_on_lan()`
- 637 `load_app_settings()`
- 646 `save_app_settings()`
- 1487 `get_hotspot_user_for_client()`
- 1541 `is_pldt_active()`
- 1770 `_legacy_sync_blocked()`
- 1780 `_scripts_needing_missing_mount()`
- 1803 `check_sync_log()`
- 1961 `_save_jw_settings()`
- 1973 `load_jw_config()`
- 2002 `jw_timer_thread()`
- 2023 `_jw_relay_on()`
- 2026 `_jw_mark_stopped()`
- 2035 `_jw_telemetry_fresh()`
- 2039 `_jw_apply_charge_control()`
- 2066 `_jw_periodic_charge_check()`
- 2350 `flush_solar_pending()`
- 2371 `solar_watchdog_thread()`
- 2402 `solar_notice()`
- 2407 `temperature_push()`
- 2411 `_solar_alarm_channels()`
- 2426 `clean_pf_val()`
- 2434 `solar_polling_thread()`
- 2870 `load_cctv_mappings()`
- 2877 `save_cctv_mappings()`
- 2883 `execute_trickle_pulse()`
- 2902 `_cctv_signed_in()`
- 2997 `prewarm_cctv_tts_phrases()`
- 3004 `get_cctv_alarm_manager()`
- 3115 `scan_for_power_meters()`
- 3148 `power_polling_thread()`
- 3454 `load_dito_settings()`
- 3467 `save_dito_settings()`
- 3476 `get_dito_yearly_file()`
- 3481 `load_dito_history()`
- 3491 `append_dito_hourly_delta()`
- 3515 `get_dito_hw_bytes()`
- 3550 `sync_dito_usage_delta()`
- 3579 `dito_hourly_sync_daemon()`
- 3674 `dito_reminder_thread()`
- 3850 `_normalize_mac()`
- 3853 `_is_globally_unique_mac()`
- 3859 `_classify_iot_vendor()`
- 3870 `_ros_time_to_seconds()`
- 3882 `_save_enroll_disk_state()`
- 3898 `_load_enroll_disk_state()`
- 3915 `_sync_mt_enroll_globals()`
- 3953 `_read_mt_enroll_globals()`
- 4375 `_is_env_configured()`
- 4379 `send_pushover_notification()`
- 4400 `send_cctv_pushover()`
- 4403 `get_cctv_telegram_config()`
- 4408 `get_cctv_channel_status()`
- 4419 `fetch_cctv_snapshot()`
- 4465 `_shrink_snapshot_for_telegram()`
- 4487 `_tg_extract_migrated_id()`
- 4492 `send_ntfy_cctv()`
- 4502 `send_telegram_notification()`
- 4579 `load_alert_settings()`
- 4705 `say()`
- 4887 `load_eq_settings()`
- 4896 `save_eq_settings()`
- 4994 `run_fire_sequence()`
- 5046 `smoke_alarm_local_thread()`
- 5074 `smoke_alert_is_real()`
- 5178 `load_boarder_vouchers()`
- 5188 `save_boarder_vouchers()`
- 5456 `gen_tapo_stream()`
- 5487 `is_ffmpeg_running()`
- 5505 `scheduled_timelapse_stop()`
- 5679 `save_printer_settings()`
- 5690 `_fmt_duration_hms()`
- 5699 `_fmt_est_finish()`
- 5708 `_trigger_tuya_poweroff()`
- 5721 `_elegoo_mqtt_worker()`
- 5922 `_printer_monitor_worker()`
- 6083 `_obico_alert()`
- 6363 `_flush_ram_on_exit()`
- 6382 `_flush_jw_ram_on_exit()`
- 6391 `_sigterm_handler()`
- 6399 `_sync_jw_breaker_hardware_state()`
- 6429 `_seed_jw_from_log_and_start_watchdog()`
- 6488 `load_nas_lifepo4_shutdown()`
- 6507 `save_nas_lifepo4_shutdown()`
- 6512 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 592 thread `timer_thread`
- 697 thread `do_reboot`
- 834 thread `jw_timer_thread`
- 876 thread `jw_timer_thread`
- 1920 thread `do_exit`
- 2064 thread `jw_timer_thread`
- 2245 thread `jw_timer_thread`
- 2383 thread `solar_watchdog_thread`
- 2792 thread `solar_polling_thread`
- 2985 thread `execute_trickle_pulse`
- 3295 thread `power_polling_thread`
- 3591 thread `dito_hourly_sync_daemon`
- 3951 thread `_bg_ssh_sync`
- 4779 thread `run_tts`
- 4857 thread `run_sfx_player`
- 4969 thread `run_siren_sequence`
- 5068 thread `run_fire_sequence`
- 5112 thread `lambda`
- 5135 thread `hybrid_verify_and_trigger`
- 6079 thread `_printer_monitor_worker`
- 6080 thread `_elegoo_mqtt_worker`
- 6480 thread `_jw_stale_watchdog`
- 6570 thread `monitor_fan`
- 6583 thread `monitor_fan`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## cctv_alarm.py (570 lines)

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
- 547 `status_for_role()`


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


## jw_charge.py (88 lines)

**Other top-level functions**

- 27 `parse_hhmm()`
- 37 `in_window()`
- 44 `_num()`
- 51 `is_locked_today()`
- 57 `decide()`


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


## solar_health.py (212 lines)

**Other top-level functions**

- 27 `setup()`
- 44 `flush()`
- 50 `_poll_loop()`
- 64 `_upkeep_loop()`
- 94 `_signed_in()`
- 98 `_forecast_kwh()`
- 106 `solar_health()`
- 126 `solar_alarm_list()`
- 138 `solar_alarm_test()`
- 155 `solar_trend()`
- 173 `_trend_row()`
- 186 `solar_cleanings()`
- 206 `delete_solar_cleaning()`

**Background threads started**

- 39 thread `_poll_loop`
- 40 thread `_upkeep_loop`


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


## solar_store.py (148 lines)


## solar_weather.py (47 lines)

**Other top-level functions**

- 17 `parse_weather()`
- 34 `fetch_recent()`
- 39 `fetch_history()`
- 43 `_get()`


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


## tests/test_elegoo_mqtt.py (109 lines)

**Other top-level functions**

- 18 `_load_code()`
- 77 `run()`


## tests/test_goodwe_local.py (68 lines)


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


## tests/test_secret_fields.py (183 lines)

**Other top-level functions**

- 24 `write()`
- 29 `read()`


## tests/test_smoke_alarm.py (92 lines)

**Other top-level functions**

- 20 `status()`


## tests/test_solar_alarms.py (143 lines)


## tests/test_solar_api.py (69 lines)


## tests/test_solar_health.py (114 lines)

**Other top-level functions**

- 15 `day_samples()`
- 25 `rows()`


## tests/test_solar_recorder.py (65 lines)


## tests/test_solar_source.py (96 lines)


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


## tests/test_tts_engine.py (167 lines)


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `access_control.py` | 263 |  |
| `alert_routes.py` | 221 |  |
| `app.py` | 6587 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 570 |  |
| `cctv_clients.py` | 352 |  |
| `generate_daily_codes.py` | 102 |  |
| `goodwe_local.py` | 210 |  |
| `hotspot_sync.py` | 359 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 88 |  |
| `make_system_backup.sh` | 90 |  |
| `movies_gate.py` | 86 |  |
| `nas_backup_status.py` | 118 |  |
| `net_monitor.py` | 106 |  |
| `ntfy_alerts.py` | 183 |  |
| `obico_power.py` | 179 |  |
| `patch_goodwe.py` | 23 |  |
| `patch_worker.py` | 1 |  |
| `probe_endpoints.py` | 55 |  |
| `run_with_env.sh` | 7 |  |
| `safe_fields.py` | 68 |  |
| `sems_client.py` | 264 |  |
| `sniff.py` | 24 |  |
| `sniff_elegoo.py` | 23 |  |
| `solar_advisor.py` | 161 |  |
| `solar_alarms.py` | 191 |  |
| `solar_daily.py` | 89 |  |
| `solar_health.py` | 212 |  |
| `solar_model.py` | 48 |  |
| `solar_recorder.py` | 126 |  |
| `solar_source.py` | 100 |  |
| `solar_store.py` | 148 |  |
| `solar_weather.py` | 47 |  |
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
| `py/make_backup.py` | 185 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 43 |  |
| `static/css/alert_routes.css` | 35 |  |
| `static/css/app_setup.css` | 74 |  |
| `static/css/christmas.css` | 57 |  |
| `static/css/custom.css` | 265 |  |
| `static/css/home.css` | 426 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 106 |  |
| `static/css/ntfy_alerts.css` | 16 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/printers.css` | 253 |  |
| `static/css/solar_health.css` | 55 |  |
| `static/css/theme.css` | 287 |  |
| `static/css/tts_speak.css` | 42 |  |
| `static/js/alert_routes.js` | 163 |  |
| `static/js/app_setup.js` | 88 |  |
| `static/js/cctv-mse.js` | 284 |  |
| `static/js/cctv-player.js` | 347 |  |
| `static/js/cctv-preview.js` | 74 |  |
| `static/js/cctv_alarm.js` | 442 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/ntfy_alerts.js` | 79 |  |
| `static/js/obico_power.js` | 77 |  |
| `static/js/powerline.js` | 132 |  |
| `static/js/scripts.js` | 6211 |  |
| `static/js/solar_alarms.js` | 96 |  |
| `static/js/solar_health.js` | 238 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `static/js/tts_speak.js` | 86 |  |
| `templates/index.html` | 2378 | RM OPi Control Panel |
| `templates/movies_denied.html` | 72 | Not allowed · RM Movies |
| `tests/app_harness.py` | 62 |  |
| `tests/app_setup.test.js` | 31 |  |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/enroll_escaping.test.js` | 70 |  |
| `tests/enroll_scan.test.js` | 59 |  |
| `tests/printers_tab.test.js` | 43 |  |
| `tests/test_access_control.py` | 205 |  |
| `tests/test_cctv_alarm.py` | 357 |  |
| `tests/test_elegoo_mqtt.py` | 109 |  |
| `tests/test_goodwe_local.py` | 68 |  |
| `tests/test_med_admin.py` | 100 |  |
| `tests/test_med_engine.py` | 215 |  |
| `tests/test_med_schedule.py` | 100 |  |
| `tests/test_movies_gate.py` | 99 |  |
| `tests/test_no_private_ips.py` | 19 |  |
| `tests/test_ntfy_alerts.py` | 139 |  |
| `tests/test_ntfy_hooks.py` | 180 |  |
| `tests/test_obico_power.py` | 153 |  |
| `tests/test_secret_fields.py` | 183 |  |
| `tests/test_smoke_alarm.py` | 92 |  |
| `tests/test_solar_alarms.py` | 143 |  |
| `tests/test_solar_api.py` | 69 |  |
| `tests/test_solar_health.py` | 114 |  |
| `tests/test_solar_recorder.py` | 65 |  |
| `tests/test_solar_source.py` | 96 |  |
| `tests/test_solar_watchdog.py` | 98 |  |
| `tests/test_spotify_controls.py` | 116 |  |
| `tests/test_spotify_hub.py` | 314 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 167 |  |


## med_reminder/templates/admin.html (63 lines)


## med_reminder/templates/med_form.html (99 lines)


## med_reminder/templates/now.html (75 lines)


## templates/index.html (2378 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 164 | `member-panel-tab` |
| 440 | `relay-control-tab` |
| 452 | `james-watt-tab` |
| 579 | `solar-tab` |
| 771 | `alerts-tab` |
| 926 | `tts-tab` |
| 1078 | `nas-tab` |
| 1270 | `cctv-tab` |
| 1381 | `printers-tab` |
| 1743 | `mikrotik-tab` |
| 1792 | `backup-tab` |
| 1802 | `unraid-tab` |
| 1819 | `settings-tab` |
| 1987 | `info-tab` |
| 2018 | `enroll-devices-tab` |
| 2093 | `wifi-codes-tab` |
| 2112 | `hotlines-tab` |

**Landmark comments**

- 62 <!-- PWA Settings -->
- 162 <!-- 1. MEMBER TAB -->
- 339 <!-- 2. SYSTEM RESOURCES TAB -->
- 343 <!-- 3. TUYA DEVICES TAB -->
- 356 <!-- 4. FAN SETTINGS TAB -->
- 359 <!-- 1. CPU FAN BOX -->
- 393 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 439 <!-- 5. MANUAL RELAY TAB -->
- 446 <!-- Empty container for JavaScript to populate safely -->
- 450 <!-- 6. JAMES WATT TAB -->
- 486 <!-- NEW: AUTO CHARGE SETTINGS -->
- 517 <!-- DISCHARGE CONTROL SECTION -->
- 577 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 616 <!-- Solar health: cleaning, strings, inverter, grid, battery (solar_health -->
- 660 <!-- Inverter and battery alarms (solar_alarms.js) -->
- 675 <!-- Expanded 8-Card Detailed Telemetry -->
- 723 <!-- Chart Toggle Chips -->
- 757 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 769 <!-- 8. ALERTS TAB -->
- 774 <!-- Where each alert goes (alert_routes.js) -->
- 826 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 845 <!-- Added Column Header -->
- 850 <!-- Dynamic schedule rows load here -->
- 861 <!-- Phone notifications (ntfy_alerts.js) -->
- 873 <!-- NEW LED STATUS INDICATOR -->
- 920 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 924 <!-- 10. SPEAKER TAB -->
- 934 <!-- Hidden Native HTML5 Audio Player Element -->
- 937 <!-- Output target (also used by saved phrases and the soundboard) -->
- 950 <!-- Main actions: Stop + Speak -->
- 960 <!-- Adjust voice (collapsed by default; tts_speak.js) -->
- 1001 <!-- Below the fold: saved phrases + soundboard -->
- 1003 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 1019 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 1031 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 1039 <!-- ADD SAVED PHRASE MODAL -->
- 1076 <!-- 11. NAS TAB -->
- 1102 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1268 <!-- 12. CCTV TAB -->
- 1380 <!-- 12.5 3D PRINTER CAM TAB -->
- 1391 <!-- Snapmaker U1 Card -->
- 1515 <!-- Elegoo Centauri Carbon 2 Card -->
- 1624 <!-- Tapo C100 Stream & Timelapse -->
- 1644 <!-- Recording Indicator Badge -->
- 1653 <!-- Live Stream Screen -->
- 1664 <!-- Action Controls with Auto-Stop Timer -->
- 1706 <!-- Saved Recordings & Timelapses Explorer -->
- 1739 <!-- 13. MIKROTIK TAB -->
- 1741 <!-- 13. MIKROTIK TAB -->
- 1746 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1756 <!-- Priority Scripts Box -->
- 1764 <!-- Other Scripts Box -->
- 1772 <!-- System Telemetry -->
- 1780 <!-- Backups Section -->
- 1789 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1800 <!-- 15. UNRAID TAB -->
- 1817 <!-- 16. SETTINGS TAB -->
- 1855 <!-- Spotify on the Nest Hub -->
- 1912 <!-- DITO Mobile Data Budget Config -->
- 1966 <!-- Restart: one button, then a dialog asks what to restart (admin only) -->
- 1985 <!-- 17. ENERGY MONITOR TAB -->
- 2016 <!-- 18. ENROLL DEVICE TAB -->
- 2043 <!-- Primary Detected New IoT Devices Table -->
- 2063 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2092 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2111 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2162 <!-- VIEW 2: In-Page Detail View -->
- 2198 <!-- QR Code & Link Modal -->
- 2206 <!-- QR Code Container -->
- 2209 <!-- Action Buttons Row -->
- 2230 <!-- App setup window (app_setup.js sets the download links for the device) -->
- 2279 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2290 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 1040 modal `tts-phrase-modal`
- 2179 modal `safety-modal`
- 2183 modal `modal-filename`
- 2199 modal `qr-modal`
- 2224 modal `modal-toast-msg`


## templates/movies_denied.html (72 lines)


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


## static/js/cctv_alarm.js (442 lines)

**Functions**

- 14 `esc()`
- 20 `setFeedback()`
- 27 `setStatusPill()`
- 35 `currentCameraOptions()`
- 51 `buildCamOptionsHtml()`
- 57 `syncScheduleCamLabels()`
- 65 `createScheduleRowEl()`
- 90 `updateEmptyScheduleNotice()`
- 105 `addCctvScheduleRow()`
- 114 `removeCctvScheduleRow()`
- 123 `isAdminUser()`
- 129 `syncAdminVisibility()`
- 152 `renderBar()`
- 188 `renderForm()`
- 268 `renderEvents()`
- 287 `apiJson()`
- 300 `fetchStatus()`
- 313 `setCctvAlarmMode()`
- 327 `saveCctvAlarmConfig()`
- 376 `testCctvAlarmChannel()`
- 394 `toggleCctvAlarmDrawer()`
- 407 `startCctvAlarmPolling()`
- 419 `stopCctvAlarmPolling()`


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


## static/js/powerline.js (132 lines)

**Functions**

- 7 `syncLine()`
- 21 `tickClock()`
- 31 `num()`
- 39 `describeFlow()`
- 49 `syncLine1()`
- 97 `syncPower()`
- 114 `applyTheme()`


## static/js/scripts.js (6211 lines)

**Sections**

- 57 section: 1. AUTHENTICATION
- 59 section: List of all tabs in your system
- 210 section: 2. TABS LOGIC
- 251 section: 3. SYSTEM RESOURCES & VISIBILITY HELPERS
- 337 section: 4. FAN SETTINGS
- 503 section: 5. TUYA DEVICES
- 566 section: 6. RESTART
- 604 section: 7. RELAY CONTROL
- 668 section: 8. NAS CONTROL & HEALTH
- 875 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 1048 section: 10. BATTERY TIMERS
- 1089 section: 11. BACKUP MONITORING
- 1171 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1195 section: 13. UNRAID SCRIPTS
- 1260 section: 14. HDD SPIN STATUS LOGIC
- 1328 section: 15. JAMES WATT / BMS
- 2150 section: 17. CONSOLIDATED MASTER INIT
- 2153 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2503 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2638 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2730 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3464 section: UNIFIED GLANCE TELEMETRY WORKER
- 3951 section: 20. GOODWE SOLAR GRAPH
- 4637 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4885 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5451 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5628 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5723 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 6005 section: URL Hash Tab Router & Refresh Persistence
- 6026 section: James Watt Ideal Diode Discharge Control
- 6147 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

**Functions**

- 4 `returnToLogin()`
- 30 `getLocalLANIP()`
- 90 `logout()`
- 121 `populateSettingsMenu()`
- 150 `saveAppSettings()`
- 203 `showControlPanel()`
- 212 `showTab()`
- 253 `isPanelActive()`
- 259 `isTabVisible()`
- 266 `loadScriptOnce()`
- 277 `ensureChartJs()`
- 279 `ensureQrCodeJs()`
- 283 `ensureHlsJs()`
- 290 `refreshSystemResources()`
- 303 `setTxt()`
- 328 `formatBytes()`
- 339 `loadFanSettings()`
- 352 `setCpuFanLed()`
- 360 `populateFanSettings()`
- 391 `fetchCpuTemp()`
- 425 `getTuyaDevices()`
- 439 `loadInvFanSettings()`
- 505 `runWizard()`
- 519 `loadDevices()`
- 556 `sendTuyaCommand()`
- 570 `openRestartDialog()`
- 574 `confirmRestart()`
- 580 `restartOrangePi()`
- 585 `restartFlaskServer()`
- 606 `toggleRelay()`
- 619 `updateRelayIndicators()`
- 670 `sendNasCommand()`
- 699 `confirmNasAction()`
- 705 `updateNasStatus()`
- 751 `toggleSafetyMode()`
- 768 `updateServiceHealth()`
- 823 `toggleWorkMode()`
- 854 `fetchWorkModeStatus()`
- 883 `toggleMikrotikRouter()`
- 904 `updateMTInfo()`
- 916 `loadMikroTikScripts()`
- 963 `runMikroTikScript()`
- 983 `loadBackups()`
- 1003 `openUploadModal()`
- 1027 `closeModal()`
- 1032 `executeUpload()`
- 1050 `saveTime()`
- 1058 `updateBattery()`
- 1091 `updateBackupStatus()`
- 1173 `triggerManualBackup()`
- 1197 `loadUnraidScripts()`
- 1231 `runUnraidScript()`
- 1262 `updateDiskStatus()`
- 1295 `wakeDisk()`
- 1316 `setDiskWakingUI()`
- 1334 `getChartConfig()`
- 1385 `loadBMSGraph()`
- 1424 `switchJwUi()`
- 1430 `saveJwConfig()`
- 1478 `jwAction()`
- 1486 `pollJw()`
- 1542 `sendTTS()`
- 1580 `parseRateNum()`
- 1586 `formatRateParam()`
- 1591 `updateRateLabel()`
- 1600 `syncRateSliders()`
- 1614 `changeTtsRate()`
- 1623 `syncVoiceDropdowns()`
- 1634 `changeTtsVoice()`
- 1643 `saveVoiceSetting()`
- 1681 `loadAlertCacheStatus()`
- 1704 `cacheAlertPhrasesNow()`
- 1747 `loadSavedTtsPhrases()`
- 1756 `renderSavedTtsPhrases()`
- 1806 `openAddPhraseModal()`
- 1825 `closeAddPhraseModal()`
- 1830 `saveNewTtsPhrase()`
- 1868 `playSavedTtsPhrase()`
- 1912 `deleteSavedTtsPhrase()`
- 1920 `adjustTtsTabVolume()`
- 1936 `dispatchTtsAnnouncement()`
- 1946 `toggleSfxOutputRoute()`
- 1976 `loadDynamicSoundboardButtons()`
- 1998 `renderSoundboardGrid()`
- 2025 `sendPhoneTTS()`
- 2090 `triggerSoundEffect()`
- 2135 `stopAllActiveAudio()`
- 2155 `_parseHashAndCam()`
- 2168 `getRequestedHashTab()`
- 2262 `initDashboardUI()`
- 2362 `runDashboardInitialization()`
- 2371 `scheduleIdlePrefetch()`
- 2372 `runPrefetch()`
- 2509 `loadDashWifiCodes()`
- 2532 `copyDashCode()`
- 2574 `copyModalLinkOnly()`
- 2584 `legacyCopyFallback()`
- 2598 `triggerWebShare()`
- 2611 `showModalToast()`
- 2626 `closeQrModal()`
- 2640 `saveNetworkConfig()`
- 2662 `loadNetworkSettings()`
- 2687 `populateTuyaSelector()`
- 2735 `addCctvMappingRow()`
- 2780 `prebuildTuyaDropdownCache()`
- 2880 `fireCctvOverlayAction()`
- 2892 `hydrateCctvOverlayButtons()`
- 2916 `fetchCctvMappings()`
- 2917 `hydrateCctvOnly()`
- 3027 `enterFullscreen()`
- 3088 `renderMemberTuyaGrid()`
- 3112 `toggleMemberTuya()`
- 3123 `launchApp()`
- 3165 `rescanPowerMeters()`
- 3175 `pollPowerData()`
- 3237 `loadPowerGraph()`
- 3354 `updatePldtIcmp()`
- 3392 `updateDitoTelemetry()`
- 3424 `loadDitoSettings()`
- 3439 `updateIspStatus()`
- 3466 `updateDashboardGlance()`
- 3550 `loadHotspotProfileStatus()`
- 3596 `toggleHotspotProfile()`
- 3624 `setEnrollButtonsUi()`
- 3644 `updateEnrollTimerDisplay()`
- 3659 `startLocalEnrollCountdown()`
- 3671 `stopLocalEnrollCountdown()`
- 3679 `toggleFilteredDevicesDrawer()`
- 3699 `syncEnrollmentStateFromRouter()`
- 3726 `startHotspotEnrollScan()`
- 3765 `stopHotspotEnrollScan()`
- 3794 `escapeHtml()`
- 3800 `renderEnrollRow()`
- 3840 `pollHotspotEnrollCandidates()`
- 3888 `confirmHotspotEnroll()`
- 3957 `solarTimeTick()`
- 3962 `loadSolarGraph()`
- 4091 `toggleSolarDataset()`
- 4099 `applySolarPayloadToUI()`
- 4102 `setTxt()`
- 4178 `setSolarStatusBadges()`
- 4213 `updateSolarDashboard()`
- 4219 `setTxt()`
- 4301 `updateSolarLiveCards()`
- 4305 `loadAlertSettings()`
- 4344 `saveAlertSettings()`
- 4379 `testAlertAudio()`
- 4386 `addMuteScheduleRow()`
- 4420 `sendPtzCmd()`
- 4430 `initRelayGrid()`
- 4434 `renderRow()`
- 4464 `loadAutomatedCctvGrid()`
- 4495 `renderCctvFrames()`
- 4581 `launchICSeeApp()`
- 4619 `toggleCctvStreamQuality()`
- 4641 `destroyAllCctvStreams()`
- 4669 `parkCctvStreams()`
- 4675 `closeCctvModal()`
- 4688 `openCctvConsoleWithTimeout()`
- 4733 `setLoginState()`
- 4745 `handleGoogleAuthResponse()`
- 4796 `loadEarthquakeSettings()`
- 4822 `saveEarthquakeSettings()`
- 4839 `stopEarthquakeAlarm()`
- 4846 `testEarthquakeTrigger()`
- 4852 `testFireTrigger()`
- 4864 `pollEmergencyStatus()`
- 5123 `showHotlineDetails()`
- 5199 `backToHotlineCategories()`
- 5207 `confirmDial()`
- 5213 `triggerMenuNudge()`
- 5221 `setupMenuNudgeCancellation()`
- 5227 `killAnimation()`
- 5242 `setupSwipeTabNavigation()`
- 5252 `navigateTabs()`
- 5300 `isZoomed()`
- 5301 `swipeBlocked()`
- 5371 `submitTvQuickConnect()`
- 5410 `initSwipeHint()`
- 5432 `dismissSwipeHint()`
- 5456 `initCam3dTab()`
- 5481 `teardownCam3dTab()`
- 5494 `checkCam3dStatus()`
- 5542 `triggerCam3dTimelapse()`
- 5572 `renderVideoList()`
- 5598 `toggleSelectAllVideos()`
- 5602 `deleteSelectedVideos()`
- 5632 `initPrinterTelemetry()`
- 5639 `togglePrinterMonitoring()`
- 5653 `powerOffPrinter()`
- 5682 `powerOnPrinter()`
- 5725 `populatePrinterDropdownsFromCctvCache()`
- 5759 `fetchPrinterStatus()`
- 5931 `savePrinterRule()`
- 6007 `initHashTabRouter()`
- 6028 `updateJwDischargeBadge()`
- 6040 `initJwDischargeUI()`
- 6062 `saveJwDischargeConfig()`
- 6072 `jwDischargeAction()`
- 6108 `changeCctvStreamMode()`
- 6118 `forceAutoplayCctvIframe()`
- 6122 `kickVideo()`
- 6151 `togglePrinterCamera()`
- 6174 `pullFrame()`
- 6203 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`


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


## static/js/tts_speak.js (86 lines)

**Functions**

- 8 `isAdmin()`
- 10 `rateText()`
- 16 `voiceName()`
- 22 `updateSummary()`
- 31 `setRate()`
- 37 `applyRole()`
- 44 `applyDefaults()`


## tests/app_setup.test.js (31 lines)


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


## tests/printers_tab.test.js (43 lines)

**Functions**

- 11 `openPrintersTab()`

