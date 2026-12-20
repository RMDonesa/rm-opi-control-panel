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


## app.py (6673 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 65-135 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 137-497 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 499-655 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 657-1238 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1240-1418 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1420-1945 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1947-2892 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2894-3153 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3155-3370 | 9. POWER MONITORING GLOBALS |
| 3372-3456 | 10. OTHERS |
| 3458-3493 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3495-4928 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4930-5027 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 5029-5196 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5198-5210 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5212-5226 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5228-5350 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5352-5396 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5398-5495 | 14. JELLYFIN/immich login |
| 5497-5682 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5684-6367 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6369-6673 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 660 | `/robots.txt` | GET | `robots_txt` |
| 667 | `/` | GET | `home` |
| 676 | `/tv` | GET | `tv_page` |
| 685 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 694 | `/restart` | POST | `restart` |
| 717 | `/system_resources` | GET | `system_resources` |
| 727 | `/load_devices` | GET | `load_devices` |
| 736 | `/run_wizard` | POST | `run_wizard` |
| 755 | `/send_tuya_command` | POST | `send_tuya_command` |
| 775 | `/command` | GET,POST | `handle_command` |
| 830 | `/toggle_relay` | POST | `relay_control` |
| 863 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 873 | `/control_relay` | POST | `control_relay` |
| 914 | `/relay_status` | GET | `relay_status` |
| 925 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 932 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 939 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 951 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 960 | `/get_fan_settings` | GET | `get_fan_settings` |
| 976 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 983 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 992 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 1023 | `/battery_settings` | GET | `get_all_battery_settings` |
| 1027 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1040 | `/login` | POST | `google_oauth_login` |
| 1083 | `/logout` | POST | `backend_logout` |
| 1105 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1130 | `/api/spotify/play` | POST | `spotify_play` |
| 1149 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1155 | `/api/spotify/control` | POST | `spotify_control` |
| 1168 | `/api/spotify/now` | GET | `spotify_now` |
| 1177 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1201 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1208 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1218 | `/spotify/login` | GET | `spotify_login` |
| 1227 | `/spotify/callback` | GET | `spotify_callback` |
| 1248 | `/nas/control` | POST | `nas_control` |
| 1274 | `/nas/health` | GET | `nas_health_check` |
| 1300 | `/nas_status` | GET | `nas_status` |
| 1313 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1345 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1366 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1395 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1401 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1408 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1423 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1468 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1578 | `/api/stamp_lan_ip` | POST | `api_stamp_lan_ip` |
| 1590 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1698 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1724 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1752 | `/mikrotik_backups` | GET | `list_backups` |
| 1765 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1769 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1848 | `/rclone_status` | GET | `get_rclone_status` |
| 1860 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1873 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1884 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1892 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1908 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1928 | `/restart_flask` | POST | `restart_flask` |
| 2095 | `/jw/flush` | POST | `jw_flush_ram` |
| 2100 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2115 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2194 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2224 | `/bms/history` | GET | `get_bms_history` |
| 2253 | `/jw/control` | POST | `jw_control` |
| 2273 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2305 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2327 | `/static/<path:filename>` | GET | `custom_static` |
| 2823 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2829 | `/solar/live` | GET | `get_solar_live_data` |
| 2833 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2935 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2944 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2984 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 3000 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 3072 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 3092 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 3101 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 3113 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 3123 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3143 | `/api/speak` | POST | `manual_speak` |
| 3350 | `/power/live` | GET | `power_live` |
| 3355 | `/power/rescan` | POST | `power_rescan` |
| 3360 | `/power/graph` | GET | `power_graph` |
| 3381 | `/api/isp_status` | GET,POST | `update_isp` |
| 3448 | `/api/get_isp_status` | GET | `get_isp` |
| 3460 | `/api/glance` | GET | `get_dashboard_glance` |
| 3645 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3662 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3789 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 4022 | `/api/hotspot/status` | GET | `hotspot_status` |
| 4068 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 4136 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 4147 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4291 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4399 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4659 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4682 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4695 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4717 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4742 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4751 | `/api/alerts/test` | POST | `test_alert` |
| 4834 | `/api/phone_speak` | POST | `phone_speak` |
| 4862 | `/api/list_sfx` | GET | `list_sfx` |
| 4878 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4920 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4952 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4962 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4974 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 5158 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5192 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5200 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5216 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5250 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5311 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5342 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5354 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5413 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5488 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5492 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5522 | `/api/camera/stream` | GET | `camera_stream` |
| 5526 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5565 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5623 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5662 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5668 | `/api/camera/delete` | POST | `delete_3drecords` |
| 6162 | `/api/printer_videos/status` | GET | `api_printer_videos_status` |
| 6168 | `/api/printer_videos/sync` | POST | `api_printer_videos_sync` |
| 6173 | `/api/printer_videos/delete` | POST | `api_printer_videos_delete` |
| 6182 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 6193 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6209 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6242 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6294 | `/api/printers/status` | GET | `api_printers_status` |
| 6334 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6345 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6371 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6409 | `/api/mikrotik/init_globals` | GET,POST | `api_mikrotik_init_globals` |
| 6641 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 89 `_parse_pairs()`
- 100 `get_api()`
- 127 `cleanup_gpio()`
- 159 `_gzip_static_file()`
- 182 `compress_response()`
- 230 `_cache_get()`
- 239 `_cache_set()`
- 245 `_cache_invalidate()`
- 268 `enforce_auth_session()`
- 285 `enforce_proxy_host_fallback()`
- 315 `load_inv_fan_settings()`
- 335 `save_inv_fan_settings()`
- 341 `monitor_inverter_fan()`
- 372 `trigger_inv_tuya_device()`
- 401 `load_fan_settings()`
- 432 `save_fan_settings()`
- 441 `monitor_fan()`
- 504 `get_nas_work_mode()`
- 513 `set_nas_work_mode()`
- 520 `get_cached_cpu_temp()`
- 527 `get_system_resources()`
- 558 `save_battery_settings()`
- 570 `load_battery_settings()`
- 587 `log_event()`
- 590 `start_charger()`
- 600 `stop_charger()`
- 606 `timer_thread()`
- 627 `wake_on_lan()`
- 643 `load_app_settings()`
- 652 `save_app_settings()`
- 1509 `get_hotspot_user_for_client()`
- 1563 `is_pldt_active()`
- 1792 `_legacy_sync_blocked()`
- 1802 `_scripts_needing_missing_mount()`
- 1825 `check_sync_log()`
- 1983 `_save_jw_settings()`
- 1995 `load_jw_config()`
- 2024 `jw_timer_thread()`
- 2045 `_jw_relay_on()`
- 2048 `_jw_mark_stopped()`
- 2057 `_jw_telemetry_fresh()`
- 2061 `_jw_apply_charge_control()`
- 2088 `_jw_periodic_charge_check()`
- 2372 `flush_solar_pending()`
- 2393 `solar_watchdog_thread()`
- 2431 `solar_notice()`
- 2436 `temperature_push()`
- 2440 `_solar_alarm_channels()`
- 2455 `clean_pf_val()`
- 2463 `solar_polling_thread()`
- 2899 `load_cctv_mappings()`
- 2906 `save_cctv_mappings()`
- 2912 `execute_trickle_pulse()`
- 2931 `_cctv_signed_in()`
- 3024 `_cctv_clip_telegram()`
- 3036 `_cctv_emergency_telegram()`
- 3048 `prewarm_cctv_tts_phrases()`
- 3055 `get_cctv_alarm_manager()`
- 3167 `scan_for_power_meters()`
- 3200 `power_polling_thread()`
- 3506 `load_dito_settings()`
- 3519 `save_dito_settings()`
- 3528 `get_dito_yearly_file()`
- 3533 `load_dito_history()`
- 3543 `append_dito_hourly_delta()`
- 3567 `get_dito_hw_bytes()`
- 3602 `sync_dito_usage_delta()`
- 3631 `dito_hourly_sync_daemon()`
- 3726 `dito_reminder_thread()`
- 3902 `_normalize_mac()`
- 3905 `_is_globally_unique_mac()`
- 3911 `_classify_iot_vendor()`
- 3922 `_ros_time_to_seconds()`
- 3934 `_save_enroll_disk_state()`
- 3950 `_load_enroll_disk_state()`
- 3967 `_sync_mt_enroll_globals()`
- 4005 `_read_mt_enroll_globals()`
- 4427 `_is_env_configured()`
- 4431 `send_pushover_notification()`
- 4452 `send_cctv_pushover()`
- 4455 `get_cctv_telegram_config()`
- 4460 `get_cctv_channel_status()`
- 4471 `fetch_cctv_snapshot()`
- 4517 `_shrink_snapshot_for_telegram()`
- 4539 `_tg_extract_migrated_id()`
- 4544 `send_ntfy_cctv()`
- 4554 `send_telegram_notification()`
- 4631 `load_alert_settings()`
- 4757 `say()`
- 4939 `load_eq_settings()`
- 4948 `save_eq_settings()`
- 5047 `run_fire_sequence()`
- 5100 `smoke_alarm_local_thread()`
- 5128 `smoke_alert_is_real()`
- 5232 `load_boarder_vouchers()`
- 5242 `save_boarder_vouchers()`
- 5510 `gen_tapo_stream()`
- 5541 `is_ffmpeg_running()`
- 5559 `scheduled_timelapse_stop()`
- 5733 `save_printer_settings()`
- 5744 `_fmt_duration_hms()`
- 5753 `_fmt_est_finish()`
- 5762 `_trigger_tuya_poweroff()`
- 5775 `_elegoo_mqtt_worker()`
- 5981 `_printer_monitor_worker()`
- 6142 `_obico_alert()`
- 6449 `_flush_ram_on_exit()`
- 6468 `_flush_jw_ram_on_exit()`
- 6477 `_sigterm_handler()`
- 6485 `_sync_jw_breaker_hardware_state()`
- 6515 `_seed_jw_from_log_and_start_watchdog()`
- 6574 `load_nas_lifepo4_shutdown()`
- 6593 `save_nas_lifepo4_shutdown()`
- 6598 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 598 thread `timer_thread`
- 712 thread `do_reboot`
- 849 thread `jw_timer_thread`
- 891 thread `jw_timer_thread`
- 1942 thread `do_exit`
- 2086 thread `jw_timer_thread`
- 2267 thread `jw_timer_thread`
- 2405 thread `solar_watchdog_thread`
- 2821 thread `solar_polling_thread`
- 3014 thread `execute_trickle_pulse`
- 3347 thread `power_polling_thread`
- 3643 thread `dito_hourly_sync_daemon`
- 4003 thread `_bg_ssh_sync`
- 4831 thread `run_tts`
- 4909 thread `run_sfx_player`
- 5022 thread `run_siren_sequence`
- 5122 thread `run_fire_sequence`
- 5166 thread `lambda`
- 5189 thread `hybrid_verify_and_trigger`
- 6138 thread `_printer_monitor_worker`
- 6139 thread `_elegoo_mqtt_worker`
- 6566 thread `_jw_stale_watchdog`
- 6656 thread `monitor_fan`
- 6669 thread `monitor_fan`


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


## tests/test_tv_route.py (42 lines)


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `access_control.py` | 268 |  |
| `alert_routes.py` | 221 |  |
| `app.py` | 6673 |  |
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
| `jw_charge.py` | 88 |  |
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
| `static/js/powerline.js` | 134 |  |
| `static/js/printer_videos.js` | 245 |  |
| `static/js/printer_videos_model.js` | 87 |  |
| `static/js/reveal.js` | 9 |  |
| `static/js/scripts.js` | 6194 |  |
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
| `templates/index.html` | 2465 | RM OPi Control Panel |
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
| `tests/test_solar_recorder.py` | 65 |  |
| `tests/test_solar_source.py` | 96 |  |
| `tests/test_solar_watchdog.py` | 98 |  |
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


## templates/index.html (2465 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 181 | `member-panel-tab` |
| 365 | `relay-control-tab` |
| 399 | `solar-tab` |
| 595 | `tts-tab` |
| 747 | `nas-tab` |
| 955 | `cctv-tab` |
| 1000 | `printers-tab` |
| 1364 | `mikrotik-tab` |
| 1413 | `backup-tab` |
| 1423 | `unraid-tab` |
| 1449 | `settings-tab` |
| 1609 | `alerts-tab` |
| 1932 | `james-watt-tab` |
| 2074 | `info-tab` |
| 2105 | `enroll-devices-tab` |
| 2180 | `wifi-codes-tab` |
| 2199 | `hotlines-tab` |

**Landmark comments**

- 85 <!-- PWA Settings -->
- 179 <!-- 1. MEMBER TAB -->
- 360 <!-- 2. SYSTEM RESOURCES TAB -->
- 364 <!-- 5. MANUAL RELAY TAB -->
- 371 <!-- Empty container for JavaScript to populate safely -->
- 375 <!-- 3. TUYA DEVICES TAB -->
- 397 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 436 <!-- Solar health: cleaning, strings, inverter, grid, battery (solar_health -->
- 480 <!-- Inverter and battery alarms (solar_alarms.js) -->
- 495 <!-- Expanded 8-Card Detailed Telemetry -->
- 543 <!-- Chart Toggle Chips -->
- 577 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 589 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 593 <!-- 10. SPEAKER TAB -->
- 603 <!-- Hidden Native HTML5 Audio Player Element -->
- 606 <!-- Output target (also used by saved phrases and the soundboard) -->
- 619 <!-- Main actions: Stop + Speak -->
- 629 <!-- Adjust voice (collapsed by default; tts_speak.js) -->
- 670 <!-- Below the fold: saved phrases + soundboard -->
- 672 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 688 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 700 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 708 <!-- ADD SAVED PHRASE MODAL -->
- 745 <!-- 11. NAS TAB -->
- 771 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 876 <!-- Disk 2 removed (failed drive). Set DISK2_INSTALLED = True in app.py wh -->
- 953 <!-- 12. CCTV TAB -->
- 999 <!-- 12.5 3D PRINTER CAM TAB -->
- 1010 <!-- Snapmaker U1 Card -->
- 1135 <!-- Elegoo Centauri Carbon 2 Card -->
- 1245 <!-- Tapo C100 Stream & Timelapse -->
- 1265 <!-- Recording Indicator Badge -->
- 1274 <!-- Live Stream Screen -->
- 1285 <!-- Action Controls with Auto-Stop Timer -->
- 1327 <!-- Saved Recordings & Timelapses Explorer -->
- 1360 <!-- 13. MIKROTIK TAB -->
- 1362 <!-- 13. MIKROTIK TAB -->
- 1367 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1377 <!-- Priority Scripts Box -->
- 1385 <!-- Other Scripts Box -->
- 1393 <!-- System Telemetry -->
- 1401 <!-- Backups Section -->
- 1410 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1421 <!-- 15. UNRAID TAB -->
- 1447 <!-- 16. SETTINGS TAB -->
- 1495 <!-- Spotify on the Nest Hub -->
- 1552 <!-- DITO Mobile Data Budget Config -->
- 1606 <!-- Restart: one button, then a dialog asks what to restart (admin only) -->
- 1607 <!-- 8. ALERTS (Settings → Alerts sub-tab; group in tab_groups.js) -->
- 1611 <!-- Where each alert goes (alert_routes.js) -->
- 1663 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 1682 <!-- Added Column Header -->
- 1687 <!-- Dynamic schedule rows load here -->
- 1698 <!-- Phone notifications (ntfy_alerts.js) -->
- 1710 <!-- NEW LED STATUS INDICATOR -->
- 1757 <!-- CCTV alarm settings (Settings → Camera alarm sub-tab; cctv_alarm.js).  -->
- 1828 <!-- 4. FAN SETTINGS TAB -->
- 1831 <!-- 1. CPU FAN BOX -->
- 1865 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 1930 <!-- 6. JAMES WATT TAB (shown inside the Power group, see tab_groups.js) -->
- 1966 <!-- Settings: hidden until the ⚙ Settings button is pressed -->
- 2072 <!-- 17. ENERGY MONITOR TAB -->
- 2103 <!-- 18. ENROLL DEVICE TAB -->
- 2130 <!-- Primary Detected New IoT Devices Table -->
- 2150 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2179 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2198 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2249 <!-- VIEW 2: In-Page Detail View -->
- 2285 <!-- QR Code & Link Modal -->
- 2293 <!-- QR Code Container -->
- 2296 <!-- Action Buttons Row -->
- 2317 <!-- App setup window (app_setup.js sets the download links for the device) -->
- 2366 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2377 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 709 modal `tts-phrase-modal`
- 2266 modal `safety-modal`
- 2270 modal `modal-filename`
- 2286 modal `qr-modal`
- 2311 modal `modal-toast-msg`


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


## static/js/scripts.js (6194 lines)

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
- 3974 section: 20. GOODWE SOLAR GRAPH
- 4616 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4864 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5430 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5607 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5702 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5988 section: URL Hash Tab Router & Refresh Persistence
- 6009 section: James Watt Ideal Diode Discharge Control
- 6130 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 3567 `loadHotspotProfileStatus()`
- 3619 `toggleHotspotProfile()`
- 3647 `setEnrollButtonsUi()`
- 3667 `updateEnrollTimerDisplay()`
- 3682 `startLocalEnrollCountdown()`
- 3694 `stopLocalEnrollCountdown()`
- 3702 `toggleFilteredDevicesDrawer()`
- 3722 `syncEnrollmentStateFromRouter()`
- 3749 `startHotspotEnrollScan()`
- 3788 `stopHotspotEnrollScan()`
- 3817 `escapeHtml()`
- 3823 `renderEnrollRow()`
- 3863 `pollHotspotEnrollCandidates()`
- 3911 `confirmHotspotEnroll()`
- 3980 `solarTimeTick()`
- 3985 `loadSolarGraph()`
- 4114 `toggleSolarDataset()`
- 4122 `applySolarPayloadToUI()`
- 4125 `setTxt()`
- 4201 `setSolarStatusBadges()`
- 4236 `updateSolarDashboard()`
- 4242 `setTxt()`
- 4324 `updateSolarLiveCards()`
- 4328 `loadAlertSettings()`
- 4367 `saveAlertSettings()`
- 4402 `testAlertAudio()`
- 4409 `addMuteScheduleRow()`
- 4447 `initRelayGrid()`
- 4451 `renderRow()`
- 4481 `loadAutomatedCctvGrid()`
- 4512 `renderCctvFrames()`
- 4598 `toggleCctvStreamQuality()`
- 4620 `destroyAllCctvStreams()`
- 4648 `parkCctvStreams()`
- 4654 `closeCctvModal()`
- 4667 `openCctvConsoleWithTimeout()`
- 4712 `setLoginState()`
- 4724 `handleGoogleAuthResponse()`
- 4775 `loadEarthquakeSettings()`
- 4801 `saveEarthquakeSettings()`
- 4818 `stopEarthquakeAlarm()`
- 4825 `testEarthquakeTrigger()`
- 4831 `testFireTrigger()`
- 4843 `pollEmergencyStatus()`
- 5102 `showHotlineDetails()`
- 5178 `backToHotlineCategories()`
- 5186 `confirmDial()`
- 5192 `triggerMenuNudge()`
- 5200 `setupMenuNudgeCancellation()`
- 5206 `killAnimation()`
- 5221 `setupSwipeTabNavigation()`
- 5231 `navigateTabs()`
- 5279 `isZoomed()`
- 5280 `swipeBlocked()`
- 5350 `submitTvQuickConnect()`
- 5389 `initSwipeHint()`
- 5411 `dismissSwipeHint()`
- 5435 `initCam3dTab()`
- 5460 `teardownCam3dTab()`
- 5473 `checkCam3dStatus()`
- 5521 `triggerCam3dTimelapse()`
- 5551 `renderVideoList()`
- 5577 `toggleSelectAllVideos()`
- 5581 `deleteSelectedVideos()`
- 5611 `initPrinterTelemetry()`
- 5618 `togglePrinterMonitoring()`
- 5632 `powerOffPrinter()`
- 5661 `powerOnPrinter()`
- 5704 `populatePrinterDropdownsFromCctvCache()`
- 5738 `fetchPrinterStatus()`
- 5914 `savePrinterRule()`
- 5990 `initHashTabRouter()`
- 6011 `updateJwDischargeBadge()`
- 6023 `initJwDischargeUI()`
- 6045 `saveJwDischargeConfig()`
- 6055 `jwDischargeAction()`
- 6091 `changeCctvStreamMode()`
- 6101 `forceAutoplayCctvIframe()`
- 6105 `kickVideo()`
- 6134 `togglePrinterCamera()`
- 6157 `pullFrame()`
- 6186 `switchElegooCamSource()`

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

