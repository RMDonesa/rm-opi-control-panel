# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## access_control.py (275 lines)

**Other top-level functions**

- 145 `level_for()`
- 152 `same_origin()`
- 163 `_token_ok()`
- 173 `_grace_group()`
- 181 `_home_page_origin()`
- 193 `_log_grace()`
- 201 `_deny()`
- 205 `_check_device()`
- 226 `check_access()`
- 246 `add_security_headers()`
- 272 `init_app()`


## alert_routes.py (221 lines)

**Other top-level functions**

- 165 `_run_all()`
- 175 `setup()`
- 183 `_admin_only()`
- 189 `alert_routes()`
- 202 `alert_routes_test()`

**Background threads started**

- 160 thread `_run_all`


## app.py (6652 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 73-143 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 145-558 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 560-716 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 718-1302 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1304-1485 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1487-2012 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 2014-2997 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2999-3273 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3275-3490 | 9. POWER MONITORING GLOBALS |
| 3492-3576 | 10. OTHERS |
| 3578-3611 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3613-4984 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4986-5083 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 5085-5273 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5275-5287 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5289-5303 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5305-5427 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5429-5473 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5475-5572 | 14. JELLYFIN/immich login |
| 5574-5661 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5663-6346 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6348-6652 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 721 | `/robots.txt` | GET | `robots_txt` |
| 728 | `/` | GET | `home` |
| 738 | `/tv` | GET | `tv_page` |
| 747 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 756 | `/restart` | POST | `restart` |
| 779 | `/system_resources` | GET | `system_resources` |
| 789 | `/load_devices` | GET | `load_devices` |
| 798 | `/run_wizard` | POST | `run_wizard` |
| 817 | `/send_tuya_command` | POST | `send_tuya_command` |
| 837 | `/command` | GET,POST | `handle_command` |
| 892 | `/toggle_relay` | POST | `relay_control` |
| 926 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 936 | `/control_relay` | POST | `control_relay` |
| 978 | `/relay_status` | GET | `relay_status` |
| 989 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 996 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 1003 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 1015 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 1024 | `/get_fan_settings` | GET | `get_fan_settings` |
| 1040 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 1047 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 1056 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 1087 | `/battery_settings` | GET | `get_all_battery_settings` |
| 1091 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1104 | `/login` | POST | `google_oauth_login` |
| 1147 | `/logout` | POST | `backend_logout` |
| 1169 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1194 | `/api/spotify/play` | POST | `spotify_play` |
| 1213 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1219 | `/api/spotify/control` | POST | `spotify_control` |
| 1232 | `/api/spotify/now` | GET | `spotify_now` |
| 1241 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1265 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1272 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1282 | `/spotify/login` | GET | `spotify_login` |
| 1291 | `/spotify/callback` | GET | `spotify_callback` |
| 1312 | `/nas/control` | POST | `nas_control` |
| 1341 | `/nas/health` | GET | `nas_health_check` |
| 1367 | `/nas_status` | GET | `nas_status` |
| 1380 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1412 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1433 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1462 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1468 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1475 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1490 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1535 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1645 | `/api/stamp_lan_ip` | POST | `api_stamp_lan_ip` |
| 1657 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1765 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1791 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1819 | `/mikrotik_backups` | GET | `list_backups` |
| 1832 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1836 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1915 | `/rclone_status` | GET | `get_rclone_status` |
| 1927 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1940 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1951 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1959 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1975 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1995 | `/restart_flask` | POST | `restart_flask` |
| 2180 | `/jw/flush` | POST | `jw_flush_ram` |
| 2185 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2200 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2279 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2309 | `/bms/history` | GET | `get_bms_history` |
| 2338 | `/jw/control` | POST | `jw_control` |
| 2361 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2393 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2415 | `/static/<path:filename>` | GET | `custom_static` |
| 2928 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2934 | `/solar/live` | GET | `get_solar_live_data` |
| 2938 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 3040 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 3049 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 3089 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 3105 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 3192 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 3212 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 3221 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 3233 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 3243 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3263 | `/api/speak` | POST | `manual_speak` |
| 3470 | `/power/live` | GET | `power_live` |
| 3475 | `/power/rescan` | POST | `power_rescan` |
| 3480 | `/power/graph` | GET | `power_graph` |
| 3501 | `/api/isp_status` | GET,POST | `update_isp` |
| 3568 | `/api/get_isp_status` | GET | `get_isp` |
| 3580 | `/api/glance` | GET | `get_dashboard_glance` |
| 3763 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3780 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3907 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 4140 | `/api/hotspot/status` | GET | `hotspot_status` |
| 4186 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 4254 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 4265 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4409 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4455 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4715 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4738 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4751 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4773 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4798 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4807 | `/api/alerts/test` | POST | `test_alert` |
| 4890 | `/api/phone_speak` | POST | `phone_speak` |
| 4918 | `/api/list_sfx` | GET | `list_sfx` |
| 4934 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4976 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 5008 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 5018 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 5030 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 5235 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5269 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5277 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5293 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5327 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5388 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5419 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5431 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5490 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5565 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5569 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5601 | `/api/camera/stream` | GET | `camera_stream` |
| 5605 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5618 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5637 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5641 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5647 | `/api/camera/delete` | POST | `delete_3drecords` |
| 6141 | `/api/printer_videos/status` | GET | `api_printer_videos_status` |
| 6147 | `/api/printer_videos/sync` | POST | `api_printer_videos_sync` |
| 6152 | `/api/printer_videos/delete` | POST | `api_printer_videos_delete` |
| 6161 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 6172 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6188 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6221 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6273 | `/api/printers/status` | GET | `api_printers_status` |
| 6313 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6324 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6350 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6388 | `/api/mikrotik/init_globals` | GET,POST | `api_mikrotik_init_globals` |
| 6619 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 97 `_parse_pairs()`
- 108 `get_api()`
- 135 `cleanup_gpio()`
- 167 `_gzip_static_file()`
- 190 `allow_service_worker()`
- 198 `compress_response()`
- 246 `_cache_get()`
- 255 `_cache_set()`
- 261 `_cache_peek()`
- 275 `_cached_or_refresh()`
- 305 `_cache_invalidate()`
- 328 `enforce_auth_session()`
- 346 `enforce_proxy_host_fallback()`
- 376 `load_inv_fan_settings()`
- 396 `save_inv_fan_settings()`
- 402 `monitor_inverter_fan()`
- 433 `trigger_inv_tuya_device()`
- 462 `load_fan_settings()`
- 493 `save_fan_settings()`
- 502 `monitor_fan()`
- 565 `get_nas_work_mode()`
- 574 `set_nas_work_mode()`
- 581 `get_cached_cpu_temp()`
- 588 `get_system_resources()`
- 619 `save_battery_settings()`
- 631 `load_battery_settings()`
- 648 `log_event()`
- 651 `start_charger()`
- 661 `stop_charger()`
- 667 `timer_thread()`
- 688 `wake_on_lan()`
- 704 `load_app_settings()`
- 713 `save_app_settings()`
- 1576 `get_hotspot_user_for_client()`
- 1630 `is_pldt_active()`
- 1859 `_legacy_sync_blocked()`
- 1869 `_scripts_needing_missing_mount()`
- 1892 `check_sync_log()`
- 2050 `_save_jw_settings()`
- 2062 `load_jw_config()`
- 2091 `jw_timer_thread()`
- 2112 `_jw_relay_on()`
- 2115 `_jw_mark_stopped()`
- 2128 `_jw_event()`
- 2143 `_jw_telemetry_fresh()`
- 2147 `_jw_apply_charge_control()`
- 2173 `_jw_periodic_charge_check()`
- 2460 `flush_solar_pending()`
- 2481 `solar_watchdog_thread()`
- 2529 `solar_notice()`
- 2534 `temperature_push()`
- 2538 `_solar_alarm_channels()`
- 2553 `clean_pf_val()`
- 2563 `should_alert_solar_insufficient()`
- 2568 `solar_polling_thread()`
- 3004 `load_cctv_mappings()`
- 3011 `save_cctv_mappings()`
- 3017 `execute_trickle_pulse()`
- 3036 `_cctv_signed_in()`
- 3129 `_cctv_clip_telegram()`
- 3141 `_cctv_emergency_telegram()`
- 3153 `prewarm_cctv_tts_phrases()`
- 3160 `get_cctv_alarm_manager()`
- 3177 `_sync_emergency_cams()`
- 3182 `_cctv_cameras_changed()`
- 3287 `scan_for_power_meters()`
- 3320 `power_polling_thread()`
- 3624 `load_dito_settings()`
- 3637 `save_dito_settings()`
- 3646 `get_dito_yearly_file()`
- 3651 `load_dito_history()`
- 3661 `append_dito_hourly_delta()`
- 3685 `get_dito_hw_bytes()`
- 3720 `sync_dito_usage_delta()`
- 3749 `dito_hourly_sync_daemon()`
- 3844 `dito_reminder_thread()`
- 4020 `_normalize_mac()`
- 4023 `_is_globally_unique_mac()`
- 4029 `_classify_iot_vendor()`
- 4040 `_ros_time_to_seconds()`
- 4052 `_save_enroll_disk_state()`
- 4068 `_load_enroll_disk_state()`
- 4085 `_sync_mt_enroll_globals()`
- 4123 `_read_mt_enroll_globals()`
- 4483 `_is_env_configured()`
- 4487 `send_pushover_notification()`
- 4508 `send_cctv_pushover()`
- 4511 `get_cctv_telegram_config()`
- 4516 `get_cctv_channel_status()`
- 4527 `fetch_cctv_snapshot()`
- 4573 `_shrink_snapshot_for_telegram()`
- 4595 `_tg_extract_migrated_id()`
- 4600 `send_ntfy_cctv()`
- 4610 `send_telegram_notification()`
- 4687 `load_alert_settings()`
- 4813 `say()`
- 4995 `load_eq_settings()`
- 5004 `save_eq_settings()`
- 5103 `_fire_text()`
- 5113 `run_fire_sequence()`
- 5177 `smoke_alarm_local_thread()`
- 5205 `smoke_alert_is_real()`
- 5309 `load_boarder_vouchers()`
- 5319 `save_boarder_vouchers()`
- 5589 `gen_tapo_stream()`
- 5712 `save_printer_settings()`
- 5723 `_fmt_duration_hms()`
- 5732 `_fmt_est_finish()`
- 5741 `_trigger_tuya_poweroff()`
- 5754 `_elegoo_mqtt_worker()`
- 5960 `_printer_monitor_worker()`
- 6121 `_obico_alert()`
- 6428 `_flush_ram_on_exit()`
- 6447 `_flush_jw_ram_on_exit()`
- 6456 `_sigterm_handler()`
- 6464 `_sync_jw_breaker_hardware_state()`
- 6494 `_seed_jw_from_log_and_start_watchdog()`
- 6552 `load_nas_lifepo4_shutdown()`
- 6571 `save_nas_lifepo4_shutdown()`
- 6576 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 297 thread `work`
- 659 thread `timer_thread`
- 774 thread `do_reboot`
- 912 thread `jw_timer_thread`
- 955 thread `jw_timer_thread`
- 2009 thread `do_exit`
- 2171 thread `jw_timer_thread`
- 2354 thread `jw_timer_thread`
- 2493 thread `solar_watchdog_thread`
- 2926 thread `solar_polling_thread`
- 3119 thread `execute_trickle_pulse`
- 3467 thread `power_polling_thread`
- 3761 thread `dito_hourly_sync_daemon`
- 4121 thread `_bg_ssh_sync`
- 4887 thread `run_tts`
- 4965 thread `run_sfx_player`
- 5078 thread `run_siren_sequence`
- 5199 thread `run_fire_sequence`
- 5243 thread `lambda`
- 5266 thread `hybrid_verify_and_trigger`
- 6117 thread `_printer_monitor_worker`
- 6118 thread `_elegoo_mqtt_worker`
- 6544 thread `_jw_stale_watchdog`
- 6635 thread `monitor_fan`
- 6648 thread `monitor_fan`


## asset_bundle.py (114 lines)

**Other top-level functions**

- 26 `_groups()`
- 45 `_join()`
- 110 `init_app()`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## cctv_alarm.py (592 lines)

**Other top-level functions**

- 41 `_base_config()`
- 46 `_parse_hhmm()`
- 55 `_valid_hhmm()`
- 66 `_normalize_methods()`
- 77 `is_time_in_window()`
- 85 `_effective_schedules()`
- 99 `get_active_methods()`
- 125 `is_armed_now()`
- 149 `format_announcement()`
- 156 `effective_camera_filter()`
- 165 `build_cache_phrases()`
- 186 `_normalize_schedules()`
- 213 `_normalize_config()`
- 568 `status_for_role()`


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


## cctv_cameras.py (126 lines)

**Other top-level functions**

- 29 `_valid_added()`
- 34 `setup()`
- 53 `_save()`
- 66 `_ids()`
- 72 `ids()`
- 77 `cameras()`
- 88 `is_added()`
- 93 `creds()`
- 100 `set_order()`
- 108 `add()`
- 120 `remove()`


## cctv_cameras_admin.py (162 lines)

**Other top-level functions**

- 32 `_nas()`
- 46 `_listing()`
- 57 `_reply()`
- 61 `_error()`
- 65 `_clean()`
- 88 `api_cameras()`
- 123 `api_order()`
- 138 `api_remove()`
- 158 `setup()`


## cctv_clients.py (357 lines)

**Other top-level functions**

- 35 `sofia_hash()`
- 42 `classify_dvrip_event()`
- 55 `_local_tag()`
- 59 `_classify_onvif_item()`
- 72 `parse_onvif_events()`
- 125 `_parse_go2rtc_streams()`
- 145 `_fetch_go2rtc_creds_cached()`
- 165 `resolve_camera_creds()`
- 187 `_dvrip_send()`
- 192 `_dvrip_recv()`
- 211 `_dvrip_login()`
- 220 `run_dvrip_session()`
- 274 `_soap_envelope()`
- 297 `run_onvif_session()`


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


## cctv_probe.py (102 lines)

**Other top-level functions**

- 20 `_rtsp_request()`
- 41 `_digest()`
- 51 `rtsp_has_video()`
- 60 `_icsee()`
- 84 `_tapo()`
- 97 `sources()`


## cctv_ptz.py (226 lines)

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
- 222 `setup()`


## cctv_ptz_home.py (267 lines)

**Other top-level functions**

- 41 `_load()`
- 50 `_positions_path()`
- 55 `_load_positions()`
- 64 `_write_json()`
- 72 `_save()`
- 77 `_settings_path()`
- 82 `_valid_minutes()`
- 89 `_load_idle_min()`
- 97 `idle_minutes()`
- 101 `idle_secs()`
- 105 `note_move()`
- 110 `home_ids()`
- 114 `positions()`
- 118 `run_preset()`
- 131 `tick()`
- 154 `_loop()`
- 163 `_remember()`
- 179 `_saved_reply()`
- 184 `api_cctv_ptz_home()`
- 229 `api_cctv_ptz_settings()`
- 248 `setup()`

**Background threads started**

- 266 thread `_loop`


## cctv_record.py (230 lines)

**Other top-level functions**

- 36 `build_command()`
- 49 `_default_runner()`
- 54 `_result()`
- 193 `_member()`
- 197 `_error()`
- 202 `api_status()`
- 211 `api_record()`
- 226 `setup()`

**Background threads started**

- 173 thread `self`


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


## printer_timelapse.py (149 lines)

**Other top-level functions**

- 26 `_ffmpeg()`

**Background threads started**

- 74 thread `self`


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


## solar_load_advisor.py (332 lines)

**Other top-level functions**

- 28 `_num()`
- 32 `_fmt_dur()`
- 37 `_fmt_watts()`
- 41 `_hours_to_6am()`
- 46 `_load_profile()`
- 62 `_build_profile()`
- 89 `_slot_model_w()`
- 97 `_today_signals()`
- 128 `_remaining_curve()`
- 169 `_safe_spare_w()`
- 182 `_simulate()`
- 200 `_runtime_from_soc()`
- 209 `_rate_day_loads()`
- 232 `_rate_night_loads()`
- 248 `build_load_advice()`

**Background threads started**

- 59 thread `_build_profile`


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


## solar_store.py (159 lines)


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


## tts_engine.py (410 lines)

**Other top-level functions**

- 72 `resolve_voice()`
- 79 `resolve_rate()`
- 95 `split_segments()`
- 125 `_cache_path()`
- 133 `_prune_cache()`
- 152 `_write_atomic()`
- 160 `_edge_tts_bytes_async()`
- 171 `_run_edge_tts()`
- 182 `_run_gtts()`
- 191 `synthesize_mp3_bytes()`
- 229 `get_or_synthesize_file()`
- 269 `start_file()`
- 290 `synthesize_to_file()`
- 297 `cache_status()`
- 310 `prewarm_sync()`
- 332 `prewarm_common_alerts()`
- 365 `prewarm_phrases_async()`

**Background threads started**

- 280 thread `_worker`
- 359 thread `_worker`
- 409 thread `_worker`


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


## py/make_backup.py (93 lines)

**Other top-level functions**

- 20 `main()`


## restore/restore.py (93 lines)

**Other top-level functions**

- 14 `run()`
- 25 `copy()`
- 34 `main()`


## tests/app_harness.py (63 lines)

**Other top-level functions**

- 24 `_blocked()`
- 28 `load()`


## tests/test_access_control.py (205 lines)

**Other top-level functions**

- 26 `routes()`


## tests/test_asset_bundle.py (92 lines)

**Other top-level functions**

- 20 `real_app()`


## tests/test_cctv_alarm.py (357 lines)


## tests/test_cctv_audio.py (136 lines)


## tests/test_cctv_audio_levels.py (149 lines)

**Other top-level functions**

- 31 `rms()`

**Background threads started**

- 121 thread `srv`


## tests/test_cctv_camera_script.py (71 lines)


## tests/test_cctv_cameras.py (200 lines)


## tests/test_cctv_clip.py (188 lines)


## tests/test_cctv_emergency.py (167 lines)

**Other top-level functions**

- 36 `make()`
- 42 `run_sync()`


## tests/test_cctv_nas_scripts.py (123 lines)


## tests/test_cctv_ptz.py (155 lines)

**Other top-level functions**

- 16 `make_client()`


## tests/test_cctv_ptz_home.py (222 lines)


## tests/test_cctv_record.py (136 lines)


## tests/test_cctv_record_script.py (156 lines)


## tests/test_elegoo_mqtt.py (115 lines)

**Other top-level functions**

- 18 `_load_code()`
- 77 `run()`


## tests/test_fire_voice.py (90 lines)


## tests/test_glance_speed.py (68 lines)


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


## tests/test_nas_soft_shutdown.py (97 lines)

**Other top-level functions**

- 17 `nas_commands()`


## tests/test_no_private_ips.py (19 lines)


## tests/test_ntfy_alerts.py (139 lines)


## tests/test_ntfy_hooks.py (180 lines)


## tests/test_obico_power.py (153 lines)


## tests/test_printer_timelapse.py (75 lines)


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


## tests/test_solar_load_advisor.py (264 lines)

**Other top-level functions**

- 14 `_seed_history()`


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
| `access_control.py` | 275 |  |
| `alert_routes.py` | 221 |  |
| `app.py` | 6652 |  |
| `asset_bundle.py` | 114 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 114 |  |
| `cctv_alarm.py` | 592 |  |
| `cctv_audio.py` | 205 |  |
| `cctv_audio_levels.py` | 131 |  |
| `cctv_cameras.py` | 126 |  |
| `cctv_cameras_admin.py` | 162 |  |
| `cctv_clients.py` | 357 |  |
| `cctv_clip.py` | 181 |  |
| `cctv_emergency.py` | 199 |  |
| `cctv_probe.py` | 102 |  |
| `cctv_ptz.py` | 226 |  |
| `cctv_ptz_home.py` | 267 |  |
| `cctv_record.py` | 230 |  |
| `generate_daily_codes.py` | 102 |  |
| `goodwe_local.py` | 210 |  |
| `hotspot_enroll.py` | 100 |  |
| `hotspot_sync.py` | 359 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 98 |  |
| `make_system_backup.sh` | 108 |  |
| `movies_gate.py` | 86 |  |
| `nas_backup_status.py` | 118 |  |
| `net_monitor.py` | 106 |  |
| `ntfy_alerts.py` | 183 |  |
| `obico_power.py` | 179 |  |
| `patch_goodwe.py` | 23 |  |
| `patch_worker.py` | 1 |  |
| `printer_timelapse.py` | 149 |  |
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
| `solar_load_advisor.py` | 332 |  |
| `solar_model.py` | 48 |  |
| `solar_recorder.py` | 126 |  |
| `solar_source.py` | 100 |  |
| `solar_store.py` | 159 |  |
| `solar_weather.py` | 117 |  |
| `spotify_controls.py` | 93 |  |
| `spotify_desktop.py` | 152 |  |
| `spotify_hub.py` | 327 |  |
| `spotify_idle.py` | 119 |  |
| `test_hk_gw.py` | 32 |  |
| `test_sems.py` | 22 |  |
| `test_sems_live.py` | 65 |  |
| `tts_engine.py` | 410 |  |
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
| `nas/cctv_record.sh` | 130 |  |
| `nas/printer_video.sh` | 57 |  |
| `py/make_backup.py` | 93 |  |
| `restore/restore.py` | 93 |  |
| `restore/restore_system.sh` | 164 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 52 |  |
| `static/css/alert_routes.css` | 35 |  |
| `static/css/app_setup.css` | 74 |  |
| `static/css/bg_pattern.css` | 40 |  |
| `static/css/cctv_audio.css` | 63 |  |
| `static/css/cctv_clips.css` | 96 |  |
| `static/css/cctv_ptz.css` | 114 |  |
| `static/css/cctv_record.css` | 60 |  |
| `static/css/cctv_views.css` | 103 |  |
| `static/css/christmas.css` | 57 |  |
| `static/css/custom.css` | 253 |  |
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
| `static/css/tv.css` | 120 |  |
| `static/css/unraid.css` | 79 |  |
| `static/css/view_as.css` | 9 |  |
| `static/js/alert_routes.js` | 163 |  |
| `static/js/app_setup.js` | 88 |  |
| `static/js/cctv-mse.js` | 284 |  |
| `static/js/cctv-player.js` | 349 |  |
| `static/js/cctv-preview.js` | 74 |  |
| `static/js/cctv_alarm.js` | 486 |  |
| `static/js/cctv_audio.js` | 188 |  |
| `static/js/cctv_audio_levels.js` | 102 |  |
| `static/js/cctv_cameras.js` | 150 |  |
| `static/js/cctv_clips.js` | 197 |  |
| `static/js/cctv_clips_model.js` | 105 |  |
| `static/js/cctv_clips_player.js` | 107 |  |
| `static/js/cctv_ptz.js` | 277 |  |
| `static/js/cctv_ptz_settings.js` | 77 |  |
| `static/js/cctv_record.js` | 179 |  |
| `static/js/cctv_views.js` | 129 |  |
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
| `static/js/solar_health.js` | 246 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `static/js/tab_groups.js` | 34 |  |
| `static/js/tts_mic.js` | 117 |  |
| `static/js/tts_speak.js` | 106 |  |
| `static/js/tuya_tab.js` | 173 |  |
| `static/js/tv.js` | 217 |  |
| `static/js/tv_idle.js` | 113 |  |
| `static/js/tv_redirect.js` | 31 |  |
| `static/js/view_as.js` | 41 |  |
| `templates/index.html` | 2561 | RM OPi Control Panel |
| `templates/movies_denied.html` | 72 | Not allowed · RM Movies |
| `templates/tv.html` | 93 | RM OPi · TV |
| `tests/app_harness.py` | 63 |  |
| `tests/app_setup.test.js` | 31 |  |
| `tests/cctv_clips_model.test.js` | 88 |  |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/cctv_record.test.js` | 32 |  |
| `tests/cctv_views.test.js` | 35 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/enroll_escaping.test.js` | 70 |  |
| `tests/enroll_scan.test.js` | 59 |  |
| `tests/google_signin.test.js` | 59 |  |
| `tests/lite_mode.test.js` | 33 |  |
| `tests/power_advice.test.js` | 26 |  |
| `tests/printer_videos_model.test.js` | 54 |  |
| `tests/printers_tab.test.js` | 43 |  |
| `tests/sw.test.js` | 71 |  |
| `tests/tab_groups.test.js` | 24 |  |
| `tests/test_access_control.py` | 205 |  |
| `tests/test_asset_bundle.py` | 92 |  |
| `tests/test_cctv_alarm.py` | 357 |  |
| `tests/test_cctv_audio.py` | 136 |  |
| `tests/test_cctv_audio_levels.py` | 149 |  |
| `tests/test_cctv_camera_script.py` | 71 |  |
| `tests/test_cctv_cameras.py` | 200 |  |
| `tests/test_cctv_clip.py` | 188 |  |
| `tests/test_cctv_emergency.py` | 167 |  |
| `tests/test_cctv_nas_scripts.py` | 123 |  |
| `tests/test_cctv_ptz.py` | 155 |  |
| `tests/test_cctv_ptz_home.py` | 222 |  |
| `tests/test_cctv_record.py` | 136 |  |
| `tests/test_cctv_record_script.py` | 156 |  |
| `tests/test_elegoo_mqtt.py` | 115 |  |
| `tests/test_fire_voice.py` | 90 |  |
| `tests/test_glance_speed.py` | 68 |  |
| `tests/test_goodwe_local.py` | 68 |  |
| `tests/test_hotspot_enroll.py` | 86 |  |
| `tests/test_jw_charge.py` | 58 |  |
| `tests/test_med_admin.py` | 100 |  |
| `tests/test_med_engine.py` | 215 |  |
| `tests/test_med_schedule.py` | 100 |  |
| `tests/test_movies_gate.py` | 99 |  |
| `tests/test_nas_soft_shutdown.py` | 97 |  |
| `tests/test_no_private_ips.py` | 19 |  |
| `tests/test_ntfy_alerts.py` | 139 |  |
| `tests/test_ntfy_hooks.py` | 180 |  |
| `tests/test_obico_power.py` | 153 |  |
| `tests/test_printer_timelapse.py` | 75 |  |
| `tests/test_printer_video_script.py` | 70 |  |
| `tests/test_printer_videos.py` | 142 |  |
| `tests/test_secret_fields.py` | 183 |  |
| `tests/test_smoke_alarm.py` | 92 |  |
| `tests/test_solar_alarms.py` | 143 |  |
| `tests/test_solar_api.py` | 69 |  |
| `tests/test_solar_forecast.py` | 89 |  |
| `tests/test_solar_health.py` | 114 |  |
| `tests/test_solar_load_advisor.py` | 264 |  |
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
| `tests/tv.test.js` | 64 |  |
| `tests/tv_idle.test.js` | 20 |  |
| `tests/tv_redirect.test.js` | 31 |  |


## med_reminder/templates/admin.html (63 lines)


## med_reminder/templates/med_form.html (99 lines)


## med_reminder/templates/now.html (75 lines)


## templates/index.html (2561 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 218 | `member-panel-tab` |
| 420 | `relay-control-tab` |
| 454 | `solar-tab` |
| 651 | `tts-tab` |
| 791 | `nas-tab` |
| 999 | `cctv-tab` |
| 1048 | `printers-tab` |
| 1412 | `mikrotik-tab` |
| 1461 | `backup-tab` |
| 1471 | `unraid-tab` |
| 1497 | `settings-tab` |
| 1686 | `alerts-tab` |
| 2028 | `james-watt-tab` |
| 2170 | `info-tab` |
| 2201 | `enroll-devices-tab` |
| 2276 | `wifi-codes-tab` |
| 2295 | `hotlines-tab` |

**Landmark comments**

- 118 <!-- PWA Settings -->
- 216 <!-- 1. MEMBER TAB -->
- 415 <!-- 2. SYSTEM RESOURCES TAB -->
- 419 <!-- 5. MANUAL RELAY TAB -->
- 426 <!-- Empty container for JavaScript to populate safely -->
- 430 <!-- 3. TUYA DEVICES TAB -->
- 452 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 491 <!-- Solar health: cleaning, strings, inverter, grid, battery (solar_health -->
- 536 <!-- Inverter and battery alarms (solar_alarms.js) -->
- 551 <!-- Expanded 8-Card Detailed Telemetry -->
- 599 <!-- Chart Toggle Chips -->
- 633 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 645 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 649 <!-- 10. SPEAKER TAB -->
- 655 <!-- Message box: type, or talk with the mic (tts_mic.js; mic stays hidden  -->
- 672 <!-- Output (also used by saved phrases and sounds). The checkbox is what s -->
- 696 <!-- Voice settings (collapsed by default; tts_speak.js) -->
- 752 <!-- ADD SAVED PHRASE MODAL -->
- 789 <!-- 11. NAS TAB -->
- 815 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 920 <!-- Disk 2 removed (failed drive). Set DISK2_INSTALLED = True in app.py wh -->
- 997 <!-- 12. CCTV TAB -->
- 1001 <!-- One line: alarm status + gear menu, cameras per page, HD, clips, close -->
- 1047 <!-- 12.5 3D PRINTER CAM TAB -->
- 1058 <!-- Snapmaker U1 Card -->
- 1183 <!-- Elegoo Centauri Carbon 2 Card -->
- 1293 <!-- Tapo C100 Stream & Timelapse -->
- 1313 <!-- Recording Indicator Badge -->
- 1322 <!-- Live Stream Screen -->
- 1333 <!-- Action Controls with Auto-Stop Timer -->
- 1375 <!-- Saved Recordings & Timelapses Explorer -->
- 1408 <!-- 13. MIKROTIK TAB -->
- 1410 <!-- 13. MIKROTIK TAB -->
- 1415 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1425 <!-- Priority Scripts Box -->
- 1433 <!-- Other Scripts Box -->
- 1441 <!-- System Telemetry -->
- 1449 <!-- Backups Section -->
- 1458 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1469 <!-- 15. UNRAID TAB -->
- 1495 <!-- 16. SETTINGS TAB -->
- 1543 <!-- Spotify on the Nest Hub -->
- 1600 <!-- DITO Mobile Data Budget Config -->
- 1683 <!-- Restart: one button, then a dialog asks what to restart (admin only) -->
- 1684 <!-- 8. ALERTS (Settings → Alerts sub-tab; group in tab_groups.js) -->
- 1688 <!-- Where each alert goes (alert_routes.js) -->
- 1740 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 1759 <!-- Added Column Header -->
- 1764 <!-- Dynamic schedule rows load here -->
- 1775 <!-- Phone notifications (ntfy_alerts.js) -->
- 1787 <!-- NEW LED STATUS INDICATOR -->
- 1834 <!-- CCTV alarm settings (Settings → Camera alarm sub-tab; cctv_alarm.js).  -->
- 1837 <!-- Joystick return-home time (cctv_ptz_settings.js). Outside the alarm fo -->
- 1917 <!-- 4. FAN SETTINGS TAB -->
- 1920 <!-- 1. CPU FAN BOX -->
- 1954 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 2026 <!-- 6. JAMES WATT TAB (shown inside the Power group, see tab_groups.js) -->
- 2062 <!-- Settings: hidden until the ⚙ Settings button is pressed -->
- 2168 <!-- 17. ENERGY MONITOR TAB -->
- 2199 <!-- 18. ENROLL DEVICE TAB -->
- 2226 <!-- Primary Detected New IoT Devices Table -->
- 2246 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2275 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2294 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2345 <!-- VIEW 2: In-Page Detail View -->
- 2381 <!-- QR Code & Link Modal -->
- 2389 <!-- QR Code Container -->
- 2392 <!-- Action Buttons Row -->
- 2413 <!-- App setup window (app_setup.js sets the download links for the device) -->
- 2462 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2473 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 753 modal `tts-phrase-modal`
- 2362 modal `safety-modal`
- 2366 modal `modal-filename`
- 2382 modal `qr-modal`
- 2407 modal `modal-toast-msg`


## templates/movies_denied.html (72 lines)


## templates/tv.html (93 lines)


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


## static/js/cctv_alarm.js (486 lines)

**Functions**

- 14 `esc()`
- 20 `setFeedback()`
- 28 `setStatusPill()`
- 38 `currentCameraOptions()`
- 55 `camsInOrder()`
- 60 `buildCamOptionsHtml()`
- 66 `syncScheduleCamLabels()`
- 74 `createScheduleRowEl()`
- 99 `updateEmptyScheduleNotice()`
- 114 `addCctvScheduleRow()`
- 123 `removeCctvScheduleRow()`
- 132 `isAdminUser()`
- 138 `syncAdminVisibility()`
- 159 `renderBar()`
- 197 `renderForm()`
- 277 `renderEvents()`
- 296 `apiJson()`
- 309 `fetchStatus()`
- 322 `setMenuError()`
- 325 `closeAlarmMenu()`
- 335 `setCctvAlarmMode()`
- 351 `saveCctvAlarmConfig()`
- 400 `testCctvAlarmChannel()`
- 420 `openCctvAlarmSettings()`
- 426 `toggleCctvAlarmDrawer()`
- 430 `watchSettingsPage()`
- 434 `check()`
- 450 `startCctvAlarmPolling()`
- 462 `stopCctvAlarmPolling()`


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


## static/js/cctv_cameras.js (150 lines)

**Functions**

- 7 `send()`
- 17 `shownName()`
- 19 `button()`
- 29 `init()`
- 40 `say()`
- 45 `paint()`
- 72 `change()`
- 92 `move()`
- 101 `remove()`
- 114 `paintHint()`
- 122 `load()`
- 137 `check()`


## static/js/cctv_clips.js (197 lines)

**Functions**

- 15 `el()`
- 23 `camName()`
- 26 `getJson()`
- 34 `build()`
- 72 `stateLine()`
- 83 `dayLabel()`
- 92 `render()`
- 122 `loadMore()`
- 140 `reload()`
- 175 `tryPending()`


## static/js/cctv_clips_model.js (105 lines)

**Functions**

- 20 `parseClipName()`
- 31 `parseListing()`
- 39 `mergeDays()`
- 49 `camNum()`
- 50 `fullName()`
- 53 `buildIndex()`
- 77 `filterEvents()`
- 83 `parseClipParam()`
- 91 `camLabel()`
- 93 `clipUrl()`
- 94 `sdName()`
- 95 `listUrl()`
- 96 `kindLabel()`


## static/js/cctv_clips_player.js (107 lines)

**Functions**

- 7 `create()`
- 8 `el()`
- 41 `setMode()`
- 58 `failed()`


## static/js/cctv_ptz.js (277 lines)

**Functions**

- 17 `currentStep()`
- 22 `addStepPicker()`
- 27 `paint()`
- 52 `isAdmin()`
- 56 `isSignedIn()`
- 60 `setStatus()`
- 66 `nudge()`
- 79 `positionAction()`
- 92 `addPositions()`
- 95 `label()`
- 103 `paint()`
- 122 `run()`
- 174 `bindButton()`
- 176 `run()`
- 184 `start()`
- 192 `stop()`
- 200 `buildPad()`
- 240 `loadPtzCams()`
- 250 `sync()`
- 261 `init()`

**Warning, defined more than once (the last one wins):** `paint`, `run`


## static/js/cctv_ptz_settings.js (77 lines)

**Functions**

- 6 `init()`
- 14 `say()`
- 18 `lock()`
- 20 `request()`
- 27 `load()`
- 65 `check()`


## static/js/cctv_record.js (179 lines)

**Functions**

- 8 `timeText()`
- 14 `viewOf()`
- 23 `endedOf()`
- 42 `cards()`
- 43 `isOpen()`
- 48 `note()`
- 53 `noteEnd()`
- 55 `accept()`
- 63 `poll()`
- 76 `tap()`
- 97 `build()`
- 108 `paintInfo()`
- 144 `paint()`
- 161 `init()`
- 167 `opened()`


## static/js/cctv_views.js (129 lines)

**Functions**

- 10 `firstView()`
- 13 `pageOf()`
- 20 `validCams()`
- 42 `ids()`
- 43 `cards()`
- 44 `cctvOpen()`
- 46 `setCams()`
- 56 `refresh()`
- 63 `paintBar()`
- 76 `apply()`
- 97 `setView()`
- 106 `init()`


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
- 3461 section: UNIFIED GLANCE TELEMETRY WORKER
- 3973 section: 20. GOODWE SOLAR GRAPH
- 4595 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4844 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5410 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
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
- 3083 `renderMemberTuyaGrid()`
- 3107 `toggleMemberTuya()`
- 3118 `launchApp()`
- 3162 `rescanPowerMeters()`
- 3172 `pollPowerData()`
- 3234 `loadPowerGraph()`
- 3351 `updatePldtIcmp()`
- 3389 `updateDitoTelemetry()`
- 3421 `loadDitoSettings()`
- 3436 `updateIspStatus()`
- 3465 `updateDashboardGlance()`
- 3470 `done()`
- 3565 `loadHotspotProfileStatus()`
- 3617 `toggleHotspotProfile()`
- 3645 `setEnrollButtonsUi()`
- 3665 `updateEnrollTimerDisplay()`
- 3680 `startLocalEnrollCountdown()`
- 3692 `stopLocalEnrollCountdown()`
- 3700 `toggleFilteredDevicesDrawer()`
- 3720 `syncEnrollmentStateFromRouter()`
- 3747 `startHotspotEnrollScan()`
- 3786 `stopHotspotEnrollScan()`
- 3815 `escapeHtml()`
- 3821 `renderEnrollRow()`
- 3861 `pollHotspotEnrollCandidates()`
- 3909 `confirmHotspotEnroll()`
- 3979 `solarTimeTick()`
- 3984 `loadSolarGraph()`
- 4113 `toggleSolarDataset()`
- 4121 `applySolarPayloadToUI()`
- 4124 `setTxt()`
- 4200 `setSolarStatusBadges()`
- 4235 `updateSolarDashboard()`
- 4241 `setTxt()`
- 4323 `updateSolarLiveCards()`
- 4327 `loadAlertSettings()`
- 4366 `saveAlertSettings()`
- 4401 `testAlertAudio()`
- 4408 `addMuteScheduleRow()`
- 4446 `initRelayGrid()`
- 4450 `renderRow()`
- 4480 `loadAutomatedCctvGrid()`
- 4491 `renderCctvFrames()`
- 4577 `toggleCctvStreamQuality()`
- 4599 `destroyAllCctvStreams()`
- 4627 `parkCctvStreams()`
- 4633 `closeCctvModal()`
- 4646 `openCctvConsoleWithTimeout()`
- 4692 `setLoginState()`
- 4704 `handleGoogleAuthResponse()`
- 4755 `loadEarthquakeSettings()`
- 4781 `saveEarthquakeSettings()`
- 4798 `stopEarthquakeAlarm()`
- 4805 `testEarthquakeTrigger()`
- 4811 `testFireTrigger()`
- 4823 `pollEmergencyStatus()`
- 5082 `showHotlineDetails()`
- 5158 `backToHotlineCategories()`
- 5166 `confirmDial()`
- 5172 `triggerMenuNudge()`
- 5180 `setupMenuNudgeCancellation()`
- 5186 `killAnimation()`
- 5201 `setupSwipeTabNavigation()`
- 5211 `navigateTabs()`
- 5259 `isZoomed()`
- 5260 `swipeBlocked()`
- 5330 `submitTvQuickConnect()`
- 5369 `initSwipeHint()`
- 5391 `dismissSwipeHint()`
- 5415 `initCam3dTab()`
- 5440 `teardownCam3dTab()`
- 5453 `checkCam3dStatus()`
- 5506 `triggerCam3dTimelapse()`
- 5537 `renderVideoList()`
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

**Warning, defined more than once (the last one wins):** `setTxt`, `done`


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


## static/js/solar_health.js (246 lines)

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
- 127 `lastClearText()`
- 134 `renderTrend()`
- 141 `cleaned()`
- 155 `loadTrend()`
- 168 `loadHealth()`
- 183 `open()`
- 188 `save()`
- 208 `remove()`
- 220 `toggleForm()`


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


## static/js/tv.js (217 lines)

**Functions**

- 10 `moveFocus()`
- 21 `solarView()`
- 38 `ispView()`
- 43 `camLabel()`
- 46 `adviceView()`
- 63 `setTile()`
- 68 `renderClock()`
- 74 `renderGlance()`
- 104 `pollGlance()`
- 115 `paintCamLabel()`
- 121 `loadFrame()`
- 138 `loadCams()`
- 152 `switchCam()`
- 159 `startTimers()`
- 167 `stopTimers()`
- 172 `tiles()`
- 173 `cols()`
- 176 `openCamera()`
- 181 `closeCamera()`
- 186 `onKey()`
- 202 `init()`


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


## tests/cctv_clips_model.test.js (88 lines)

**Functions**

- 5 `f()`


## tests/cctv_mse.test.js (49 lines)


## tests/cctv_record.test.js (32 lines)

**Functions**

- 6 `state()`


## tests/cctv_views.test.js (35 lines)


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


## tests/google_signin.test.js (59 lines)

**Functions**

- 10 `page()`


## tests/lite_mode.test.js (33 lines)


## tests/power_advice.test.js (26 lines)


## tests/printer_videos_model.test.js (54 lines)

**Functions**

- 5 `f()`


## tests/printers_tab.test.js (43 lines)

**Functions**

- 11 `openPrintersTab()`


## tests/sw.test.js (71 lines)

**Functions**

- 10 `load()`
- 12 `strip()`
- 23 `get()`
- 33 `reply()`
- 34 `settle()`


## tests/tab_groups.test.js (24 lines)


## tests/tv.test.js (64 lines)


## tests/tv_idle.test.js (20 lines)


## tests/tv_redirect.test.js (31 lines)

