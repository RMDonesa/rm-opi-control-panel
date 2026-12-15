# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## access_control.py (256 lines)

**Other top-level functions**

- 128 `level_for()`
- 135 `same_origin()`
- 146 `_token_ok()`
- 156 `_grace_group()`
- 164 `_home_page_origin()`
- 176 `_log_grace()`
- 184 `_deny()`
- 188 `_check_device()`
- 209 `check_access()`
- 229 `add_security_headers()`
- 253 `init_app()`


## app.py (6586 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 57-127 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 129-489 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 491-647 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 649-1214 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1216-1387 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1389-1914 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1916-2854 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2856-3092 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3094-3309 | 9. POWER MONITORING GLOBALS |
| 3311-3397 | 10. OTHERS |
| 3399-3434 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3436-4865 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4867-4962 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4964-5129 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5131-5143 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5145-5159 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5161-5283 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5285-5329 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5331-5428 | 14. JELLYFIN/immich login |
| 5430-5615 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5617-6280 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6282-6586 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 652 | `/` | GET | `home` |
| 661 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 670 | `/restart` | POST | `restart` |
| 693 | `/system_resources` | GET | `system_resources` |
| 703 | `/load_devices` | GET | `load_devices` |
| 712 | `/run_wizard` | POST | `run_wizard` |
| 731 | `/send_tuya_command` | POST | `send_tuya_command` |
| 751 | `/command` | GET,POST | `handle_command` |
| 806 | `/toggle_relay` | POST | `relay_control` |
| 839 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 849 | `/control_relay` | POST | `control_relay` |
| 890 | `/relay_status` | GET | `relay_status` |
| 901 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 908 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 915 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 927 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 936 | `/get_fan_settings` | GET | `get_fan_settings` |
| 952 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 959 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 968 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 999 | `/battery_settings` | GET | `get_all_battery_settings` |
| 1003 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1016 | `/login` | POST | `google_oauth_login` |
| 1059 | `/logout` | POST | `backend_logout` |
| 1081 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1106 | `/api/spotify/play` | POST | `spotify_play` |
| 1125 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1131 | `/api/spotify/control` | POST | `spotify_control` |
| 1144 | `/api/spotify/now` | GET | `spotify_now` |
| 1153 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1177 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1184 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1194 | `/spotify/login` | GET | `spotify_login` |
| 1203 | `/spotify/callback` | GET | `spotify_callback` |
| 1224 | `/nas/control` | POST | `nas_control` |
| 1250 | `/nas/health` | GET | `nas_health_check` |
| 1276 | `/nas_status` | GET | `nas_status` |
| 1285 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1316 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1335 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1364 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1370 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1377 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1392 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1437 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1547 | `/api/stamp_lan_ip` | POST | `api_stamp_lan_ip` |
| 1559 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1667 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1693 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1721 | `/mikrotik_backups` | GET | `list_backups` |
| 1734 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1738 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1817 | `/rclone_status` | GET | `get_rclone_status` |
| 1829 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1842 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1853 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1861 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1877 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1897 | `/restart_flask` | POST | `restart_flask` |
| 2064 | `/jw/flush` | POST | `jw_flush_ram` |
| 2069 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2084 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2163 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2193 | `/bms/history` | GET | `get_bms_history` |
| 2222 | `/jw/control` | POST | `jw_control` |
| 2242 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2274 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2296 | `/static/<path:filename>` | GET | `custom_static` |
| 2785 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2791 | `/solar/live` | GET | `get_solar_live_data` |
| 2795 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2897 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2906 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2946 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2962 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 3011 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 3031 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 3040 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 3052 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 3062 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3082 | `/api/speak` | POST | `manual_speak` |
| 3289 | `/power/live` | GET | `power_live` |
| 3294 | `/power/rescan` | POST | `power_rescan` |
| 3299 | `/power/graph` | GET | `power_graph` |
| 3320 | `/api/isp_status` | GET,POST | `update_isp` |
| 3389 | `/api/get_isp_status` | GET | `get_isp` |
| 3401 | `/api/glance` | GET | `get_dashboard_glance` |
| 3586 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3603 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3730 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3963 | `/api/hotspot/status` | GET | `hotspot_status` |
| 4009 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 4077 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 4088 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4232 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4340 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4600 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4623 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4636 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4656 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4681 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4688 | `/api/alerts/test` | POST | `test_alert` |
| 4771 | `/api/phone_speak` | POST | `phone_speak` |
| 4799 | `/api/list_sfx` | GET | `list_sfx` |
| 4815 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4857 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4889 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4899 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4911 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 5092 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5125 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5133 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5149 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5183 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5244 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5275 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5287 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5346 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5421 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5425 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5455 | `/api/camera/stream` | GET | `camera_stream` |
| 5459 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5498 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5556 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5595 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5601 | `/api/camera/delete` | POST | `delete_3drecords` |
| 6095 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 6106 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6122 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6155 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6207 | `/api/printers/status` | GET | `api_printers_status` |
| 6247 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6258 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6284 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6322 | `/api/mikrotik/init_globals` | GET,POST | `api_mikrotik_init_globals` |
| 6554 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 81 `_parse_pairs()`
- 92 `get_api()`
- 119 `cleanup_gpio()`
- 151 `_gzip_static_file()`
- 174 `compress_response()`
- 222 `_cache_get()`
- 231 `_cache_set()`
- 237 `_cache_invalidate()`
- 260 `enforce_auth_session()`
- 277 `enforce_proxy_host_fallback()`
- 307 `load_inv_fan_settings()`
- 327 `save_inv_fan_settings()`
- 333 `monitor_inverter_fan()`
- 364 `trigger_inv_tuya_device()`
- 393 `load_fan_settings()`
- 424 `save_fan_settings()`
- 433 `monitor_fan()`
- 496 `get_nas_work_mode()`
- 505 `set_nas_work_mode()`
- 512 `get_cached_cpu_temp()`
- 519 `get_system_resources()`
- 550 `save_battery_settings()`
- 562 `load_battery_settings()`
- 579 `log_event()`
- 582 `start_charger()`
- 592 `stop_charger()`
- 598 `timer_thread()`
- 619 `wake_on_lan()`
- 635 `load_app_settings()`
- 644 `save_app_settings()`
- 1478 `get_hotspot_user_for_client()`
- 1532 `is_pldt_active()`
- 1761 `_legacy_sync_blocked()`
- 1771 `_scripts_needing_missing_mount()`
- 1794 `check_sync_log()`
- 1952 `_save_jw_settings()`
- 1964 `load_jw_config()`
- 1993 `jw_timer_thread()`
- 2014 `_jw_relay_on()`
- 2017 `_jw_mark_stopped()`
- 2026 `_jw_telemetry_fresh()`
- 2030 `_jw_apply_charge_control()`
- 2057 `_jw_periodic_charge_check()`
- 2341 `flush_solar_pending()`
- 2362 `solar_watchdog_thread()`
- 2380 `solar_notice()`
- 2387 `temperature_push()`
- 2393 `_solar_alarm_channels()`
- 2420 `clean_pf_val()`
- 2428 `solar_polling_thread()`
- 2861 `load_cctv_mappings()`
- 2868 `save_cctv_mappings()`
- 2874 `execute_trickle_pulse()`
- 2893 `_cctv_signed_in()`
- 2988 `prewarm_cctv_tts_phrases()`
- 2995 `get_cctv_alarm_manager()`
- 3106 `scan_for_power_meters()`
- 3139 `power_polling_thread()`
- 3447 `load_dito_settings()`
- 3460 `save_dito_settings()`
- 3469 `get_dito_yearly_file()`
- 3474 `load_dito_history()`
- 3484 `append_dito_hourly_delta()`
- 3508 `get_dito_hw_bytes()`
- 3543 `sync_dito_usage_delta()`
- 3572 `dito_hourly_sync_daemon()`
- 3667 `dito_reminder_thread()`
- 3843 `_normalize_mac()`
- 3846 `_is_globally_unique_mac()`
- 3852 `_classify_iot_vendor()`
- 3863 `_ros_time_to_seconds()`
- 3875 `_save_enroll_disk_state()`
- 3891 `_load_enroll_disk_state()`
- 3908 `_sync_mt_enroll_globals()`
- 3946 `_read_mt_enroll_globals()`
- 4368 `_is_env_configured()`
- 4372 `send_pushover_notification()`
- 4393 `send_cctv_pushover()`
- 4396 `get_cctv_telegram_config()`
- 4401 `get_cctv_channel_status()`
- 4412 `fetch_cctv_snapshot()`
- 4458 `_shrink_snapshot_for_telegram()`
- 4480 `_tg_extract_migrated_id()`
- 4485 `send_ntfy_cctv()`
- 4495 `send_telegram_notification()`
- 4572 `load_alert_settings()`
- 4694 `say()`
- 4876 `load_eq_settings()`
- 4885 `save_eq_settings()`
- 4982 `run_fire_sequence()`
- 5034 `smoke_alarm_local_thread()`
- 5062 `smoke_alert_is_real()`
- 5165 `load_boarder_vouchers()`
- 5175 `save_boarder_vouchers()`
- 5443 `gen_tapo_stream()`
- 5474 `is_ffmpeg_running()`
- 5492 `scheduled_timelapse_stop()`
- 5666 `save_printer_settings()`
- 5677 `_fmt_duration_hms()`
- 5686 `_fmt_est_finish()`
- 5695 `_trigger_tuya_poweroff()`
- 5708 `_elegoo_mqtt_worker()`
- 5909 `_printer_monitor_worker()`
- 6070 `_obico_alert()`
- 6362 `_flush_ram_on_exit()`
- 6381 `_flush_jw_ram_on_exit()`
- 6390 `_sigterm_handler()`
- 6398 `_sync_jw_breaker_hardware_state()`
- 6428 `_seed_jw_from_log_and_start_watchdog()`
- 6487 `load_nas_lifepo4_shutdown()`
- 6506 `save_nas_lifepo4_shutdown()`
- 6511 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 590 thread `timer_thread`
- 688 thread `do_reboot`
- 825 thread `jw_timer_thread`
- 867 thread `jw_timer_thread`
- 1911 thread `do_exit`
- 2055 thread `jw_timer_thread`
- 2236 thread `jw_timer_thread`
- 2374 thread `solar_watchdog_thread`
- 2783 thread `solar_polling_thread`
- 2976 thread `execute_trickle_pulse`
- 3286 thread `power_polling_thread`
- 3584 thread `dito_hourly_sync_daemon`
- 3944 thread `_bg_ssh_sync`
- 4768 thread `run_tts`
- 4846 thread `run_sfx_player`
- 4958 thread `run_siren_sequence`
- 5056 thread `run_fire_sequence`
- 5100 thread `lambda`
- 5122 thread `hybrid_verify_and_trigger`
- 6066 thread `_printer_monitor_worker`
- 6067 thread `_elegoo_mqtt_worker`
- 6479 thread `_jw_stale_watchdog`
- 6569 thread `monitor_fan`
- 6582 thread `monitor_fan`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## cctv_alarm.py (570 lines)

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
- 547 `status_for_role()`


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


## ntfy_alerts.py (178 lines)

**Other top-level functions**

- 144 `setup()`
- 152 `_admin_only()`
- 158 `ntfy_settings()`
- 171 `ntfy_test()`

**Background threads started**

- 116 thread `self`
- 133 thread `run`


## obico_power.py (179 lines)

**Other top-level functions**

- 28 `make_ssh()`
- 41 `make_http_ready()`

**Background threads started**

- 95 thread `self`


## patch_goodwe.py (23 lines)


## patch_worker.py (1 lines)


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


## tests/test_access_control.py (190 lines)

**Other top-level functions**

- 25 `routes()`


## tests/test_cctv_alarm.py (357 lines)


## tests/test_elegoo_mqtt.py (109 lines)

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


## tests/test_no_private_ips.py (19 lines)


## tests/test_ntfy_alerts.py (139 lines)


## tests/test_ntfy_hooks.py (127 lines)


## tests/test_obico_power.py (153 lines)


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


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `access_control.py` | 256 |  |
| `app.py` | 6586 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 570 |  |
| `cctv_clients.py` | 352 |  |
| `generate_daily_codes.py` | 102 |  |
| `goodwe_local.py` | 210 |  |
| `hotspot_sync.py` | 359 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 88 |  |
| `make_system_backup.sh` | 90 |  |
| `nas_backup_status.py` | 118 |  |
| `net_monitor.py` | 106 |  |
| `ntfy_alerts.py` | 178 |  |
| `obico_power.py` | 179 |  |
| `patch_goodwe.py` | 23 |  |
| `patch_worker.py` | 1 |  |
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
| `py/make_backup.py` | 185 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 43 |  |
| `static/css/app_setup.css` | 74 |  |
| `static/css/christmas.css` | 57 |  |
| `static/css/custom.css` | 265 |  |
| `static/css/home.css` | 426 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 106 |  |
| `static/css/ntfy_alerts.css` | 16 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/printers.css` | 253 |  |
| `static/css/solar_health.css` | 55 |  |
| `static/css/theme.css` | 287 |  |
| `static/css/tts_speak.css` | 42 |  |
| `static/js/app_setup.js` | 88 |  |
| `static/js/cctv-mse.js` | 284 |  |
| `static/js/cctv-player.js` | 347 |  |
| `static/js/cctv-preview.js` | 74 |  |
| `static/js/cctv_alarm.js` | 442 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/ntfy_alerts.js` | 79 |  |
| `static/js/obico_power.js` | 77 |  |
| `static/js/powerline.js` | 132 |  |
| `static/js/scripts.js` | 6221 |  |
| `static/js/solar_alarms.js` | 96 |  |
| `static/js/solar_health.js` | 238 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `static/js/tts_speak.js` | 86 |  |
| `templates/index.html` | 2405 | RM OPi Control Panel |
| `tests/app_harness.py` | 62 |  |
| `tests/app_setup.test.js` | 31 |  |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/enroll_escaping.test.js` | 70 |  |
| `tests/enroll_scan.test.js` | 59 |  |
| `tests/printers_tab.test.js` | 43 |  |
| `tests/test_access_control.py` | 190 |  |
| `tests/test_cctv_alarm.py` | 357 |  |
| `tests/test_elegoo_mqtt.py` | 109 |  |
| `tests/test_goodwe_local.py` | 68 |  |
| `tests/test_med_admin.py` | 100 |  |
| `tests/test_med_engine.py` | 215 |  |
| `tests/test_med_schedule.py` | 100 |  |
| `tests/test_no_private_ips.py` | 19 |  |
| `tests/test_ntfy_alerts.py` | 139 |  |
| `tests/test_ntfy_hooks.py` | 127 |  |
| `tests/test_obico_power.py` | 153 |  |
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


## med_reminder/templates/admin.html (63 lines)


## med_reminder/templates/med_form.html (99 lines)


## med_reminder/templates/now.html (75 lines)


## templates/index.html (2405 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 162 | `member-panel-tab` |
| 437 | `relay-control-tab` |
| 449 | `james-watt-tab` |
| 576 | `solar-tab` |
| 768 | `alerts-tab` |
| 953 | `tts-tab` |
| 1105 | `nas-tab` |
| 1297 | `cctv-tab` |
| 1408 | `printers-tab` |
| 1770 | `mikrotik-tab` |
| 1819 | `backup-tab` |
| 1829 | `unraid-tab` |
| 1846 | `settings-tab` |
| 2014 | `info-tab` |
| 2045 | `enroll-devices-tab` |
| 2120 | `wifi-codes-tab` |
| 2139 | `hotlines-tab` |

**Landmark comments**

- 60 <!-- PWA Settings -->
- 160 <!-- 1. MEMBER TAB -->
- 336 <!-- 2. SYSTEM RESOURCES TAB -->
- 340 <!-- 3. TUYA DEVICES TAB -->
- 353 <!-- 4. FAN SETTINGS TAB -->
- 356 <!-- 1. CPU FAN BOX -->
- 390 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 436 <!-- 5. MANUAL RELAY TAB -->
- 443 <!-- Empty container for JavaScript to populate safely -->
- 447 <!-- 6. JAMES WATT TAB -->
- 483 <!-- NEW: AUTO CHARGE SETTINGS -->
- 514 <!-- DISCHARGE CONTROL SECTION -->
- 574 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 613 <!-- Solar health: cleaning, strings, inverter, grid, battery (solar_health -->
- 657 <!-- Inverter and battery alarms (solar_alarms.js) -->
- 672 <!-- Expanded 8-Card Detailed Telemetry -->
- 720 <!-- Chart Toggle Chips -->
- 754 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 766 <!-- 8. ALERTS TAB -->
- 772 <!-- Alert Toggles -->
- 848 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 867 <!-- Added Column Header -->
- 872 <!-- Dynamic schedule rows load here -->
- 883 <!-- Phone notifications (ntfy_alerts.js) -->
- 900 <!-- NEW LED STATUS INDICATOR -->
- 947 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 951 <!-- 10. SPEAKER TAB -->
- 961 <!-- Hidden Native HTML5 Audio Player Element -->
- 964 <!-- Output target (also used by saved phrases and the soundboard) -->
- 977 <!-- Main actions: Stop + Speak -->
- 987 <!-- Adjust voice (collapsed by default; tts_speak.js) -->
- 1028 <!-- Below the fold: saved phrases + soundboard -->
- 1030 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 1046 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 1058 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 1066 <!-- ADD SAVED PHRASE MODAL -->
- 1103 <!-- 11. NAS TAB -->
- 1129 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1295 <!-- 12. CCTV TAB -->
- 1407 <!-- 12.5 3D PRINTER CAM TAB -->
- 1418 <!-- Snapmaker U1 Card -->
- 1542 <!-- Elegoo Centauri Carbon 2 Card -->
- 1651 <!-- Tapo C100 Stream & Timelapse -->
- 1671 <!-- Recording Indicator Badge -->
- 1680 <!-- Live Stream Screen -->
- 1691 <!-- Action Controls with Auto-Stop Timer -->
- 1733 <!-- Saved Recordings & Timelapses Explorer -->
- 1766 <!-- 13. MIKROTIK TAB -->
- 1768 <!-- 13. MIKROTIK TAB -->
- 1773 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1783 <!-- Priority Scripts Box -->
- 1791 <!-- Other Scripts Box -->
- 1799 <!-- System Telemetry -->
- 1807 <!-- Backups Section -->
- 1816 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1827 <!-- 15. UNRAID TAB -->
- 1844 <!-- 16. SETTINGS TAB -->
- 1882 <!-- Spotify on the Nest Hub -->
- 1939 <!-- DITO Mobile Data Budget Config -->
- 1993 <!-- Restart: one button, then a dialog asks what to restart (admin only) -->
- 2012 <!-- 17. ENERGY MONITOR TAB -->
- 2043 <!-- 18. ENROLL DEVICE TAB -->
- 2070 <!-- Primary Detected New IoT Devices Table -->
- 2090 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2119 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2138 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2189 <!-- VIEW 2: In-Page Detail View -->
- 2225 <!-- QR Code & Link Modal -->
- 2233 <!-- QR Code Container -->
- 2236 <!-- Action Buttons Row -->
- 2257 <!-- App setup window (app_setup.js sets the download links for the device) -->
- 2306 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2317 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 1067 modal `tts-phrase-modal`
- 2206 modal `safety-modal`
- 2210 modal `modal-filename`
- 2226 modal `qr-modal`
- 2251 modal `modal-toast-msg`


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


## static/js/cctv-player.js (347 lines)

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
- 219 `retry()`
- 233 `bindVideo()`
- 263 `tick()`
- 291 `destroyTile()`
- 298 `pauseTile()`
- 310 `pauseAll()`
- 312 `pauseExcept()`
- 316 `resumeAll()`
- 331 `resumeGrid()`


## static/js/cctv-preview.js (74 lines)

**Functions**

- 12 `camIdFromUrl()`
- 17 `start()`
- 39 `next()`
- 61 `stop()`


## static/js/cctv_alarm.js (442 lines)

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
- 152 `renderBar()`
- 188 `renderForm()`
- 268 `renderEvents()`
- 287 `apiJson()`
- 300 `fetchStatus()`
- 313 `setCctvAlarmMode()`
- 327 `saveCctvAlarmConfig()`
- 376 `testCctvAlarmChannel()`
- 394 `toggleCctvAlarmDrawer()`
- 407 `startCctvAlarmPolling()`
- 419 `stopCctvAlarmPolling()`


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


## static/js/powerline.js (132 lines)

**Functions**

- 7 `syncLine()`
- 21 `tickClock()`
- 31 `num()`
- 39 `describeFlow()`
- 49 `syncLine1()`
- 97 `syncPower()`
- 114 `applyTheme()`


## static/js/scripts.js (6221 lines)

**Sections**

- 57 section: 1. AUTHENTICATION
- 59 section: List of all tabs in your system
- 210 section: 2. TABS LOGIC
- 251 section: 3. SYSTEM RESOURCES & VISIBILITY HELPERS
- 337 section: 4. FAN SETTINGS
- 503 section: 5. TUYA DEVICES
- 566 section: 6. RESTART
- 604 section: 7. RELAY CONTROL
- 668 section: 8. NAS CONTROL & HEALTH
- 875 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 1048 section: 10. BATTERY TIMERS
- 1089 section: 11. BACKUP MONITORING
- 1171 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1195 section: 13. UNRAID SCRIPTS
- 1260 section: 14. HDD SPIN STATUS LOGIC
- 1328 section: 15. JAMES WATT / BMS
- 2144 section: 17. CONSOLIDATED MASTER INIT
- 2147 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2497 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2632 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2724 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3458 section: UNIFIED GLANCE TELEMETRY WORKER
- 3945 section: 20. GOODWE SOLAR GRAPH
- 4647 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4895 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5461 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5638 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5733 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 6015 section: URL Hash Tab Router & Refresh Persistence
- 6036 section: James Watt Ideal Diode Discharge Control
- 6157 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

**Functions**

- 4 `returnToLogin()`
- 30 `getLocalLANIP()`
- 90 `logout()`
- 121 `populateSettingsMenu()`
- 150 `saveAppSettings()`
- 203 `showControlPanel()`
- 212 `showTab()`
- 253 `isPanelActive()`
- 259 `isTabVisible()`
- 266 `loadScriptOnce()`
- 277 `ensureChartJs()`
- 279 `ensureQrCodeJs()`
- 283 `ensureHlsJs()`
- 290 `refreshSystemResources()`
- 303 `setTxt()`
- 328 `formatBytes()`
- 339 `loadFanSettings()`
- 352 `setCpuFanLed()`
- 360 `populateFanSettings()`
- 391 `fetchCpuTemp()`
- 425 `getTuyaDevices()`
- 439 `loadInvFanSettings()`
- 505 `runWizard()`
- 519 `loadDevices()`
- 556 `sendTuyaCommand()`
- 570 `openRestartDialog()`
- 574 `confirmRestart()`
- 580 `restartOrangePi()`
- 585 `restartFlaskServer()`
- 606 `toggleRelay()`
- 619 `updateRelayIndicators()`
- 670 `sendNasCommand()`
- 699 `confirmNasAction()`
- 705 `updateNasStatus()`
- 751 `toggleSafetyMode()`
- 768 `updateServiceHealth()`
- 823 `toggleWorkMode()`
- 854 `fetchWorkModeStatus()`
- 883 `toggleMikrotikRouter()`
- 904 `updateMTInfo()`
- 916 `loadMikroTikScripts()`
- 963 `runMikroTikScript()`
- 983 `loadBackups()`
- 1003 `openUploadModal()`
- 1027 `closeModal()`
- 1032 `executeUpload()`
- 1050 `saveTime()`
- 1058 `updateBattery()`
- 1091 `updateBackupStatus()`
- 1173 `triggerManualBackup()`
- 1197 `loadUnraidScripts()`
- 1231 `runUnraidScript()`
- 1262 `updateDiskStatus()`
- 1295 `wakeDisk()`
- 1316 `setDiskWakingUI()`
- 1334 `getChartConfig()`
- 1385 `loadBMSGraph()`
- 1424 `switchJwUi()`
- 1430 `saveJwConfig()`
- 1478 `jwAction()`
- 1486 `pollJw()`
- 1542 `sendTTS()`
- 1580 `parseRateNum()`
- 1586 `formatRateParam()`
- 1591 `updateRateLabel()`
- 1600 `syncRateSliders()`
- 1614 `changeTtsRate()`
- 1623 `syncVoiceDropdowns()`
- 1634 `changeTtsVoice()`
- 1643 `saveVoiceSetting()`
- 1681 `loadAlertCacheStatus()`
- 1704 `cacheAlertPhrasesNow()`
- 1747 `loadSavedTtsPhrases()`
- 1756 `renderSavedTtsPhrases()`
- 1800 `openAddPhraseModal()`
- 1819 `closeAddPhraseModal()`
- 1824 `saveNewTtsPhrase()`
- 1862 `playSavedTtsPhrase()`
- 1906 `deleteSavedTtsPhrase()`
- 1914 `adjustTtsTabVolume()`
- 1930 `dispatchTtsAnnouncement()`
- 1940 `toggleSfxOutputRoute()`
- 1970 `loadDynamicSoundboardButtons()`
- 1992 `renderSoundboardGrid()`
- 2019 `sendPhoneTTS()`
- 2084 `triggerSoundEffect()`
- 2129 `stopAllActiveAudio()`
- 2149 `_parseHashAndCam()`
- 2162 `getRequestedHashTab()`
- 2256 `initDashboardUI()`
- 2356 `runDashboardInitialization()`
- 2365 `scheduleIdlePrefetch()`
- 2366 `runPrefetch()`
- 2503 `loadDashWifiCodes()`
- 2526 `copyDashCode()`
- 2568 `copyModalLinkOnly()`
- 2578 `legacyCopyFallback()`
- 2592 `triggerWebShare()`
- 2605 `showModalToast()`
- 2620 `closeQrModal()`
- 2634 `saveNetworkConfig()`
- 2656 `loadNetworkSettings()`
- 2681 `populateTuyaSelector()`
- 2729 `addCctvMappingRow()`
- 2774 `prebuildTuyaDropdownCache()`
- 2874 `fireCctvOverlayAction()`
- 2886 `hydrateCctvOverlayButtons()`
- 2910 `fetchCctvMappings()`
- 2911 `hydrateCctvOnly()`
- 3021 `enterFullscreen()`
- 3082 `renderMemberTuyaGrid()`
- 3106 `toggleMemberTuya()`
- 3117 `launchApp()`
- 3159 `rescanPowerMeters()`
- 3169 `pollPowerData()`
- 3231 `loadPowerGraph()`
- 3348 `updatePldtIcmp()`
- 3386 `updateDitoTelemetry()`
- 3418 `loadDitoSettings()`
- 3433 `updateIspStatus()`
- 3460 `updateDashboardGlance()`
- 3544 `loadHotspotProfileStatus()`
- 3590 `toggleHotspotProfile()`
- 3618 `setEnrollButtonsUi()`
- 3638 `updateEnrollTimerDisplay()`
- 3653 `startLocalEnrollCountdown()`
- 3665 `stopLocalEnrollCountdown()`
- 3673 `toggleFilteredDevicesDrawer()`
- 3693 `syncEnrollmentStateFromRouter()`
- 3720 `startHotspotEnrollScan()`
- 3759 `stopHotspotEnrollScan()`
- 3788 `escapeHtml()`
- 3794 `renderEnrollRow()`
- 3834 `pollHotspotEnrollCandidates()`
- 3882 `confirmHotspotEnroll()`
- 3951 `solarTimeTick()`
- 3956 `loadSolarGraph()`
- 4085 `toggleSolarDataset()`
- 4093 `applySolarPayloadToUI()`
- 4096 `setTxt()`
- 4172 `setSolarStatusBadges()`
- 4207 `updateSolarDashboard()`
- 4213 `setTxt()`
- 4295 `updateSolarLiveCards()`
- 4299 `loadAlertSettings()`
- 4346 `saveAlertSettings()`
- 4389 `testAlertAudio()`
- 4396 `addMuteScheduleRow()`
- 4430 `sendPtzCmd()`
- 4440 `initRelayGrid()`
- 4444 `renderRow()`
- 4474 `loadAutomatedCctvGrid()`
- 4505 `renderCctvFrames()`
- 4591 `launchICSeeApp()`
- 4629 `toggleCctvStreamQuality()`
- 4651 `destroyAllCctvStreams()`
- 4679 `parkCctvStreams()`
- 4685 `closeCctvModal()`
- 4698 `openCctvConsoleWithTimeout()`
- 4743 `setLoginState()`
- 4755 `handleGoogleAuthResponse()`
- 4806 `loadEarthquakeSettings()`
- 4832 `saveEarthquakeSettings()`
- 4849 `stopEarthquakeAlarm()`
- 4856 `testEarthquakeTrigger()`
- 4862 `testFireTrigger()`
- 4874 `pollEmergencyStatus()`
- 5133 `showHotlineDetails()`
- 5209 `backToHotlineCategories()`
- 5217 `confirmDial()`
- 5223 `triggerMenuNudge()`
- 5231 `setupMenuNudgeCancellation()`
- 5237 `killAnimation()`
- 5252 `setupSwipeTabNavigation()`
- 5262 `navigateTabs()`
- 5310 `isZoomed()`
- 5311 `swipeBlocked()`
- 5381 `submitTvQuickConnect()`
- 5420 `initSwipeHint()`
- 5442 `dismissSwipeHint()`
- 5466 `initCam3dTab()`
- 5491 `teardownCam3dTab()`
- 5504 `checkCam3dStatus()`
- 5552 `triggerCam3dTimelapse()`
- 5582 `renderVideoList()`
- 5608 `toggleSelectAllVideos()`
- 5612 `deleteSelectedVideos()`
- 5642 `initPrinterTelemetry()`
- 5649 `togglePrinterMonitoring()`
- 5663 `powerOffPrinter()`
- 5692 `powerOnPrinter()`
- 5735 `populatePrinterDropdownsFromCctvCache()`
- 5769 `fetchPrinterStatus()`
- 5941 `savePrinterRule()`
- 6017 `initHashTabRouter()`
- 6038 `updateJwDischargeBadge()`
- 6050 `initJwDischargeUI()`
- 6072 `saveJwDischargeConfig()`
- 6082 `jwDischargeAction()`
- 6118 `changeCctvStreamMode()`
- 6128 `forceAutoplayCctvIframe()`
- 6132 `kickVideo()`
- 6161 `togglePrinterCamera()`
- 6184 `pullFrame()`
- 6213 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`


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


## static/js/tts_speak.js (86 lines)

**Functions**

- 8 `isAdmin()`
- 10 `rateText()`
- 16 `voiceName()`
- 22 `updateSummary()`
- 31 `setRate()`
- 37 `applyRole()`
- 44 `applyDefaults()`


## tests/app_setup.test.js (31 lines)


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


## tests/printers_tab.test.js (43 lines)

**Functions**

- 11 `openPrintersTab()`

