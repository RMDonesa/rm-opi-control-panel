# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (5940 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 45-115 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 117-421 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 423-579 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 581-1126 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1128-1293 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1295-1737 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1739-2620 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2622-2722 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2724-2938 | 9. POWER MONITORING GLOBALS |
| 2940-3019 | 10. OTHERS |
| 3021-3056 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3058-4287 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4289-4380 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4382-4541 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4543-4555 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4557-4571 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4573-4693 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 4695-4739 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 4741-4835 | 14. JELLYFIN/immich login |
| 4837-5022 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5024-5640 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 5642-5940 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 584 | `/` | GET | `home` |
| 593 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 602 | `/restart` | POST | `restart` |
| 625 | `/system_resources` | GET | `system_resources` |
| 635 | `/load_devices` | GET | `load_devices` |
| 644 | `/run_wizard` | GET | `run_wizard` |
| 662 | `/send_tuya_command` | POST | `send_tuya_command` |
| 680 | `/command` | GET | `handle_command` |
| 729 | `/toggle_relay` | POST | `relay_control` |
| 762 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 772 | `/control_relay` | GET | `control_relay` |
| 813 | `/relay_status` | GET | `relay_status` |
| 824 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 831 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 838 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 850 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 859 | `/get_fan_settings` | GET | `get_fan_settings` |
| 875 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 882 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 891 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 922 | `/battery_settings` | GET | `get_all_battery_settings` |
| 926 | `/battery_settings` | POST | `update_all_battery_settings` |
| 939 | `/login` | POST | `google_oauth_login` |
| 982 | `/logout` | POST | `backend_logout` |
| 1004 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1027 | `/api/spotify/play` | POST | `spotify_play` |
| 1043 | `/api/spotify/control` | POST | `spotify_control` |
| 1056 | `/api/spotify/now` | GET | `spotify_now` |
| 1065 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1089 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1096 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1106 | `/spotify/login` | GET | `spotify_login` |
| 1115 | `/spotify/callback` | GET | `spotify_callback` |
| 1136 | `/nas/control` | POST | `nas_control` |
| 1162 | `/nas/health` | GET | `nas_health_check` |
| 1188 | `/nas_status` | GET | `nas_status` |
| 1197 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1228 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1247 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1276 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1282 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1289 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1298 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1343 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1453 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1465 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1573 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1599 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1627 | `/mikrotik_backups` | GET | `list_backups` |
| 1640 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1644 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1690 | `/rclone_status` | GET | `get_rclone_status` |
| 1700 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1710 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1720 | `/restart_flask` | POST | `restart_flask` |
| 1887 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1894 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 1909 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 1988 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2018 | `/bms/history` | GET | `get_bms_history` |
| 2047 | `/jw/control` | POST | `jw_control` |
| 2067 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2099 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2113 | `/static/<path:filename>` | GET | `custom_static` |
| 2551 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2557 | `/solar/live` | GET | `get_solar_live_data` |
| 2561 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2653 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2675 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2691 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2713 | `/api/speak` | POST | `manual_speak` |
| 2919 | `/power/live` | GET | `power_live` |
| 2923 | `/power/rescan` | POST | `power_rescan` |
| 2928 | `/power/graph` | GET | `power_graph` |
| 2949 | `/api/isp_status` | GET | `update_isp` |
| 3011 | `/api/get_isp_status` | GET | `get_isp` |
| 3023 | `/api/glance` | GET | `get_dashboard_glance` |
| 3208 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3225 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3352 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3585 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3631 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3699 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3710 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 3854 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 3962 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4035 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4053 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4063 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4081 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4106 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4113 | `/api/alerts/test` | POST | `test_alert` |
| 4195 | `/api/phone_speak` | POST | `phone_speak` |
| 4221 | `/api/list_sfx` | GET | `list_sfx` |
| 4237 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4279 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4310 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4320 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4331 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4479 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4537 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4545 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4561 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4595 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 4654 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 4685 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 4697 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 4756 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 4828 | `/launch/immich` | GET | `launch_immich_seamless` |
| 4832 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 4862 | `/api/camera/stream` | GET | `camera_stream` |
| 4866 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 4905 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 4963 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5002 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5008 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5468 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5483 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5516 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5568 | `/api/printers/status` | GET | `api_printers_status` |
| 5607 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5618 | `/api/printers/settings` | POST | `api_printers_settings` |
| 5644 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 5682 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 5914 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 69 `_parse_pairs()`
- 80 `get_api()`
- 107 `cleanup_gpio()`
- 131 `add_cors_headers()`
- 158 `_cache_get()`
- 167 `_cache_set()`
- 173 `_cache_invalidate()`
- 196 `enforce_auth_session()`
- 209 `enforce_proxy_host_fallback()`
- 239 `load_inv_fan_settings()`
- 259 `save_inv_fan_settings()`
- 265 `monitor_inverter_fan()`
- 296 `trigger_inv_tuya_device()`
- 325 `load_fan_settings()`
- 356 `save_fan_settings()`
- 365 `monitor_fan()`
- 428 `get_nas_work_mode()`
- 437 `set_nas_work_mode()`
- 444 `get_cached_cpu_temp()`
- 451 `get_system_resources()`
- 482 `save_battery_settings()`
- 494 `load_battery_settings()`
- 511 `log_event()`
- 514 `start_charger()`
- 524 `stop_charger()`
- 530 `timer_thread()`
- 551 `wake_on_lan()`
- 567 `load_app_settings()`
- 576 `save_app_settings()`
- 1384 `get_hotspot_user_for_client()`
- 1438 `is_pldt_active()`
- 1667 `check_sync_log()`
- 1775 `_save_jw_settings()`
- 1787 `load_jw_config()`
- 1816 `jw_timer_thread()`
- 1837 `_jw_relay_on()`
- 1840 `_jw_mark_stopped()`
- 1849 `_jw_telemetry_fresh()`
- 1853 `_jw_apply_charge_control()`
- 1880 `_jw_periodic_charge_check()`
- 2158 `flush_solar_pending()`
- 2178 `solar_watchdog_thread()`
- 2192 `clean_pf_val()`
- 2200 `solar_polling_thread()`
- 2627 `load_cctv_mappings()`
- 2634 `save_cctv_mappings()`
- 2640 `execute_trickle_pulse()`
- 2736 `scan_for_power_meters()`
- 2769 `power_polling_thread()`
- 3069 `load_dito_settings()`
- 3082 `save_dito_settings()`
- 3091 `get_dito_yearly_file()`
- 3096 `load_dito_history()`
- 3106 `append_dito_hourly_delta()`
- 3130 `get_dito_hw_bytes()`
- 3165 `sync_dito_usage_delta()`
- 3194 `dito_hourly_sync_daemon()`
- 3289 `dito_reminder_thread()`
- 3465 `_normalize_mac()`
- 3468 `_is_globally_unique_mac()`
- 3474 `_classify_iot_vendor()`
- 3485 `_ros_time_to_seconds()`
- 3497 `_save_enroll_disk_state()`
- 3513 `_load_enroll_disk_state()`
- 3530 `_sync_mt_enroll_globals()`
- 3568 `_read_mt_enroll_globals()`
- 3990 `send_pushover_notification()`
- 4009 `load_alert_settings()`
- 4119 `say()`
- 4297 `load_eq_settings()`
- 4306 `save_eq_settings()`
- 4400 `run_fire_sequence()`
- 4451 `smoke_alarm_local_thread()`
- 4577 `load_boarder_vouchers()`
- 4587 `save_boarder_vouchers()`
- 4850 `gen_tapo_stream()`
- 4881 `is_ffmpeg_running()`
- 4899 `scheduled_timelapse_stop()`
- 5073 `save_printer_settings()`
- 5084 `_fmt_duration_hms()`
- 5093 `_fmt_est_finish()`
- 5102 `_trigger_tuya_poweroff()`
- 5115 `_elegoo_mqtt_worker()`
- 5308 `_printer_monitor_worker()`
- 5722 `_flush_ram_on_exit()`
- 5741 `_flush_jw_ram_on_exit()`
- 5750 `_sigterm_handler()`
- 5758 `_sync_jw_breaker_hardware_state()`
- 5788 `_seed_jw_from_log_and_start_watchdog()`
- 5847 `load_nas_lifepo4_shutdown()`
- 5866 `save_nas_lifepo4_shutdown()`
- 5871 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 522 thread `timer_thread`
- 620 thread `do_reboot`
- 748 thread `jw_timer_thread`
- 790 thread `jw_timer_thread`
- 1734 thread `do_exit`
- 1878 thread `jw_timer_thread`
- 2061 thread `jw_timer_thread`
- 2190 thread `solar_watchdog_thread`
- 2549 thread `solar_polling_thread`
- 2705 thread `execute_trickle_pulse`
- 2916 thread `power_polling_thread`
- 3206 thread `dito_hourly_sync_daemon`
- 3566 thread `_bg_ssh_sync`
- 4192 thread `run_tts`
- 4268 thread `run_sfx_player`
- 4378 thread `run_siren_sequence`
- 4473 thread `run_fire_sequence`
- 4534 thread `hybrid_verify_and_trigger`
- 5465 thread `_printer_monitor_worker`
- 5466 thread `_elegoo_mqtt_worker`
- 5839 thread `_jw_stale_watchdog`
- 5929 thread `monitor_fan`
- 5936 thread `monitor_fan`


## auth_sessions.py (94 lines)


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


## tts_engine.py (295 lines)

**Other top-level functions**

- 52 `resolve_voice()`
- 59 `split_segments()`
- 89 `_cache_path()`
- 94 `_prune_cache()`
- 113 `_write_atomic()`
- 121 `_edge_tts_bytes_async()`
- 132 `_run_edge_tts()`
- 143 `_run_gtts()`
- 152 `synthesize_mp3_bytes()`
- 189 `get_or_synthesize_file()`
- 228 `synthesize_to_file()`
- 235 `cache_status()`
- 247 `prewarm_sync()`
- 268 `prewarm_common_alerts()`

**Background threads started**

- 294 thread `_worker`


## tts_phrases.py (113 lines)

**Other top-level functions**

- 13 `_load_list()`
- 24 `_save_list()`
- 32 `phrase_audio_path()`
- 37 `list_phrases()`
- 51 `add_phrase()`
- 78 `get_phrase()`
- 87 `ensure_phrase_audio()`
- 98 `delete_phrase()`


## tuya_power.py (36 lines)

**Other top-level functions**

- 5 `tuya_on()`
- 10 `tuya_off()`
- 15 `tuya_set()`


## docker/patch_pwa.py (84 lines)


## py/make_backup.py (173 lines)

**Other top-level functions**

- 111 `main()`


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


## tests/test_tts_engine.py (134 lines)


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `app.py` | 5940 |  |
| `auth_sessions.py` | 94 |  |
| `backup_to_nas.sh` | 49 |  |
| `generate_daily_codes.py` | 101 |  |
| `hotspot_sync.py` | 358 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 88 |  |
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
| `tts_engine.py` | 295 |  |
| `tts_phrases.py` | 113 |  |
| `tuya_power.py` | 36 |  |
| `docker/get-docker.sh` | 817 |  |
| `docker/patch_pwa.py` | 84 |  |
| `py/make_backup.py` | 173 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 43 |  |
| `static/css/christmas.css` | 57 |  |
| `static/css/custom.css` | 64 |  |
| `static/css/home.css` | 352 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 81 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/theme.css` | 292 |  |
| `static/js/cctv-player.js` | 250 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/powerline.js` | 132 |  |
| `static/js/scripts.js` | 5934 |  |
| `static/js/spotify_hub.js` | 139 |  |
| `static/js/spotify_player.js` | 136 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2251 | RM OPi Control Panel |
| `tests/christmas.test.js` | 22 |  |
| `tests/test_spotify_controls.py` | 96 |  |
| `tests/test_spotify_hub.py` | 247 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 134 |  |


## templates/index.html (2251 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 127 | `member-panel-tab` |
| 398 | `relay-control-tab` |
| 410 | `james-watt-tab` |
| 537 | `solar-tab` |
| 670 | `alerts-tab` |
| 838 | `tts-tab` |
| 980 | `nas-tab` |
| 1151 | `cctv-tab` |
| 1180 | `printers-tab` |
| 1545 | `mikrotik-tab` |
| 1593 | `backup-tab` |
| 1602 | `unraid-tab` |
| 1619 | `settings-tab` |
| 1756 | `info-tab` |
| 1787 | `enroll-devices-tab` |
| 1862 | `wifi-codes-tab` |
| 1881 | `hotlines-tab` |

**Landmark comments**

- 25 <!-- PWA Settings -->
- 125 <!-- 1. MEMBER TAB -->
- 297 <!-- 2. SYSTEM RESOURCES TAB -->
- 301 <!-- 3. TUYA DEVICES TAB -->
- 314 <!-- 4. FAN SETTINGS TAB -->
- 317 <!-- 1. CPU FAN BOX -->
- 351 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 397 <!-- 5. MANUAL RELAY TAB -->
- 404 <!-- Empty container for JavaScript to populate safely -->
- 408 <!-- 6. JAMES WATT TAB -->
- 444 <!-- NEW: AUTO CHARGE SETTINGS -->
- 475 <!-- DISCHARGE CONTROL SECTION -->
- 535 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 574 <!-- Expanded 8-Card Detailed Telemetry -->
- 622 <!-- Chart Toggle Chips -->
- 656 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 668 <!-- 8. ALERTS TAB -->
- 674 <!-- Alert Toggles -->
- 745 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 764 <!-- Added Column Header -->
- 769 <!-- Dynamic schedule rows load here -->
- 785 <!-- NEW LED STATUS INDICATOR -->
- 832 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 836 <!-- 10. SPEAKER TAB -->
- 846 <!-- Hidden Native HTML5 Audio Player Element -->
- 849 <!-- Voice Selector (Multilingual English/Taglish + Filipino) -->
- 871 <!-- Dedicated TTS Tab Volume Control Slider -->
- 880 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 893 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 909 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 915 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 931 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 939 <!-- ADD SAVED PHRASE MODAL -->
- 978 <!-- 11. NAS TAB -->
- 1149 <!-- 12. CCTV TAB -->
- 1179 <!-- 12.5 3D PRINTER CAM TAB -->
- 1193 <!-- Snapmaker U1 Card -->
- 1323 <!-- Elegoo Centauri Carbon 2 Card -->
- 1450 <!-- Recording Indicator Badge -->
- 1458 <!-- Live Stream Screen -->
- 1467 <!-- Action Controls with Auto-Stop Timer -->
- 1474 <!-- Live Timer Countdown Display -->
- 1480 <!-- Duration Inputs (Slicer + Offset) -->
- 1505 <!-- Saved Recordings & Timelapses Explorer -->
- 1541 <!-- 13. MIKROTIK TAB -->
- 1543 <!-- 13. MIKROTIK TAB -->
- 1548 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1558 <!-- Priority Scripts Box -->
- 1566 <!-- Other Scripts Box -->
- 1574 <!-- System Telemetry -->
- 1582 <!-- Backups Section -->
- 1591 <!-- 14. BACKUP TAB -->
- 1600 <!-- 15. UNRAID TAB -->
- 1617 <!-- 16. SETTINGS TAB -->
- 1655 <!-- Spotify on the Nest Hub -->
- 1696 <!-- DITO Mobile Data Budget Config -->
- 1754 <!-- 17. ENERGY MONITOR TAB -->
- 1785 <!-- 18. ENROLL DEVICE TAB -->
- 1812 <!-- Primary Detected New IoT Devices Table -->
- 1832 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 1861 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 1880 <!-- 20. EMERGENCY HOTLINES TAB -->
- 1931 <!-- VIEW 2: In-Page Detail View -->
- 1981 <!-- QR Code & Link Modal -->
- 1989 <!-- QR Code Container -->
- 1992 <!-- Action Buttons Row -->
- 2013 <!-- Clean App Setup Guide Modal -->
- 2023 <!-- Immich Setup Card -->
- 2045 <!-- Jellyfin Setup Card -->
- 2071 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2082 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 940 modal `tts-phrase-modal`
- 1962 modal `safety-modal`
- 1966 modal `modal-filename`
- 1982 modal `qr-modal`
- 2007 modal `modal-toast-msg`
- 2014 modal `instructions-modal`
- 2027 modal `modal-immich-store`
- 2049 modal `modal-jellyfin-store`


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


## static/js/scripts.js (5934 lines)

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
- 1110 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1134 section: 13. UNRAID SCRIPTS
- 1193 section: 14. HDD SPIN STATUS LOGIC
- 1261 section: 15. JAMES WATT / BMS
- 2013 section: 17. CONSOLIDATED MASTER INIT
- 2016 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2307 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2440 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2528 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3166 section: UNIFIED GLANCE TELEMETRY WORKER
- 3645 section: 20. GOODWE SOLAR GRAPH
- 4338 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4565 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5034 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 5178 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5355 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5450 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5728 section: URL Hash Tab Router & Refresh Persistence
- 5751 section: James Watt Ideal Diode Discharge Control
- 5870 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 1112 `triggerManualBackup()`
- 1136 `loadUnraidScripts()`
- 1164 `runUnraidScript()`
- 1195 `updateDiskStatus()`
- 1228 `wakeDisk()`
- 1249 `setDiskWakingUI()`
- 1267 `getChartConfig()`
- 1318 `loadBMSGraph()`
- 1357 `switchJwUi()`
- 1363 `saveJwConfig()`
- 1411 `jwAction()`
- 1419 `pollJw()`
- 1475 `sendTTS()`
- 1512 `syncVoiceDropdowns()`
- 1523 `changeTtsVoice()`
- 1532 `saveVoiceSetting()`
- 1565 `loadAlertCacheStatus()`
- 1584 `cacheAlertPhrasesNow()`
- 1625 `loadSavedTtsPhrases()`
- 1634 `renderSavedTtsPhrases()`
- 1678 `openAddPhraseModal()`
- 1691 `closeAddPhraseModal()`
- 1696 `saveNewTtsPhrase()`
- 1732 `playSavedTtsPhrase()`
- 1776 `deleteSavedTtsPhrase()`
- 1784 `adjustTtsTabVolume()`
- 1800 `dispatchTtsAnnouncement()`
- 1810 `toggleSfxOutputRoute()`
- 1840 `loadDynamicSoundboardButtons()`
- 1862 `renderSoundboardGrid()`
- 1889 `sendPhoneTTS()`
- 1953 `triggerSoundEffect()`
- 1998 `stopAllActiveAudio()`
- 2090 `initDashboardUI()`
- 2188 `runDashboardInitialization()`
- 2312 `loadDashWifiCodes()`
- 2334 `copyDashCode()`
- 2376 `copyModalLinkOnly()`
- 2386 `legacyCopyFallback()`
- 2400 `triggerWebShare()`
- 2413 `showModalToast()`
- 2428 `closeQrModal()`
- 2442 `saveNetworkConfig()`
- 2462 `loadNetworkSettings()`
- 2483 `populateTuyaSelector()`
- 2533 `addCctvMappingRow()`
- 2578 `prebuildTuyaDropdownCache()`
- 2679 `fireCctvOverlayAction()`
- 2790 `renderMemberTuyaGrid()`
- 2814 `toggleMemberTuya()`
- 2825 `launchApp()`
- 2867 `rescanPowerMeters()`
- 2877 `pollPowerData()`
- 2939 `loadPowerGraph()`
- 3056 `updatePldtIcmp()`
- 3094 `updateDitoTelemetry()`
- 3126 `loadDitoSettings()`
- 3141 `updateIspStatus()`
- 3168 `updateDashboardGlance()`
- 3252 `loadHotspotProfileStatus()`
- 3298 `toggleHotspotProfile()`
- 3325 `setEnrollButtonsUi()`
- 3345 `updateEnrollTimerDisplay()`
- 3360 `startLocalEnrollCountdown()`
- 3372 `stopLocalEnrollCountdown()`
- 3380 `toggleFilteredDevicesDrawer()`
- 3400 `syncEnrollmentStateFromRouter()`
- 3427 `startHotspotEnrollScan()`
- 3466 `stopHotspotEnrollScan()`
- 3494 `renderEnrollRow()`
- 3534 `pollHotspotEnrollCandidates()`
- 3582 `confirmHotspotEnroll()`
- 3651 `solarTimeTick()`
- 3656 `loadSolarGraph()`
- 3785 `toggleSolarDataset()`
- 3793 `applySolarPayloadToUI()`
- 3796 `setTxt()`
- 3870 `setSolarStatusBadges()`
- 3905 `updateSolarDashboard()`
- 3911 `setTxt()`
- 3993 `updateSolarLiveCards()`
- 3997 `loadAlertSettings()`
- 4039 `saveAlertSettings()`
- 4080 `testAlertAudio()`
- 4087 `addMuteScheduleRow()`
- 4121 `sendPtzCmd()`
- 4131 `initRelayGrid()`
- 4135 `renderRow()`
- 4165 `loadAutomatedCctvGrid()`
- 4196 `renderCctvFrames()`
- 4282 `launchICSeeApp()`
- 4320 `toggleCctvStreamQuality()`
- 4342 `destroyAllCctvStreams()`
- 4366 `parkCctvStreams()`
- 4372 `closeCctvModal()`
- 4380 `openCctvConsoleWithTimeout()`
- 4415 `setLoginState()`
- 4427 `handleGoogleAuthResponse()`
- 4478 `loadEarthquakeSettings()`
- 4504 `saveEarthquakeSettings()`
- 4521 `stopEarthquakeAlarm()`
- 4528 `testEarthquakeTrigger()`
- 4534 `testFireTrigger()`
- 4544 `pollEmergencyStatus()`
- 4803 `showHotlineDetails()`
- 4879 `backToHotlineCategories()`
- 4887 `confirmDial()`
- 4893 `triggerMenuNudge()`
- 4901 `setupMenuNudgeCancellation()`
- 4907 `killAnimation()`
- 4922 `setupSwipeTabNavigation()`
- 4932 `navigateTabs()`
- 5036 `copyModalUrl()`
- 5038 `finish()`
- 5055 `updateInstructionsButtonState()`
- 5066 `openInstructionsModal()`
- 5092 `closeInstructionsModal()`
- 5098 `submitTvQuickConnect()`
- 5137 `initSwipeHint()`
- 5159 `dismissSwipeHint()`
- 5183 `initCam3dTab()`
- 5208 `teardownCam3dTab()`
- 5221 `checkCam3dStatus()`
- 5269 `triggerCam3dTimelapse()`
- 5299 `renderVideoList()`
- 5325 `toggleSelectAllVideos()`
- 5329 `deleteSelectedVideos()`
- 5359 `initPrinterTelemetry()`
- 5366 `togglePrinterMonitoring()`
- 5380 `powerOffPrinter()`
- 5409 `powerOnPrinter()`
- 5452 `populatePrinterDropdownsFromCctvCache()`
- 5487 `fetchPrinterStatus()`
- 5655 `savePrinterRule()`
- 5730 `initHashTabRouter()`
- 5753 `updateJwDischargeBadge()`
- 5765 `initJwDischargeUI()`
- 5787 `saveJwDischargeConfig()`
- 5797 `jwDischargeAction()`
- 5831 `changeCctvStreamMode()`
- 5841 `forceAutoplayCctvIframe()`
- 5845 `kickVideo()`
- 5874 `togglePrinterCamera()`
- 5897 `pullFrame()`
- 5926 `switchElegooCamSource()`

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

