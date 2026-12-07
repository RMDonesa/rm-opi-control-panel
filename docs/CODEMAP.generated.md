# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (5873 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 44-114 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 116-420 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 422-578 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 580-1125 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1127-1292 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1294-1736 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1738-2619 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2621-2721 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2723-2937 | 9. POWER MONITORING GLOBALS |
| 2939-3018 | 10. OTHERS |
| 3020-3055 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3057-4220 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4222-4313 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4315-4474 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4476-4488 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4490-4504 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4506-4626 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 4628-4672 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 4674-4768 | 14. JELLYFIN/immich login |
| 4770-4955 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 4957-5573 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 5575-5873 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 583 | `/` | GET | `home` |
| 592 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 601 | `/restart` | POST | `restart` |
| 624 | `/system_resources` | GET | `system_resources` |
| 634 | `/load_devices` | GET | `load_devices` |
| 643 | `/run_wizard` | GET | `run_wizard` |
| 661 | `/send_tuya_command` | POST | `send_tuya_command` |
| 679 | `/command` | GET | `handle_command` |
| 728 | `/toggle_relay` | POST | `relay_control` |
| 761 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 771 | `/control_relay` | GET | `control_relay` |
| 812 | `/relay_status` | GET | `relay_status` |
| 823 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 830 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 837 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 849 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 858 | `/get_fan_settings` | GET | `get_fan_settings` |
| 874 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 881 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 890 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 921 | `/battery_settings` | GET | `get_all_battery_settings` |
| 925 | `/battery_settings` | POST | `update_all_battery_settings` |
| 938 | `/login` | POST | `google_oauth_login` |
| 981 | `/logout` | POST | `backend_logout` |
| 1003 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1026 | `/api/spotify/play` | POST | `spotify_play` |
| 1042 | `/api/spotify/control` | POST | `spotify_control` |
| 1055 | `/api/spotify/now` | GET | `spotify_now` |
| 1064 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1088 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1095 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1105 | `/spotify/login` | GET | `spotify_login` |
| 1114 | `/spotify/callback` | GET | `spotify_callback` |
| 1135 | `/nas/control` | POST | `nas_control` |
| 1161 | `/nas/health` | GET | `nas_health_check` |
| 1187 | `/nas_status` | GET | `nas_status` |
| 1196 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1227 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1246 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1275 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1281 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1288 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1297 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1342 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1452 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1464 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1572 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1598 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1626 | `/mikrotik_backups` | GET | `list_backups` |
| 1639 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1643 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1689 | `/rclone_status` | GET | `get_rclone_status` |
| 1699 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1709 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1719 | `/restart_flask` | POST | `restart_flask` |
| 1886 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1893 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 1908 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 1987 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2017 | `/bms/history` | GET | `get_bms_history` |
| 2046 | `/jw/control` | POST | `jw_control` |
| 2066 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2098 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2112 | `/static/<path:filename>` | GET | `custom_static` |
| 2550 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2556 | `/solar/live` | GET | `get_solar_live_data` |
| 2560 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2652 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2674 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2690 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2712 | `/api/speak` | POST | `manual_speak` |
| 2918 | `/power/live` | GET | `power_live` |
| 2922 | `/power/rescan` | POST | `power_rescan` |
| 2927 | `/power/graph` | GET | `power_graph` |
| 2948 | `/api/isp_status` | GET | `update_isp` |
| 3010 | `/api/get_isp_status` | GET | `get_isp` |
| 3022 | `/api/glance` | GET | `get_dashboard_glance` |
| 3207 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3224 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3351 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3584 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3630 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3698 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3709 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 3853 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 3961 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4032 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4046 | `/api/alerts/test` | POST | `test_alert` |
| 4128 | `/api/phone_speak` | POST | `phone_speak` |
| 4154 | `/api/list_sfx` | GET | `list_sfx` |
| 4170 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4212 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4243 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4253 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4264 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4412 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4470 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4478 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4494 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4528 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 4587 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 4618 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 4630 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 4689 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 4761 | `/launch/immich` | GET | `launch_immich_seamless` |
| 4765 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 4795 | `/api/camera/stream` | GET | `camera_stream` |
| 4799 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 4838 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 4896 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 4935 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 4941 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5401 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5416 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5449 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5501 | `/api/printers/status` | GET | `api_printers_status` |
| 5540 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5551 | `/api/printers/settings` | POST | `api_printers_settings` |
| 5577 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 5615 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 5847 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 68 `_parse_pairs()`
- 79 `get_api()`
- 106 `cleanup_gpio()`
- 130 `add_cors_headers()`
- 157 `_cache_get()`
- 166 `_cache_set()`
- 172 `_cache_invalidate()`
- 195 `enforce_auth_session()`
- 208 `enforce_proxy_host_fallback()`
- 238 `load_inv_fan_settings()`
- 258 `save_inv_fan_settings()`
- 264 `monitor_inverter_fan()`
- 295 `trigger_inv_tuya_device()`
- 324 `load_fan_settings()`
- 355 `save_fan_settings()`
- 364 `monitor_fan()`
- 427 `get_nas_work_mode()`
- 436 `set_nas_work_mode()`
- 443 `get_cached_cpu_temp()`
- 450 `get_system_resources()`
- 481 `save_battery_settings()`
- 493 `load_battery_settings()`
- 510 `log_event()`
- 513 `start_charger()`
- 523 `stop_charger()`
- 529 `timer_thread()`
- 550 `wake_on_lan()`
- 566 `load_app_settings()`
- 575 `save_app_settings()`
- 1383 `get_hotspot_user_for_client()`
- 1437 `is_pldt_active()`
- 1666 `check_sync_log()`
- 1774 `_save_jw_settings()`
- 1786 `load_jw_config()`
- 1815 `jw_timer_thread()`
- 1836 `_jw_relay_on()`
- 1839 `_jw_mark_stopped()`
- 1848 `_jw_telemetry_fresh()`
- 1852 `_jw_apply_charge_control()`
- 1879 `_jw_periodic_charge_check()`
- 2157 `flush_solar_pending()`
- 2177 `solar_watchdog_thread()`
- 2191 `clean_pf_val()`
- 2199 `solar_polling_thread()`
- 2626 `load_cctv_mappings()`
- 2633 `save_cctv_mappings()`
- 2639 `execute_trickle_pulse()`
- 2735 `scan_for_power_meters()`
- 2768 `power_polling_thread()`
- 3068 `load_dito_settings()`
- 3081 `save_dito_settings()`
- 3090 `get_dito_yearly_file()`
- 3095 `load_dito_history()`
- 3105 `append_dito_hourly_delta()`
- 3129 `get_dito_hw_bytes()`
- 3164 `sync_dito_usage_delta()`
- 3193 `dito_hourly_sync_daemon()`
- 3288 `dito_reminder_thread()`
- 3464 `_normalize_mac()`
- 3467 `_is_globally_unique_mac()`
- 3473 `_classify_iot_vendor()`
- 3484 `_ros_time_to_seconds()`
- 3496 `_save_enroll_disk_state()`
- 3512 `_load_enroll_disk_state()`
- 3529 `_sync_mt_enroll_globals()`
- 3567 `_read_mt_enroll_globals()`
- 3989 `send_pushover_notification()`
- 4008 `load_alert_settings()`
- 4052 `say()`
- 4230 `load_eq_settings()`
- 4239 `save_eq_settings()`
- 4333 `run_fire_sequence()`
- 4384 `smoke_alarm_local_thread()`
- 4510 `load_boarder_vouchers()`
- 4520 `save_boarder_vouchers()`
- 4783 `gen_tapo_stream()`
- 4814 `is_ffmpeg_running()`
- 4832 `scheduled_timelapse_stop()`
- 5006 `save_printer_settings()`
- 5017 `_fmt_duration_hms()`
- 5026 `_fmt_est_finish()`
- 5035 `_trigger_tuya_poweroff()`
- 5048 `_elegoo_mqtt_worker()`
- 5241 `_printer_monitor_worker()`
- 5655 `_flush_ram_on_exit()`
- 5674 `_flush_jw_ram_on_exit()`
- 5683 `_sigterm_handler()`
- 5691 `_sync_jw_breaker_hardware_state()`
- 5721 `_seed_jw_from_log_and_start_watchdog()`
- 5780 `load_nas_lifepo4_shutdown()`
- 5799 `save_nas_lifepo4_shutdown()`
- 5804 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 521 thread `timer_thread`
- 619 thread `do_reboot`
- 747 thread `jw_timer_thread`
- 789 thread `jw_timer_thread`
- 1733 thread `do_exit`
- 1877 thread `jw_timer_thread`
- 2060 thread `jw_timer_thread`
- 2189 thread `solar_watchdog_thread`
- 2548 thread `solar_polling_thread`
- 2704 thread `execute_trickle_pulse`
- 2915 thread `power_polling_thread`
- 3205 thread `dito_hourly_sync_daemon`
- 3565 thread `_bg_ssh_sync`
- 4125 thread `run_tts`
- 4201 thread `run_sfx_player`
- 4311 thread `run_siren_sequence`
- 4406 thread `run_fire_sequence`
- 4467 thread `hybrid_verify_and_trigger`
- 5398 thread `_printer_monitor_worker`
- 5399 thread `_elegoo_mqtt_worker`
- 5772 thread `_jw_stale_watchdog`
- 5862 thread `monitor_fan`
- 5869 thread `monitor_fan`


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


## tts_engine.py (262 lines)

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
- 235 `prewarm_common_alerts()`

**Background threads started**

- 261 thread `_worker`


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


## tests/test_tts_engine.py (109 lines)


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `app.py` | 5873 |  |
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
| `tts_engine.py` | 262 |  |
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
| `static/js/scripts.js` | 5668 |  |
| `static/js/spotify_hub.js` | 139 |  |
| `static/js/spotify_player.js` | 136 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2164 | RM OPi Control Panel |
| `tests/christmas.test.js` | 22 |  |
| `tests/test_spotify_controls.py` | 96 |  |
| `tests/test_spotify_hub.py` | 247 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 109 |  |


## templates/index.html (2164 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 127 | `member-panel-tab` |
| 398 | `relay-control-tab` |
| 410 | `james-watt-tab` |
| 537 | `solar-tab` |
| 670 | `alerts-tab` |
| 811 | `tts-tab` |
| 893 | `nas-tab` |
| 1064 | `cctv-tab` |
| 1093 | `printers-tab` |
| 1458 | `mikrotik-tab` |
| 1506 | `backup-tab` |
| 1515 | `unraid-tab` |
| 1532 | `settings-tab` |
| 1669 | `info-tab` |
| 1700 | `enroll-devices-tab` |
| 1775 | `wifi-codes-tab` |
| 1794 | `hotlines-tab` |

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
- 718 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 737 <!-- Added Column Header -->
- 742 <!-- Dynamic schedule rows load here -->
- 758 <!-- NEW LED STATUS INDICATOR -->
- 805 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 809 <!-- 10. SPEAKER TAB -->
- 819 <!-- Hidden Native HTML5 Audio Player Element -->
- 822 <!-- Voice Selector (Multilingual English/Taglish + Filipino) -->
- 839 <!-- Dedicated TTS Tab Volume Control Slider -->
- 848 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 861 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 867 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 883 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 891 <!-- 11. NAS TAB -->
- 1062 <!-- 12. CCTV TAB -->
- 1092 <!-- 12.5 3D PRINTER CAM TAB -->
- 1106 <!-- Snapmaker U1 Card -->
- 1236 <!-- Elegoo Centauri Carbon 2 Card -->
- 1363 <!-- Recording Indicator Badge -->
- 1371 <!-- Live Stream Screen -->
- 1380 <!-- Action Controls with Auto-Stop Timer -->
- 1387 <!-- Live Timer Countdown Display -->
- 1393 <!-- Duration Inputs (Slicer + Offset) -->
- 1418 <!-- Saved Recordings & Timelapses Explorer -->
- 1454 <!-- 13. MIKROTIK TAB -->
- 1456 <!-- 13. MIKROTIK TAB -->
- 1461 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1471 <!-- Priority Scripts Box -->
- 1479 <!-- Other Scripts Box -->
- 1487 <!-- System Telemetry -->
- 1495 <!-- Backups Section -->
- 1504 <!-- 14. BACKUP TAB -->
- 1513 <!-- 15. UNRAID TAB -->
- 1530 <!-- 16. SETTINGS TAB -->
- 1568 <!-- Spotify on the Nest Hub -->
- 1609 <!-- DITO Mobile Data Budget Config -->
- 1667 <!-- 17. ENERGY MONITOR TAB -->
- 1698 <!-- 18. ENROLL DEVICE TAB -->
- 1725 <!-- Primary Detected New IoT Devices Table -->
- 1745 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 1774 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 1793 <!-- 20. EMERGENCY HOTLINES TAB -->
- 1844 <!-- VIEW 2: In-Page Detail View -->
- 1894 <!-- QR Code & Link Modal -->
- 1902 <!-- QR Code Container -->
- 1905 <!-- Action Buttons Row -->
- 1926 <!-- Clean App Setup Guide Modal -->
- 1936 <!-- Immich Setup Card -->
- 1958 <!-- Jellyfin Setup Card -->
- 1984 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 1995 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 1875 modal `safety-modal`
- 1879 modal `modal-filename`
- 1895 modal `qr-modal`
- 1920 modal `modal-toast-msg`
- 1927 modal `instructions-modal`
- 1940 modal `modal-immich-store`
- 1962 modal `modal-jellyfin-store`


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


## static/js/scripts.js (5668 lines)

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
- 1752 section: 17. CONSOLIDATED MASTER INIT
- 1755 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2046 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2179 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2267 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 2905 section: UNIFIED GLANCE TELEMETRY WORKER
- 3384 section: 20. GOODWE SOLAR GRAPH
- 4072 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4299 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 4768 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 4912 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5089 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5184 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5462 section: URL Hash Tab Router & Refresh Persistence
- 5485 section: James Watt Ideal Diode Discharge Control
- 5604 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 1512 `changeTtsVoice()`
- 1523 `adjustTtsTabVolume()`
- 1539 `dispatchTtsAnnouncement()`
- 1549 `toggleSfxOutputRoute()`
- 1579 `loadDynamicSoundboardButtons()`
- 1601 `renderSoundboardGrid()`
- 1628 `sendPhoneTTS()`
- 1692 `triggerSoundEffect()`
- 1737 `stopAllActiveAudio()`
- 1829 `initDashboardUI()`
- 1927 `runDashboardInitialization()`
- 2051 `loadDashWifiCodes()`
- 2073 `copyDashCode()`
- 2115 `copyModalLinkOnly()`
- 2125 `legacyCopyFallback()`
- 2139 `triggerWebShare()`
- 2152 `showModalToast()`
- 2167 `closeQrModal()`
- 2181 `saveNetworkConfig()`
- 2201 `loadNetworkSettings()`
- 2222 `populateTuyaSelector()`
- 2272 `addCctvMappingRow()`
- 2317 `prebuildTuyaDropdownCache()`
- 2418 `fireCctvOverlayAction()`
- 2529 `renderMemberTuyaGrid()`
- 2553 `toggleMemberTuya()`
- 2564 `launchApp()`
- 2606 `rescanPowerMeters()`
- 2616 `pollPowerData()`
- 2678 `loadPowerGraph()`
- 2795 `updatePldtIcmp()`
- 2833 `updateDitoTelemetry()`
- 2865 `loadDitoSettings()`
- 2880 `updateIspStatus()`
- 2907 `updateDashboardGlance()`
- 2991 `loadHotspotProfileStatus()`
- 3037 `toggleHotspotProfile()`
- 3064 `setEnrollButtonsUi()`
- 3084 `updateEnrollTimerDisplay()`
- 3099 `startLocalEnrollCountdown()`
- 3111 `stopLocalEnrollCountdown()`
- 3119 `toggleFilteredDevicesDrawer()`
- 3139 `syncEnrollmentStateFromRouter()`
- 3166 `startHotspotEnrollScan()`
- 3205 `stopHotspotEnrollScan()`
- 3233 `renderEnrollRow()`
- 3273 `pollHotspotEnrollCandidates()`
- 3321 `confirmHotspotEnroll()`
- 3390 `solarTimeTick()`
- 3395 `loadSolarGraph()`
- 3524 `toggleSolarDataset()`
- 3532 `applySolarPayloadToUI()`
- 3535 `setTxt()`
- 3609 `setSolarStatusBadges()`
- 3644 `updateSolarDashboard()`
- 3650 `setTxt()`
- 3732 `updateSolarLiveCards()`
- 3736 `loadAlertSettings()`
- 3775 `saveAlertSettings()`
- 3814 `testAlertAudio()`
- 3821 `addMuteScheduleRow()`
- 3855 `sendPtzCmd()`
- 3865 `initRelayGrid()`
- 3869 `renderRow()`
- 3899 `loadAutomatedCctvGrid()`
- 3930 `renderCctvFrames()`
- 4016 `launchICSeeApp()`
- 4054 `toggleCctvStreamQuality()`
- 4076 `destroyAllCctvStreams()`
- 4100 `parkCctvStreams()`
- 4106 `closeCctvModal()`
- 4114 `openCctvConsoleWithTimeout()`
- 4149 `setLoginState()`
- 4161 `handleGoogleAuthResponse()`
- 4212 `loadEarthquakeSettings()`
- 4238 `saveEarthquakeSettings()`
- 4255 `stopEarthquakeAlarm()`
- 4262 `testEarthquakeTrigger()`
- 4268 `testFireTrigger()`
- 4278 `pollEmergencyStatus()`
- 4537 `showHotlineDetails()`
- 4613 `backToHotlineCategories()`
- 4621 `confirmDial()`
- 4627 `triggerMenuNudge()`
- 4635 `setupMenuNudgeCancellation()`
- 4641 `killAnimation()`
- 4656 `setupSwipeTabNavigation()`
- 4666 `navigateTabs()`
- 4770 `copyModalUrl()`
- 4772 `finish()`
- 4789 `updateInstructionsButtonState()`
- 4800 `openInstructionsModal()`
- 4826 `closeInstructionsModal()`
- 4832 `submitTvQuickConnect()`
- 4871 `initSwipeHint()`
- 4893 `dismissSwipeHint()`
- 4917 `initCam3dTab()`
- 4942 `teardownCam3dTab()`
- 4955 `checkCam3dStatus()`
- 5003 `triggerCam3dTimelapse()`
- 5033 `renderVideoList()`
- 5059 `toggleSelectAllVideos()`
- 5063 `deleteSelectedVideos()`
- 5093 `initPrinterTelemetry()`
- 5100 `togglePrinterMonitoring()`
- 5114 `powerOffPrinter()`
- 5143 `powerOnPrinter()`
- 5186 `populatePrinterDropdownsFromCctvCache()`
- 5221 `fetchPrinterStatus()`
- 5389 `savePrinterRule()`
- 5464 `initHashTabRouter()`
- 5487 `updateJwDischargeBadge()`
- 5499 `initJwDischargeUI()`
- 5521 `saveJwDischargeConfig()`
- 5531 `jwDischargeAction()`
- 5565 `changeCctvStreamMode()`
- 5575 `forceAutoplayCctvIframe()`
- 5579 `kickVideo()`
- 5608 `togglePrinterCamera()`
- 5631 `pullFrame()`
- 5660 `switchElegooCamSource()`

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

