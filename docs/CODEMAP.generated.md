# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## access_control.py (281 lines)

**Other top-level functions**

- 151 `level_for()`
- 158 `same_origin()`
- 169 `_token_ok()`
- 179 `_grace_group()`
- 187 `_home_page_origin()`
- 199 `_log_grace()`
- 207 `_deny()`
- 211 `_check_device()`
- 232 `check_access()`
- 252 `add_security_headers()`
- 278 `init_app()`


## alert_routes.py (221 lines)

**Other top-level functions**

- 165 `_run_all()`
- 175 `setup()`
- 183 `_admin_only()`
- 189 `alert_routes()`
- 202 `alert_routes_test()`

**Background threads started**

- 160 thread `_run_all`


## app.py (6712 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 79-149 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 151-564 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 566-722 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 724-1319 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1321-1483 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1485-2004 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 2006-3018 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 3020-3312 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3314-3529 | 9. POWER MONITORING GLOBALS |
| 3531-3615 | 10. OTHERS |
| 3617-3650 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3652-5030 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 5032-5129 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 5131-5319 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5321-5333 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5335-5349 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5351-5473 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5475-5519 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5521-5618 | 14. JELLYFIN/immich login |
| 5620-5719 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5721-6406 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6408-6712 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 727 | `/robots.txt` | GET | `robots_txt` |
| 734 | `/` | GET | `home` |
| 744 | `/tv` | GET | `tv_page` |
| 753 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 762 | `/restart` | POST | `restart` |
| 785 | `/system_resources` | GET | `system_resources` |
| 795 | `/load_devices` | GET | `load_devices` |
| 804 | `/run_wizard` | POST | `run_wizard` |
| 823 | `/send_tuya_command` | POST | `send_tuya_command` |
| 846 | `/command` | GET,POST | `handle_command` |
| 901 | `/toggle_relay` | POST | `relay_control` |
| 935 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 945 | `/control_relay` | POST | `control_relay` |
| 987 | `/relay_status` | GET | `relay_status` |
| 998 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 1005 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 1012 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 1024 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 1033 | `/get_fan_settings` | GET | `get_fan_settings` |
| 1049 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 1056 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 1065 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 1096 | `/battery_settings` | GET | `get_all_battery_settings` |
| 1100 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1113 | `/login` | POST | `google_oauth_login` |
| 1156 | `/logout` | POST | `backend_logout` |
| 1178 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1205 | `/api/spotify/play` | POST | `spotify_play` |
| 1229 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1235 | `/api/spotify/control` | POST | `spotify_control` |
| 1249 | `/api/spotify/now` | GET | `spotify_now` |
| 1258 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1282 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1289 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1299 | `/spotify/login` | GET | `spotify_login` |
| 1308 | `/spotify/callback` | GET | `spotify_callback` |
| 1329 | `/nas/control` | POST | `nas_control` |
| 1358 | `/nas/overview` | GET | `nas_overview_route` |
| 1365 | `/nas_status` | GET | `nas_status` |
| 1378 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1410 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1431 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1460 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1466 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1473 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1488 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1533 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1643 | `/api/stamp_lan_ip` | POST | `api_stamp_lan_ip` |
| 1655 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1763 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1783 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1811 | `/mikrotik_backups` | GET | `list_backups` |
| 1824 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1828 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1907 | `/rclone_status` | GET | `get_rclone_status` |
| 1919 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1932 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1943 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1951 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1967 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1987 | `/restart_flask` | POST | `restart_flask` |
| 2172 | `/jw/flush` | POST | `jw_flush_ram` |
| 2177 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2192 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2271 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2301 | `/bms/history` | GET | `get_bms_history` |
| 2330 | `/jw/control` | POST | `jw_control` |
| 2353 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2385 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2407 | `/static/<path:filename>` | GET | `custom_static` |
| 2931 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2937 | `/solar/live` | GET | `get_solar_live_data` |
| 2941 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 3061 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 3070 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 3110 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 3126 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 3226 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 3248 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 3257 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 3269 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 3279 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3299 | `/api/speak` | POST | `manual_speak` |
| 3509 | `/power/live` | GET | `power_live` |
| 3514 | `/power/rescan` | POST | `power_rescan` |
| 3519 | `/power/graph` | GET | `power_graph` |
| 3540 | `/api/isp_status` | GET,POST | `update_isp` |
| 3607 | `/api/get_isp_status` | GET | `get_isp` |
| 3619 | `/api/glance` | GET | `get_dashboard_glance` |
| 3802 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3819 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3946 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 4179 | `/api/hotspot/status` | GET | `hotspot_status` |
| 4225 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 4290 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 4301 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4445 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4491 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4751 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4774 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4787 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4809 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4834 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4843 | `/api/alerts/test` | POST | `test_alert` |
| 4933 | `/api/phone_speak` | POST | `phone_speak` |
| 4964 | `/api/list_sfx` | GET | `list_sfx` |
| 4980 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 5022 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 5054 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 5064 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 5076 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 5281 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5315 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5323 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5339 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5373 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5434 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5465 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5477 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5536 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5611 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5615 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5653 | `/api/camera/stream` | GET | `camera_stream` |
| 5659 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5674 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5695 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5699 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5705 | `/api/camera/delete` | POST | `delete_3drecords` |
| 6199 | `/api/printer_videos/status` | GET | `api_printer_videos_status` |
| 6205 | `/api/printer_videos/sync` | POST | `api_printer_videos_sync` |
| 6210 | `/api/printer_videos/delete` | POST | `api_printer_videos_delete` |
| 6219 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 6230 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6246 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6279 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6333 | `/api/printers/status` | GET | `api_printers_status` |
| 6373 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6384 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6410 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6448 | `/api/mikrotik/init_globals` | GET,POST | `api_mikrotik_init_globals` |
| 6679 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 103 `_parse_pairs()`
- 114 `get_api()`
- 141 `cleanup_gpio()`
- 173 `_gzip_static_file()`
- 196 `allow_service_worker()`
- 204 `compress_response()`
- 252 `_cache_get()`
- 261 `_cache_set()`
- 267 `_cache_peek()`
- 281 `_cached_or_refresh()`
- 311 `_cache_invalidate()`
- 334 `enforce_auth_session()`
- 352 `enforce_proxy_host_fallback()`
- 382 `load_inv_fan_settings()`
- 402 `save_inv_fan_settings()`
- 408 `monitor_inverter_fan()`
- 439 `trigger_inv_tuya_device()`
- 468 `load_fan_settings()`
- 499 `save_fan_settings()`
- 508 `monitor_fan()`
- 571 `get_nas_work_mode()`
- 580 `set_nas_work_mode()`
- 587 `get_cached_cpu_temp()`
- 594 `get_system_resources()`
- 625 `save_battery_settings()`
- 637 `load_battery_settings()`
- 654 `log_event()`
- 657 `start_charger()`
- 667 `stop_charger()`
- 673 `timer_thread()`
- 694 `wake_on_lan()`
- 710 `load_app_settings()`
- 719 `save_app_settings()`
- 1574 `get_hotspot_user_for_client()`
- 1628 `is_pldt_active()`
- 1851 `_legacy_sync_blocked()`
- 1861 `_scripts_needing_missing_mount()`
- 1884 `check_sync_log()`
- 2042 `_save_jw_settings()`
- 2054 `load_jw_config()`
- 2083 `jw_timer_thread()`
- 2104 `_jw_relay_on()`
- 2107 `_jw_mark_stopped()`
- 2120 `_jw_event()`
- 2135 `_jw_telemetry_fresh()`
- 2139 `_jw_apply_charge_control()`
- 2165 `_jw_periodic_charge_check()`
- 2452 `flush_solar_pending()`
- 2473 `solar_watchdog_thread()`
- 2525 `solar_notice()`
- 2530 `temperature_push()`
- 2534 `_solar_alarm_channels()`
- 2549 `clean_pf_val()`
- 2559 `should_alert_solar_insufficient()`
- 2564 `solar_polling_thread()`
- 3025 `load_cctv_mappings()`
- 3032 `save_cctv_mappings()`
- 3038 `execute_trickle_pulse()`
- 3057 `_cctv_signed_in()`
- 3150 `_cctv_clip_telegram()`
- 3162 `_cctv_emergency_telegram()`
- 3174 `prewarm_cctv_tts_phrases()`
- 3181 `get_cctv_alarm_manager()`
- 3198 `_cctv_known_cameras()`
- 3203 `_cctv_live_cameras()`
- 3208 `_sync_emergency_cams()`
- 3215 `_cctv_cameras_changed()`
- 3326 `scan_for_power_meters()`
- 3359 `power_polling_thread()`
- 3663 `load_dito_settings()`
- 3676 `save_dito_settings()`
- 3685 `get_dito_yearly_file()`
- 3690 `load_dito_history()`
- 3700 `append_dito_hourly_delta()`
- 3724 `get_dito_hw_bytes()`
- 3759 `sync_dito_usage_delta()`
- 3788 `dito_hourly_sync_daemon()`
- 3883 `dito_reminder_thread()`
- 4059 `_normalize_mac()`
- 4062 `_is_globally_unique_mac()`
- 4068 `_classify_iot_vendor()`
- 4079 `_ros_time_to_seconds()`
- 4091 `_save_enroll_disk_state()`
- 4107 `_load_enroll_disk_state()`
- 4124 `_sync_mt_enroll_globals()`
- 4162 `_read_mt_enroll_globals()`
- 4519 `_is_env_configured()`
- 4523 `send_pushover_notification()`
- 4544 `send_cctv_pushover()`
- 4547 `get_cctv_telegram_config()`
- 4552 `get_cctv_channel_status()`
- 4563 `fetch_cctv_snapshot()`
- 4609 `_shrink_snapshot_for_telegram()`
- 4631 `_tg_extract_migrated_id()`
- 4636 `send_ntfy_cctv()`
- 4646 `send_telegram_notification()`
- 4723 `load_alert_settings()`
- 4849 `say()`
- 5041 `load_eq_settings()`
- 5050 `save_eq_settings()`
- 5149 `_fire_text()`
- 5159 `run_fire_sequence()`
- 5223 `smoke_alarm_local_thread()`
- 5251 `smoke_alert_is_real()`
- 5355 `load_boarder_vouchers()`
- 5365 `save_boarder_vouchers()`
- 5635 `_tapo_not_here()`
- 5641 `gen_tapo_stream()`
- 5770 `save_printer_settings()`
- 5781 `_fmt_duration_hms()`
- 5790 `_fmt_est_finish()`
- 5799 `_trigger_tuya_poweroff()`
- 5812 `_elegoo_mqtt_worker()`
- 6018 `_printer_monitor_worker()`
- 6179 `_obico_alert()`
- 6488 `_flush_ram_on_exit()`
- 6507 `_flush_jw_ram_on_exit()`
- 6516 `_sigterm_handler()`
- 6524 `_sync_jw_breaker_hardware_state()`
- 6554 `_seed_jw_from_log_and_start_watchdog()`
- 6612 `load_nas_lifepo4_shutdown()`
- 6631 `save_nas_lifepo4_shutdown()`
- 6636 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 303 thread `work`
- 665 thread `timer_thread`
- 780 thread `do_reboot`
- 921 thread `jw_timer_thread`
- 964 thread `jw_timer_thread`
- 2001 thread `do_exit`
- 2163 thread `jw_timer_thread`
- 2346 thread `jw_timer_thread`
- 2485 thread `solar_watchdog_thread`
- 2929 thread `solar_polling_thread`
- 3140 thread `execute_trickle_pulse`
- 3506 thread `power_polling_thread`
- 3800 thread `dito_hourly_sync_daemon`
- 4160 thread `_bg_ssh_sync`
- 4930 thread `run_tts`
- 5011 thread `run_sfx_player`
- 5124 thread `run_siren_sequence`
- 5245 thread `run_fire_sequence`
- 5289 thread `lambda`
- 5312 thread `hybrid_verify_and_trigger`
- 6175 thread `_printer_monitor_worker`
- 6176 thread `_elegoo_mqtt_worker`
- 6604 thread `_jw_stale_watchdog`
- 6695 thread `monitor_fan`
- 6708 thread `monitor_fan`


## asset_bundle.py (118 lines)

**Other top-level functions**

- 28 `_groups()`
- 47 `_join()`
- 114 `init_app()`


## auth_sessions.py (103 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## billing_gate.py (132 lines)

**Other top-level functions**

- 30 `parse_users()`
- 35 `device_id()`
- 40 `device_label()`
- 46 `raw_next()`
- 55 `setup()`


## cctv_alarm.py (596 lines)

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
- 572 `status_for_role()`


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


## cctv_cameras.py (168 lines)

**Other top-level functions**

- 36 `_valid_added()`
- 41 `setup()`
- 61 `_save()`
- 74 `_ids()`
- 80 `ids()`
- 85 `cameras()`
- 96 `tapo_use()`
- 101 `set_tapo_use()`
- 108 `in_use()`
- 113 `is_remote()`
- 119 `home_cameras()`
- 124 `remote_cameras()`
- 128 `is_added()`
- 133 `creds()`
- 140 `set_order()`
- 148 `add()`
- 162 `remove()`


## cctv_cameras_admin.py (195 lines)

**Other top-level functions**

- 34 `_nas()`
- 48 `_listing()`
- 65 `_reply()`
- 70 `_error()`
- 74 `_clean()`
- 100 `api_cameras()`
- 136 `api_order()`
- 151 `api_tapo_use()`
- 171 `api_remove()`
- 191 `setup()`


## cctv_clients.py (362 lines)

**Other top-level functions**

- 36 `sofia_hash()`
- 43 `classify_dvrip_event()`
- 56 `_local_tag()`
- 60 `_classify_onvif_item()`
- 73 `parse_onvif_events()`
- 126 `_parse_go2rtc_streams()`
- 146 `_fetch_go2rtc_creds_cached()`
- 166 `resolve_camera_creds()`
- 188 `_dvrip_send()`
- 193 `_dvrip_recv()`
- 212 `_dvrip_login()`
- 221 `run_dvrip_session()`
- 275 `_soap_envelope()`
- 298 `run_onvif_session()`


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


## cctv_probe.py (113 lines)

**Other top-level functions**

- 20 `_rtsp_request()`
- 41 `_digest()`
- 51 `rtsp_has_video()`
- 60 `_h264_copy()`
- 68 `_icsee()`
- 92 `_tapo()`
- 105 `sources()`


## cctv_ptz.py (227 lines)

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
- 223 `setup()`


## cctv_ptz_home.py (312 lines)

**Other top-level functions**

- 48 `_load()`
- 57 `_positions_path()`
- 62 `_load_positions()`
- 71 `_write_json()`
- 79 `_save()`
- 84 `_settings_path()`
- 89 `_valid_minutes()`
- 96 `_load_idle_min()`
- 104 `_load_auto_off()`
- 113 `idle_minutes()`
- 117 `idle_secs()`
- 121 `note_move()`
- 127 `home_ids()`
- 131 `positions()`
- 135 `run_preset()`
- 148 `tick()`
- 174 `_loop()`
- 183 `_remember()`
- 199 `_saved_reply()`
- 204 `api_cctv_ptz_home()`
- 252 `_settings_reply()`
- 260 `api_cctv_ptz_settings()`
- 290 `setup()`

**Background threads started**

- 311 thread `_loop`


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


## hotspot_enroll.py (119 lines)

**Other top-level functions**

- 18 `norm_mac()`
- 22 `run()`
- 27 `used_ips()`
- 39 `pick_ip()`
- 50 `_leases_of()`
- 54 `_save_lease()`
- 71 `_save_binding()`
- 84 `bound_macs()`
- 102 `enroll_device()`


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


## mikrotik_overview.py (86 lines)

**Other top-level functions**

- 11 `_read()`
- 16 `_optional()`
- 26 `_int()`
- 33 `_usage()`
- 40 `_temperature()`
- 48 `_count()`
- 53 `_traffic()`
- 58 `_ports()`
- 71 `overview()`


## monster_voice.py (86 lines)

**Other top-level functions**

- 19 `_layer()`
- 24 `_two()`
- 28 `_fft()`
- 44 `_filter()`
- 48 `wanted()`
- 54 `_ffmpeg()`
- 59 `available()`
- 66 `convert()`
- 78 `convert_file()`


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


## nas_overview.py (131 lines)

**Other top-level functions**

- 40 `_num()`
- 47 `_cpu_percent()`
- 57 `_container()`
- 66 `parse()`
- 111 `_port_open()`
- 119 `overview()`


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


## printer_timelapse.py (152 lines)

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


## quick_controls.py (93 lines)

**Other top-level functions**

- 18 `read_device()`
- 83 `setup()`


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


## sems_client.py (314 lines)

**Other top-level functions**

- 10 `energy_kwh()`


## sems_history.py (171 lines)

**Other top-level functions**

- 24 `map_cloud_alarm()`
- 44 `_epoch_to_stamp()`
- 56 `parse_cloud_alarms()`
- 79 `parse_daily_stats()`
- 106 `_alarm_chunks()`
- 114 `_year_chunks()`
- 119 `_install_date()`
- 136 `sync_cloud_history()`


## sniff.py (24 lines)

**Other top-level functions**

- 6 `on_connect()`
- 9 `on_message()`


## sniff_elegoo.py (23 lines)

**Other top-level functions**

- 4 `on_connect()`
- 7 `on_message()`


## socoteco_rates.py (149 lines)

**Other top-level functions**

- 74 `parse_month_label()`
- 87 `parse_rate_cell()`
- 93 `parse_rates_html()`
- 106 `_http_get()`
- 115 `fetch_rates()`
- 134 `sync_rates()`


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


## solar_available.py (114 lines)

**Other top-level functions**

- 23 `_curve()`
- 30 `_volts()`
- 35 `curve_peak_w()`
- 56 `_at()`
- 61 `estimate()`
- 96 `for_live()`
- 109 `for_sample()`


## solar_daily.py (148 lines)

**Other top-level functions**

- 16 `_present()`
- 20 `energy_kwh()`
- 29 `energy_flows()`
- 46 `day_graph_rows()`
- 85 `clear_index()`
- 104 `_shares()`
- 111 `_outside()`
- 115 `summarise_day()`


## solar_health.py (357 lines)

**Other top-level functions**

- 33 `_ensure_backfilled()`
- 42 `_try_sync_rates()`
- 51 `_try_sync_cloud_history()`
- 60 `setup()`
- 77 `flush()`
- 83 `get_store()`
- 88 `day_graph()`
- 103 `_poll_loop()`
- 117 `_upkeep_loop()`
- 150 `_signed_in()`
- 154 `_forecast_kwh()`
- 162 `solar_health()`
- 182 `solar_alarm_list()`
- 194 `solar_alarm_test()`
- 211 `solar_trend()`
- 229 `_trend_row()`
- 244 `solar_cleanings()`
- 264 `delete_solar_cleaning()`
- 273 `solar_ledger_view()`
- 289 `solar_rates()`
- 310 `delete_solar_rate()`
- 322 `sync_solar_rates()`
- 333 `sync_solar_cloud()`
- 344 `solar_roi_settings()`

**Background threads started**

- 72 thread `_poll_loop`
- 73 thread `_upkeep_loop`


## solar_ledger.py (247 lines)

**Other top-level functions**

- 20 `validate_month()`
- 27 `validate_rate()`
- 36 `_parse_stamp()`
- 43 `_floor_bucket()`
- 47 `backfill_flows()`
- 74 `rate_for_month()`
- 85 `_merge_today()`
- 101 `_month_row()`
- 115 `build_savings()`
- 153 `_merge_window()`
- 162 `build_brownouts()`
- 232 `build_ledger()`


## solar_load_advisor.py (340 lines)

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
- 182 `_spare_from_estimate()`
- 188 `_simulate()`
- 206 `_runtime_from_soc()`
- 215 `_rate_day_loads()`
- 238 `_rate_night_loads()`
- 254 `build_load_advice()`

**Background threads started**

- 59 thread `_build_profile`


## solar_model.py (48 lines)

**Other top-level functions**

- 15 `clear_sky_poa()`
- 38 `expected_w()`
- 43 `is_throttled()`


## solar_recorder.py (134 lines)

**Other top-level functions**

- 17 `average()`
- 32 `parse_csv()`
- 47 `curve_samples()`


## solar_roi.py (215 lines)

**Other top-level functions**

- 21 `_clean_num()`
- 32 `seasonal_multiplier()`
- 46 `validate_roi_config()`
- 71 `load_roi_config()`
- 92 `save_roi_config()`
- 104 `_month_days()`
- 112 `_payback_block()`
- 140 `build_roi()`
- 194 `redact_for_member()`


## solar_source.py (100 lines)

**Other top-level functions**

- 14 `_watts()`
- 18 `from_station()`


## solar_store.py (323 lines)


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


## spotify_hub.py (341 lines)

**Other top-level functions**

- 42 `normalize()`
- 52 `_items()`
- 57 `_track_match()`
- 63 `pick_match()`
- 86 `_clean_commands()`
- 107 `_direct_match()`
- 121 `load_settings()`
- 133 `save_settings()`
- 161 `_client()`
- 168 `authorize_url()`
- 175 `start_auth()`
- 185 `check_auth_state()`
- 190 `_save_token()`
- 201 `_token_request()`
- 208 `exchange_code()`
- 213 `is_connected()`
- 217 `access_token()`
- 231 `find_device()`
- 240 `hub_device()`
- 254 `_h()`
- 258 `_body()`
- 277 `_ensure_shuffle()`
- 292 `play()`


## spotify_idle.py (127 lines)

**Other top-level functions**

- 32 `_read()`
- 40 `_write()`
- 46 `arm()`
- 54 `_on_hub()`
- 60 `check()`
- 116 `_loop()`
- 125 `start()`

**Background threads started**

- 126 thread `_loop`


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


## youtube_after.py (50 lines)

**Other top-level functions**

- 16 `_busy_elsewhere()`
- 24 `hand_over()`


## youtube_cast.py (123 lines)

**Other top-level functions**

- 18 `_lounge()`


## youtube_end.py (42 lines)


## youtube_hub.py (229 lines)

**Other top-level functions**

- 29 `_url()`
- 38 `is_youtube()`
- 43 `video_id()`
- 67 `_remember()`
- 76 `_finish()`
- 92 `_watch()`
- 114 `_begin()`
- 122 `play()`
- 152 `release()`
- 159 `is_playing()`
- 165 `now()`
- 179 `control()`
- 206 `_pick_up()`
- 227 `start()`

**Background threads started**

- 119 thread `_watch`
- 228 thread `_pick_up`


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


## tests/test_access_control.py (206 lines)

**Other top-level functions**

- 27 `routes()`


## tests/test_asset_bundle.py (108 lines)

**Other top-level functions**

- 20 `real_app()`


## tests/test_billing_devices.py (115 lines)


## tests/test_billing_gate.py (181 lines)

**Other top-level functions**

- 23 `make_app()`


## tests/test_cctv_alarm.py (357 lines)


## tests/test_cctv_audio.py (136 lines)


## tests/test_cctv_audio_levels.py (149 lines)

**Other top-level functions**

- 31 `rms()`

**Background threads started**

- 121 thread `srv`


## tests/test_cctv_camera_script.py (82 lines)


## tests/test_cctv_cameras.py (201 lines)


## tests/test_cctv_clip.py (188 lines)


## tests/test_cctv_emergency.py (167 lines)

**Other top-level functions**

- 36 `make()`
- 42 `run_sync()`


## tests/test_cctv_nas_scripts.py (123 lines)


## tests/test_cctv_ptz.py (155 lines)

**Other top-level functions**

- 16 `make_client()`


## tests/test_cctv_ptz_home.py (313 lines)


## tests/test_cctv_record.py (136 lines)


## tests/test_cctv_record_script.py (156 lines)


## tests/test_cctv_remote.py (140 lines)


## tests/test_elegoo_mqtt.py (115 lines)

**Other top-level functions**

- 18 `_load_code()`
- 77 `run()`


## tests/test_fire_voice.py (90 lines)


## tests/test_glance_speed.py (68 lines)


## tests/test_goodwe_local.py (68 lines)


## tests/test_hotspot_enroll.py (112 lines)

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


## tests/test_mikrotik_overview.py (110 lines)


## tests/test_monster_api.py (59 lines)


## tests/test_monster_voice.py (55 lines)

**Other top-level functions**

- 12 `tone()`


## tests/test_movies_gate.py (99 lines)

**Other top-level functions**

- 19 `make_app()`


## tests/test_nas_overview.py (80 lines)


## tests/test_nas_soft_shutdown.py (97 lines)

**Other top-level functions**

- 17 `nas_commands()`


## tests/test_no_private_ips.py (19 lines)


## tests/test_ntfy_alerts.py (139 lines)


## tests/test_ntfy_hooks.py (180 lines)


## tests/test_obico_power.py (153 lines)


## tests/test_onvif_pace.py (59 lines)


## tests/test_printer_timelapse.py (75 lines)


## tests/test_printer_video_script.py (70 lines)


## tests/test_printer_videos.py (142 lines)

**Other top-level functions**

- 62 `item()`


## tests/test_quick_controls.py (82 lines)


## tests/test_secret_fields.py (183 lines)

**Other top-level functions**

- 24 `write()`
- 29 `read()`


## tests/test_sems_history.py (121 lines)

**Other top-level functions**

- 18 `ms()`


## tests/test_smoke_alarm.py (92 lines)

**Other top-level functions**

- 20 `status()`


## tests/test_socoteco_rates.py (116 lines)


## tests/test_solar_alarms.py (143 lines)


## tests/test_solar_api.py (138 lines)


## tests/test_solar_available.py (63 lines)

**Other top-level functions**

- 14 `est()`


## tests/test_solar_forecast.py (89 lines)

**Other top-level functions**

- 23 `weather()`
- 31 `note()`


## tests/test_solar_health.py (114 lines)

**Other top-level functions**

- 15 `day_samples()`
- 25 `rows()`


## tests/test_solar_ledger.py (279 lines)

**Other top-level functions**

- 25 `make_samples()`


## tests/test_solar_load_advisor.py (276 lines)

**Other top-level functions**

- 14 `_seed_history()`


## tests/test_solar_recorder.py (65 lines)


## tests/test_solar_roi.py (224 lines)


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


## tests/test_tapo_use.py (168 lines)


## tests/test_tts_engine.py (167 lines)


## tests/test_tv_route.py (42 lines)


## tests/test_view_as.py (57 lines)


## tests/test_youtube_hub.py (185 lines)

**Other top-level functions**

- 27 `test_video_id()`
- 31 `run()`
- 60 `test_end()`
- 85 `hub()`
- 101 `test_now_and_controls()`
- 111 `test_failed_start_and_bad_link()`
- 122 `test_watch_hands_over_only_at_the_end()`
- 134 `test_pick_up_after_restart()`
- 143 `test_idle_leaves_speaker_on_during_video()`
- 157 `after()`
- 169 `test_after_choices()`
- 178 `test_after_setting_saved_and_reset()`


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `access_control.py` | 281 |  |
| `alert_routes.py` | 221 |  |
| `app.py` | 6712 |  |
| `asset_bundle.py` | 118 |  |
| `auth_sessions.py` | 103 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 114 |  |
| `billing_gate.py` | 132 |  |
| `cctv_alarm.py` | 596 |  |
| `cctv_audio.py` | 205 |  |
| `cctv_audio_levels.py` | 131 |  |
| `cctv_cameras.py` | 168 |  |
| `cctv_cameras_admin.py` | 195 |  |
| `cctv_clients.py` | 362 |  |
| `cctv_clip.py` | 181 |  |
| `cctv_emergency.py` | 199 |  |
| `cctv_probe.py` | 113 |  |
| `cctv_ptz.py` | 227 |  |
| `cctv_ptz_home.py` | 312 |  |
| `cctv_record.py` | 230 |  |
| `generate_daily_codes.py` | 102 |  |
| `goodwe_local.py` | 210 |  |
| `hotspot_enroll.py` | 119 |  |
| `hotspot_sync.py` | 359 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 98 |  |
| `make_system_backup.sh` | 108 |  |
| `mikrotik_overview.py` | 86 |  |
| `monster_voice.py` | 86 |  |
| `movies_gate.py` | 86 |  |
| `nas_backup_status.py` | 118 |  |
| `nas_overview.py` | 131 |  |
| `net_monitor.py` | 106 |  |
| `ntfy_alerts.py` | 183 |  |
| `obico_power.py` | 179 |  |
| `patch_goodwe.py` | 23 |  |
| `patch_worker.py` | 1 |  |
| `printer_timelapse.py` | 152 |  |
| `printer_video_sources.py` | 152 |  |
| `printer_videos.py` | 198 |  |
| `probe_endpoints.py` | 55 |  |
| `quick_controls.py` | 93 |  |
| `run_with_env.sh` | 7 |  |
| `safe_fields.py` | 68 |  |
| `sems_client.py` | 314 |  |
| `sems_history.py` | 171 |  |
| `sniff.py` | 24 |  |
| `sniff_elegoo.py` | 23 |  |
| `socoteco_rates.py` | 149 |  |
| `solar_advisor.py` | 161 |  |
| `solar_alarms.py` | 191 |  |
| `solar_available.py` | 114 |  |
| `solar_daily.py` | 148 |  |
| `solar_health.py` | 357 |  |
| `solar_ledger.py` | 247 |  |
| `solar_load_advisor.py` | 340 |  |
| `solar_model.py` | 48 |  |
| `solar_recorder.py` | 134 |  |
| `solar_roi.py` | 215 |  |
| `solar_source.py` | 100 |  |
| `solar_store.py` | 323 |  |
| `solar_weather.py` | 117 |  |
| `spotify_controls.py` | 93 |  |
| `spotify_desktop.py` | 152 |  |
| `spotify_hub.py` | 341 |  |
| `spotify_idle.py` | 127 |  |
| `test_hk_gw.py` | 32 |  |
| `test_sems.py` | 22 |  |
| `test_sems_live.py` | 65 |  |
| `tts_engine.py` | 410 |  |
| `tts_phrases.py` | 115 |  |
| `tuya_power.py` | 36 |  |
| `view_as.py` | 39 |  |
| `youtube_after.py` | 50 |  |
| `youtube_cast.py` | 123 |  |
| `youtube_end.py` | 42 |  |
| `youtube_hub.py` | 229 |  |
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
| `nas/cctv_camera.sh` | 86 |  |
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
| `static/css/cctv_views.css` | 114 |  |
| `static/css/custom.css` | 225 |  |
| `static/css/home.css` | 436 |  |
| `static/css/lite.css` | 28 |  |
| `static/css/mikrotik_tab.css` | 46 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nas_tab.css` | 109 |  |
| `static/css/nav.css` | 116 |  |
| `static/css/ntfy_alerts.css` | 16 |  |
| `static/css/pages.css` | 143 |  |
| `static/css/power_advice.css` | 178 |  |
| `static/css/printer_videos.css` | 89 |  |
| `static/css/printers.css` | 259 |  |
| `static/css/settings_subtabs.css` | 29 |  |
| `static/css/solar_available.css` | 8 |  |
| `static/css/solar_health.css` | 55 |  |
| `static/css/solar_ledger.css` | 91 |  |
| `static/css/theme.css` | 292 |  |
| `static/css/theme_light.css` | 103 |  |
| `static/css/tts_speak.css` | 132 |  |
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
| `static/js/cctv_cameras.js` | 171 |  |
| `static/js/cctv_clips.js` | 197 |  |
| `static/js/cctv_clips_model.js` | 105 |  |
| `static/js/cctv_clips_player.js` | 107 |  |
| `static/js/cctv_ptz.js` | 279 |  |
| `static/js/cctv_ptz_settings.js` | 101 |  |
| `static/js/cctv_record.js` | 179 |  |
| `static/js/cctv_views.js` | 129 |  |
| `static/js/lite_mode.js` | 62 |  |
| `static/js/mikrotik_tab.js` | 238 |  |
| `static/js/motion.js` | 95 |  |
| `static/js/nas_backup.js` | 179 |  |
| `static/js/nas_overview.js` | 185 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/ntfy_alerts.js` | 79 |  |
| `static/js/obico_power.js` | 77 |  |
| `static/js/power_advice.js` | 177 |  |
| `static/js/powerline.js` | 134 |  |
| `static/js/printer_videos.js` | 245 |  |
| `static/js/printer_videos_model.js` | 87 |  |
| `static/js/quick_controls.js` | 137 |  |
| `static/js/reveal.js` | 9 |  |
| `static/js/scripts.js` | 5793 |  |
| `static/js/settings_subtabs.js` | 61 |  |
| `static/js/solar_alarms.js` | 96 |  |
| `static/js/solar_available.js` | 38 |  |
| `static/js/solar_graph_nav.js` | 123 |  |
| `static/js/solar_health.js` | 246 |  |
| `static/js/solar_ledger.js` | 250 |  |
| `static/js/solar_ledger_model.js` | 131 |  |
| `static/js/solar_roi.js` | 176 |  |
| `static/js/spotify_hub.js` | 291 |  |
| `static/js/spotify_player.js` | 156 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `static/js/tab_groups.js` | 34 |  |
| `static/js/tts_mic.js` | 117 |  |
| `static/js/tts_monster.js` | 34 |  |
| `static/js/tts_speak.js` | 106 |  |
| `static/js/tuya_tab.js` | 173 |  |
| `static/js/tv.js` | 219 |  |
| `static/js/tv_idle.js` | 113 |  |
| `static/js/tv_redirect.js` | 31 |  |
| `static/js/view_as.js` | 41 |  |
| `templates/billing_devices.html` | 67 | Billing devices · RM |
| `templates/billing_signin.html` | 51 | Sign in · Redtop Billing |
| `templates/index.html` | 2682 | RM OPi Control Panel |
| `templates/movies_denied.html` | 72 | Not allowed · RM Movies |
| `templates/tv.html` | 93 | RM OPi · TV |
| `tests/app_harness.py` | 63 |  |
| `tests/app_setup.test.js` | 31 |  |
| `tests/cctv_clips_model.test.js` | 88 |  |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/cctv_record.test.js` | 32 |  |
| `tests/cctv_views.test.js` | 35 |  |
| `tests/enroll_escaping.test.js` | 70 |  |
| `tests/enroll_scan.test.js` | 59 |  |
| `tests/google_signin.test.js` | 59 |  |
| `tests/lite_mode.test.js` | 33 |  |
| `tests/mikrotik_tab.test.js` | 35 |  |
| `tests/nas_overview.test.js` | 34 |  |
| `tests/power_advice.test.js` | 26 |  |
| `tests/printer_videos_model.test.js` | 54 |  |
| `tests/printers_tab.test.js` | 43 |  |
| `tests/quick_controls.test.js` | 19 |  |
| `tests/solar_available.test.js` | 46 |  |
| `tests/solar_graph_nav.test.js` | 65 |  |
| `tests/solar_ledger.test.js` | 208 |  |
| `tests/solar_roi.test.js` | 206 |  |
| `tests/sw.test.js` | 71 |  |
| `tests/tab_groups.test.js` | 24 |  |
| `tests/test_access_control.py` | 206 |  |
| `tests/test_asset_bundle.py` | 108 |  |
| `tests/test_billing_devices.py` | 115 |  |
| `tests/test_billing_gate.py` | 181 |  |
| `tests/test_cctv_alarm.py` | 357 |  |
| `tests/test_cctv_audio.py` | 136 |  |
| `tests/test_cctv_audio_levels.py` | 149 |  |
| `tests/test_cctv_camera_script.py` | 82 |  |
| `tests/test_cctv_cameras.py` | 201 |  |
| `tests/test_cctv_clip.py` | 188 |  |
| `tests/test_cctv_emergency.py` | 167 |  |
| `tests/test_cctv_nas_scripts.py` | 123 |  |
| `tests/test_cctv_ptz.py` | 155 |  |
| `tests/test_cctv_ptz_home.py` | 313 |  |
| `tests/test_cctv_record.py` | 136 |  |
| `tests/test_cctv_record_script.py` | 156 |  |
| `tests/test_cctv_remote.py` | 140 |  |
| `tests/test_elegoo_mqtt.py` | 115 |  |
| `tests/test_fire_voice.py` | 90 |  |
| `tests/test_glance_speed.py` | 68 |  |
| `tests/test_goodwe_local.py` | 68 |  |
| `tests/test_hotspot_enroll.py` | 112 |  |
| `tests/test_jw_charge.py` | 58 |  |
| `tests/test_med_admin.py` | 100 |  |
| `tests/test_med_engine.py` | 215 |  |
| `tests/test_med_schedule.py` | 100 |  |
| `tests/test_mikrotik_overview.py` | 110 |  |
| `tests/test_monster_api.py` | 59 |  |
| `tests/test_monster_voice.py` | 55 |  |
| `tests/test_movies_gate.py` | 99 |  |
| `tests/test_nas_overview.py` | 80 |  |
| `tests/test_nas_soft_shutdown.py` | 97 |  |
| `tests/test_no_private_ips.py` | 19 |  |
| `tests/test_ntfy_alerts.py` | 139 |  |
| `tests/test_ntfy_hooks.py` | 180 |  |
| `tests/test_obico_power.py` | 153 |  |
| `tests/test_onvif_pace.py` | 59 |  |
| `tests/test_printer_timelapse.py` | 75 |  |
| `tests/test_printer_video_script.py` | 70 |  |
| `tests/test_printer_videos.py` | 142 |  |
| `tests/test_quick_controls.py` | 82 |  |
| `tests/test_secret_fields.py` | 183 |  |
| `tests/test_sems_history.py` | 121 |  |
| `tests/test_smoke_alarm.py` | 92 |  |
| `tests/test_socoteco_rates.py` | 116 |  |
| `tests/test_solar_alarms.py` | 143 |  |
| `tests/test_solar_api.py` | 138 |  |
| `tests/test_solar_available.py` | 63 |  |
| `tests/test_solar_forecast.py` | 89 |  |
| `tests/test_solar_health.py` | 114 |  |
| `tests/test_solar_ledger.py` | 279 |  |
| `tests/test_solar_load_advisor.py` | 276 |  |
| `tests/test_solar_recorder.py` | 65 |  |
| `tests/test_solar_roi.py` | 224 |  |
| `tests/test_solar_source.py` | 96 |  |
| `tests/test_solar_watchdog.py` | 123 |  |
| `tests/test_spotify_controls.py` | 116 |  |
| `tests/test_spotify_hub.py` | 314 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tapo_use.py` | 168 |  |
| `tests/test_tts_engine.py` | 167 |  |
| `tests/test_tv_route.py` | 42 |  |
| `tests/test_view_as.py` | 57 |  |
| `tests/test_youtube_hub.py` | 185 |  |
| `tests/tts_monster.test.js` | 22 |  |
| `tests/tv.test.js` | 64 |  |
| `tests/tv_idle.test.js` | 20 |  |
| `tests/tv_redirect.test.js` | 31 |  |


## med_reminder/templates/admin.html (63 lines)


## med_reminder/templates/med_form.html (99 lines)


## med_reminder/templates/now.html (75 lines)


## templates/billing_devices.html (67 lines)


## templates/billing_signin.html (51 lines)


## templates/index.html (2682 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 229 | `member-panel-tab` |
| 432 | `relay-control-tab` |
| 466 | `solar-tab` |
| 800 | `tts-tab` |
| 953 | `nas-tab` |
| 1085 | `cctv-tab` |
| 1134 | `printers-tab` |
| 1498 | `mikrotik-tab` |
| 1558 | `backup-tab` |
| 1568 | `unraid-tab` |
| 1594 | `settings-tab` |
| 1795 | `alerts-tab` |
| 2149 | `james-watt-tab` |
| 2291 | `info-tab` |
| 2322 | `enroll-devices-tab` |
| 2397 | `wifi-codes-tab` |
| 2416 | `hotlines-tab` |

**Landmark comments**

- 129 <!-- PWA Settings -->
- 227 <!-- 1. MEMBER TAB -->
- 427 <!-- 2. SYSTEM RESOURCES TAB -->
- 431 <!-- 5. MANUAL RELAY TAB -->
- 438 <!-- Empty container for JavaScript to populate safely -->
- 442 <!-- 3. TUYA DEVICES TAB -->
- 464 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 504 <!-- Solar health: cleaning, strings, inverter, grid, battery (solar_health -->
- 549 <!-- Inverter and battery alarms (solar_alarms.js) -->
- 564 <!-- Solar Savings & SOCOTECO II Brownout Ledger (solar_ledger.js) -->
- 686 <!-- Expanded 8-Card Detailed Telemetry -->
- 734 <!-- Solar graph day navigator (solar_graph_nav.js) -->
- 745 <!-- Chart Toggle Chips -->
- 782 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 794 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 798 <!-- 10. SPEAKER TAB -->
- 804 <!-- Message box: type, or talk with the mic (tts_mic.js; mic stays hidden  -->
- 821 <!-- Output (also used by saved phrases and sounds). The checkbox is what s -->
- 858 <!-- Voice settings (collapsed by default; tts_speak.js) -->
- 914 <!-- ADD SAVED PHRASE MODAL -->
- 951 <!-- 11. NAS TAB -->
- 967 <!-- Resources, services, containers (static/js/nas_overview.js, /nas/overv -->
- 992 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1038 <!-- Disk 2 removed (failed drive). Set DISK2_INSTALLED = True in app.py wh -->
- 1083 <!-- 12. CCTV TAB -->
- 1087 <!-- One line: alarm status + gear menu, cameras per page, HD, clips, close -->
- 1133 <!-- 12.5 3D PRINTER CAM TAB -->
- 1144 <!-- Snapmaker U1 Card -->
- 1269 <!-- Elegoo Centauri Carbon 2 Card -->
- 1379 <!-- Tapo C100 Stream & Timelapse -->
- 1399 <!-- Recording Indicator Badge -->
- 1410 <!-- Live Stream Screen -->
- 1421 <!-- Action Controls with Auto-Stop Timer -->
- 1463 <!-- Saved Recordings & Timelapses Explorer -->
- 1496 <!-- 13. MIKROTIK TAB (static/js/mikrotik_tab.js) -->
- 1555 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1566 <!-- 15. UNRAID TAB -->
- 1592 <!-- 16. SETTINGS TAB -->
- 1640 <!-- Spotify on the Nest Hub -->
- 1699 <!-- DITO Mobile Data Budget Config -->
- 1792 <!-- Restart: one button, then a dialog asks what to restart (admin only) -->
- 1793 <!-- 8. ALERTS (Settings → Alerts sub-tab; group in tab_groups.js) -->
- 1797 <!-- Where each alert goes (alert_routes.js) -->
- 1849 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 1868 <!-- Added Column Header -->
- 1873 <!-- Dynamic schedule rows load here -->
- 1884 <!-- Phone notifications (ntfy_alerts.js) -->
- 1896 <!-- NEW LED STATUS INDICATOR -->
- 1943 <!-- CCTV alarm settings (Settings → Camera alarm sub-tab; cctv_alarm.js).  -->
- 1946 <!-- Joystick return-home time (cctv_ptz_settings.js). Outside the alarm fo -->
- 2031 <!-- 4. FAN SETTINGS TAB -->
- 2034 <!-- 1. CPU FAN BOX -->
- 2068 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 2147 <!-- 6. JAMES WATT TAB (shown inside the Power group, see tab_groups.js) -->
- 2183 <!-- Settings: hidden until the ⚙ Settings button is pressed -->
- 2289 <!-- 17. ENERGY MONITOR TAB -->
- 2320 <!-- 18. ENROLL DEVICE TAB -->
- 2347 <!-- Primary Detected New IoT Devices Table -->
- 2367 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2396 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2415 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2466 <!-- VIEW 2: In-Page Detail View -->
- 2502 <!-- QR Code & Link Modal -->
- 2510 <!-- QR Code Container -->
- 2513 <!-- Action Buttons Row -->
- 2534 <!-- App setup window (app_setup.js sets the download links for the device) -->
- 2583 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2594 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 915 modal `tts-phrase-modal`
- 2483 modal `safety-modal`
- 2487 modal `modal-filename`
- 2503 modal `qr-modal`
- 2528 modal `modal-toast-msg`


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


## static/js/cctv_cameras.js (171 lines)

**Functions**

- 7 `send()`
- 17 `shownName()`
- 19 `button()`
- 29 `init()`
- 42 `take()`
- 44 `say()`
- 49 `paint()`
- 84 `change()`
- 104 `move()`
- 113 `remove()`
- 135 `paintHint()`
- 143 `load()`
- 158 `check()`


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


## static/js/cctv_ptz.js (279 lines)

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
- 176 `bindButton()`
- 178 `run()`
- 186 `start()`
- 194 `stop()`
- 202 `buildPad()`
- 242 `loadPtzCams()`
- 252 `sync()`
- 263 `init()`

**Warning, defined more than once (the last one wins):** `paint`, `run`


## static/js/cctv_ptz_settings.js (101 lines)

**Functions**

- 7 `init()`
- 15 `boxes()`
- 17 `say()`
- 21 `lock()`
- 23 `render()`
- 38 `request()`
- 45 `load()`
- 89 `check()`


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


## static/js/lite_mode.js (62 lines)

**Functions**

- 10 `autoLite()`
- 18 `decide()`
- 27 `modernSyntax()`
- 31 `showTooOld()`
- 43 `apply()`


## static/js/mikrotik_tab.js (238 lines)

**Functions**

- 9 `level()`
- 16 `uptime()`
- 17 `n()`
- 18 `plural()`
- 25 `size()`
- 30 `speed()`
- 37 `latestBackup()`
- 50 `el()`
- 57 `button()`
- 64 `getJson()`
- 69 `setVal()`
- 74 `renderPorts()`
- 86 `renderNumbers()`
- 103 `setState()`
- 113 `showFailed()`
- 122 `loadInfo()`
- 141 `scriptButtons()`
- 146 `showScriptsMessage()`
- 153 `loadScripts()`
- 174 `runScript()`
- 188 `loadBackups()`
- 216 `selectRouter()`


## static/js/motion.js (95 lines)

**Functions**

- 12 `tint()`
- 20 `ring()`
- 38 `num()`
- 40 `tick()`
- 53 `flash()`
- 76 `on()`


## static/js/nas_backup.js (179 lines)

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
- 122 `loadOneDriveBackupCard()`
- 135 `toggleOneDriveLog()`
- 157 `runOneDriveUploadNow()`


## static/js/nas_overview.js (185 lines)

**Functions**

- 10 `level()`
- 16 `size()`
- 22 `uptime()`
- 24 `plural()`
- 30 `serviceSummary()`
- 38 `containerSummary()`
- 40 `n()`
- 52 `el()`
- 59 `setVal()`
- 65 `meter()`
- 76 `renderStorage()`
- 104 `renderServices()`
- 128 `renderContainers()`
- 138 `render()`
- 156 `showStale()`
- 165 `loadNasOverview()`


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


## static/js/quick_controls.js (137 lines)

**Functions**

- 8 `keyOf()`
- 10 `stateOf()`
- 12 `paint()`
- 24 `isHome()`
- 25 `wait()`
- 27 `getStates()`
- 33 `poll()`
- 39 `current()`
- 54 `press()`
- 89 `buildRow()`
- 90 `make()`


## static/js/reveal.js (9 lines)

**Functions**

- 3 `toggleReveal()`


## static/js/scripts.js (5793 lines)

**Sections**

- 31 section: 1. AUTHENTICATION
- 33 section: List of all tabs in your system
- 180 section: 2. TABS LOGIC
- 230 section: 3. SYSTEM RESOURCES & VISIBILITY HELPERS
- 324 section: 4. FAN SETTINGS
- 492 section: 6. RESTART
- 530 section: 7. RELAY CONTROL
- 594 section: 8. NAS CONTROL & HEALTH
- 723 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 725 section: Numbers, scripts and the backup list: static/js/mikrotik_tab.js. Only 
- 777 section: 10. BATTERY TIMERS
- 810 section: 11. BACKUP MONITORING
- 892 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 916 section: 13. UNRAID SCRIPTS
- 1033 section: 14. HDD SPIN STATUS LOGIC
- 1099 section: 15. JAMES WATT / BMS
- 1903 section: 17. CONSOLIDATED MASTER INIT
- 1906 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2258 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2393 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2485 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3093 section: UNIFIED GLANCE TELEMETRY WORKER
- 3605 section: 20. GOODWE SOLAR GRAPH
- 4252 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4511 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5048 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5259 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5340 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5626 section: URL Hash Tab Router & Refresh Persistence
- 5647 section: James Watt Ideal Diode Discharge Control
- 5729 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

**Functions**

- 4 `returnToLogin()`
- 65 `logout()`
- 96 `populateSettingsMenu()`
- 125 `saveAppSettings()`
- 182 `showTab()`
- 232 `isPanelActive()`
- 239 `canSeeTab()`
- 246 `isTabVisible()`
- 253 `loadScriptOnce()`
- 264 `ensureChartJs()`
- 266 `ensureQrCodeJs()`
- 270 `ensureHlsJs()`
- 277 `refreshSystemResources()`
- 290 `setTxt()`
- 315 `formatBytes()`
- 326 `loadFanSettings()`
- 339 `setCpuFanLed()`
- 347 `populateFanSettings()`
- 378 `fetchCpuTemp()`
- 412 `getTuyaDevices()`
- 426 `loadInvFanSettings()`
- 496 `openRestartDialog()`
- 500 `confirmRestart()`
- 506 `restartOrangePi()`
- 511 `restartFlaskServer()`
- 532 `toggleRelay()`
- 545 `updateRelayIndicators()`
- 596 `sendNasCommand()`
- 625 `confirmNasAction()`
- 631 `updateNasStatus()`
- 681 `toggleSafetyMode()`
- 686 `toggleWorkMode()`
- 710 `fetchWorkModeStatus()`
- 729 `openUploadModal()`
- 753 `closeModal()`
- 758 `executeUpload()`
- 779 `updateBattery()`
- 812 `updateBackupStatus()`
- 894 `triggerManualBackup()`
- 918 `_urEl()`
- 925 `_urStatus()`
- 933 `_urMessage()`
- 945 `_urHidden()`
- 954 `loadUnraidScripts()`
- 997 `runUnraidScript()`
- 1002 `done()`
- 1035 `updateDiskStatus()`
- 1060 `showHddSpin()`
- 1066 `wakeDisk()`
- 1087 `setDiskWakingUI()`
- 1105 `getChartConfig()`
- 1156 `loadBMSGraph()`
- 1195 `switchJwUi()`
- 1201 `saveJwConfig()`
- 1249 `jwAction()`
- 1257 `pollJw()`
- 1314 `sendTTS()`
- 1344 `parseRateNum()`
- 1350 `formatRateParam()`
- 1355 `updateRateLabel()`
- 1364 `syncRateSliders()`
- 1378 `syncVoiceDropdowns()`
- 1389 `saveVoiceSetting()`
- 1427 `loadAlertCacheStatus()`
- 1450 `cacheAlertPhrasesNow()`
- 1493 `loadSavedTtsPhrases()`
- 1502 `renderSavedTtsPhrases()`
- 1553 `openAddPhraseModal()`
- 1572 `closeAddPhraseModal()`
- 1577 `saveNewTtsPhrase()`
- 1615 `playSavedTtsPhrase()`
- 1659 `deleteSavedTtsPhrase()`
- 1667 `adjustTtsTabVolume()`
- 1683 `dispatchTtsAnnouncement()`
- 1694 `renderSpeakButton()`
- 1705 `pickSpeakOutput()`
- 1711 `loadDynamicSoundboardButtons()`
- 1733 `renderSoundboardGrid()`
- 1772 `speechKey()`
- 1776 `playSpeechUrl()`
- 1784 `sendPhoneTTS()`
- 1843 `triggerSoundEffect()`
- 1888 `stopAllActiveAudio()`
- 1908 `_parseHashAndCam()`
- 1921 `getRequestedHashTab()`
- 2018 `initDashboardUI()`
- 2119 `runDashboardInitialization()`
- 2129 `scheduleIdlePrefetch()`
- 2130 `runPrefetch()`
- 2264 `loadDashWifiCodes()`
- 2287 `copyDashCode()`
- 2329 `copyModalLinkOnly()`
- 2339 `legacyCopyFallback()`
- 2353 `triggerWebShare()`
- 2366 `showModalToast()`
- 2381 `closeQrModal()`
- 2395 `saveNetworkConfig()`
- 2417 `loadNetworkSettings()`
- 2442 `populateTuyaSelector()`
- 2490 `addCctvMappingRow()`
- 2535 `prebuildTuyaDropdownCache()`
- 2635 `fireCctvOverlayAction()`
- 2647 `hydrateCctvOverlayButtons()`
- 2671 `fetchCctvMappings()`
- 2672 `hydrateCctvOnly()`
- 2782 `enterFullscreen()`
- 2843 `launchApp()`
- 2887 `rescanPowerMeters()`
- 2897 `pollPowerData()`
- 2959 `loadPowerGraph()`
- 3077 `loadDitoSettings()`
- 3097 `updateDashboardGlance()`
- 3102 `done()`
- 3197 `loadHotspotProfileStatus()`
- 3249 `toggleHotspotProfile()`
- 3277 `setEnrollButtonsUi()`
- 3297 `updateEnrollTimerDisplay()`
- 3312 `startLocalEnrollCountdown()`
- 3324 `stopLocalEnrollCountdown()`
- 3332 `toggleFilteredDevicesDrawer()`
- 3352 `syncEnrollmentStateFromRouter()`
- 3379 `startHotspotEnrollScan()`
- 3418 `stopHotspotEnrollScan()`
- 3447 `escapeHtml()`
- 3453 `renderEnrollRow()`
- 3493 `pollHotspotEnrollCandidates()`
- 3541 `confirmHotspotEnroll()`
- 3612 `solarTimeTick()`
- 3617 `loadSolarGraph()`
- 3773 `toggleSolarDataset()`
- 3781 `applySolarPayloadToUI()`
- 3784 `setTxt()`
- 3861 `setSolarStatusBadges()`
- 3896 `updateSolarDashboard()`
- 3902 `setTxt()`
- 3984 `loadAlertSettings()`
- 4023 `saveAlertSettings()`
- 4058 `testAlertAudio()`
- 4065 `addMuteScheduleRow()`
- 4103 `initRelayGrid()`
- 4107 `renderRow()`
- 4137 `loadAutomatedCctvGrid()`
- 4148 `renderCctvFrames()`
- 4234 `toggleCctvStreamQuality()`
- 4256 `destroyAllCctvStreams()`
- 4284 `parkCctvStreams()`
- 4290 `closeCctvModal()`
- 4303 `openCctvConsoleWithTimeout()`
- 4349 `setLoginState()`
- 4361 `handleGoogleAuthResponse()`
- 4422 `loadEarthquakeSettings()`
- 4448 `saveEarthquakeSettings()`
- 4465 `stopEarthquakeAlarm()`
- 4472 `testEarthquakeTrigger()`
- 4478 `testFireTrigger()`
- 4490 `pollEmergencyStatus()`
- 4749 `showHotlineDetails()`
- 4825 `backToHotlineCategories()`
- 4833 `confirmDial()`
- 4839 `setupSwipeTabNavigation()`
- 4849 `navigateTabs()`
- 4897 `isZoomed()`
- 4898 `swipeBlocked()`
- 4968 `submitTvQuickConnect()`
- 5007 `initSwipeHint()`
- 5029 `dismissSwipeHint()`
- 5054 `applyTapoUse()`
- 5075 `initCam3dTab()`
- 5099 `teardownCam3dTab()`
- 5112 `checkCam3dStatus()`
- 5168 `triggerCam3dTimelapse()`
- 5199 `renderVideoList()`
- 5229 `toggleSelectAllVideos()`
- 5233 `deleteSelectedVideos()`
- 5263 `initPrinterTelemetry()`
- 5270 `powerOffPrinter()`
- 5299 `powerOnPrinter()`
- 5342 `populatePrinterDropdownsFromCctvCache()`
- 5376 `fetchPrinterStatus()`
- 5552 `savePrinterRule()`
- 5628 `initHashTabRouter()`
- 5649 `updateJwDischargeBadge()`
- 5661 `initJwDischargeUI()`
- 5683 `saveJwDischargeConfig()`
- 5693 `jwDischargeAction()`
- 5733 `togglePrinterCamera()`
- 5756 `pullFrame()`
- 5785 `switchElegooCamSource()`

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


## static/js/solar_available.js (38 lines)

**Functions**

- 5 `valid()`
- 6 `kw()`
- 8 `text()`
- 17 `render()`


## static/js/solar_graph_nav.js (123 lines)

**Functions**

- 8 `localToday()`
- 13 `shiftDay()`
- 20 `formatDay()`
- 31 `syncControls()`
- 47 `setStatus()`
- 54 `selectDate()`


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


## static/js/solar_ledger.js (250 lines)

**Functions**

- 8 `M()`
- 9 `hasVal()`
- 10 `visible()`
- 14 `el()`
- 21 `linkBtn()`
- 29 `api()`
- 36 `openRateForm()`
- 52 `closeRateForm()`
- 58 `renderSavings()`
- 122 `brownoutItem()`
- 135 `renderBrownouts()`
- 164 `render()`
- 185 `load()`
- 198 `saveRate()`
- 214 `runSync()`
- 226 `deleteRate()`


## static/js/solar_ledger_model.js (131 lines)

**Functions**

- 7 `comma()`
- 14 `fmtPhp()`
- 21 `fmtRate()`
- 29 `fmtKwh()`
- 36 `fmtWatts()`
- 41 `fmtMonth()`
- 48 `fmtDate()`
- 55 `fmtDuration()`
- 63 `fmtStamp()`
- 77 `fmtWindow()`
- 83 `fmtSocRange()`
- 95 `fmtGlitchSummary()`
- 110 `fmtSyncResult()`
- 117 `fmtCloudSyncResult()`


## static/js/solar_roi.js (176 lines)

**Functions**

- 5 `hasVal()`
- 6 `M()`
- 8 `clampPct()`
- 14 `fmtCapexSummary()`
- 21 `fmtOldTitle()`
- 29 `fmtPaybackLine()`
- 48 `fmtBonusText()`
- 59 `setBar()`
- 64 `closeForm()`
- 70 `openForm()`
- 82 `saveForm()`
- 111 `bindOnce()`
- 121 `render()`


## static/js/spotify_hub.js (291 lines)

**Functions**

- 6 `setStatus()`
- 13 `setCommandsDisabled()`
- 17 `renderSpotifyCommands()`
- 37 `loadSpotifyCommands()`
- 47 `spotifyPlay()`
- 83 `syncCmdsEmptyState()`
- 91 `addSpotifyCommandRow()`
- 127 `renderSettingsCommands()`
- 135 `isYouTube()`
- 138 `renderAfterYouTube()`
- 154 `collectSpotifyCommands()`
- 174 `loadSpotifySettings()`
- 209 `saveSpotifySettings()`
- 237 `startSpotifyWake()`
- 253 `finishSpotifyWake()`


## static/js/spotify_player.js (156 lines)

**Functions**

- 11 `recent()`
- 13 `setOpen()`
- 20 `status()`
- 22 `showPlaying()`
- 29 `showShuffle()`
- 42 `showVolume()`
- 52 `showNow()`
- 81 `refresh()`
- 95 `control()`
- 122 `onHome()`
- 124 `tick()`
- 127 `wake()`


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


## static/js/tts_monster.js (34 lines)

**Functions**

- 8 `voiceEffect()`
- 13 `withEffect()`
- 18 `splitSounds()`
- 26 `soundLabel()`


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


## static/js/tv.js (219 lines)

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
- 139 `loadCams()`
- 154 `switchCam()`
- 161 `startTimers()`
- 169 `stopTimers()`
- 174 `tiles()`
- 175 `cols()`
- 178 `openCamera()`
- 183 `closeCamera()`
- 188 `onKey()`
- 204 `init()`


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


## tests/mikrotik_tab.test.js (35 lines)


## tests/nas_overview.test.js (34 lines)

**Functions**

- 14 `s()`


## tests/power_advice.test.js (26 lines)


## tests/printer_videos_model.test.js (54 lines)

**Functions**

- 5 `f()`


## tests/printers_tab.test.js (43 lines)

**Functions**

- 11 `openPrintersTab()`


## tests/quick_controls.test.js (19 lines)

**Functions**

- 5 `button()`
- 6 `row()`
- 13 `lit()`


## tests/solar_available.test.js (46 lines)


## tests/solar_graph_nav.test.js (65 lines)

**Functions**

- 19 `mk()`


## tests/solar_ledger.test.js (208 lines)

**Functions**

- 10 `makeNode()`
- 29 `mountLedger()`


## tests/solar_roi.test.js (206 lines)

**Functions**

- 11 `makeNode()`
- 26 `mountRoi()`


## tests/sw.test.js (71 lines)

**Functions**

- 10 `load()`
- 12 `strip()`
- 23 `get()`
- 33 `reply()`
- 34 `settle()`


## tests/tab_groups.test.js (24 lines)


## tests/tts_monster.test.js (22 lines)


## tests/tv.test.js (64 lines)


## tests/tv_idle.test.js (20 lines)


## tests/tv_redirect.test.js (31 lines)

