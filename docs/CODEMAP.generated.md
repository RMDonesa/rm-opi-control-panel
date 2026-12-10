# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (6301 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 48-118 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 120-427 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 429-585 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 587-1132 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1134-1299 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1301-1826 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1828-2709 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2711-2912 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2914-3128 | 9. POWER MONITORING GLOBALS |
| 3130-3209 | 10. OTHERS |
| 3211-3246 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3248-4643 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4645-4736 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4738-4897 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4899-4911 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4913-4927 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4929-5049 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5051-5095 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5097-5191 | 14. JELLYFIN/immich login |
| 5193-5378 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5380-5996 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 5998-6301 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 590 | `/` | GET | `home` |
| 599 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 608 | `/restart` | POST | `restart` |
| 631 | `/system_resources` | GET | `system_resources` |
| 641 | `/load_devices` | GET | `load_devices` |
| 650 | `/run_wizard` | GET | `run_wizard` |
| 668 | `/send_tuya_command` | POST | `send_tuya_command` |
| 686 | `/command` | GET | `handle_command` |
| 735 | `/toggle_relay` | POST | `relay_control` |
| 768 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 778 | `/control_relay` | GET | `control_relay` |
| 819 | `/relay_status` | GET | `relay_status` |
| 830 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 837 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 844 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 856 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 865 | `/get_fan_settings` | GET | `get_fan_settings` |
| 881 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 888 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 897 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 928 | `/battery_settings` | GET | `get_all_battery_settings` |
| 932 | `/battery_settings` | POST | `update_all_battery_settings` |
| 945 | `/login` | POST | `google_oauth_login` |
| 988 | `/logout` | POST | `backend_logout` |
| 1010 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1033 | `/api/spotify/play` | POST | `spotify_play` |
| 1049 | `/api/spotify/control` | POST | `spotify_control` |
| 1062 | `/api/spotify/now` | GET | `spotify_now` |
| 1071 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1095 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1102 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1112 | `/spotify/login` | GET | `spotify_login` |
| 1121 | `/spotify/callback` | GET | `spotify_callback` |
| 1142 | `/nas/control` | POST | `nas_control` |
| 1168 | `/nas/health` | GET | `nas_health_check` |
| 1194 | `/nas_status` | GET | `nas_status` |
| 1203 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1234 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1253 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1282 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1288 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1295 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1304 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1349 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1459 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1471 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1579 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1605 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1633 | `/mikrotik_backups` | GET | `list_backups` |
| 1646 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1650 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1729 | `/rclone_status` | GET | `get_rclone_status` |
| 1741 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1754 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1765 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1773 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1789 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1809 | `/restart_flask` | POST | `restart_flask` |
| 1976 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1983 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 1998 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2077 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2107 | `/bms/history` | GET | `get_bms_history` |
| 2136 | `/jw/control` | POST | `jw_control` |
| 2156 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2188 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2202 | `/static/<path:filename>` | GET | `custom_static` |
| 2640 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2646 | `/solar/live` | GET | `get_solar_live_data` |
| 2650 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2748 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2786 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2802 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2850 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 2859 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 2872 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 2882 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 2902 | `/api/speak` | POST | `manual_speak` |
| 3109 | `/power/live` | GET | `power_live` |
| 3113 | `/power/rescan` | POST | `power_rescan` |
| 3118 | `/power/graph` | GET | `power_graph` |
| 3139 | `/api/isp_status` | GET | `update_isp` |
| 3201 | `/api/get_isp_status` | GET | `get_isp` |
| 3213 | `/api/glance` | GET | `get_dashboard_glance` |
| 3398 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3415 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3542 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3775 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3821 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3889 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3900 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4044 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4152 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4379 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4401 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4414 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4434 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4459 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4466 | `/api/alerts/test` | POST | `test_alert` |
| 4549 | `/api/phone_speak` | POST | `phone_speak` |
| 4577 | `/api/list_sfx` | GET | `list_sfx` |
| 4593 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4635 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4666 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4676 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4687 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4835 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4893 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4901 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4917 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4951 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5010 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5041 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5053 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5112 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5184 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5188 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5218 | `/api/camera/stream` | GET | `camera_stream` |
| 5222 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5261 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5319 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5358 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5364 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5824 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5839 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5872 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5924 | `/api/printers/status` | GET | `api_printers_status` |
| 5963 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5974 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6000 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6038 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 6270 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 72 `_parse_pairs()`
- 83 `get_api()`
- 110 `cleanup_gpio()`
- 136 `add_cors_headers()`
- 164 `_cache_get()`
- 173 `_cache_set()`
- 179 `_cache_invalidate()`
- 202 `enforce_auth_session()`
- 215 `enforce_proxy_host_fallback()`
- 245 `load_inv_fan_settings()`
- 265 `save_inv_fan_settings()`
- 271 `monitor_inverter_fan()`
- 302 `trigger_inv_tuya_device()`
- 331 `load_fan_settings()`
- 362 `save_fan_settings()`
- 371 `monitor_fan()`
- 434 `get_nas_work_mode()`
- 443 `set_nas_work_mode()`
- 450 `get_cached_cpu_temp()`
- 457 `get_system_resources()`
- 488 `save_battery_settings()`
- 500 `load_battery_settings()`
- 517 `log_event()`
- 520 `start_charger()`
- 530 `stop_charger()`
- 536 `timer_thread()`
- 557 `wake_on_lan()`
- 573 `load_app_settings()`
- 582 `save_app_settings()`
- 1390 `get_hotspot_user_for_client()`
- 1444 `is_pldt_active()`
- 1673 `_legacy_sync_blocked()`
- 1683 `_scripts_needing_missing_mount()`
- 1706 `check_sync_log()`
- 1864 `_save_jw_settings()`
- 1876 `load_jw_config()`
- 1905 `jw_timer_thread()`
- 1926 `_jw_relay_on()`
- 1929 `_jw_mark_stopped()`
- 1938 `_jw_telemetry_fresh()`
- 1942 `_jw_apply_charge_control()`
- 1969 `_jw_periodic_charge_check()`
- 2247 `flush_solar_pending()`
- 2267 `solar_watchdog_thread()`
- 2281 `clean_pf_val()`
- 2289 `solar_polling_thread()`
- 2716 `load_cctv_mappings()`
- 2723 `save_cctv_mappings()`
- 2729 `execute_trickle_pulse()`
- 2828 `prewarm_cctv_tts_phrases()`
- 2835 `get_cctv_alarm_manager()`
- 2926 `scan_for_power_meters()`
- 2959 `power_polling_thread()`
- 3259 `load_dito_settings()`
- 3272 `save_dito_settings()`
- 3281 `get_dito_yearly_file()`
- 3286 `load_dito_history()`
- 3296 `append_dito_hourly_delta()`
- 3320 `get_dito_hw_bytes()`
- 3355 `sync_dito_usage_delta()`
- 3384 `dito_hourly_sync_daemon()`
- 3479 `dito_reminder_thread()`
- 3655 `_normalize_mac()`
- 3658 `_is_globally_unique_mac()`
- 3664 `_classify_iot_vendor()`
- 3675 `_ros_time_to_seconds()`
- 3687 `_save_enroll_disk_state()`
- 3703 `_load_enroll_disk_state()`
- 3720 `_sync_mt_enroll_globals()`
- 3758 `_read_mt_enroll_globals()`
- 4180 `_is_env_configured()`
- 4184 `send_pushover_notification()`
- 4205 `send_cctv_pushover()`
- 4208 `get_cctv_telegram_config()`
- 4213 `get_cctv_channel_status()`
- 4223 `fetch_cctv_snapshot()`
- 4271 `_tg_extract_migrated_id()`
- 4276 `send_telegram_notification()`
- 4351 `load_alert_settings()`
- 4472 `say()`
- 4653 `load_eq_settings()`
- 4662 `save_eq_settings()`
- 4756 `run_fire_sequence()`
- 4807 `smoke_alarm_local_thread()`
- 4933 `load_boarder_vouchers()`
- 4943 `save_boarder_vouchers()`
- 5206 `gen_tapo_stream()`
- 5237 `is_ffmpeg_running()`
- 5255 `scheduled_timelapse_stop()`
- 5429 `save_printer_settings()`
- 5440 `_fmt_duration_hms()`
- 5449 `_fmt_est_finish()`
- 5458 `_trigger_tuya_poweroff()`
- 5471 `_elegoo_mqtt_worker()`
- 5664 `_printer_monitor_worker()`
- 6078 `_flush_ram_on_exit()`
- 6097 `_flush_jw_ram_on_exit()`
- 6106 `_sigterm_handler()`
- 6114 `_sync_jw_breaker_hardware_state()`
- 6144 `_seed_jw_from_log_and_start_watchdog()`
- 6203 `load_nas_lifepo4_shutdown()`
- 6222 `save_nas_lifepo4_shutdown()`
- 6227 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 528 thread `timer_thread`
- 626 thread `do_reboot`
- 754 thread `jw_timer_thread`
- 796 thread `jw_timer_thread`
- 1823 thread `do_exit`
- 1967 thread `jw_timer_thread`
- 2150 thread `jw_timer_thread`
- 2279 thread `solar_watchdog_thread`
- 2638 thread `solar_polling_thread`
- 2816 thread `execute_trickle_pulse`
- 3106 thread `power_polling_thread`
- 3396 thread `dito_hourly_sync_daemon`
- 3756 thread `_bg_ssh_sync`
- 4546 thread `run_tts`
- 4624 thread `run_sfx_player`
- 4734 thread `run_siren_sequence`
- 4829 thread `run_fire_sequence`
- 4890 thread `hybrid_verify_and_trigger`
- 5821 thread `_printer_monitor_worker`
- 5822 thread `_elegoo_mqtt_worker`
- 6195 thread `_jw_stale_watchdog`
- 6285 thread `monitor_fan`
- 6297 thread `monitor_fan`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## cctv_alarm.py (532 lines)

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


## tests/test_cctv_alarm.py (318 lines)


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
| `app.py` | 6301 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 532 |  |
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
| `spotify_controls.py` | 86 |  |
| `spotify_desktop.py` | 152 |  |
| `spotify_hub.py` | 255 |  |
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
| `static/css/custom.css` | 263 |  |
| `static/css/home.css` | 352 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 81 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/theme.css` | 292 |  |
| `static/js/cctv-player.js` | 263 |  |
| `static/js/cctv_alarm.js` | 396 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/powerline.js` | 132 |  |
| `static/js/scripts.js` | 6132 |  |
| `static/js/spotify_hub.js` | 139 |  |
| `static/js/spotify_player.js` | 136 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2383 | RM OPi Control Panel |
| `tests/christmas.test.js` | 22 |  |
| `tests/test_cctv_alarm.py` | 318 |  |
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


## static/js/cctv-player.js (263 lines)

**Functions**

- 17 `now()`
- 18 `useNative()`
- 20 `buildOverlay()`
- 33 `show()`
- 48 `hide()`
- 54 `progress()`
- 59 `teardown()`
- 68 `start()`
- 114 `retry()`
- 128 `bindVideo()`
- 146 `tick()`
- 171 `pauseTile()`
- 182 `pauseAll()`
- 186 `pauseExcept()`
- 190 `resumeAll()`
- 203 `resumeGrid()`
- 224 `warmAllowed()`
- 230 `warm()`
- 245 `scheduleWarm()`


## static/js/cctv_alarm.js (396 lines)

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
- 231 `renderEvents()`
- 249 `apiJson()`
- 262 `fetchStatus()`
- 275 `setCctvAlarmMode()`
- 288 `saveCctvAlarmConfig()`
- 337 `testCctvAlarmChannel()`
- 355 `toggleCctvAlarmDrawer()`
- 364 `startCctvAlarmPolling()`
- 373 `stopCctvAlarmPolling()`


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


## static/js/scripts.js (6132 lines)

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
- 2435 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2568 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2656 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3344 section: UNIFIED GLANCE TELEMETRY WORKER
- 3823 section: 20. GOODWE SOLAR GRAPH
- 4521 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4763 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5233 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 5377 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5554 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5649 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5928 section: URL Hash Tab Router & Refresh Persistence
- 5949 section: James Watt Ideal Diode Discharge Control
- 6068 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 2087 `_parseHashAndCam()`
- 2100 `getRequestedHashTab()`
- 2192 `initDashboardUI()`
- 2296 `runDashboardInitialization()`
- 2305 `scheduleIdlePrefetch()`
- 2306 `runPrefetch()`
- 2440 `loadDashWifiCodes()`
- 2462 `copyDashCode()`
- 2504 `copyModalLinkOnly()`
- 2514 `legacyCopyFallback()`
- 2528 `triggerWebShare()`
- 2541 `showModalToast()`
- 2556 `closeQrModal()`
- 2570 `saveNetworkConfig()`
- 2590 `loadNetworkSettings()`
- 2611 `populateTuyaSelector()`
- 2661 `addCctvMappingRow()`
- 2706 `prebuildTuyaDropdownCache()`
- 2807 `fireCctvOverlayAction()`
- 2819 `hydrateCctvOverlayButtons()`
- 2907 `enterFullscreen()`
- 2968 `renderMemberTuyaGrid()`
- 2992 `toggleMemberTuya()`
- 3003 `launchApp()`
- 3045 `rescanPowerMeters()`
- 3055 `pollPowerData()`
- 3117 `loadPowerGraph()`
- 3234 `updatePldtIcmp()`
- 3272 `updateDitoTelemetry()`
- 3304 `loadDitoSettings()`
- 3319 `updateIspStatus()`
- 3346 `updateDashboardGlance()`
- 3430 `loadHotspotProfileStatus()`
- 3476 `toggleHotspotProfile()`
- 3503 `setEnrollButtonsUi()`
- 3523 `updateEnrollTimerDisplay()`
- 3538 `startLocalEnrollCountdown()`
- 3550 `stopLocalEnrollCountdown()`
- 3558 `toggleFilteredDevicesDrawer()`
- 3578 `syncEnrollmentStateFromRouter()`
- 3605 `startHotspotEnrollScan()`
- 3644 `stopHotspotEnrollScan()`
- 3672 `renderEnrollRow()`
- 3712 `pollHotspotEnrollCandidates()`
- 3760 `confirmHotspotEnroll()`
- 3829 `solarTimeTick()`
- 3834 `loadSolarGraph()`
- 3963 `toggleSolarDataset()`
- 3971 `applySolarPayloadToUI()`
- 3974 `setTxt()`
- 4048 `setSolarStatusBadges()`
- 4083 `updateSolarDashboard()`
- 4089 `setTxt()`
- 4171 `updateSolarLiveCards()`
- 4175 `loadAlertSettings()`
- 4221 `saveAlertSettings()`
- 4263 `testAlertAudio()`
- 4270 `addMuteScheduleRow()`
- 4304 `sendPtzCmd()`
- 4314 `initRelayGrid()`
- 4318 `renderRow()`
- 4348 `loadAutomatedCctvGrid()`
- 4379 `renderCctvFrames()`
- 4465 `launchICSeeApp()`
- 4503 `toggleCctvStreamQuality()`
- 4525 `destroyAllCctvStreams()`
- 4549 `parkCctvStreams()`
- 4555 `closeCctvModal()`
- 4568 `openCctvConsoleWithTimeout()`
- 4613 `setLoginState()`
- 4625 `handleGoogleAuthResponse()`
- 4676 `loadEarthquakeSettings()`
- 4702 `saveEarthquakeSettings()`
- 4719 `stopEarthquakeAlarm()`
- 4726 `testEarthquakeTrigger()`
- 4732 `testFireTrigger()`
- 4742 `pollEmergencyStatus()`
- 5001 `showHotlineDetails()`
- 5077 `backToHotlineCategories()`
- 5085 `confirmDial()`
- 5091 `triggerMenuNudge()`
- 5099 `setupMenuNudgeCancellation()`
- 5105 `killAnimation()`
- 5120 `setupSwipeTabNavigation()`
- 5130 `navigateTabs()`
- 5235 `copyModalUrl()`
- 5237 `finish()`
- 5254 `updateInstructionsButtonState()`
- 5265 `openInstructionsModal()`
- 5291 `closeInstructionsModal()`
- 5297 `submitTvQuickConnect()`
- 5336 `initSwipeHint()`
- 5358 `dismissSwipeHint()`
- 5382 `initCam3dTab()`
- 5407 `teardownCam3dTab()`
- 5420 `checkCam3dStatus()`
- 5468 `triggerCam3dTimelapse()`
- 5498 `renderVideoList()`
- 5524 `toggleSelectAllVideos()`
- 5528 `deleteSelectedVideos()`
- 5558 `initPrinterTelemetry()`
- 5565 `togglePrinterMonitoring()`
- 5579 `powerOffPrinter()`
- 5608 `powerOnPrinter()`
- 5651 `populatePrinterDropdownsFromCctvCache()`
- 5686 `fetchPrinterStatus()`
- 5854 `savePrinterRule()`
- 5930 `initHashTabRouter()`
- 5951 `updateJwDischargeBadge()`
- 5963 `initJwDischargeUI()`
- 5985 `saveJwDischargeConfig()`
- 5995 `jwDischargeAction()`
- 6029 `changeCctvStreamMode()`
- 6039 `forceAutoplayCctvIframe()`
- 6043 `kickVideo()`
- 6072 `togglePrinterCamera()`
- 6095 `pullFrame()`
- 6124 `switchElegooCamSource()`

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

