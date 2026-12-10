# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (6227 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 48-118 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 120-424 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 426-582 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 584-1129 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1131-1296 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1298-1823 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1825-2706 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2708-2876 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2878-3092 | 9. POWER MONITORING GLOBALS |
| 3094-3173 | 10. OTHERS |
| 3175-3210 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3212-4569 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4571-4662 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4664-4823 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4825-4837 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4839-4853 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4855-4975 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 4977-5021 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5023-5117 | 14. JELLYFIN/immich login |
| 5119-5304 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5306-5922 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 5924-6227 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 587 | `/` | GET | `home` |
| 596 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 605 | `/restart` | POST | `restart` |
| 628 | `/system_resources` | GET | `system_resources` |
| 638 | `/load_devices` | GET | `load_devices` |
| 647 | `/run_wizard` | GET | `run_wizard` |
| 665 | `/send_tuya_command` | POST | `send_tuya_command` |
| 683 | `/command` | GET | `handle_command` |
| 732 | `/toggle_relay` | POST | `relay_control` |
| 765 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 775 | `/control_relay` | GET | `control_relay` |
| 816 | `/relay_status` | GET | `relay_status` |
| 827 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 834 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 841 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 853 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 862 | `/get_fan_settings` | GET | `get_fan_settings` |
| 878 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 885 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 894 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 925 | `/battery_settings` | GET | `get_all_battery_settings` |
| 929 | `/battery_settings` | POST | `update_all_battery_settings` |
| 942 | `/login` | POST | `google_oauth_login` |
| 985 | `/logout` | POST | `backend_logout` |
| 1007 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1030 | `/api/spotify/play` | POST | `spotify_play` |
| 1046 | `/api/spotify/control` | POST | `spotify_control` |
| 1059 | `/api/spotify/now` | GET | `spotify_now` |
| 1068 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1092 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1099 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1109 | `/spotify/login` | GET | `spotify_login` |
| 1118 | `/spotify/callback` | GET | `spotify_callback` |
| 1139 | `/nas/control` | POST | `nas_control` |
| 1165 | `/nas/health` | GET | `nas_health_check` |
| 1191 | `/nas_status` | GET | `nas_status` |
| 1200 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1231 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1250 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1279 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1285 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1292 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1301 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1346 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1456 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1468 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1576 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1602 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1630 | `/mikrotik_backups` | GET | `list_backups` |
| 1643 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1647 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1726 | `/rclone_status` | GET | `get_rclone_status` |
| 1738 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1751 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1762 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1770 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1786 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1806 | `/restart_flask` | POST | `restart_flask` |
| 1973 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1980 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 1995 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2074 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2104 | `/bms/history` | GET | `get_bms_history` |
| 2133 | `/jw/control` | POST | `jw_control` |
| 2153 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2185 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2199 | `/static/<path:filename>` | GET | `custom_static` |
| 2637 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2643 | `/solar/live` | GET | `get_solar_live_data` |
| 2647 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2739 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2761 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2777 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2817 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 2826 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 2839 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 2849 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 2866 | `/api/speak` | POST | `manual_speak` |
| 3073 | `/power/live` | GET | `power_live` |
| 3077 | `/power/rescan` | POST | `power_rescan` |
| 3082 | `/power/graph` | GET | `power_graph` |
| 3103 | `/api/isp_status` | GET | `update_isp` |
| 3165 | `/api/get_isp_status` | GET | `get_isp` |
| 3177 | `/api/glance` | GET | `get_dashboard_glance` |
| 3362 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3379 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3506 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3739 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3785 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3853 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3864 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4008 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4116 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4306 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4327 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4340 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4360 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4385 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4392 | `/api/alerts/test` | POST | `test_alert` |
| 4475 | `/api/phone_speak` | POST | `phone_speak` |
| 4503 | `/api/list_sfx` | GET | `list_sfx` |
| 4519 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4561 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4592 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4602 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4613 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4761 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4819 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4827 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4843 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4877 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 4936 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 4967 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 4979 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5038 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5110 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5114 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5144 | `/api/camera/stream` | GET | `camera_stream` |
| 5148 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5187 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5245 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5284 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5290 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5750 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5765 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5798 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5850 | `/api/printers/status` | GET | `api_printers_status` |
| 5889 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5900 | `/api/printers/settings` | POST | `api_printers_settings` |
| 5926 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 5964 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 6196 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 72 `_parse_pairs()`
- 83 `get_api()`
- 110 `cleanup_gpio()`
- 134 `add_cors_headers()`
- 161 `_cache_get()`
- 170 `_cache_set()`
- 176 `_cache_invalidate()`
- 199 `enforce_auth_session()`
- 212 `enforce_proxy_host_fallback()`
- 242 `load_inv_fan_settings()`
- 262 `save_inv_fan_settings()`
- 268 `monitor_inverter_fan()`
- 299 `trigger_inv_tuya_device()`
- 328 `load_fan_settings()`
- 359 `save_fan_settings()`
- 368 `monitor_fan()`
- 431 `get_nas_work_mode()`
- 440 `set_nas_work_mode()`
- 447 `get_cached_cpu_temp()`
- 454 `get_system_resources()`
- 485 `save_battery_settings()`
- 497 `load_battery_settings()`
- 514 `log_event()`
- 517 `start_charger()`
- 527 `stop_charger()`
- 533 `timer_thread()`
- 554 `wake_on_lan()`
- 570 `load_app_settings()`
- 579 `save_app_settings()`
- 1387 `get_hotspot_user_for_client()`
- 1441 `is_pldt_active()`
- 1670 `_legacy_sync_blocked()`
- 1680 `_scripts_needing_missing_mount()`
- 1703 `check_sync_log()`
- 1861 `_save_jw_settings()`
- 1873 `load_jw_config()`
- 1902 `jw_timer_thread()`
- 1923 `_jw_relay_on()`
- 1926 `_jw_mark_stopped()`
- 1935 `_jw_telemetry_fresh()`
- 1939 `_jw_apply_charge_control()`
- 1966 `_jw_periodic_charge_check()`
- 2244 `flush_solar_pending()`
- 2264 `solar_watchdog_thread()`
- 2278 `clean_pf_val()`
- 2286 `solar_polling_thread()`
- 2713 `load_cctv_mappings()`
- 2720 `save_cctv_mappings()`
- 2726 `execute_trickle_pulse()`
- 2803 `get_cctv_alarm_manager()`
- 2890 `scan_for_power_meters()`
- 2923 `power_polling_thread()`
- 3223 `load_dito_settings()`
- 3236 `save_dito_settings()`
- 3245 `get_dito_yearly_file()`
- 3250 `load_dito_history()`
- 3260 `append_dito_hourly_delta()`
- 3284 `get_dito_hw_bytes()`
- 3319 `sync_dito_usage_delta()`
- 3348 `dito_hourly_sync_daemon()`
- 3443 `dito_reminder_thread()`
- 3619 `_normalize_mac()`
- 3622 `_is_globally_unique_mac()`
- 3628 `_classify_iot_vendor()`
- 3639 `_ros_time_to_seconds()`
- 3651 `_save_enroll_disk_state()`
- 3667 `_load_enroll_disk_state()`
- 3684 `_sync_mt_enroll_globals()`
- 3722 `_read_mt_enroll_globals()`
- 4144 `_is_env_configured()`
- 4148 `send_pushover_notification()`
- 4169 `send_cctv_pushover()`
- 4172 `get_cctv_telegram_config()`
- 4177 `get_cctv_channel_status()`
- 4187 `fetch_cctv_snapshot()`
- 4220 `send_telegram_notification()`
- 4278 `load_alert_settings()`
- 4398 `say()`
- 4579 `load_eq_settings()`
- 4588 `save_eq_settings()`
- 4682 `run_fire_sequence()`
- 4733 `smoke_alarm_local_thread()`
- 4859 `load_boarder_vouchers()`
- 4869 `save_boarder_vouchers()`
- 5132 `gen_tapo_stream()`
- 5163 `is_ffmpeg_running()`
- 5181 `scheduled_timelapse_stop()`
- 5355 `save_printer_settings()`
- 5366 `_fmt_duration_hms()`
- 5375 `_fmt_est_finish()`
- 5384 `_trigger_tuya_poweroff()`
- 5397 `_elegoo_mqtt_worker()`
- 5590 `_printer_monitor_worker()`
- 6004 `_flush_ram_on_exit()`
- 6023 `_flush_jw_ram_on_exit()`
- 6032 `_sigterm_handler()`
- 6040 `_sync_jw_breaker_hardware_state()`
- 6070 `_seed_jw_from_log_and_start_watchdog()`
- 6129 `load_nas_lifepo4_shutdown()`
- 6148 `save_nas_lifepo4_shutdown()`
- 6153 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 525 thread `timer_thread`
- 623 thread `do_reboot`
- 751 thread `jw_timer_thread`
- 793 thread `jw_timer_thread`
- 1820 thread `do_exit`
- 1964 thread `jw_timer_thread`
- 2147 thread `jw_timer_thread`
- 2276 thread `solar_watchdog_thread`
- 2635 thread `solar_polling_thread`
- 2791 thread `execute_trickle_pulse`
- 3070 thread `power_polling_thread`
- 3360 thread `dito_hourly_sync_daemon`
- 3720 thread `_bg_ssh_sync`
- 4472 thread `run_tts`
- 4550 thread `run_sfx_player`
- 4660 thread `run_siren_sequence`
- 4755 thread `run_fire_sequence`
- 4816 thread `hybrid_verify_and_trigger`
- 5747 thread `_printer_monitor_worker`
- 5748 thread `_elegoo_mqtt_worker`
- 6121 thread `_jw_stale_watchdog`
- 6211 thread `monitor_fan`
- 6223 thread `monitor_fan`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## cctv_alarm.py (465 lines)

**Other top-level functions**

- 47 `_parse_hhmm()`
- 56 `_valid_hhmm()`
- 67 `_normalize_methods()`
- 78 `is_time_in_window()`
- 86 `_effective_schedules()`
- 100 `get_active_methods()`
- 126 `is_armed_now()`
- 150 `format_announcement()`
- 157 `_normalize_schedules()`
- 184 `_normalize_config()`


## cctv_clients.py (263 lines)

**Other top-level functions**

- 32 `sofia_hash()`
- 39 `classify_dvrip_event()`
- 45 `parse_onvif_events()`
- 63 `_parse_go2rtc_streams()`
- 83 `_fetch_go2rtc_creds_cached()`
- 103 `resolve_camera_creds()`
- 122 `_dvrip_send()`
- 127 `_dvrip_recv()`
- 146 `_dvrip_login()`
- 155 `run_dvrip_session()`
- 209 `_soap_envelope()`
- 232 `run_onvif_session()`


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


## spotify_controls.py (86 lines)

**Other top-level functions**

- 13 `_player()`
- 18 `now_playing()`
- 38 `control()`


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


## spotify_hub.py (255 lines)

**Other top-level functions**

- 33 `normalize()`
- 43 `_items()`
- 48 `_track_match()`
- 54 `pick_match()`
- 77 `load_settings()`
- 87 `save_settings()`
- 109 `_client()`
- 116 `authorize_url()`
- 123 `start_auth()`
- 133 `check_auth_state()`
- 138 `_save_token()`
- 149 `_token_request()`
- 156 `exchange_code()`
- 161 `is_connected()`
- 165 `access_token()`
- 179 `find_device()`
- 188 `_h()`
- 192 `_body()`
- 210 `play()`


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


## tts_engine.py (317 lines)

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

**Background threads started**

- 316 thread `_worker`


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


## tests/test_cctv_alarm.py (238 lines)


## tests/test_spotify_controls.py (96 lines)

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


## tests/test_spotify_hub.py (247 lines)

**Other top-level functions**

- 9 `R()`
- 22 `test_normalize()`
- 27 `test_artist_exact()`
- 31 `test_track_suffix()`
- 38 `test_playlist_fallback_skips_nulls()`
- 43 `test_track_when_no_playlist()`
- 47 `test_nothing()`
- 51 `test_wake_not_connected_raises_wake_error()`
- 100 `env()`
- 122 `test_play_blank_query()`
- 127 `test_play_tuya_offline_continues()`
- 133 `test_play_waits_bt()`
- 138 `test_play_found_device_no_wake()`
- 146 `test_play_wakes_when_missing()`
- 152 `test_play_wake_fails()`
- 158 `test_play_not_connected()`
- 166 `test_play_no_results()`
- 171 `test_track_plays_uris()`
- 184 `test_tuya_on_single_retry()`
- 204 `test_play_no_hub_name()`
- 210 `test_bt_wait_capped()`
- 215 `test_not_connected_message_clean()`
- 223 `test_play_after_wake_uses_listed_device()`
- 236 `test_oauth_state_saved_server_side()`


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
| `app.py` | 6227 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 465 |  |
| `cctv_clients.py` | 263 |  |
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
| `spotify_controls.py` | 86 |  |
| `spotify_desktop.py` | 152 |  |
| `spotify_hub.py` | 255 |  |
| `spotify_idle.py` | 119 |  |
| `test_hk_gw.py` | 32 |  |
| `test_sems.py` | 22 |  |
| `test_sems_live.py` | 65 |  |
| `tts_engine.py` | 317 |  |
| `tts_phrases.py` | 115 |  |
| `tuya_power.py` | 36 |  |
| `docker/get-docker.sh` | 817 |  |
| `docker/patch_pwa.py` | 84 |  |
| `py/make_backup.py` | 185 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 43 |  |
| `static/css/christmas.css` | 57 |  |
| `static/css/custom.css` | 257 |  |
| `static/css/home.css` | 352 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 81 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/theme.css` | 292 |  |
| `static/js/cctv-player.js` | 250 |  |
| `static/js/cctv_alarm.js` | 385 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/powerline.js` | 132 |  |
| `static/js/scripts.js` | 6034 |  |
| `static/js/spotify_hub.js` | 139 |  |
| `static/js/spotify_player.js` | 136 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2383 | RM OPi Control Panel |
| `tests/christmas.test.js` | 22 |  |
| `tests/test_cctv_alarm.py` | 238 |  |
| `tests/test_spotify_controls.py` | 96 |  |
| `tests/test_spotify_hub.py` | 247 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 143 |  |


## templates/index.html (2383 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 129 | `member-panel-tab` |
| 400 | `relay-control-tab` |
| 412 | `james-watt-tab` |
| 539 | `solar-tab` |
| 672 | `alerts-tab` |
| 850 | `tts-tab` |
| 1009 | `nas-tab` |
| 1201 | `cctv-tab` |
| 1310 | `printers-tab` |
| 1675 | `mikrotik-tab` |
| 1724 | `backup-tab` |
| 1734 | `unraid-tab` |
| 1751 | `settings-tab` |
| 1888 | `info-tab` |
| 1919 | `enroll-devices-tab` |
| 1994 | `wifi-codes-tab` |
| 2013 | `hotlines-tab` |

**Landmark comments**

- 27 <!-- PWA Settings -->
- 127 <!-- 1. MEMBER TAB -->
- 299 <!-- 2. SYSTEM RESOURCES TAB -->
- 303 <!-- 3. TUYA DEVICES TAB -->
- 316 <!-- 4. FAN SETTINGS TAB -->
- 319 <!-- 1. CPU FAN BOX -->
- 353 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 399 <!-- 5. MANUAL RELAY TAB -->
- 406 <!-- Empty container for JavaScript to populate safely -->
- 410 <!-- 6. JAMES WATT TAB -->
- 446 <!-- NEW: AUTO CHARGE SETTINGS -->
- 477 <!-- DISCHARGE CONTROL SECTION -->
- 537 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 576 <!-- Expanded 8-Card Detailed Telemetry -->
- 624 <!-- Chart Toggle Chips -->
- 658 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 670 <!-- 8. ALERTS TAB -->
- 676 <!-- Alert Toggles -->
- 757 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 776 <!-- Added Column Header -->
- 781 <!-- Dynamic schedule rows load here -->
- 797 <!-- NEW LED STATUS INDICATOR -->
- 844 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 848 <!-- 10. SPEAKER TAB -->
- 858 <!-- Hidden Native HTML5 Audio Player Element -->
- 861 <!-- Voice Selector (Multilingual English/Taglish + Filipino) -->
- 893 <!-- Dedicated TTS Tab Volume Control Slider -->
- 902 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 915 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 931 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 937 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 953 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 961 <!-- ADD SAVED PHRASE MODAL -->
- 1007 <!-- 11. NAS TAB -->
- 1033 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1199 <!-- 12. CCTV TAB -->
- 1309 <!-- 12.5 3D PRINTER CAM TAB -->
- 1323 <!-- Snapmaker U1 Card -->
- 1453 <!-- Elegoo Centauri Carbon 2 Card -->
- 1580 <!-- Recording Indicator Badge -->
- 1588 <!-- Live Stream Screen -->
- 1597 <!-- Action Controls with Auto-Stop Timer -->
- 1604 <!-- Live Timer Countdown Display -->
- 1610 <!-- Duration Inputs (Slicer + Offset) -->
- 1635 <!-- Saved Recordings & Timelapses Explorer -->
- 1671 <!-- 13. MIKROTIK TAB -->
- 1673 <!-- 13. MIKROTIK TAB -->
- 1678 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1688 <!-- Priority Scripts Box -->
- 1696 <!-- Other Scripts Box -->
- 1704 <!-- System Telemetry -->
- 1712 <!-- Backups Section -->
- 1721 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1732 <!-- 15. UNRAID TAB -->
- 1749 <!-- 16. SETTINGS TAB -->
- 1787 <!-- Spotify on the Nest Hub -->
- 1828 <!-- DITO Mobile Data Budget Config -->
- 1886 <!-- 17. ENERGY MONITOR TAB -->
- 1917 <!-- 18. ENROLL DEVICE TAB -->
- 1944 <!-- Primary Detected New IoT Devices Table -->
- 1964 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 1993 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2012 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2063 <!-- VIEW 2: In-Page Detail View -->
- 2113 <!-- QR Code & Link Modal -->
- 2121 <!-- QR Code Container -->
- 2124 <!-- Action Buttons Row -->
- 2145 <!-- Clean App Setup Guide Modal -->
- 2155 <!-- Immich Setup Card -->
- 2177 <!-- Jellyfin Setup Card -->
- 2203 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2214 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 962 modal `tts-phrase-modal`
- 2094 modal `safety-modal`
- 2098 modal `modal-filename`
- 2114 modal `qr-modal`
- 2139 modal `modal-toast-msg`
- 2146 modal `instructions-modal`
- 2159 modal `modal-immich-store`
- 2181 modal `modal-jellyfin-store`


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


## static/js/cctv_alarm.js (385 lines)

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
- 122 `renderBar()`
- 155 `renderForm()`
- 225 `renderEvents()`
- 243 `apiJson()`
- 254 `fetchStatus()`
- 266 `setCctvAlarmMode()`
- 279 `saveCctvAlarmConfig()`
- 326 `testCctvAlarmChannel()`
- 344 `toggleCctvAlarmDrawer()`
- 353 `startCctvAlarmPolling()`
- 362 `stopCctvAlarmPolling()`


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


## static/js/scripts.js (6034 lines)

**Sections**

- 29 section: 1. AUTHENTICATION
- 31 section: List of all tabs in your system
- 183 section: 2. TABS LOGIC
- 224 section: 3. SYSTEM RESOURCES & VISIBILITY HELPERS
- 301 section: 4. FAN SETTINGS
- 449 section: 5. TUYA DEVICES
- 513 section: 6. RESTART
- 544 section: 7. RELAY CONTROL
- 608 section: 8. NAS CONTROL & HEALTH
- 815 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 988 section: 10. BATTERY TIMERS
- 1029 section: 11. BACKUP MONITORING
- 1111 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1135 section: 13. UNRAID SCRIPTS
- 1200 section: 14. HDD SPIN STATUS LOGIC
- 1268 section: 15. JAMES WATT / BMS
- 2082 section: 17. CONSOLIDATED MASTER INIT
- 2085 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2402 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2535 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2623 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3261 section: UNIFIED GLANCE TELEMETRY WORKER
- 3740 section: 20. GOODWE SOLAR GRAPH
- 4438 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4667 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5137 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 5281 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5458 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5553 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5832 section: URL Hash Tab Router & Refresh Persistence
- 5851 section: James Watt Ideal Diode Discharge Control
- 5970 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 252 `ensureHlsJs()`
- 254 `refreshSystemResources()`
- 267 `setTxt()`
- 292 `formatBytes()`
- 303 `loadFanSettings()`
- 316 `setCpuFanLed()`
- 324 `populateFanSettings()`
- 355 `fetchCpuTemp()`
- 385 `loadInvFanSettings()`
- 451 `runWizard()`
- 465 `loadDevices()`
- 503 `sendTuyaCommand()`
- 516 `restartOrangePi()`
- 523 `restartFlaskServer()`
- 546 `toggleRelay()`
- 559 `updateRelayIndicators()`
- 610 `sendNasCommand()`
- 639 `confirmNasAction()`
- 645 `updateNasStatus()`
- 691 `toggleSafetyMode()`
- 708 `updateServiceHealth()`
- 763 `toggleWorkMode()`
- 794 `fetchWorkModeStatus()`
- 823 `toggleMikrotikRouter()`
- 844 `updateMTInfo()`
- 856 `loadMikroTikScripts()`
- 903 `runMikroTikScript()`
- 923 `loadBackups()`
- 943 `openUploadModal()`
- 967 `closeModal()`
- 972 `executeUpload()`
- 990 `saveTime()`
- 998 `updateBattery()`
- 1031 `updateBackupStatus()`
- 1113 `triggerManualBackup()`
- 1137 `loadUnraidScripts()`
- 1171 `runUnraidScript()`
- 1202 `updateDiskStatus()`
- 1235 `wakeDisk()`
- 1256 `setDiskWakingUI()`
- 1274 `getChartConfig()`
- 1325 `loadBMSGraph()`
- 1364 `switchJwUi()`
- 1370 `saveJwConfig()`
- 1418 `jwAction()`
- 1426 `pollJw()`
- 1482 `sendTTS()`
- 1520 `parseRateNum()`
- 1526 `formatRateParam()`
- 1531 `updateRateLabel()`
- 1540 `syncRateSliders()`
- 1554 `changeTtsRate()`
- 1563 `syncVoiceDropdowns()`
- 1574 `changeTtsVoice()`
- 1583 `saveVoiceSetting()`
- 1619 `loadAlertCacheStatus()`
- 1642 `cacheAlertPhrasesNow()`
- 1685 `loadSavedTtsPhrases()`
- 1694 `renderSavedTtsPhrases()`
- 1738 `openAddPhraseModal()`
- 1757 `closeAddPhraseModal()`
- 1762 `saveNewTtsPhrase()`
- 1800 `playSavedTtsPhrase()`
- 1844 `deleteSavedTtsPhrase()`
- 1852 `adjustTtsTabVolume()`
- 1868 `dispatchTtsAnnouncement()`
- 1878 `toggleSfxOutputRoute()`
- 1908 `loadDynamicSoundboardButtons()`
- 1930 `renderSoundboardGrid()`
- 1957 `sendPhoneTTS()`
- 2022 `triggerSoundEffect()`
- 2067 `stopAllActiveAudio()`
- 2091 `getRequestedHashTab()`
- 2179 `initDashboardUI()`
- 2283 `runDashboardInitialization()`
- 2407 `loadDashWifiCodes()`
- 2429 `copyDashCode()`
- 2471 `copyModalLinkOnly()`
- 2481 `legacyCopyFallback()`
- 2495 `triggerWebShare()`
- 2508 `showModalToast()`
- 2523 `closeQrModal()`
- 2537 `saveNetworkConfig()`
- 2557 `loadNetworkSettings()`
- 2578 `populateTuyaSelector()`
- 2628 `addCctvMappingRow()`
- 2673 `prebuildTuyaDropdownCache()`
- 2774 `fireCctvOverlayAction()`
- 2885 `renderMemberTuyaGrid()`
- 2909 `toggleMemberTuya()`
- 2920 `launchApp()`
- 2962 `rescanPowerMeters()`
- 2972 `pollPowerData()`
- 3034 `loadPowerGraph()`
- 3151 `updatePldtIcmp()`
- 3189 `updateDitoTelemetry()`
- 3221 `loadDitoSettings()`
- 3236 `updateIspStatus()`
- 3263 `updateDashboardGlance()`
- 3347 `loadHotspotProfileStatus()`
- 3393 `toggleHotspotProfile()`
- 3420 `setEnrollButtonsUi()`
- 3440 `updateEnrollTimerDisplay()`
- 3455 `startLocalEnrollCountdown()`
- 3467 `stopLocalEnrollCountdown()`
- 3475 `toggleFilteredDevicesDrawer()`
- 3495 `syncEnrollmentStateFromRouter()`
- 3522 `startHotspotEnrollScan()`
- 3561 `stopHotspotEnrollScan()`
- 3589 `renderEnrollRow()`
- 3629 `pollHotspotEnrollCandidates()`
- 3677 `confirmHotspotEnroll()`
- 3746 `solarTimeTick()`
- 3751 `loadSolarGraph()`
- 3880 `toggleSolarDataset()`
- 3888 `applySolarPayloadToUI()`
- 3891 `setTxt()`
- 3965 `setSolarStatusBadges()`
- 4000 `updateSolarDashboard()`
- 4006 `setTxt()`
- 4088 `updateSolarLiveCards()`
- 4092 `loadAlertSettings()`
- 4138 `saveAlertSettings()`
- 4180 `testAlertAudio()`
- 4187 `addMuteScheduleRow()`
- 4221 `sendPtzCmd()`
- 4231 `initRelayGrid()`
- 4235 `renderRow()`
- 4265 `loadAutomatedCctvGrid()`
- 4296 `renderCctvFrames()`
- 4382 `launchICSeeApp()`
- 4420 `toggleCctvStreamQuality()`
- 4442 `destroyAllCctvStreams()`
- 4466 `parkCctvStreams()`
- 4472 `closeCctvModal()`
- 4481 `openCctvConsoleWithTimeout()`
- 4517 `setLoginState()`
- 4529 `handleGoogleAuthResponse()`
- 4580 `loadEarthquakeSettings()`
- 4606 `saveEarthquakeSettings()`
- 4623 `stopEarthquakeAlarm()`
- 4630 `testEarthquakeTrigger()`
- 4636 `testFireTrigger()`
- 4646 `pollEmergencyStatus()`
- 4905 `showHotlineDetails()`
- 4981 `backToHotlineCategories()`
- 4989 `confirmDial()`
- 4995 `triggerMenuNudge()`
- 5003 `setupMenuNudgeCancellation()`
- 5009 `killAnimation()`
- 5024 `setupSwipeTabNavigation()`
- 5034 `navigateTabs()`
- 5139 `copyModalUrl()`
- 5141 `finish()`
- 5158 `updateInstructionsButtonState()`
- 5169 `openInstructionsModal()`
- 5195 `closeInstructionsModal()`
- 5201 `submitTvQuickConnect()`
- 5240 `initSwipeHint()`
- 5262 `dismissSwipeHint()`
- 5286 `initCam3dTab()`
- 5311 `teardownCam3dTab()`
- 5324 `checkCam3dStatus()`
- 5372 `triggerCam3dTimelapse()`
- 5402 `renderVideoList()`
- 5428 `toggleSelectAllVideos()`
- 5432 `deleteSelectedVideos()`
- 5462 `initPrinterTelemetry()`
- 5469 `togglePrinterMonitoring()`
- 5483 `powerOffPrinter()`
- 5512 `powerOnPrinter()`
- 5555 `populatePrinterDropdownsFromCctvCache()`
- 5590 `fetchPrinterStatus()`
- 5758 `savePrinterRule()`
- 5834 `initHashTabRouter()`
- 5853 `updateJwDischargeBadge()`
- 5865 `initJwDischargeUI()`
- 5887 `saveJwDischargeConfig()`
- 5897 `jwDischargeAction()`
- 5931 `changeCctvStreamMode()`
- 5941 `forceAutoplayCctvIframe()`
- 5945 `kickVideo()`
- 5974 `togglePrinterCamera()`
- 5997 `pullFrame()`
- 6026 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`


## static/js/spotify_hub.js (139 lines)

**Functions**

- 6 `setStatus()`
- 13 `spotifyPlay()`
- 40 `loadSpotifySettings()`
- 72 `saveSpotifySettings()`
- 92 `startSpotifyWake()`
- 108 `finishSpotifyWake()`


## static/js/spotify_player.js (136 lines)

**Functions**

- 11 `recent()`
- 13 `setOpen()`
- 20 `status()`
- 22 `showPlaying()`
- 29 `showVolume()`
- 39 `showNow()`
- 66 `refresh()`
- 79 `control()`
- 104 `onHome()`
- 106 `tick()`
- 109 `wake()`


## static/js/spotify_voice.js (60 lines)

**Functions**

- 6 `status()`
- 23 `setListening()`
- 28 `start()`


## tests/christmas.test.js (22 lines)

