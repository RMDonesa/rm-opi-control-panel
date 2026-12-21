# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## access_control.py (268 lines)

**Other top-level functions**

- 138 `level_for()`
- 145 `same_origin()`
- 156 `_token_ok()`
- 166 `_grace_group()`
- 174 `_home_page_origin()`
- 186 `_log_grace()`
- 194 `_deny()`
- 198 `_check_device()`
- 219 `check_access()`
- 239 `add_security_headers()`
- 265 `init_app()`


## alert_routes.py (221 lines)

**Other top-level functions**

- 165 `_run_all()`
- 175 `setup()`
- 183 `_admin_only()`
- 189 `alert_routes()`
- 202 `alert_routes_test()`

**Background threads started**

- 160 thread `_run_all`


## app.py (6711 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 66-136 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 138-498 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 500-656 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 658-1241 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1243-1421 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1423-1948 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1950-2923 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2925-3184 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3186-3401 | 9. POWER MONITORING GLOBALS |
| 3403-3487 | 10. OTHERS |
| 3489-3532 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3534-4967 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4969-5066 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 5068-5235 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5237-5249 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5251-5265 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5267-5389 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5391-5435 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5437-5534 | 14. JELLYFIN/immich login |
| 5536-5721 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5723-6406 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6408-6711 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 661 | `/robots.txt` | GET | `robots_txt` |
| 668 | `/` | GET | `home` |
| 677 | `/tv` | GET | `tv_page` |
| 686 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 695 | `/restart` | POST | `restart` |
| 718 | `/system_resources` | GET | `system_resources` |
| 728 | `/load_devices` | GET | `load_devices` |
| 737 | `/run_wizard` | POST | `run_wizard` |
| 756 | `/send_tuya_command` | POST | `send_tuya_command` |
| 776 | `/command` | GET,POST | `handle_command` |
| 831 | `/toggle_relay` | POST | `relay_control` |
| 865 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 875 | `/control_relay` | POST | `control_relay` |
| 917 | `/relay_status` | GET | `relay_status` |
| 928 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 935 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 942 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 954 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 963 | `/get_fan_settings` | GET | `get_fan_settings` |
| 979 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 986 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 995 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 1026 | `/battery_settings` | GET | `get_all_battery_settings` |
| 1030 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1043 | `/login` | POST | `google_oauth_login` |
| 1086 | `/logout` | POST | `backend_logout` |
| 1108 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1133 | `/api/spotify/play` | POST | `spotify_play` |
| 1152 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1158 | `/api/spotify/control` | POST | `spotify_control` |
| 1171 | `/api/spotify/now` | GET | `spotify_now` |
| 1180 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1204 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1211 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1221 | `/spotify/login` | GET | `spotify_login` |
| 1230 | `/spotify/callback` | GET | `spotify_callback` |
| 1251 | `/nas/control` | POST | `nas_control` |
| 1277 | `/nas/health` | GET | `nas_health_check` |
| 1303 | `/nas_status` | GET | `nas_status` |
| 1316 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1348 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1369 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1398 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1404 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1411 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1426 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1471 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1581 | `/api/stamp_lan_ip` | POST | `api_stamp_lan_ip` |
| 1593 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1701 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1727 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1755 | `/mikrotik_backups` | GET | `list_backups` |
| 1768 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1772 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1851 | `/rclone_status` | GET | `get_rclone_status` |
| 1863 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1876 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1887 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1895 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1911 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1931 | `/restart_flask` | POST | `restart_flask` |
| 2116 | `/jw/flush` | POST | `jw_flush_ram` |
| 2121 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2136 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2215 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2245 | `/bms/history` | GET | `get_bms_history` |
| 2274 | `/jw/control` | POST | `jw_control` |
| 2297 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2329 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2351 | `/static/<path:filename>` | GET | `custom_static` |
| 2854 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2860 | `/solar/live` | GET | `get_solar_live_data` |
| 2864 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2966 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2975 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 3015 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 3031 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 3103 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 3123 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 3132 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 3144 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 3154 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3174 | `/api/speak` | POST | `manual_speak` |
| 3381 | `/power/live` | GET | `power_live` |
| 3386 | `/power/rescan` | POST | `power_rescan` |
| 3391 | `/power/graph` | GET | `power_graph` |
| 3412 | `/api/isp_status` | GET,POST | `update_isp` |
| 3479 | `/api/get_isp_status` | GET | `get_isp` |
| 3491 | `/api/glance` | GET | `get_dashboard_glance` |
| 3684 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3701 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3828 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 4061 | `/api/hotspot/status` | GET | `hotspot_status` |
| 4107 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 4175 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 4186 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4330 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4438 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4698 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4721 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4734 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4756 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4781 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4790 | `/api/alerts/test` | POST | `test_alert` |
| 4873 | `/api/phone_speak` | POST | `phone_speak` |
| 4901 | `/api/list_sfx` | GET | `list_sfx` |
| 4917 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4959 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4991 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 5001 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 5013 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 5197 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5231 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5239 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5255 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5289 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5350 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5381 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5393 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5452 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5527 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5531 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5561 | `/api/camera/stream` | GET | `camera_stream` |
| 5565 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5604 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5662 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5701 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5707 | `/api/camera/delete` | POST | `delete_3drecords` |
| 6201 | `/api/printer_videos/status` | GET | `api_printer_videos_status` |
| 6207 | `/api/printer_videos/sync` | POST | `api_printer_videos_sync` |
| 6212 | `/api/printer_videos/delete` | POST | `api_printer_videos_delete` |
| 6221 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 6232 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6248 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6281 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6333 | `/api/printers/status` | GET | `api_printers_status` |
| 6373 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6384 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6410 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6448 | `/api/mikrotik/init_globals` | GET,POST | `api_mikrotik_init_globals` |
| 6679 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 90 `_parse_pairs()`
- 101 `get_api()`
- 128 `cleanup_gpio()`
- 160 `_gzip_static_file()`
- 183 `compress_response()`
- 231 `_cache_get()`
- 240 `_cache_set()`
- 246 `_cache_invalidate()`
- 269 `enforce_auth_session()`
- 286 `enforce_proxy_host_fallback()`
- 316 `load_inv_fan_settings()`
- 336 `save_inv_fan_settings()`
- 342 `monitor_inverter_fan()`
- 373 `trigger_inv_tuya_device()`
- 402 `load_fan_settings()`
- 433 `save_fan_settings()`
- 442 `monitor_fan()`
- 505 `get_nas_work_mode()`
- 514 `set_nas_work_mode()`
- 521 `get_cached_cpu_temp()`
- 528 `get_system_resources()`
- 559 `save_battery_settings()`
- 571 `load_battery_settings()`
- 588 `log_event()`
- 591 `start_charger()`
- 601 `stop_charger()`
- 607 `timer_thread()`
- 628 `wake_on_lan()`
- 644 `load_app_settings()`
- 653 `save_app_settings()`
- 1512 `get_hotspot_user_for_client()`
- 1566 `is_pldt_active()`
- 1795 `_legacy_sync_blocked()`
- 1805 `_scripts_needing_missing_mount()`
- 1828 `check_sync_log()`
- 1986 `_save_jw_settings()`
- 1998 `load_jw_config()`
- 2027 `jw_timer_thread()`
- 2048 `_jw_relay_on()`
- 2051 `_jw_mark_stopped()`
- 2064 `_jw_event()`
- 2079 `_jw_telemetry_fresh()`
- 2083 `_jw_apply_charge_control()`
- 2109 `_jw_periodic_charge_check()`
- 2396 `flush_solar_pending()`
- 2417 `solar_watchdog_thread()`
- 2455 `solar_notice()`
- 2460 `temperature_push()`
- 2464 `_solar_alarm_channels()`
- 2479 `clean_pf_val()`
- 2489 `should_alert_solar_insufficient()`
- 2494 `solar_polling_thread()`
- 2930 `load_cctv_mappings()`
- 2937 `save_cctv_mappings()`
- 2943 `execute_trickle_pulse()`
- 2962 `_cctv_signed_in()`
- 3055 `_cctv_clip_telegram()`
- 3067 `_cctv_emergency_telegram()`
- 3079 `prewarm_cctv_tts_phrases()`
- 3086 `get_cctv_alarm_manager()`
- 3198 `scan_for_power_meters()`
- 3231 `power_polling_thread()`
- 3545 `load_dito_settings()`
- 3558 `save_dito_settings()`
- 3567 `get_dito_yearly_file()`
- 3572 `load_dito_history()`
- 3582 `append_dito_hourly_delta()`
- 3606 `get_dito_hw_bytes()`
- 3641 `sync_dito_usage_delta()`
- 3670 `dito_hourly_sync_daemon()`
- 3765 `dito_reminder_thread()`
- 3941 `_normalize_mac()`
- 3944 `_is_globally_unique_mac()`
- 3950 `_classify_iot_vendor()`
- 3961 `_ros_time_to_seconds()`
- 3973 `_save_enroll_disk_state()`
- 3989 `_load_enroll_disk_state()`
- 4006 `_sync_mt_enroll_globals()`
- 4044 `_read_mt_enroll_globals()`
- 4466 `_is_env_configured()`
- 4470 `send_pushover_notification()`
- 4491 `send_cctv_pushover()`
- 4494 `get_cctv_telegram_config()`
- 4499 `get_cctv_channel_status()`
- 4510 `fetch_cctv_snapshot()`
- 4556 `_shrink_snapshot_for_telegram()`
- 4578 `_tg_extract_migrated_id()`
- 4583 `send_ntfy_cctv()`
- 4593 `send_telegram_notification()`
- 4670 `load_alert_settings()`
- 4796 `say()`
- 4978 `load_eq_settings()`
- 4987 `save_eq_settings()`
- 5086 `run_fire_sequence()`
- 5139 `smoke_alarm_local_thread()`
- 5167 `smoke_alert_is_real()`
- 5271 `load_boarder_vouchers()`
- 5281 `save_boarder_vouchers()`
- 5549 `gen_tapo_stream()`
- 5580 `is_ffmpeg_running()`
- 5598 `scheduled_timelapse_stop()`
- 5772 `save_printer_settings()`
- 5783 `_fmt_duration_hms()`
- 5792 `_fmt_est_finish()`
- 5801 `_trigger_tuya_poweroff()`
- 5814 `_elegoo_mqtt_worker()`
- 6020 `_printer_monitor_worker()`
- 6181 `_obico_alert()`
- 6488 `_flush_ram_on_exit()`
- 6507 `_flush_jw_ram_on_exit()`
- 6516 `_sigterm_handler()`
- 6524 `_sync_jw_breaker_hardware_state()`
- 6554 `_seed_jw_from_log_and_start_watchdog()`
- 6612 `load_nas_lifepo4_shutdown()`
- 6631 `save_nas_lifepo4_shutdown()`
- 6636 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 599 thread `timer_thread`
- 713 thread `do_reboot`
- 851 thread `jw_timer_thread`
- 894 thread `jw_timer_thread`
- 1945 thread `do_exit`
- 2107 thread `jw_timer_thread`
- 2290 thread `jw_timer_thread`
- 2429 thread `solar_watchdog_thread`
- 2852 thread `solar_polling_thread`
- 3045 thread `execute_trickle_pulse`
- 3378 thread `power_polling_thread`
- 3682 thread `dito_hourly_sync_daemon`
- 4042 thread `_bg_ssh_sync`
- 4870 thread `run_tts`
- 4948 thread `run_sfx_player`
- 5061 thread `run_siren_sequence`
- 5161 thread `run_fire_sequence`
- 5205 thread `lambda`
- 5228 thread `hybrid_verify_and_trigger`
- 6177 thread `_printer_monitor_worker`
- 6178 thread `_elegoo_mqtt_worker`
- 6604 thread `_jw_stale_watchdog`
- 6694 thread `monitor_fan`
- 6707 thread `monitor_fan`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## cctv_alarm.py (577 lines)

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
- 554 `status_for_role()`


## cctv_audio.py (173 lines)

**Other top-level functions**

- 40 `_member()`
- 44 `stream_names()`
- 59 `caps_for()`
- 64 `api_caps()`
- 70 `_known()`
- 75 `api_listen()`
- 104 `_clean_clips()`
- 113 `play_on_camera()`
- 122 `api_talk()`
- 153 `api_clip()`
- 168 `setup()`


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


## cctv_ptz.py (223 lines)

**Other top-level functions**

- 48 `_cam_lock()`
- 53 `_dvrip_param()`
- 62 `dvrip_session()`
- 96 `nudge_dvrip()`
- 108 `_onvif_post()`
- 116 `nudge_onvif()`
- 131 `_tapo_has_ptz()`
- 143 `has_ptz()`
- 159 `nudge()`
- 173 `api_cctv_ptz()`
- 210 `api_cctv_ptz_cams()`
- 219 `setup()`


## cctv_ptz_home.py (162 lines)

**Other top-level functions**

- 35 `_load()`
- 44 `_save()`
- 55 `note_move()`
- 60 `home_ids()`
- 64 `run_preset()`
- 77 `tick()`
- 100 `_loop()`
- 110 `api_cctv_ptz_home()`
- 148 `setup()`

**Background threads started**

- 161 thread `_loop`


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


## solar_load_advisor.py (317 lines)

**Other top-level functions**

- 27 `_num()`
- 31 `_fmt_dur()`
- 36 `_fmt_watts()`
- 40 `_hours_to_6am()`
- 45 `_load_profile()`
- 80 `_slot_model_w()`
- 88 `_today_signals()`
- 114 `_remaining_curve()`
- 155 `_safe_spare_w()`
- 168 `_simulate()`
- 186 `_runtime_from_soc()`
- 195 `_rate_day_loads()`
- 218 `_rate_night_loads()`
- 234 `build_load_advice()`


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


## tests/test_cctv_audio.py (136 lines)


## tests/test_cctv_clip.py (188 lines)


## tests/test_cctv_emergency.py (167 lines)

**Other top-level functions**

- 36 `make()`
- 42 `run_sync()`


## tests/test_cctv_nas_scripts.py (123 lines)


## tests/test_cctv_ptz.py (152 lines)

**Other top-level functions**

- 16 `make_client()`


## tests/test_cctv_ptz_home.py (136 lines)


## tests/test_elegoo_mqtt.py (115 lines)

**Other top-level functions**

- 18 `_load_code()`
- 77 `run()`


## tests/test_goodwe_local.py (68 lines)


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


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `access_control.py` | 268 |  |
| `alert_routes.py` | 221 |  |
| `app.py` | 6711 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 577 |  |
| `cctv_audio.py` | 173 |  |
| `cctv_clients.py` | 352 |  |
| `cctv_clip.py` | 181 |  |
| `cctv_emergency.py` | 199 |  |
| `cctv_ptz.py` | 223 |  |
| `cctv_ptz_home.py` | 162 |  |
| `generate_daily_codes.py` | 102 |  |
| `goodwe_local.py` | 210 |  |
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
| `solar_load_advisor.py` | 317 |  |
| `solar_model.py` | 48 |  |
| `solar_recorder.py` | 126 |  |
| `solar_source.py` | 100 |  |
| `solar_store.py` | 157 |  |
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
| `static/css/cctv_audio.css` | 56 |  |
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
| `static/css/power_advice.css` | 175 |  |
| `static/css/printer_videos.css` | 89 |  |
| `static/css/printers.css` | 257 |  |
| `static/css/settings_subtabs.css` | 29 |  |
| `static/css/solar_health.css` | 55 |  |
| `static/css/theme.css` | 292 |  |
| `static/css/theme_light.css` | 103 |  |
| `static/css/tts_speak.css` | 42 |  |
| `static/css/tuya_tab.css` | 90 |  |
| `static/css/tv.css` | 117 |  |
| `static/css/unraid.css` | 79 |  |
| `static/js/alert_routes.js` | 163 |  |
| `static/js/app_setup.js` | 88 |  |
| `static/js/cctv-mse.js` | 284 |  |
| `static/js/cctv-player.js` | 349 |  |
| `static/js/cctv-preview.js` | 74 |  |
| `static/js/cctv_alarm.js` | 461 |  |
| `static/js/cctv_audio.js` | 188 |  |
| `static/js/cctv_clips.js` | 193 |  |
| `static/js/cctv_clips_model.js` | 99 |  |
| `static/js/cctv_clips_player.js` | 107 |  |
| `static/js/cctv_ptz.js` | 227 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/lite_mode.js` | 62 |  |
| `static/js/motion.js` | 95 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/ntfy_alerts.js` | 79 |  |
| `static/js/obico_power.js` | 77 |  |
| `static/js/power_advice.js` | 161 |  |
| `static/js/powerline.js` | 134 |  |
| `static/js/printer_videos.js` | 245 |  |
| `static/js/printer_videos_model.js` | 87 |  |
| `static/js/reveal.js` | 9 |  |
| `static/js/scripts.js` | 6200 |  |
| `static/js/settings_subtabs.js` | 61 |  |
| `static/js/solar_alarms.js` | 96 |  |
| `static/js/solar_health.js` | 238 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `static/js/tab_groups.js` | 34 |  |
| `static/js/tts_speak.js` | 86 |  |
| `static/js/tuya_tab.js` | 173 |  |
| `static/js/tv.js` | 184 |  |
| `static/js/tv_idle.js` | 113 |  |
| `static/js/tv_redirect.js` | 31 |  |
| `templates/index.html` | 2484 | RM OPi Control Panel |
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
| `tests/test_cctv_clip.py` | 188 |  |
| `tests/test_cctv_emergency.py` | 167 |  |
| `tests/test_cctv_nas_scripts.py` | 123 |  |
| `tests/test_cctv_ptz.py` | 152 |  |
| `tests/test_cctv_ptz_home.py` | 136 |  |
| `tests/test_elegoo_mqtt.py` | 115 |  |
| `tests/test_goodwe_local.py` | 68 |  |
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
| `tests/tv.test.js` | 49 |  |
| `tests/tv_idle.test.js` | 20 |  |
| `tests/tv_redirect.test.js` | 31 |  |


## med_reminder/templates/admin.html (63 lines)


## med_reminder/templates/med_form.html (99 lines)


## med_reminder/templates/now.html (75 lines)


## templates/index.html (2484 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 183 | `member-panel-tab` |
| 384 | `relay-control-tab` |
| 418 | `solar-tab` |
| 614 | `tts-tab` |
| 766 | `nas-tab` |
| 974 | `cctv-tab` |
| 1019 | `printers-tab` |
| 1383 | `mikrotik-tab` |
| 1432 | `backup-tab` |
| 1442 | `unraid-tab` |
| 1468 | `settings-tab` |
| 1628 | `alerts-tab` |
| 1951 | `james-watt-tab` |
| 2093 | `info-tab` |
| 2124 | `enroll-devices-tab` |
| 2199 | `wifi-codes-tab` |
| 2218 | `hotlines-tab` |

**Landmark comments**

- 87 <!-- PWA Settings -->
- 181 <!-- 1. MEMBER TAB -->
- 379 <!-- 2. SYSTEM RESOURCES TAB -->
- 383 <!-- 5. MANUAL RELAY TAB -->
- 390 <!-- Empty container for JavaScript to populate safely -->
- 394 <!-- 3. TUYA DEVICES TAB -->
- 416 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 455 <!-- Solar health: cleaning, strings, inverter, grid, battery (solar_health -->
- 499 <!-- Inverter and battery alarms (solar_alarms.js) -->
- 514 <!-- Expanded 8-Card Detailed Telemetry -->
- 562 <!-- Chart Toggle Chips -->
- 596 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 608 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 612 <!-- 10. SPEAKER TAB -->
- 622 <!-- Hidden Native HTML5 Audio Player Element -->
- 625 <!-- Output target (also used by saved phrases and the soundboard) -->
- 638 <!-- Main actions: Stop + Speak -->
- 648 <!-- Adjust voice (collapsed by default; tts_speak.js) -->
- 689 <!-- Below the fold: saved phrases + soundboard -->
- 691 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 707 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 719 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 727 <!-- ADD SAVED PHRASE MODAL -->
- 764 <!-- 11. NAS TAB -->
- 790 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 895 <!-- Disk 2 removed (failed drive). Set DISK2_INSTALLED = True in app.py wh -->
- 972 <!-- 12. CCTV TAB -->
- 1018 <!-- 12.5 3D PRINTER CAM TAB -->
- 1029 <!-- Snapmaker U1 Card -->
- 1154 <!-- Elegoo Centauri Carbon 2 Card -->
- 1264 <!-- Tapo C100 Stream & Timelapse -->
- 1284 <!-- Recording Indicator Badge -->
- 1293 <!-- Live Stream Screen -->
- 1304 <!-- Action Controls with Auto-Stop Timer -->
- 1346 <!-- Saved Recordings & Timelapses Explorer -->
- 1379 <!-- 13. MIKROTIK TAB -->
- 1381 <!-- 13. MIKROTIK TAB -->
- 1386 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1396 <!-- Priority Scripts Box -->
- 1404 <!-- Other Scripts Box -->
- 1412 <!-- System Telemetry -->
- 1420 <!-- Backups Section -->
- 1429 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1440 <!-- 15. UNRAID TAB -->
- 1466 <!-- 16. SETTINGS TAB -->
- 1514 <!-- Spotify on the Nest Hub -->
- 1571 <!-- DITO Mobile Data Budget Config -->
- 1625 <!-- Restart: one button, then a dialog asks what to restart (admin only) -->
- 1626 <!-- 8. ALERTS (Settings → Alerts sub-tab; group in tab_groups.js) -->
- 1630 <!-- Where each alert goes (alert_routes.js) -->
- 1682 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 1701 <!-- Added Column Header -->
- 1706 <!-- Dynamic schedule rows load here -->
- 1717 <!-- Phone notifications (ntfy_alerts.js) -->
- 1729 <!-- NEW LED STATUS INDICATOR -->
- 1776 <!-- CCTV alarm settings (Settings → Camera alarm sub-tab; cctv_alarm.js).  -->
- 1847 <!-- 4. FAN SETTINGS TAB -->
- 1850 <!-- 1. CPU FAN BOX -->
- 1884 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 1949 <!-- 6. JAMES WATT TAB (shown inside the Power group, see tab_groups.js) -->
- 1985 <!-- Settings: hidden until the ⚙ Settings button is pressed -->
- 2091 <!-- 17. ENERGY MONITOR TAB -->
- 2122 <!-- 18. ENROLL DEVICE TAB -->
- 2149 <!-- Primary Detected New IoT Devices Table -->
- 2169 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2198 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2217 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2268 <!-- VIEW 2: In-Page Detail View -->
- 2304 <!-- QR Code & Link Modal -->
- 2312 <!-- QR Code Container -->
- 2315 <!-- Action Buttons Row -->
- 2336 <!-- App setup window (app_setup.js sets the download links for the device) -->
- 2385 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2396 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 728 modal `tts-phrase-modal`
- 2285 modal `safety-modal`
- 2289 modal `modal-filename`
- 2305 modal `qr-modal`
- 2330 modal `modal-toast-msg`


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


## static/js/cctv_alarm.js (461 lines)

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
- 150 `renderBar()`
- 188 `renderForm()`
- 268 `renderEvents()`
- 287 `apiJson()`
- 300 `fetchStatus()`
- 313 `setCctvAlarmMode()`
- 327 `saveCctvAlarmConfig()`
- 376 `testCctvAlarmChannel()`
- 396 `openCctvAlarmSettings()`
- 401 `toggleCctvAlarmDrawer()`
- 405 `watchSettingsPage()`
- 409 `check()`
- 425 `startCctvAlarmPolling()`
- 437 `stopCctvAlarmPolling()`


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


## static/js/cctv_ptz.js (227 lines)

**Functions**

- 17 `currentStep()`
- 22 `addStepPicker()`
- 27 `paint()`
- 52 `isAdmin()`
- 56 `setStatus()`
- 62 `nudge()`
- 74 `homeAction()`
- 85 `addHomeButtons()`
- 99 `run()`
- 124 `bindButton()`
- 126 `run()`
- 134 `start()`
- 142 `stop()`
- 150 `buildPad()`
- 190 `loadPtzCams()`
- 200 `sync()`
- 211 `init()`

**Warning, defined more than once (the last one wins):** `run`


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


## static/js/power_advice.js (161 lines)

**Functions**

- 6 `formatMeta()`
- 26 `formatFootnote()`
- 33 `makeChip()`
- 42 `makeRow()`
- 74 `renderPowerAdvice()`
- 125 `setPowerAdviceState()`
- 142 `bindStaleObserver()`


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


## static/js/scripts.js (6200 lines)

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
- 2159 section: 17. CONSOLIDATED MASTER INIT
- 2162 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2518 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2653 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2745 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3481 section: UNIFIED GLANCE TELEMETRY WORKER
- 3980 section: 20. GOODWE SOLAR GRAPH
- 4622 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4870 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5436 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5613 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5708 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5994 section: URL Hash Tab Router & Refresh Persistence
- 6015 section: James Watt Ideal Diode Discharge Control
- 6136 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 1589 `parseRateNum()`
- 1595 `formatRateParam()`
- 1600 `updateRateLabel()`
- 1609 `syncRateSliders()`
- 1623 `changeTtsRate()`
- 1632 `syncVoiceDropdowns()`
- 1643 `changeTtsVoice()`
- 1652 `saveVoiceSetting()`
- 1690 `loadAlertCacheStatus()`
- 1713 `cacheAlertPhrasesNow()`
- 1756 `loadSavedTtsPhrases()`
- 1765 `renderSavedTtsPhrases()`
- 1815 `openAddPhraseModal()`
- 1834 `closeAddPhraseModal()`
- 1839 `saveNewTtsPhrase()`
- 1877 `playSavedTtsPhrase()`
- 1921 `deleteSavedTtsPhrase()`
- 1929 `adjustTtsTabVolume()`
- 1945 `dispatchTtsAnnouncement()`
- 1955 `toggleSfxOutputRoute()`
- 1985 `loadDynamicSoundboardButtons()`
- 2007 `renderSoundboardGrid()`
- 2034 `sendPhoneTTS()`
- 2099 `triggerSoundEffect()`
- 2144 `stopAllActiveAudio()`
- 2164 `_parseHashAndCam()`
- 2177 `getRequestedHashTab()`
- 2275 `initDashboardUI()`
- 2376 `runDashboardInitialization()`
- 2386 `scheduleIdlePrefetch()`
- 2387 `runPrefetch()`
- 2524 `loadDashWifiCodes()`
- 2547 `copyDashCode()`
- 2589 `copyModalLinkOnly()`
- 2599 `legacyCopyFallback()`
- 2613 `triggerWebShare()`
- 2626 `showModalToast()`
- 2641 `closeQrModal()`
- 2655 `saveNetworkConfig()`
- 2677 `loadNetworkSettings()`
- 2702 `populateTuyaSelector()`
- 2750 `addCctvMappingRow()`
- 2795 `prebuildTuyaDropdownCache()`
- 2895 `fireCctvOverlayAction()`
- 2907 `hydrateCctvOverlayButtons()`
- 2931 `fetchCctvMappings()`
- 2932 `hydrateCctvOnly()`
- 3042 `enterFullscreen()`
- 3103 `renderMemberTuyaGrid()`
- 3127 `toggleMemberTuya()`
- 3138 `launchApp()`
- 3182 `rescanPowerMeters()`
- 3192 `pollPowerData()`
- 3254 `loadPowerGraph()`
- 3371 `updatePldtIcmp()`
- 3409 `updateDitoTelemetry()`
- 3441 `loadDitoSettings()`
- 3456 `updateIspStatus()`
- 3483 `updateDashboardGlance()`
- 3573 `loadHotspotProfileStatus()`
- 3625 `toggleHotspotProfile()`
- 3653 `setEnrollButtonsUi()`
- 3673 `updateEnrollTimerDisplay()`
- 3688 `startLocalEnrollCountdown()`
- 3700 `stopLocalEnrollCountdown()`
- 3708 `toggleFilteredDevicesDrawer()`
- 3728 `syncEnrollmentStateFromRouter()`
- 3755 `startHotspotEnrollScan()`
- 3794 `stopHotspotEnrollScan()`
- 3823 `escapeHtml()`
- 3829 `renderEnrollRow()`
- 3869 `pollHotspotEnrollCandidates()`
- 3917 `confirmHotspotEnroll()`
- 3986 `solarTimeTick()`
- 3991 `loadSolarGraph()`
- 4120 `toggleSolarDataset()`
- 4128 `applySolarPayloadToUI()`
- 4131 `setTxt()`
- 4207 `setSolarStatusBadges()`
- 4242 `updateSolarDashboard()`
- 4248 `setTxt()`
- 4330 `updateSolarLiveCards()`
- 4334 `loadAlertSettings()`
- 4373 `saveAlertSettings()`
- 4408 `testAlertAudio()`
- 4415 `addMuteScheduleRow()`
- 4453 `initRelayGrid()`
- 4457 `renderRow()`
- 4487 `loadAutomatedCctvGrid()`
- 4518 `renderCctvFrames()`
- 4604 `toggleCctvStreamQuality()`
- 4626 `destroyAllCctvStreams()`
- 4654 `parkCctvStreams()`
- 4660 `closeCctvModal()`
- 4673 `openCctvConsoleWithTimeout()`
- 4718 `setLoginState()`
- 4730 `handleGoogleAuthResponse()`
- 4781 `loadEarthquakeSettings()`
- 4807 `saveEarthquakeSettings()`
- 4824 `stopEarthquakeAlarm()`
- 4831 `testEarthquakeTrigger()`
- 4837 `testFireTrigger()`
- 4849 `pollEmergencyStatus()`
- 5108 `showHotlineDetails()`
- 5184 `backToHotlineCategories()`
- 5192 `confirmDial()`
- 5198 `triggerMenuNudge()`
- 5206 `setupMenuNudgeCancellation()`
- 5212 `killAnimation()`
- 5227 `setupSwipeTabNavigation()`
- 5237 `navigateTabs()`
- 5285 `isZoomed()`
- 5286 `swipeBlocked()`
- 5356 `submitTvQuickConnect()`
- 5395 `initSwipeHint()`
- 5417 `dismissSwipeHint()`
- 5441 `initCam3dTab()`
- 5466 `teardownCam3dTab()`
- 5479 `checkCam3dStatus()`
- 5527 `triggerCam3dTimelapse()`
- 5557 `renderVideoList()`
- 5583 `toggleSelectAllVideos()`
- 5587 `deleteSelectedVideos()`
- 5617 `initPrinterTelemetry()`
- 5624 `togglePrinterMonitoring()`
- 5638 `powerOffPrinter()`
- 5667 `powerOnPrinter()`
- 5710 `populatePrinterDropdownsFromCctvCache()`
- 5744 `fetchPrinterStatus()`
- 5920 `savePrinterRule()`
- 5996 `initHashTabRouter()`
- 6017 `updateJwDischargeBadge()`
- 6029 `initJwDischargeUI()`
- 6051 `saveJwDischargeConfig()`
- 6061 `jwDischargeAction()`
- 6097 `changeCctvStreamMode()`
- 6107 `forceAutoplayCctvIframe()`
- 6111 `kickVideo()`
- 6140 `togglePrinterCamera()`
- 6163 `pullFrame()`
- 6192 `switchElegooCamSource()`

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


## static/js/tts_speak.js (86 lines)

**Functions**

- 8 `isAdmin()`
- 10 `rateText()`
- 16 `voiceName()`
- 22 `updateSummary()`
- 31 `setRate()`
- 37 `applyRole()`
- 44 `applyDefaults()`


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

