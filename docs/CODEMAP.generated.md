# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (5777 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 42-113 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 115-375 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 377-533 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 535-1076 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1078-1233 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1235-1660 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1662-2543 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2545-2643 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2645-2859 | 9. POWER MONITORING GLOBALS |
| 2861-2940 | 10. OTHERS |
| 2942-2976 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 2978-4121 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4123-4214 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4216-4375 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4377-4389 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4391-4405 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4407-4527 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 4529-4573 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 4575-4672 | 14. JELLYFIN/immich login |
| 4674-4859 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 4861-5477 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 5479-5777 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 538 | `/` | GET | `home` |
| 547 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 556 | `/restart` | POST | `restart` |
| 579 | `/system_resources` | GET | `system_resources` |
| 589 | `/load_devices` | GET | `load_devices` |
| 598 | `/run_wizard` | GET | `run_wizard` |
| 616 | `/send_tuya_command` | POST | `send_tuya_command` |
| 634 | `/command` | GET | `handle_command` |
| 683 | `/toggle_relay` | POST | `relay_control` |
| 716 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 726 | `/control_relay` | GET | `control_relay` |
| 767 | `/relay_status` | GET | `relay_status` |
| 778 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 785 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 792 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 804 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 813 | `/get_fan_settings` | GET | `get_fan_settings` |
| 829 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 836 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 845 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 872 | `/battery_settings` | GET | `get_all_battery_settings` |
| 876 | `/battery_settings` | POST | `update_all_battery_settings` |
| 889 | `/login` | POST | `google_oauth_login` |
| 932 | `/logout` | POST | `backend_logout` |
| 954 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 977 | `/api/spotify/play` | POST | `spotify_play` |
| 993 | `/api/spotify/control` | POST | `spotify_control` |
| 1006 | `/api/spotify/now` | GET | `spotify_now` |
| 1015 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1039 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1046 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1056 | `/spotify/login` | GET | `spotify_login` |
| 1065 | `/spotify/callback` | GET | `spotify_callback` |
| 1086 | `/nas/control` | POST | `nas_control` |
| 1112 | `/nas/health` | GET | `nas_health_check` |
| 1135 | `/nas_status` | GET | `nas_status` |
| 1140 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1168 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1187 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1216 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1222 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1229 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1238 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1283 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1393 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1405 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1504 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1525 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1553 | `/mikrotik_backups` | GET | `list_backups` |
| 1566 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1570 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1616 | `/rclone_status` | GET | `get_rclone_status` |
| 1623 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1633 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1643 | `/restart_flask` | POST | `restart_flask` |
| 1810 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1817 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 1832 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 1911 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 1941 | `/bms/history` | GET | `get_bms_history` |
| 1970 | `/jw/control` | POST | `jw_control` |
| 1990 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2022 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2036 | `/static/<path:filename>` | GET | `custom_static` |
| 2474 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2480 | `/solar/live` | GET | `get_solar_live_data` |
| 2484 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2576 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2598 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2614 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2636 | `/api/speak` | POST | `manual_speak` |
| 2840 | `/power/live` | GET | `power_live` |
| 2844 | `/power/rescan` | POST | `power_rescan` |
| 2849 | `/power/graph` | GET | `power_graph` |
| 2870 | `/api/isp_status` | GET | `update_isp` |
| 2932 | `/api/get_isp_status` | GET | `get_isp` |
| 2944 | `/api/glance` | GET | `get_dashboard_glance` |
| 3128 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3144 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3267 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3496 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3542 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3610 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3621 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 3765 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 3873 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 3940 | `/api/alerts` | GET,POST | `handle_alerts` |
| 3950 | `/api/alerts/test` | POST | `test_alert` |
| 4030 | `/api/phone_speak` | POST | `phone_speak` |
| 4055 | `/api/list_sfx` | GET | `list_sfx` |
| 4071 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4113 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4144 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4154 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4165 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4313 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4371 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4379 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4395 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4429 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 4488 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 4519 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 4531 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 4593 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 4665 | `/launch/immich` | GET | `launch_immich_seamless` |
| 4669 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 4699 | `/api/camera/stream` | GET | `camera_stream` |
| 4703 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 4742 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 4800 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 4839 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 4845 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5305 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5320 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5353 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5405 | `/api/printers/status` | GET | `api_printers_status` |
| 5444 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5455 | `/api/printers/settings` | POST | `api_printers_settings` |
| 5481 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 5519 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 5751 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 78 `get_api()`
- 105 `cleanup_gpio()`
- 126 `add_cors_headers()`
- 150 `enforce_auth_session()`
- 163 `enforce_proxy_host_fallback()`
- 193 `load_inv_fan_settings()`
- 213 `save_inv_fan_settings()`
- 219 `monitor_inverter_fan()`
- 250 `trigger_inv_tuya_device()`
- 279 `load_fan_settings()`
- 310 `save_fan_settings()`
- 319 `monitor_fan()`
- 382 `get_nas_work_mode()`
- 391 `set_nas_work_mode()`
- 398 `get_cached_cpu_temp()`
- 405 `get_system_resources()`
- 436 `save_battery_settings()`
- 448 `load_battery_settings()`
- 465 `log_event()`
- 468 `start_charger()`
- 478 `stop_charger()`
- 484 `timer_thread()`
- 505 `wake_on_lan()`
- 521 `load_app_settings()`
- 530 `save_app_settings()`
- 1324 `get_hotspot_user_for_client()`
- 1378 `is_pldt_active()`
- 1593 `check_sync_log()`
- 1698 `_save_jw_settings()`
- 1710 `load_jw_config()`
- 1739 `jw_timer_thread()`
- 1760 `_jw_relay_on()`
- 1763 `_jw_mark_stopped()`
- 1772 `_jw_telemetry_fresh()`
- 1776 `_jw_apply_charge_control()`
- 1803 `_jw_periodic_charge_check()`
- 2081 `flush_solar_pending()`
- 2101 `solar_watchdog_thread()`
- 2115 `clean_pf_val()`
- 2123 `solar_polling_thread()`
- 2550 `load_cctv_mappings()`
- 2557 `save_cctv_mappings()`
- 2563 `execute_trickle_pulse()`
- 2657 `scan_for_power_meters()`
- 2690 `power_polling_thread()`
- 2989 `load_dito_settings()`
- 3002 `save_dito_settings()`
- 3011 `get_dito_yearly_file()`
- 3016 `load_dito_history()`
- 3026 `append_dito_hourly_delta()`
- 3050 `get_dito_hw_bytes()`
- 3085 `sync_dito_usage_delta()`
- 3114 `dito_hourly_sync_daemon()`
- 3204 `dito_reminder_thread()`
- 3376 `_normalize_mac()`
- 3379 `_is_globally_unique_mac()`
- 3385 `_classify_iot_vendor()`
- 3396 `_ros_time_to_seconds()`
- 3408 `_save_enroll_disk_state()`
- 3424 `_load_enroll_disk_state()`
- 3441 `_sync_mt_enroll_globals()`
- 3479 `_read_mt_enroll_globals()`
- 3901 `send_pushover_notification()`
- 3920 `load_alert_settings()`
- 3956 `say()`
- 4131 `load_eq_settings()`
- 4140 `save_eq_settings()`
- 4234 `run_fire_sequence()`
- 4285 `smoke_alarm_local_thread()`
- 4411 `load_boarder_vouchers()`
- 4421 `save_boarder_vouchers()`
- 4687 `gen_tapo_stream()`
- 4718 `is_ffmpeg_running()`
- 4736 `scheduled_timelapse_stop()`
- 4910 `save_printer_settings()`
- 4921 `_fmt_duration_hms()`
- 4930 `_fmt_est_finish()`
- 4939 `_trigger_tuya_poweroff()`
- 4952 `_elegoo_mqtt_worker()`
- 5145 `_printer_monitor_worker()`
- 5559 `_flush_ram_on_exit()`
- 5578 `_flush_jw_ram_on_exit()`
- 5587 `_sigterm_handler()`
- 5595 `_sync_jw_breaker_hardware_state()`
- 5625 `_seed_jw_from_log_and_start_watchdog()`
- 5684 `load_nas_lifepo4_shutdown()`
- 5703 `save_nas_lifepo4_shutdown()`
- 5708 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 476 thread `timer_thread`
- 574 thread `do_reboot`
- 702 thread `jw_timer_thread`
- 744 thread `jw_timer_thread`
- 1657 thread `do_exit`
- 1801 thread `jw_timer_thread`
- 1984 thread `jw_timer_thread`
- 2113 thread `solar_watchdog_thread`
- 2472 thread `solar_polling_thread`
- 2628 thread `execute_trickle_pulse`
- 2837 thread `power_polling_thread`
- 3126 thread `dito_hourly_sync_daemon`
- 3477 thread `_bg_ssh_sync`
- 4027 thread `run_tts`
- 4102 thread `run_sfx_player`
- 4212 thread `run_siren_sequence`
- 4307 thread `run_fire_sequence`
- 4368 thread `hybrid_verify_and_trigger`
- 5302 thread `_printer_monitor_worker`
- 5303 thread `_elegoo_mqtt_worker`
- 5676 thread `_jw_stale_watchdog`
- 5766 thread `monitor_fan`
- 5773 thread `monitor_fan`


## auth_sessions.py (94 lines)


## generate_daily_codes.py (100 lines)

**Other top-level functions**

- 34 `generate_code()`
- 37 `update_home_mikrotik_via_ssh()`
- 63 `push_to_redtop()`
- 74 `main()`


## hotspot_sync.py (357 lines)

**Other top-level functions**

- 64 `run_ssh_commands()`
- 95 `normalize_mac()`
- 99 `get_user_identity()`
- 106 `merge_user_records()`
- 122 `get_api()`
- 129 `stage_fetch()`
- 184 `stage_consolidate()`
- 244 `stage_provision()`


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


## sems_client.py (232 lines)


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


## spotify_idle.py (93 lines)

**Other top-level functions**

- 25 `_read()`
- 33 `_write()`
- 39 `arm()`
- 45 `check()`
- 82 `_loop()`
- 91 `start()`

**Background threads started**

- 92 thread `_loop`


## test_hk_gw.py (32 lines)


## test_sems.py (22 lines)


## test_sems_live.py (65 lines)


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


## tests/test_spotify_idle.py (58 lines)

**Other top-level functions**

- 12 `setup()`
- 23 `test_not_armed_does_nothing()`
- 29 `test_playing_keeps_it_on()`
- 36 `test_waits_until_timeout()`
- 43 `test_idle_pauses_then_switches_off_once()`
- 53 `test_zero_minutes_means_never()`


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


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `app.py` | 5777 |  |
| `auth_sessions.py` | 94 |  |
| `backup_to_nas.sh` | 49 |  |
| `generate_daily_codes.py` | 100 |  |
| `hotspot_sync.py` | 357 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 88 |  |
| `net_monitor.py` | 106 |  |
| `patch_goodwe.py` | 23 |  |
| `patch_worker.py` | 1 |  |
| `probe_endpoints.py` | 55 |  |
| `run_with_env.sh` | 7 |  |
| `sems_client.py` | 232 |  |
| `sniff.py` | 24 |  |
| `sniff_elegoo.py` | 23 |  |
| `spotify_controls.py` | 86 |  |
| `spotify_desktop.py` | 152 |  |
| `spotify_hub.py` | 255 |  |
| `spotify_idle.py` | 93 |  |
| `test_hk_gw.py` | 32 |  |
| `test_sems.py` | 22 |  |
| `test_sems_live.py` | 65 |  |
| `tuya_power.py` | 36 |  |
| `docker/get-docker.sh` | 817 |  |
| `docker/patch_pwa.py` | 84 |  |
| `py/make_backup.py` | 173 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 29 |  |
| `static/css/christmas.css` | 57 |  |
| `static/css/custom.css` | 64 |  |
| `static/css/home.css` | 305 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 82 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/theme.css` | 222 |  |
| `static/js/cctv-player.js` | 250 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/powerline.js` | 83 |  |
| `static/js/scripts.js` | 5700 |  |
| `static/js/spotify_hub.js` | 139 |  |
| `static/js/spotify_player.js` | 136 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2134 | RM OPi Control Panel |
| `tests/christmas.test.js` | 22 |  |
| `tests/test_spotify_controls.py` | 96 |  |
| `tests/test_spotify_hub.py` | 247 |  |
| `tests/test_spotify_idle.py` | 58 |  |
| `tests/test_spotify_wake.py` | 183 |  |


## templates/index.html (2134 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 127 | `member-panel-tab` |
| 388 | `relay-control-tab` |
| 397 | `james-watt-tab` |
| 524 | `solar-tab` |
| 657 | `alerts-tab` |
| 798 | `tts-tab` |
| 863 | `nas-tab` |
| 1034 | `cctv-tab` |
| 1063 | `printers-tab` |
| 1428 | `mikrotik-tab` |
| 1476 | `backup-tab` |
| 1485 | `unraid-tab` |
| 1502 | `settings-tab` |
| 1639 | `info-tab` |
| 1670 | `enroll-devices-tab` |
| 1745 | `wifi-codes-tab` |
| 1764 | `hotlines-tab` |

**Landmark comments**

- 27 <!-- PWA Settings -->
- 125 <!-- 1. MEMBER TAB -->
- 287 <!-- 2. SYSTEM RESOURCES TAB -->
- 291 <!-- 3. TUYA DEVICES TAB -->
- 304 <!-- 4. FAN SETTINGS TAB -->
- 307 <!-- 1. CPU FAN BOX -->
- 341 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 387 <!-- 5. MANUAL RELAY TAB -->
- 391 <!-- Empty container for JavaScript to populate safely -->
- 395 <!-- 6. JAMES WATT TAB -->
- 431 <!-- NEW: AUTO CHARGE SETTINGS -->
- 462 <!-- DISCHARGE CONTROL SECTION -->
- 522 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 561 <!-- Expanded 8-Card Detailed Telemetry -->
- 609 <!-- Chart Toggle Checkboxes -->
- 643 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 655 <!-- 8. ALERTS TAB -->
- 661 <!-- Alert Toggles -->
- 705 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 724 <!-- Added Column Header -->
- 729 <!-- Dynamic schedule rows load here -->
- 745 <!-- NEW LED STATUS INDICATOR -->
- 792 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 796 <!-- 10. SPEAKER TAB -->
- 806 <!-- Hidden Native HTML5 Audio Player Element -->
- 809 <!-- Dedicated TTS Tab Volume Control Slider -->
- 818 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 831 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 837 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 853 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 861 <!-- 11. NAS TAB -->
- 1032 <!-- 12. CCTV TAB -->
- 1062 <!-- 12.5 3D PRINTER CAM TAB -->
- 1076 <!-- Snapmaker U1 Card -->
- 1206 <!-- Elegoo Centauri Carbon 2 Card -->
- 1333 <!-- Recording Indicator Badge -->
- 1341 <!-- Live Stream Screen -->
- 1350 <!-- Action Controls with Auto-Stop Timer -->
- 1357 <!-- Live Timer Countdown Display -->
- 1363 <!-- Duration Inputs (Slicer + Offset) -->
- 1388 <!-- Saved Recordings & Timelapses Explorer -->
- 1424 <!-- 13. MIKROTIK TAB -->
- 1426 <!-- 13. MIKROTIK TAB -->
- 1431 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1441 <!-- Priority Scripts Box -->
- 1449 <!-- Other Scripts Box -->
- 1457 <!-- System Telemetry -->
- 1465 <!-- Backups Section -->
- 1474 <!-- 14. BACKUP TAB -->
- 1483 <!-- 15. UNRAID TAB -->
- 1500 <!-- 16. SETTINGS TAB -->
- 1538 <!-- Spotify on the Nest Hub -->
- 1579 <!-- DITO Mobile Data Budget Config -->
- 1637 <!-- 17. ENERGY MONITOR TAB -->
- 1668 <!-- 18. ENROLL DEVICE TAB -->
- 1695 <!-- Primary Detected New IoT Devices Table -->
- 1715 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 1744 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 1763 <!-- 20. EMERGENCY HOTLINES TAB -->
- 1814 <!-- VIEW 2: In-Page Detail View -->
- 1864 <!-- QR Code & Link Modal -->
- 1872 <!-- QR Code Container -->
- 1875 <!-- Action Buttons Row -->
- 1896 <!-- Clean App Setup Guide Modal -->
- 1906 <!-- Immich Setup Card -->
- 1928 <!-- Jellyfin Setup Card -->
- 1954 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 1965 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 1845 modal `safety-modal`
- 1849 modal `modal-filename`
- 1865 modal `qr-modal`
- 1890 modal `modal-toast-msg`
- 1897 modal `instructions-modal`
- 1910 modal `modal-immich-store`
- 1932 modal `modal-jellyfin-store`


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
- 242 `kick()`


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


## static/js/powerline.js (83 lines)

**Functions**

- 7 `syncLine()`
- 17 `tickClock()`
- 27 `num()`
- 34 `syncLine1()`
- 68 `syncPower()`


## static/js/scripts.js (5700 lines)

**Sections**

- 29 section: 1. AUTHENTICATION
- 31 section: List of all tabs in your system
- 183 section: 2. TABS LOGIC
- 224 section: 3. SYSTEM RESOURCES
- 274 section: 4. FAN SETTINGS
- 421 section: 5. TUYA DEVICES
- 485 section: 6. RESTART
- 516 section: 7. RELAY CONTROL
- 551 section: 8. NAS CONTROL & HEALTH
- 754 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 927 section: 10. BATTERY TIMERS
- 968 section: 11. BACKUP MONITORING
- 1049 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1073 section: 13. UNRAID SCRIPTS
- 1132 section: 14. HDD SPIN STATUS LOGIC
- 1201 section: 15. JAMES WATT / BMS
- 1673 section: 17. CONSOLIDATED MASTER INIT
- 1676 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 1959 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2090 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2178 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 2811 section: UNIFIED GLANCE TELEMETRY WORKER
- 3269 section: 20. GOODWE SOLAR GRAPH
- 3912 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4140 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 4609 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 4753 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 4929 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5214 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5494 section: URL Hash Tab Router & Refresh Persistence
- 5517 section: James Watt Ideal Diode Discharge Control
- 5636 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

**Functions**

- 2 `getLocalLANIP()`
- 62 `logout()`
- 93 `populateSettingsMenu()`
- 122 `saveAppSettings()`
- 176 `showControlPanel()`
- 185 `showTab()`
- 226 `refreshSystemResources()`
- 239 `setTxt()`
- 265 `formatBytes()`
- 276 `loadFanSettings()`
- 289 `setCpuFanLed()`
- 297 `populateFanSettings()`
- 328 `fetchCpuTemp()`
- 357 `loadInvFanSettings()`
- 423 `runWizard()`
- 437 `loadDevices()`
- 475 `sendTuyaCommand()`
- 488 `restartOrangePi()`
- 495 `restartFlaskServer()`
- 518 `toggleRelay()`
- 531 `updateRelayIndicators()`
- 553 `sendNasCommand()`
- 582 `confirmNasAction()`
- 588 `updateNasStatus()`
- 632 `toggleSafetyMode()`
- 649 `updateServiceHealth()`
- 702 `toggleWorkMode()`
- 733 `fetchWorkModeStatus()`
- 762 `toggleMikrotikRouter()`
- 783 `updateMTInfo()`
- 795 `loadMikroTikScripts()`
- 842 `runMikroTikScript()`
- 862 `loadBackups()`
- 882 `openUploadModal()`
- 906 `closeModal()`
- 911 `executeUpload()`
- 929 `saveTime()`
- 937 `updateBattery()`
- 970 `updateBackupStatus()`
- 1051 `triggerManualBackup()`
- 1075 `loadUnraidScripts()`
- 1103 `runUnraidScript()`
- 1134 `updateDiskStatus()`
- 1168 `wakeDisk()`
- 1189 `setDiskWakingUI()`
- 1207 `getChartConfig()`
- 1258 `loadBMSGraph()`
- 1295 `switchJwUi()`
- 1301 `saveJwConfig()`
- 1349 `jwAction()`
- 1357 `pollJw()`
- 1413 `sendTTS()`
- 1447 `adjustTtsTabVolume()`
- 1463 `dispatchTtsAnnouncement()`
- 1473 `toggleSfxOutputRoute()`
- 1503 `loadDynamicSoundboardButtons()`
- 1525 `renderSoundboardGrid()`
- 1552 `sendPhoneTTS()`
- 1613 `triggerSoundEffect()`
- 1658 `stopAllActiveAudio()`
- 1752 `initDashboardUI()`
- 1839 `runDashboardInitialization()`
- 1964 `loadDashWifiCodes()`
- 1987 `copyDashCode()`
- 2026 `copyModalLinkOnly()`
- 2036 `legacyCopyFallback()`
- 2050 `triggerWebShare()`
- 2063 `showModalToast()`
- 2078 `closeQrModal()`
- 2092 `saveNetworkConfig()`
- 2112 `loadNetworkSettings()`
- 2133 `populateTuyaSelector()`
- 2183 `addCctvMappingRow()`
- 2228 `prebuildTuyaDropdownCache()`
- 2329 `fireCctvOverlayAction()`
- 2440 `renderMemberTuyaGrid()`
- 2464 `toggleMemberTuya()`
- 2475 `launchApp()`
- 2517 `rescanPowerMeters()`
- 2527 `pollPowerData()`
- 2589 `loadPowerGraph()`
- 2701 `updatePldtIcmp()`
- 2739 `updateDitoTelemetry()`
- 2771 `loadDitoSettings()`
- 2786 `updateIspStatus()`
- 2813 `updateDashboardGlance()`
- 2881 `loadHotspotProfileStatus()`
- 2922 `toggleHotspotProfile()`
- 2949 `setEnrollButtonsUi()`
- 2969 `updateEnrollTimerDisplay()`
- 2984 `startLocalEnrollCountdown()`
- 2996 `stopLocalEnrollCountdown()`
- 3004 `toggleFilteredDevicesDrawer()`
- 3024 `syncEnrollmentStateFromRouter()`
- 3051 `startHotspotEnrollScan()`
- 3090 `stopHotspotEnrollScan()`
- 3118 `renderEnrollRow()`
- 3158 `pollHotspotEnrollCandidates()`
- 3206 `confirmHotspotEnroll()`
- 3275 `solarTimeTick()`
- 3280 `loadSolarGraph()`
- 3406 `toggleSolarDataset()`
- 3414 `applySolarPayloadToUI()`
- 3417 `setTxt()`
- 3498 `updateSolarDashboard()`
- 3504 `setTxt()`
- 3590 `updateSolarLiveCards()`
- 3594 `loadAlertSettings()`
- 3629 `saveAlertSettings()`
- 3667 `testAlertAudio()`
- 3674 `addMuteScheduleRow()`
- 3708 `sendPtzCmd()`
- 3718 `initRelayGrid()`
- 3739 `loadAutomatedCctvGrid()`
- 3770 `renderCctvFrames()`
- 3856 `launchICSeeApp()`
- 3894 `toggleCctvStreamQuality()`
- 3916 `destroyAllCctvStreams()`
- 3940 `parkCctvStreams()`
- 3946 `closeCctvModal()`
- 3954 `openCctvConsoleWithTimeout()`
- 3989 `setLoginState()`
- 4001 `handleGoogleAuthResponse()`
- 4052 `loadEarthquakeSettings()`
- 4078 `saveEarthquakeSettings()`
- 4095 `stopEarthquakeAlarm()`
- 4102 `testEarthquakeTrigger()`
- 4108 `testFireTrigger()`
- 4118 `pollEmergencyStatus()`
- 4378 `showHotlineDetails()`
- 4454 `backToHotlineCategories()`
- 4462 `confirmDial()`
- 4468 `triggerMenuNudge()`
- 4476 `setupMenuNudgeCancellation()`
- 4482 `killAnimation()`
- 4497 `setupSwipeTabNavigation()`
- 4507 `navigateTabs()`
- 4611 `copyModalUrl()`
- 4613 `finish()`
- 4630 `updateInstructionsButtonState()`
- 4641 `openInstructionsModal()`
- 4667 `closeInstructionsModal()`
- 4673 `submitTvQuickConnect()`
- 4712 `initSwipeHint()`
- 4734 `dismissSwipeHint()`
- 4758 `initCam3dTab()`
- 4783 `teardownCam3dTab()`
- 4796 `checkCam3dStatus()`
- 4843 `triggerCam3dTimelapse()`
- 4873 `renderVideoList()`
- 4899 `toggleSelectAllVideos()`
- 4903 `deleteSelectedVideos()`
- 4933 `initPrinterTelemetry()`
- 4940 `fetchPrinterStatus()`
- 5075 `togglePrinterMonitoring()`
- 5089 `powerOffPrinter()`
- 5118 `powerOnPrinter()`
- 5157 `savePrinterRule()`
- 5216 `populatePrinterDropdownsFromCctvCache()`
- 5251 `fetchPrinterStatus()`
- 5420 `savePrinterRule()`
- 5496 `initHashTabRouter()`
- 5519 `updateJwDischargeBadge()`
- 5531 `initJwDischargeUI()`
- 5553 `saveJwDischargeConfig()`
- 5563 `jwDischargeAction()`
- 5597 `changeCctvStreamMode()`
- 5607 `forceAutoplayCctvIframe()`
- 5611 `kickVideo()`
- 5640 `togglePrinterCamera()`
- 5663 `pullFrame()`
- 5692 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`, `fetchPrinterStatus`, `savePrinterRule`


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

