# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (6309 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 48-118 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 120-427 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 429-585 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 587-1141 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1143-1308 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1310-1835 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1837-2718 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2720-2920 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 2922-3136 | 9. POWER MONITORING GLOBALS |
| 3138-3217 | 10. OTHERS |
| 3219-3254 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3256-4651 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4653-4744 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4746-4905 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 4907-4919 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 4921-4935 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 4937-5057 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5059-5103 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5105-5199 | 14. JELLYFIN/immich login |
| 5201-5386 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5388-6004 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6006-6309 | 3D PRINTERS SAFETY RULES API |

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
| 1052 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1058 | `/api/spotify/control` | POST | `spotify_control` |
| 1071 | `/api/spotify/now` | GET | `spotify_now` |
| 1080 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1104 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1111 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1121 | `/spotify/login` | GET | `spotify_login` |
| 1130 | `/spotify/callback` | GET | `spotify_callback` |
| 1151 | `/nas/control` | POST | `nas_control` |
| 1177 | `/nas/health` | GET | `nas_health_check` |
| 1203 | `/nas_status` | GET | `nas_status` |
| 1212 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1243 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1262 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1291 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1297 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1304 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1313 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1358 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1468 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1480 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1588 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1614 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1642 | `/mikrotik_backups` | GET | `list_backups` |
| 1655 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1659 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1738 | `/rclone_status` | GET | `get_rclone_status` |
| 1750 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1763 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1774 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1782 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1798 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1818 | `/restart_flask` | POST | `restart_flask` |
| 1985 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 1992 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2007 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2086 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2116 | `/bms/history` | GET | `get_bms_history` |
| 2145 | `/jw/control` | POST | `jw_control` |
| 2165 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2197 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2211 | `/static/<path:filename>` | GET | `custom_static` |
| 2649 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2655 | `/solar/live` | GET | `get_solar_live_data` |
| 2659 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2757 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2795 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2811 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2859 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 2868 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 2880 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 2890 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 2910 | `/api/speak` | POST | `manual_speak` |
| 3117 | `/power/live` | GET | `power_live` |
| 3121 | `/power/rescan` | POST | `power_rescan` |
| 3126 | `/power/graph` | GET | `power_graph` |
| 3147 | `/api/isp_status` | GET | `update_isp` |
| 3209 | `/api/get_isp_status` | GET | `get_isp` |
| 3221 | `/api/glance` | GET | `get_dashboard_glance` |
| 3406 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3423 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3550 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3783 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3829 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 3897 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 3908 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4052 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4160 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4387 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4409 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4422 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4442 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4467 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4474 | `/api/alerts/test` | POST | `test_alert` |
| 4557 | `/api/phone_speak` | POST | `phone_speak` |
| 4585 | `/api/list_sfx` | GET | `list_sfx` |
| 4601 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4643 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4674 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4684 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4695 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4843 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 4901 | `/api/emergency_status` | GET | `get_emergency_status` |
| 4909 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 4925 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 4959 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5018 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5049 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5061 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5120 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5192 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5196 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5226 | `/api/camera/stream` | GET | `camera_stream` |
| 5230 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5269 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5327 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5366 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5372 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5832 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 5847 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 5880 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 5932 | `/api/printers/status` | GET | `api_printers_status` |
| 5971 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 5982 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6008 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6046 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 6278 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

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
- 1399 `get_hotspot_user_for_client()`
- 1453 `is_pldt_active()`
- 1682 `_legacy_sync_blocked()`
- 1692 `_scripts_needing_missing_mount()`
- 1715 `check_sync_log()`
- 1873 `_save_jw_settings()`
- 1885 `load_jw_config()`
- 1914 `jw_timer_thread()`
- 1935 `_jw_relay_on()`
- 1938 `_jw_mark_stopped()`
- 1947 `_jw_telemetry_fresh()`
- 1951 `_jw_apply_charge_control()`
- 1978 `_jw_periodic_charge_check()`
- 2256 `flush_solar_pending()`
- 2276 `solar_watchdog_thread()`
- 2290 `clean_pf_val()`
- 2298 `solar_polling_thread()`
- 2725 `load_cctv_mappings()`
- 2732 `save_cctv_mappings()`
- 2738 `execute_trickle_pulse()`
- 2837 `prewarm_cctv_tts_phrases()`
- 2844 `get_cctv_alarm_manager()`
- 2934 `scan_for_power_meters()`
- 2967 `power_polling_thread()`
- 3267 `load_dito_settings()`
- 3280 `save_dito_settings()`
- 3289 `get_dito_yearly_file()`
- 3294 `load_dito_history()`
- 3304 `append_dito_hourly_delta()`
- 3328 `get_dito_hw_bytes()`
- 3363 `sync_dito_usage_delta()`
- 3392 `dito_hourly_sync_daemon()`
- 3487 `dito_reminder_thread()`
- 3663 `_normalize_mac()`
- 3666 `_is_globally_unique_mac()`
- 3672 `_classify_iot_vendor()`
- 3683 `_ros_time_to_seconds()`
- 3695 `_save_enroll_disk_state()`
- 3711 `_load_enroll_disk_state()`
- 3728 `_sync_mt_enroll_globals()`
- 3766 `_read_mt_enroll_globals()`
- 4188 `_is_env_configured()`
- 4192 `send_pushover_notification()`
- 4213 `send_cctv_pushover()`
- 4216 `get_cctv_telegram_config()`
- 4221 `get_cctv_channel_status()`
- 4231 `fetch_cctv_snapshot()`
- 4279 `_tg_extract_migrated_id()`
- 4284 `send_telegram_notification()`
- 4359 `load_alert_settings()`
- 4480 `say()`
- 4661 `load_eq_settings()`
- 4670 `save_eq_settings()`
- 4764 `run_fire_sequence()`
- 4815 `smoke_alarm_local_thread()`
- 4941 `load_boarder_vouchers()`
- 4951 `save_boarder_vouchers()`
- 5214 `gen_tapo_stream()`
- 5245 `is_ffmpeg_running()`
- 5263 `scheduled_timelapse_stop()`
- 5437 `save_printer_settings()`
- 5448 `_fmt_duration_hms()`
- 5457 `_fmt_est_finish()`
- 5466 `_trigger_tuya_poweroff()`
- 5479 `_elegoo_mqtt_worker()`
- 5672 `_printer_monitor_worker()`
- 6086 `_flush_ram_on_exit()`
- 6105 `_flush_jw_ram_on_exit()`
- 6114 `_sigterm_handler()`
- 6122 `_sync_jw_breaker_hardware_state()`
- 6152 `_seed_jw_from_log_and_start_watchdog()`
- 6211 `load_nas_lifepo4_shutdown()`
- 6230 `save_nas_lifepo4_shutdown()`
- 6235 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 528 thread `timer_thread`
- 626 thread `do_reboot`
- 754 thread `jw_timer_thread`
- 796 thread `jw_timer_thread`
- 1832 thread `do_exit`
- 1976 thread `jw_timer_thread`
- 2159 thread `jw_timer_thread`
- 2288 thread `solar_watchdog_thread`
- 2647 thread `solar_polling_thread`
- 2825 thread `execute_trickle_pulse`
- 3114 thread `power_polling_thread`
- 3404 thread `dito_hourly_sync_daemon`
- 3764 thread `_bg_ssh_sync`
- 4554 thread `run_tts`
- 4632 thread `run_sfx_player`
- 4742 thread `run_siren_sequence`
- 4837 thread `run_fire_sequence`
- 4898 thread `hybrid_verify_and_trigger`
- 5829 thread `_printer_monitor_worker`
- 5830 thread `_elegoo_mqtt_worker`
- 6203 thread `_jw_stale_watchdog`
- 6293 thread `monitor_fan`
- 6305 thread `monitor_fan`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## cctv_alarm.py (557 lines)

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
- 534 `status_for_role()`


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


## tests/test_cctv_alarm.py (343 lines)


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


## tests/test_tts_engine.py (143 lines)


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `app.py` | 6309 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 557 |  |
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
| `spotify_controls.py` | 93 |  |
| `spotify_desktop.py` | 152 |  |
| `spotify_hub.py` | 327 |  |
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
| `static/css/custom.css` | 265 |  |
| `static/css/home.css` | 402 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 81 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/theme.css` | 292 |  |
| `static/js/cctv-mse.js` | 284 |  |
| `static/js/cctv-player.js` | 374 |  |
| `static/js/cctv_alarm.js` | 438 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/powerline.js` | 132 |  |
| `static/js/scripts.js` | 6180 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2407 | RM OPi Control Panel |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/test_cctv_alarm.py` | 343 |  |
| `tests/test_spotify_controls.py` | 116 |  |
| `tests/test_spotify_hub.py` | 314 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 143 |  |


## templates/index.html (2407 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 130 | `member-panel-tab` |
| 405 | `relay-control-tab` |
| 417 | `james-watt-tab` |
| 544 | `solar-tab` |
| 677 | `alerts-tab` |
| 855 | `tts-tab` |
| 1014 | `nas-tab` |
| 1206 | `cctv-tab` |
| 1315 | `printers-tab` |
| 1680 | `mikrotik-tab` |
| 1729 | `backup-tab` |
| 1739 | `unraid-tab` |
| 1756 | `settings-tab` |
| 1909 | `info-tab` |
| 1940 | `enroll-devices-tab` |
| 2015 | `wifi-codes-tab` |
| 2034 | `hotlines-tab` |

**Landmark comments**

- 28 <!-- PWA Settings -->
- 128 <!-- 1. MEMBER TAB -->
- 304 <!-- 2. SYSTEM RESOURCES TAB -->
- 308 <!-- 3. TUYA DEVICES TAB -->
- 321 <!-- 4. FAN SETTINGS TAB -->
- 324 <!-- 1. CPU FAN BOX -->
- 358 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 404 <!-- 5. MANUAL RELAY TAB -->
- 411 <!-- Empty container for JavaScript to populate safely -->
- 415 <!-- 6. JAMES WATT TAB -->
- 451 <!-- NEW: AUTO CHARGE SETTINGS -->
- 482 <!-- DISCHARGE CONTROL SECTION -->
- 542 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 581 <!-- Expanded 8-Card Detailed Telemetry -->
- 629 <!-- Chart Toggle Chips -->
- 663 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 675 <!-- 8. ALERTS TAB -->
- 681 <!-- Alert Toggles -->
- 762 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 781 <!-- Added Column Header -->
- 786 <!-- Dynamic schedule rows load here -->
- 802 <!-- NEW LED STATUS INDICATOR -->
- 849 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 853 <!-- 10. SPEAKER TAB -->
- 863 <!-- Hidden Native HTML5 Audio Player Element -->
- 866 <!-- Voice Selector (Multilingual English/Taglish + Filipino) -->
- 898 <!-- Dedicated TTS Tab Volume Control Slider -->
- 907 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 920 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 936 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 942 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 958 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 966 <!-- ADD SAVED PHRASE MODAL -->
- 1012 <!-- 11. NAS TAB -->
- 1038 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1204 <!-- 12. CCTV TAB -->
- 1314 <!-- 12.5 3D PRINTER CAM TAB -->
- 1328 <!-- Snapmaker U1 Card -->
- 1458 <!-- Elegoo Centauri Carbon 2 Card -->
- 1585 <!-- Recording Indicator Badge -->
- 1593 <!-- Live Stream Screen -->
- 1602 <!-- Action Controls with Auto-Stop Timer -->
- 1609 <!-- Live Timer Countdown Display -->
- 1615 <!-- Duration Inputs (Slicer + Offset) -->
- 1640 <!-- Saved Recordings & Timelapses Explorer -->
- 1676 <!-- 13. MIKROTIK TAB -->
- 1678 <!-- 13. MIKROTIK TAB -->
- 1683 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1693 <!-- Priority Scripts Box -->
- 1701 <!-- Other Scripts Box -->
- 1709 <!-- System Telemetry -->
- 1717 <!-- Backups Section -->
- 1726 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1737 <!-- 15. UNRAID TAB -->
- 1754 <!-- 16. SETTINGS TAB -->
- 1792 <!-- Spotify on the Nest Hub -->
- 1849 <!-- DITO Mobile Data Budget Config -->
- 1907 <!-- 17. ENERGY MONITOR TAB -->
- 1938 <!-- 18. ENROLL DEVICE TAB -->
- 1965 <!-- Primary Detected New IoT Devices Table -->
- 1985 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2014 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2033 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2084 <!-- VIEW 2: In-Page Detail View -->
- 2134 <!-- QR Code & Link Modal -->
- 2142 <!-- QR Code Container -->
- 2145 <!-- Action Buttons Row -->
- 2166 <!-- Clean App Setup Guide Modal -->
- 2176 <!-- Immich Setup Card -->
- 2198 <!-- Jellyfin Setup Card -->
- 2224 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2235 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 967 modal `tts-phrase-modal`
- 2115 modal `safety-modal`
- 2119 modal `modal-filename`
- 2135 modal `qr-modal`
- 2160 modal `modal-toast-msg`
- 2167 modal `instructions-modal`
- 2180 modal `modal-immich-store`
- 2202 modal `modal-jellyfin-store`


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


## static/js/cctv-player.js (374 lines)

**Functions**

- 15 `now()`
- 16 `cctvOpen()`
- 20 `useNative()`
- 22 `buildOverlay()`
- 35 `prepVideo()`
- 49 `armGestureUnlock()`
- 52 `unlock()`
- 64 `show()`
- 80 `hide()`
- 86 `progress()`
- 95 `teardown()`
- 118 `startHls()`
- 127 `kick()`
- 142 `attachNow()`
- 191 `start()`
- 237 `retry()`
- 251 `bindVideo()`
- 283 `tick()`
- 314 `destroyTile()`
- 322 `pauseTile()`
- 334 `pauseAll()`
- 338 `pauseExcept()`
- 342 `resumeAll()`
- 358 `resumeGrid()`


## static/js/cctv_alarm.js (438 lines)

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
- 122 `isAdminUser()`
- 128 `syncAdminVisibility()`
- 151 `renderBar()`
- 187 `renderForm()`
- 264 `renderEvents()`
- 283 `apiJson()`
- 296 `fetchStatus()`
- 309 `setCctvAlarmMode()`
- 323 `saveCctvAlarmConfig()`
- 372 `testCctvAlarmChannel()`
- 390 `toggleCctvAlarmDrawer()`
- 403 `startCctvAlarmPolling()`
- 415 `stopCctvAlarmPolling()`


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


## static/js/scripts.js (6180 lines)

**Sections**

- 29 section: 1. AUTHENTICATION
- 31 section: List of all tabs in your system
- 183 section: 2. TABS LOGIC
- 224 section: 3. SYSTEM RESOURCES & VISIBILITY HELPERS
- 306 section: 4. FAN SETTINGS
- 454 section: 5. TUYA DEVICES
- 518 section: 6. RESTART
- 549 section: 7. RELAY CONTROL
- 613 section: 8. NAS CONTROL & HEALTH
- 820 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 993 section: 10. BATTERY TIMERS
- 1034 section: 11. BACKUP MONITORING
- 1116 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1140 section: 13. UNRAID SCRIPTS
- 1205 section: 14. HDD SPIN STATUS LOGIC
- 1273 section: 15. JAMES WATT / BMS
- 2087 section: 17. CONSOLIDATED MASTER INIT
- 2090 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2445 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2578 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2666 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3386 section: UNIFIED GLANCE TELEMETRY WORKER
- 3865 section: 20. GOODWE SOLAR GRAPH
- 4563 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4809 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5279 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 5423 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5600 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5695 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5974 section: URL Hash Tab Router & Refresh Persistence
- 5995 section: James Watt Ideal Diode Discharge Control
- 6116 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 259 `refreshSystemResources()`
- 272 `setTxt()`
- 297 `formatBytes()`
- 308 `loadFanSettings()`
- 321 `setCpuFanLed()`
- 329 `populateFanSettings()`
- 360 `fetchCpuTemp()`
- 390 `loadInvFanSettings()`
- 456 `runWizard()`
- 470 `loadDevices()`
- 508 `sendTuyaCommand()`
- 521 `restartOrangePi()`
- 528 `restartFlaskServer()`
- 551 `toggleRelay()`
- 564 `updateRelayIndicators()`
- 615 `sendNasCommand()`
- 644 `confirmNasAction()`
- 650 `updateNasStatus()`
- 696 `toggleSafetyMode()`
- 713 `updateServiceHealth()`
- 768 `toggleWorkMode()`
- 799 `fetchWorkModeStatus()`
- 828 `toggleMikrotikRouter()`
- 849 `updateMTInfo()`
- 861 `loadMikroTikScripts()`
- 908 `runMikroTikScript()`
- 928 `loadBackups()`
- 948 `openUploadModal()`
- 972 `closeModal()`
- 977 `executeUpload()`
- 995 `saveTime()`
- 1003 `updateBattery()`
- 1036 `updateBackupStatus()`
- 1118 `triggerManualBackup()`
- 1142 `loadUnraidScripts()`
- 1176 `runUnraidScript()`
- 1207 `updateDiskStatus()`
- 1240 `wakeDisk()`
- 1261 `setDiskWakingUI()`
- 1279 `getChartConfig()`
- 1330 `loadBMSGraph()`
- 1369 `switchJwUi()`
- 1375 `saveJwConfig()`
- 1423 `jwAction()`
- 1431 `pollJw()`
- 1487 `sendTTS()`
- 1525 `parseRateNum()`
- 1531 `formatRateParam()`
- 1536 `updateRateLabel()`
- 1545 `syncRateSliders()`
- 1559 `changeTtsRate()`
- 1568 `syncVoiceDropdowns()`
- 1579 `changeTtsVoice()`
- 1588 `saveVoiceSetting()`
- 1624 `loadAlertCacheStatus()`
- 1647 `cacheAlertPhrasesNow()`
- 1690 `loadSavedTtsPhrases()`
- 1699 `renderSavedTtsPhrases()`
- 1743 `openAddPhraseModal()`
- 1762 `closeAddPhraseModal()`
- 1767 `saveNewTtsPhrase()`
- 1805 `playSavedTtsPhrase()`
- 1849 `deleteSavedTtsPhrase()`
- 1857 `adjustTtsTabVolume()`
- 1873 `dispatchTtsAnnouncement()`
- 1883 `toggleSfxOutputRoute()`
- 1913 `loadDynamicSoundboardButtons()`
- 1935 `renderSoundboardGrid()`
- 1962 `sendPhoneTTS()`
- 2027 `triggerSoundEffect()`
- 2072 `stopAllActiveAudio()`
- 2092 `_parseHashAndCam()`
- 2105 `getRequestedHashTab()`
- 2197 `initDashboardUI()`
- 2305 `runDashboardInitialization()`
- 2314 `scheduleIdlePrefetch()`
- 2315 `runPrefetch()`
- 2450 `loadDashWifiCodes()`
- 2472 `copyDashCode()`
- 2514 `copyModalLinkOnly()`
- 2524 `legacyCopyFallback()`
- 2538 `triggerWebShare()`
- 2551 `showModalToast()`
- 2566 `closeQrModal()`
- 2580 `saveNetworkConfig()`
- 2600 `loadNetworkSettings()`
- 2621 `populateTuyaSelector()`
- 2671 `addCctvMappingRow()`
- 2716 `prebuildTuyaDropdownCache()`
- 2817 `fireCctvOverlayAction()`
- 2829 `hydrateCctvOverlayButtons()`
- 2853 `fetchCctvMappings()`
- 2854 `hydrateCctvOnly()`
- 2942 `enterFullscreen()`
- 3010 `renderMemberTuyaGrid()`
- 3034 `toggleMemberTuya()`
- 3045 `launchApp()`
- 3087 `rescanPowerMeters()`
- 3097 `pollPowerData()`
- 3159 `loadPowerGraph()`
- 3276 `updatePldtIcmp()`
- 3314 `updateDitoTelemetry()`
- 3346 `loadDitoSettings()`
- 3361 `updateIspStatus()`
- 3388 `updateDashboardGlance()`
- 3472 `loadHotspotProfileStatus()`
- 3518 `toggleHotspotProfile()`
- 3545 `setEnrollButtonsUi()`
- 3565 `updateEnrollTimerDisplay()`
- 3580 `startLocalEnrollCountdown()`
- 3592 `stopLocalEnrollCountdown()`
- 3600 `toggleFilteredDevicesDrawer()`
- 3620 `syncEnrollmentStateFromRouter()`
- 3647 `startHotspotEnrollScan()`
- 3686 `stopHotspotEnrollScan()`
- 3714 `renderEnrollRow()`
- 3754 `pollHotspotEnrollCandidates()`
- 3802 `confirmHotspotEnroll()`
- 3871 `solarTimeTick()`
- 3876 `loadSolarGraph()`
- 4005 `toggleSolarDataset()`
- 4013 `applySolarPayloadToUI()`
- 4016 `setTxt()`
- 4090 `setSolarStatusBadges()`
- 4125 `updateSolarDashboard()`
- 4131 `setTxt()`
- 4213 `updateSolarLiveCards()`
- 4217 `loadAlertSettings()`
- 4263 `saveAlertSettings()`
- 4305 `testAlertAudio()`
- 4312 `addMuteScheduleRow()`
- 4346 `sendPtzCmd()`
- 4356 `initRelayGrid()`
- 4360 `renderRow()`
- 4390 `loadAutomatedCctvGrid()`
- 4421 `renderCctvFrames()`
- 4507 `launchICSeeApp()`
- 4545 `toggleCctvStreamQuality()`
- 4567 `destroyAllCctvStreams()`
- 4595 `parkCctvStreams()`
- 4601 `closeCctvModal()`
- 4614 `openCctvConsoleWithTimeout()`
- 4659 `setLoginState()`
- 4671 `handleGoogleAuthResponse()`
- 4722 `loadEarthquakeSettings()`
- 4748 `saveEarthquakeSettings()`
- 4765 `stopEarthquakeAlarm()`
- 4772 `testEarthquakeTrigger()`
- 4778 `testFireTrigger()`
- 4788 `pollEmergencyStatus()`
- 5047 `showHotlineDetails()`
- 5123 `backToHotlineCategories()`
- 5131 `confirmDial()`
- 5137 `triggerMenuNudge()`
- 5145 `setupMenuNudgeCancellation()`
- 5151 `killAnimation()`
- 5166 `setupSwipeTabNavigation()`
- 5176 `navigateTabs()`
- 5281 `copyModalUrl()`
- 5283 `finish()`
- 5300 `updateInstructionsButtonState()`
- 5311 `openInstructionsModal()`
- 5337 `closeInstructionsModal()`
- 5343 `submitTvQuickConnect()`
- 5382 `initSwipeHint()`
- 5404 `dismissSwipeHint()`
- 5428 `initCam3dTab()`
- 5453 `teardownCam3dTab()`
- 5466 `checkCam3dStatus()`
- 5514 `triggerCam3dTimelapse()`
- 5544 `renderVideoList()`
- 5570 `toggleSelectAllVideos()`
- 5574 `deleteSelectedVideos()`
- 5604 `initPrinterTelemetry()`
- 5611 `togglePrinterMonitoring()`
- 5625 `powerOffPrinter()`
- 5654 `powerOnPrinter()`
- 5697 `populatePrinterDropdownsFromCctvCache()`
- 5732 `fetchPrinterStatus()`
- 5900 `savePrinterRule()`
- 5976 `initHashTabRouter()`
- 5997 `updateJwDischargeBadge()`
- 6009 `initJwDischargeUI()`
- 6031 `saveJwDischargeConfig()`
- 6041 `jwDischargeAction()`
- 6077 `changeCctvStreamMode()`
- 6087 `forceAutoplayCctvIframe()`
- 6091 `kickVideo()`
- 6120 `togglePrinterCamera()`
- 6143 `pullFrame()`
- 6172 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`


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


## tests/cctv_mse.test.js (49 lines)


## tests/christmas.test.js (22 lines)

