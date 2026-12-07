# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (6002 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 46-116 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 118-422 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 424-580 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 582-1127 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1129-1294 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1296-1785 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1787-2668 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2670-2771 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2773-2987 | 9. POWER MONITORING GLOBALS |
| 2989-3068 | 10. OTHERS |
| 3070-3105 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3107-4349 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4351-4442 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4444-4603 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4605-4617 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4619-4633 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4635-4755 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 4757-4801 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 4803-4897 | 14. JELLYFIN/immich login |
| 4899-5084 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5086-5702 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 5704-6002 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 585 | `/` | GET | `home` |
| 594 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 603 | `/restart` | POST | `restart` |
| 626 | `/system_resources` | GET | `system_resources` |
| 636 | `/load_devices` | GET | `load_devices` |
| 645 | `/run_wizard` | GET | `run_wizard` |
| 663 | `/send_tuya_command` | POST | `send_tuya_command` |
| 681 | `/command` | GET | `handle_command` |
| 730 | `/toggle_relay` | POST | `relay_control` |
| 763 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 773 | `/control_relay` | GET | `control_relay` |
| 814 | `/relay_status` | GET | `relay_status` |
| 825 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 832 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 839 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 851 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 860 | `/get_fan_settings` | GET | `get_fan_settings` |
| 876 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 883 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 892 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 923 | `/battery_settings` | GET | `get_all_battery_settings` |
| 927 | `/battery_settings` | POST | `update_all_battery_settings` |
| 940 | `/login` | POST | `google_oauth_login` |
| 983 | `/logout` | POST | `backend_logout` |
| 1005 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1028 | `/api/spotify/play` | POST | `spotify_play` |
| 1044 | `/api/spotify/control` | POST | `spotify_control` |
| 1057 | `/api/spotify/now` | GET | `spotify_now` |
| 1066 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1090 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1097 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1107 | `/spotify/login` | GET | `spotify_login` |
| 1116 | `/spotify/callback` | GET | `spotify_callback` |
| 1137 | `/nas/control` | POST | `nas_control` |
| 1163 | `/nas/health` | GET | `nas_health_check` |
| 1189 | `/nas_status` | GET | `nas_status` |
| 1198 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1229 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1248 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1277 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1283 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1290 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1299 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1344 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1454 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1466 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1574 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1600 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1628 | `/mikrotik_backups` | GET | `list_backups` |
| 1641 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1645 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1700 | `/rclone_status` | GET | `get_rclone_status` |
| 1712 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1725 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1736 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1744 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1756 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1768 | `/restart_flask` | POST | `restart_flask` |
| 1935 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1942 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 1957 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2036 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2066 | `/bms/history` | GET | `get_bms_history` |
| 2095 | `/jw/control` | POST | `jw_control` |
| 2115 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2147 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2161 | `/static/<path:filename>` | GET | `custom_static` |
| 2599 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2605 | `/solar/live` | GET | `get_solar_live_data` |
| 2609 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2701 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2723 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2739 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2761 | `/api/speak` | POST | `manual_speak` |
| 2968 | `/power/live` | GET | `power_live` |
| 2972 | `/power/rescan` | POST | `power_rescan` |
| 2977 | `/power/graph` | GET | `power_graph` |
| 2998 | `/api/isp_status` | GET | `update_isp` |
| 3060 | `/api/get_isp_status` | GET | `get_isp` |
| 3072 | `/api/glance` | GET | `get_dashboard_glance` |
| 3257 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3274 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3401 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3634 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3680 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3748 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3759 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 3903 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4011 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4086 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4107 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4120 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4140 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4165 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4172 | `/api/alerts/test` | POST | `test_alert` |
| 4255 | `/api/phone_speak` | POST | `phone_speak` |
| 4283 | `/api/list_sfx` | GET | `list_sfx` |
| 4299 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4341 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4372 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4382 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4393 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4541 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4599 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4607 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4623 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4657 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 4716 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 4747 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 4759 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 4818 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 4890 | `/launch/immich` | GET | `launch_immich_seamless` |
| 4894 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 4924 | `/api/camera/stream` | GET | `camera_stream` |
| 4928 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 4967 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5025 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5064 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5070 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5530 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5545 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5578 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5630 | `/api/printers/status` | GET | `api_printers_status` |
| 5669 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5680 | `/api/printers/settings` | POST | `api_printers_settings` |
| 5706 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 5744 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 5976 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 70 `_parse_pairs()`
- 81 `get_api()`
- 108 `cleanup_gpio()`
- 132 `add_cors_headers()`
- 159 `_cache_get()`
- 168 `_cache_set()`
- 174 `_cache_invalidate()`
- 197 `enforce_auth_session()`
- 210 `enforce_proxy_host_fallback()`
- 240 `load_inv_fan_settings()`
- 260 `save_inv_fan_settings()`
- 266 `monitor_inverter_fan()`
- 297 `trigger_inv_tuya_device()`
- 326 `load_fan_settings()`
- 357 `save_fan_settings()`
- 366 `monitor_fan()`
- 429 `get_nas_work_mode()`
- 438 `set_nas_work_mode()`
- 445 `get_cached_cpu_temp()`
- 452 `get_system_resources()`
- 483 `save_battery_settings()`
- 495 `load_battery_settings()`
- 512 `log_event()`
- 515 `start_charger()`
- 525 `stop_charger()`
- 531 `timer_thread()`
- 552 `wake_on_lan()`
- 568 `load_app_settings()`
- 577 `save_app_settings()`
- 1385 `get_hotspot_user_for_client()`
- 1439 `is_pldt_active()`
- 1668 `_legacy_sync_blocked()`
- 1677 `check_sync_log()`
- 1823 `_save_jw_settings()`
- 1835 `load_jw_config()`
- 1864 `jw_timer_thread()`
- 1885 `_jw_relay_on()`
- 1888 `_jw_mark_stopped()`
- 1897 `_jw_telemetry_fresh()`
- 1901 `_jw_apply_charge_control()`
- 1928 `_jw_periodic_charge_check()`
- 2206 `flush_solar_pending()`
- 2226 `solar_watchdog_thread()`
- 2240 `clean_pf_val()`
- 2248 `solar_polling_thread()`
- 2675 `load_cctv_mappings()`
- 2682 `save_cctv_mappings()`
- 2688 `execute_trickle_pulse()`
- 2785 `scan_for_power_meters()`
- 2818 `power_polling_thread()`
- 3118 `load_dito_settings()`
- 3131 `save_dito_settings()`
- 3140 `get_dito_yearly_file()`
- 3145 `load_dito_history()`
- 3155 `append_dito_hourly_delta()`
- 3179 `get_dito_hw_bytes()`
- 3214 `sync_dito_usage_delta()`
- 3243 `dito_hourly_sync_daemon()`
- 3338 `dito_reminder_thread()`
- 3514 `_normalize_mac()`
- 3517 `_is_globally_unique_mac()`
- 3523 `_classify_iot_vendor()`
- 3534 `_ros_time_to_seconds()`
- 3546 `_save_enroll_disk_state()`
- 3562 `_load_enroll_disk_state()`
- 3579 `_sync_mt_enroll_globals()`
- 3617 `_read_mt_enroll_globals()`
- 4039 `send_pushover_notification()`
- 4058 `load_alert_settings()`
- 4178 `say()`
- 4359 `load_eq_settings()`
- 4368 `save_eq_settings()`
- 4462 `run_fire_sequence()`
- 4513 `smoke_alarm_local_thread()`
- 4639 `load_boarder_vouchers()`
- 4649 `save_boarder_vouchers()`
- 4912 `gen_tapo_stream()`
- 4943 `is_ffmpeg_running()`
- 4961 `scheduled_timelapse_stop()`
- 5135 `save_printer_settings()`
- 5146 `_fmt_duration_hms()`
- 5155 `_fmt_est_finish()`
- 5164 `_trigger_tuya_poweroff()`
- 5177 `_elegoo_mqtt_worker()`
- 5370 `_printer_monitor_worker()`
- 5784 `_flush_ram_on_exit()`
- 5803 `_flush_jw_ram_on_exit()`
- 5812 `_sigterm_handler()`
- 5820 `_sync_jw_breaker_hardware_state()`
- 5850 `_seed_jw_from_log_and_start_watchdog()`
- 5909 `load_nas_lifepo4_shutdown()`
- 5928 `save_nas_lifepo4_shutdown()`
- 5933 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 523 thread `timer_thread`
- 621 thread `do_reboot`
- 749 thread `jw_timer_thread`
- 791 thread `jw_timer_thread`
- 1782 thread `do_exit`
- 1926 thread `jw_timer_thread`
- 2109 thread `jw_timer_thread`
- 2238 thread `solar_watchdog_thread`
- 2597 thread `solar_polling_thread`
- 2753 thread `execute_trickle_pulse`
- 2965 thread `power_polling_thread`
- 3255 thread `dito_hourly_sync_daemon`
- 3615 thread `_bg_ssh_sync`
- 4252 thread `run_tts`
- 4330 thread `run_sfx_player`
- 4440 thread `run_siren_sequence`
- 4535 thread `run_fire_sequence`
- 4596 thread `hybrid_verify_and_trigger`
- 5527 thread `_printer_monitor_worker`
- 5528 thread `_elegoo_mqtt_worker`
- 5901 thread `_jw_stale_watchdog`
- 5991 thread `monitor_fan`
- 5998 thread `monitor_fan`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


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
| `app.py` | 6002 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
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
| `static/css/custom.css` | 95 |  |
| `static/css/home.css` | 352 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 81 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/theme.css` | 292 |  |
| `static/js/cctv-player.js` | 250 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/powerline.js` | 132 |  |
| `static/js/scripts.js` | 6002 |  |
| `static/js/spotify_hub.js` | 139 |  |
| `static/js/spotify_player.js` | 136 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2302 | RM OPi Control Panel |
| `tests/christmas.test.js` | 22 |  |
| `tests/test_spotify_controls.py` | 96 |  |
| `tests/test_spotify_hub.py` | 247 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 143 |  |


## templates/index.html (2302 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 128 | `member-panel-tab` |
| 399 | `relay-control-tab` |
| 411 | `james-watt-tab` |
| 538 | `solar-tab` |
| 671 | `alerts-tab` |
| 849 | `tts-tab` |
| 1008 | `nas-tab` |
| 1200 | `cctv-tab` |
| 1229 | `printers-tab` |
| 1594 | `mikrotik-tab` |
| 1643 | `backup-tab` |
| 1653 | `unraid-tab` |
| 1670 | `settings-tab` |
| 1807 | `info-tab` |
| 1838 | `enroll-devices-tab` |
| 1913 | `wifi-codes-tab` |
| 1932 | `hotlines-tab` |

**Landmark comments**

- 26 <!-- PWA Settings -->
- 126 <!-- 1. MEMBER TAB -->
- 298 <!-- 2. SYSTEM RESOURCES TAB -->
- 302 <!-- 3. TUYA DEVICES TAB -->
- 315 <!-- 4. FAN SETTINGS TAB -->
- 318 <!-- 1. CPU FAN BOX -->
- 352 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 398 <!-- 5. MANUAL RELAY TAB -->
- 405 <!-- Empty container for JavaScript to populate safely -->
- 409 <!-- 6. JAMES WATT TAB -->
- 445 <!-- NEW: AUTO CHARGE SETTINGS -->
- 476 <!-- DISCHARGE CONTROL SECTION -->
- 536 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 575 <!-- Expanded 8-Card Detailed Telemetry -->
- 623 <!-- Chart Toggle Chips -->
- 657 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 669 <!-- 8. ALERTS TAB -->
- 675 <!-- Alert Toggles -->
- 756 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 775 <!-- Added Column Header -->
- 780 <!-- Dynamic schedule rows load here -->
- 796 <!-- NEW LED STATUS INDICATOR -->
- 843 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 847 <!-- 10. SPEAKER TAB -->
- 857 <!-- Hidden Native HTML5 Audio Player Element -->
- 860 <!-- Voice Selector (Multilingual English/Taglish + Filipino) -->
- 892 <!-- Dedicated TTS Tab Volume Control Slider -->
- 901 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 914 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 930 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 936 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 952 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 960 <!-- ADD SAVED PHRASE MODAL -->
- 1006 <!-- 11. NAS TAB -->
- 1032 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1198 <!-- 12. CCTV TAB -->
- 1228 <!-- 12.5 3D PRINTER CAM TAB -->
- 1242 <!-- Snapmaker U1 Card -->
- 1372 <!-- Elegoo Centauri Carbon 2 Card -->
- 1499 <!-- Recording Indicator Badge -->
- 1507 <!-- Live Stream Screen -->
- 1516 <!-- Action Controls with Auto-Stop Timer -->
- 1523 <!-- Live Timer Countdown Display -->
- 1529 <!-- Duration Inputs (Slicer + Offset) -->
- 1554 <!-- Saved Recordings & Timelapses Explorer -->
- 1590 <!-- 13. MIKROTIK TAB -->
- 1592 <!-- 13. MIKROTIK TAB -->
- 1597 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1607 <!-- Priority Scripts Box -->
- 1615 <!-- Other Scripts Box -->
- 1623 <!-- System Telemetry -->
- 1631 <!-- Backups Section -->
- 1640 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1651 <!-- 15. UNRAID TAB -->
- 1668 <!-- 16. SETTINGS TAB -->
- 1706 <!-- Spotify on the Nest Hub -->
- 1747 <!-- DITO Mobile Data Budget Config -->
- 1805 <!-- 17. ENERGY MONITOR TAB -->
- 1836 <!-- 18. ENROLL DEVICE TAB -->
- 1863 <!-- Primary Detected New IoT Devices Table -->
- 1883 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 1912 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 1931 <!-- 20. EMERGENCY HOTLINES TAB -->
- 1982 <!-- VIEW 2: In-Page Detail View -->
- 2032 <!-- QR Code & Link Modal -->
- 2040 <!-- QR Code Container -->
- 2043 <!-- Action Buttons Row -->
- 2064 <!-- Clean App Setup Guide Modal -->
- 2074 <!-- Immich Setup Card -->
- 2096 <!-- Jellyfin Setup Card -->
- 2122 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2133 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 961 modal `tts-phrase-modal`
- 2013 modal `safety-modal`
- 2017 modal `modal-filename`
- 2033 modal `qr-modal`
- 2058 modal `modal-toast-msg`
- 2065 modal `instructions-modal`
- 2078 modal `modal-immich-store`
- 2100 modal `modal-jellyfin-store`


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


## static/js/scripts.js (6002 lines)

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
- 1194 section: 14. HDD SPIN STATUS LOGIC
- 1262 section: 15. JAMES WATT / BMS
- 2076 section: 17. CONSOLIDATED MASTER INIT
- 2079 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2370 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2503 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2591 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3229 section: UNIFIED GLANCE TELEMETRY WORKER
- 3708 section: 20. GOODWE SOLAR GRAPH
- 4406 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4633 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5102 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 5246 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5423 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5518 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5796 section: URL Hash Tab Router & Refresh Persistence
- 5819 section: James Watt Ideal Diode Discharge Control
- 5938 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 1165 `runUnraidScript()`
- 1196 `updateDiskStatus()`
- 1229 `wakeDisk()`
- 1250 `setDiskWakingUI()`
- 1268 `getChartConfig()`
- 1319 `loadBMSGraph()`
- 1358 `switchJwUi()`
- 1364 `saveJwConfig()`
- 1412 `jwAction()`
- 1420 `pollJw()`
- 1476 `sendTTS()`
- 1514 `parseRateNum()`
- 1520 `formatRateParam()`
- 1525 `updateRateLabel()`
- 1534 `syncRateSliders()`
- 1548 `changeTtsRate()`
- 1557 `syncVoiceDropdowns()`
- 1568 `changeTtsVoice()`
- 1577 `saveVoiceSetting()`
- 1613 `loadAlertCacheStatus()`
- 1636 `cacheAlertPhrasesNow()`
- 1679 `loadSavedTtsPhrases()`
- 1688 `renderSavedTtsPhrases()`
- 1732 `openAddPhraseModal()`
- 1751 `closeAddPhraseModal()`
- 1756 `saveNewTtsPhrase()`
- 1794 `playSavedTtsPhrase()`
- 1838 `deleteSavedTtsPhrase()`
- 1846 `adjustTtsTabVolume()`
- 1862 `dispatchTtsAnnouncement()`
- 1872 `toggleSfxOutputRoute()`
- 1902 `loadDynamicSoundboardButtons()`
- 1924 `renderSoundboardGrid()`
- 1951 `sendPhoneTTS()`
- 2016 `triggerSoundEffect()`
- 2061 `stopAllActiveAudio()`
- 2153 `initDashboardUI()`
- 2251 `runDashboardInitialization()`
- 2375 `loadDashWifiCodes()`
- 2397 `copyDashCode()`
- 2439 `copyModalLinkOnly()`
- 2449 `legacyCopyFallback()`
- 2463 `triggerWebShare()`
- 2476 `showModalToast()`
- 2491 `closeQrModal()`
- 2505 `saveNetworkConfig()`
- 2525 `loadNetworkSettings()`
- 2546 `populateTuyaSelector()`
- 2596 `addCctvMappingRow()`
- 2641 `prebuildTuyaDropdownCache()`
- 2742 `fireCctvOverlayAction()`
- 2853 `renderMemberTuyaGrid()`
- 2877 `toggleMemberTuya()`
- 2888 `launchApp()`
- 2930 `rescanPowerMeters()`
- 2940 `pollPowerData()`
- 3002 `loadPowerGraph()`
- 3119 `updatePldtIcmp()`
- 3157 `updateDitoTelemetry()`
- 3189 `loadDitoSettings()`
- 3204 `updateIspStatus()`
- 3231 `updateDashboardGlance()`
- 3315 `loadHotspotProfileStatus()`
- 3361 `toggleHotspotProfile()`
- 3388 `setEnrollButtonsUi()`
- 3408 `updateEnrollTimerDisplay()`
- 3423 `startLocalEnrollCountdown()`
- 3435 `stopLocalEnrollCountdown()`
- 3443 `toggleFilteredDevicesDrawer()`
- 3463 `syncEnrollmentStateFromRouter()`
- 3490 `startHotspotEnrollScan()`
- 3529 `stopHotspotEnrollScan()`
- 3557 `renderEnrollRow()`
- 3597 `pollHotspotEnrollCandidates()`
- 3645 `confirmHotspotEnroll()`
- 3714 `solarTimeTick()`
- 3719 `loadSolarGraph()`
- 3848 `toggleSolarDataset()`
- 3856 `applySolarPayloadToUI()`
- 3859 `setTxt()`
- 3933 `setSolarStatusBadges()`
- 3968 `updateSolarDashboard()`
- 3974 `setTxt()`
- 4056 `updateSolarLiveCards()`
- 4060 `loadAlertSettings()`
- 4106 `saveAlertSettings()`
- 4148 `testAlertAudio()`
- 4155 `addMuteScheduleRow()`
- 4189 `sendPtzCmd()`
- 4199 `initRelayGrid()`
- 4203 `renderRow()`
- 4233 `loadAutomatedCctvGrid()`
- 4264 `renderCctvFrames()`
- 4350 `launchICSeeApp()`
- 4388 `toggleCctvStreamQuality()`
- 4410 `destroyAllCctvStreams()`
- 4434 `parkCctvStreams()`
- 4440 `closeCctvModal()`
- 4448 `openCctvConsoleWithTimeout()`
- 4483 `setLoginState()`
- 4495 `handleGoogleAuthResponse()`
- 4546 `loadEarthquakeSettings()`
- 4572 `saveEarthquakeSettings()`
- 4589 `stopEarthquakeAlarm()`
- 4596 `testEarthquakeTrigger()`
- 4602 `testFireTrigger()`
- 4612 `pollEmergencyStatus()`
- 4871 `showHotlineDetails()`
- 4947 `backToHotlineCategories()`
- 4955 `confirmDial()`
- 4961 `triggerMenuNudge()`
- 4969 `setupMenuNudgeCancellation()`
- 4975 `killAnimation()`
- 4990 `setupSwipeTabNavigation()`
- 5000 `navigateTabs()`
- 5104 `copyModalUrl()`
- 5106 `finish()`
- 5123 `updateInstructionsButtonState()`
- 5134 `openInstructionsModal()`
- 5160 `closeInstructionsModal()`
- 5166 `submitTvQuickConnect()`
- 5205 `initSwipeHint()`
- 5227 `dismissSwipeHint()`
- 5251 `initCam3dTab()`
- 5276 `teardownCam3dTab()`
- 5289 `checkCam3dStatus()`
- 5337 `triggerCam3dTimelapse()`
- 5367 `renderVideoList()`
- 5393 `toggleSelectAllVideos()`
- 5397 `deleteSelectedVideos()`
- 5427 `initPrinterTelemetry()`
- 5434 `togglePrinterMonitoring()`
- 5448 `powerOffPrinter()`
- 5477 `powerOnPrinter()`
- 5520 `populatePrinterDropdownsFromCctvCache()`
- 5555 `fetchPrinterStatus()`
- 5723 `savePrinterRule()`
- 5798 `initHashTabRouter()`
- 5821 `updateJwDischargeBadge()`
- 5833 `initJwDischargeUI()`
- 5855 `saveJwDischargeConfig()`
- 5865 `jwDischargeAction()`
- 5899 `changeCctvStreamMode()`
- 5909 `forceAutoplayCctvIframe()`
- 5913 `kickVideo()`
- 5942 `togglePrinterCamera()`
- 5965 `pullFrame()`
- 5994 `switchElegooCamSource()`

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

