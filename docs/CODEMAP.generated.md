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


## app.py (6529 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 56-126 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 128-488 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 490-646 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 648-1213 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1215-1386 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1388-1913 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1915-2822 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2824-3059 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3061-3276 | 9. POWER MONITORING GLOBALS |
| 3278-3360 | 10. OTHERS |
| 3362-3397 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3399-4817 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4819-4910 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4912-5073 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5075-5087 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5089-5103 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5105-5227 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5229-5273 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5275-5372 | 14. JELLYFIN/immich login |
| 5374-5559 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5561-6223 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6225-6529 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 651 | `/` | GET | `home` |
| 660 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 669 | `/restart` | POST | `restart` |
| 692 | `/system_resources` | GET | `system_resources` |
| 702 | `/load_devices` | GET | `load_devices` |
| 711 | `/run_wizard` | POST | `run_wizard` |
| 730 | `/send_tuya_command` | POST | `send_tuya_command` |
| 750 | `/command` | GET,POST | `handle_command` |
| 805 | `/toggle_relay` | POST | `relay_control` |
| 838 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 848 | `/control_relay` | POST | `control_relay` |
| 889 | `/relay_status` | GET | `relay_status` |
| 900 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 907 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 914 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 926 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 935 | `/get_fan_settings` | GET | `get_fan_settings` |
| 951 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 958 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 967 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 998 | `/battery_settings` | GET | `get_all_battery_settings` |
| 1002 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1015 | `/login` | POST | `google_oauth_login` |
| 1058 | `/logout` | POST | `backend_logout` |
| 1080 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1105 | `/api/spotify/play` | POST | `spotify_play` |
| 1124 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1130 | `/api/spotify/control` | POST | `spotify_control` |
| 1143 | `/api/spotify/now` | GET | `spotify_now` |
| 1152 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1176 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1183 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1193 | `/spotify/login` | GET | `spotify_login` |
| 1202 | `/spotify/callback` | GET | `spotify_callback` |
| 1223 | `/nas/control` | POST | `nas_control` |
| 1249 | `/nas/health` | GET | `nas_health_check` |
| 1275 | `/nas_status` | GET | `nas_status` |
| 1284 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1315 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1334 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1363 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1369 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1376 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1391 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1436 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1546 | `/api/stamp_lan_ip` | POST | `api_stamp_lan_ip` |
| 1558 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1666 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1692 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1720 | `/mikrotik_backups` | GET | `list_backups` |
| 1733 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1737 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1816 | `/rclone_status` | GET | `get_rclone_status` |
| 1828 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1841 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1852 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1860 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1876 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1896 | `/restart_flask` | POST | `restart_flask` |
| 2063 | `/jw/flush` | POST | `jw_flush_ram` |
| 2068 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2083 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2162 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2192 | `/bms/history` | GET | `get_bms_history` |
| 2221 | `/jw/control` | POST | `jw_control` |
| 2241 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2273 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2295 | `/static/<path:filename>` | GET | `custom_static` |
| 2753 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2759 | `/solar/live` | GET | `get_solar_live_data` |
| 2763 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2865 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2874 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2914 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2930 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2978 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 2998 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 3007 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 3019 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 3029 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3049 | `/api/speak` | POST | `manual_speak` |
| 3256 | `/power/live` | GET | `power_live` |
| 3261 | `/power/rescan` | POST | `power_rescan` |
| 3266 | `/power/graph` | GET | `power_graph` |
| 3287 | `/api/isp_status` | GET,POST | `update_isp` |
| 3352 | `/api/get_isp_status` | GET | `get_isp` |
| 3364 | `/api/glance` | GET | `get_dashboard_glance` |
| 3549 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3566 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3693 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3926 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3972 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 4040 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 4051 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4195 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4303 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4552 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4575 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4588 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4608 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4633 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4640 | `/api/alerts/test` | POST | `test_alert` |
| 4723 | `/api/phone_speak` | POST | `phone_speak` |
| 4751 | `/api/list_sfx` | GET | `list_sfx` |
| 4767 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4809 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4840 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4850 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4861 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 5040 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5069 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5077 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5093 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5127 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5188 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5219 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5231 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5290 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5365 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5369 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5399 | `/api/camera/stream` | GET | `camera_stream` |
| 5403 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5442 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5500 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5539 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5545 | `/api/camera/delete` | POST | `delete_3drecords` |
| 6038 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 6049 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6065 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6098 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6150 | `/api/printers/status` | GET | `api_printers_status` |
| 6190 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6201 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6227 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6265 | `/api/mikrotik/init_globals` | GET,POST | `api_mikrotik_init_globals` |
| 6497 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 80 `_parse_pairs()`
- 91 `get_api()`
- 118 `cleanup_gpio()`
- 150 `_gzip_static_file()`
- 173 `compress_response()`
- 221 `_cache_get()`
- 230 `_cache_set()`
- 236 `_cache_invalidate()`
- 259 `enforce_auth_session()`
- 276 `enforce_proxy_host_fallback()`
- 306 `load_inv_fan_settings()`
- 326 `save_inv_fan_settings()`
- 332 `monitor_inverter_fan()`
- 363 `trigger_inv_tuya_device()`
- 392 `load_fan_settings()`
- 423 `save_fan_settings()`
- 432 `monitor_fan()`
- 495 `get_nas_work_mode()`
- 504 `set_nas_work_mode()`
- 511 `get_cached_cpu_temp()`
- 518 `get_system_resources()`
- 549 `save_battery_settings()`
- 561 `load_battery_settings()`
- 578 `log_event()`
- 581 `start_charger()`
- 591 `stop_charger()`
- 597 `timer_thread()`
- 618 `wake_on_lan()`
- 634 `load_app_settings()`
- 643 `save_app_settings()`
- 1477 `get_hotspot_user_for_client()`
- 1531 `is_pldt_active()`
- 1760 `_legacy_sync_blocked()`
- 1770 `_scripts_needing_missing_mount()`
- 1793 `check_sync_log()`
- 1951 `_save_jw_settings()`
- 1963 `load_jw_config()`
- 1992 `jw_timer_thread()`
- 2013 `_jw_relay_on()`
- 2016 `_jw_mark_stopped()`
- 2025 `_jw_telemetry_fresh()`
- 2029 `_jw_apply_charge_control()`
- 2056 `_jw_periodic_charge_check()`
- 2340 `flush_solar_pending()`
- 2361 `solar_watchdog_thread()`
- 2377 `_solar_alarm_channels()`
- 2399 `clean_pf_val()`
- 2407 `solar_polling_thread()`
- 2829 `load_cctv_mappings()`
- 2836 `save_cctv_mappings()`
- 2842 `execute_trickle_pulse()`
- 2861 `_cctv_signed_in()`
- 2956 `prewarm_cctv_tts_phrases()`
- 2963 `get_cctv_alarm_manager()`
- 3073 `scan_for_power_meters()`
- 3106 `power_polling_thread()`
- 3410 `load_dito_settings()`
- 3423 `save_dito_settings()`
- 3432 `get_dito_yearly_file()`
- 3437 `load_dito_history()`
- 3447 `append_dito_hourly_delta()`
- 3471 `get_dito_hw_bytes()`
- 3506 `sync_dito_usage_delta()`
- 3535 `dito_hourly_sync_daemon()`
- 3630 `dito_reminder_thread()`
- 3806 `_normalize_mac()`
- 3809 `_is_globally_unique_mac()`
- 3815 `_classify_iot_vendor()`
- 3826 `_ros_time_to_seconds()`
- 3838 `_save_enroll_disk_state()`
- 3854 `_load_enroll_disk_state()`
- 3871 `_sync_mt_enroll_globals()`
- 3909 `_read_mt_enroll_globals()`
- 4331 `_is_env_configured()`
- 4335 `send_pushover_notification()`
- 4356 `send_cctv_pushover()`
- 4359 `get_cctv_telegram_config()`
- 4364 `get_cctv_channel_status()`
- 4374 `fetch_cctv_snapshot()`
- 4420 `_shrink_snapshot_for_telegram()`
- 4442 `_tg_extract_migrated_id()`
- 4447 `send_telegram_notification()`
- 4524 `load_alert_settings()`
- 4646 `say()`
- 4827 `load_eq_settings()`
- 4836 `save_eq_settings()`
- 4930 `run_fire_sequence()`
- 4982 `smoke_alarm_local_thread()`
- 5010 `smoke_alert_is_real()`
- 5109 `load_boarder_vouchers()`
- 5119 `save_boarder_vouchers()`
- 5387 `gen_tapo_stream()`
- 5418 `is_ffmpeg_running()`
- 5436 `scheduled_timelapse_stop()`
- 5610 `save_printer_settings()`
- 5621 `_fmt_duration_hms()`
- 5630 `_fmt_est_finish()`
- 5639 `_trigger_tuya_poweroff()`
- 5652 `_elegoo_mqtt_worker()`
- 5853 `_printer_monitor_worker()`
- 6014 `_obico_alert()`
- 6305 `_flush_ram_on_exit()`
- 6324 `_flush_jw_ram_on_exit()`
- 6333 `_sigterm_handler()`
- 6341 `_sync_jw_breaker_hardware_state()`
- 6371 `_seed_jw_from_log_and_start_watchdog()`
- 6430 `load_nas_lifepo4_shutdown()`
- 6449 `save_nas_lifepo4_shutdown()`
- 6454 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 589 thread `timer_thread`
- 687 thread `do_reboot`
- 824 thread `jw_timer_thread`
- 866 thread `jw_timer_thread`
- 1910 thread `do_exit`
- 2054 thread `jw_timer_thread`
- 2235 thread `jw_timer_thread`
- 2373 thread `solar_watchdog_thread`
- 2751 thread `solar_polling_thread`
- 2944 thread `execute_trickle_pulse`
- 3253 thread `power_polling_thread`
- 3547 thread `dito_hourly_sync_daemon`
- 3907 thread `_bg_ssh_sync`
- 4720 thread `run_tts`
- 4798 thread `run_sfx_player`
- 4908 thread `run_siren_sequence`
- 5004 thread `run_fire_sequence`
- 5048 thread `lambda`
- 5066 thread `hybrid_verify_and_trigger`
- 6010 thread `_printer_monitor_worker`
- 6011 thread `_elegoo_mqtt_worker`
- 6422 thread `_jw_stale_watchdog`
- 6512 thread `monitor_fan`
- 6525 thread `monitor_fan`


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


## tts_engine.py (372 lines)

**Other top-level functions**

- 55 `resolve_voice()`
- 62 `resolve_rate()`
- 78 `split_segments()`
- 108 `_cache_path()`
- 116 `_prune_cache()`
- 135 `_write_atomic()`
- 143 `_edge_tts_bytes_async()`
- 154 `_run_edge_tts()`
- 165 `_run_gtts()`
- 174 `synthesize_mp3_bytes()`
- 212 `get_or_synthesize_file()`
- 252 `synthesize_to_file()`
- 259 `cache_status()`
- 272 `prewarm_sync()`
- 294 `prewarm_common_alerts()`
- 327 `prewarm_phrases_async()`

**Background threads started**

- 321 thread `_worker`
- 371 thread `_worker`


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


## tests/app_harness.py (62 lines)

**Other top-level functions**

- 23 `_blocked()`
- 27 `load()`


## tests/test_access_control.py (190 lines)

**Other top-level functions**

- 25 `routes()`


## tests/test_cctv_alarm.py (343 lines)


## tests/test_elegoo_mqtt.py (109 lines)

**Other top-level functions**

- 18 `_load_code()`
- 77 `run()`


## tests/test_goodwe_local.py (68 lines)


## tests/test_no_private_ips.py (19 lines)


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
| `app.py` | 6529 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 557 |  |
| `cctv_clients.py` | 352 |  |
| `generate_daily_codes.py` | 102 |  |
| `goodwe_local.py` | 210 |  |
| `hotspot_sync.py` | 359 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 88 |  |
| `make_system_backup.sh` | 90 |  |
| `nas_backup_status.py` | 118 |  |
| `net_monitor.py` | 106 |  |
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
| `tts_engine.py` | 372 |  |
| `tts_phrases.py` | 115 |  |
| `tuya_power.py` | 36 |  |
| `docker/get-docker.sh` | 817 |  |
| `docker/patch_pwa.py` | 84 |  |
| `py/make_backup.py` | 185 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 43 |  |
| `static/css/app_setup.css` | 74 |  |
| `static/css/christmas.css` | 57 |  |
| `static/css/custom.css` | 265 |  |
| `static/css/home.css` | 426 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 106 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/printers.css` | 253 |  |
| `static/css/solar_health.css` | 55 |  |
| `static/css/theme.css` | 287 |  |
| `static/js/app_setup.js` | 88 |  |
| `static/js/cctv-mse.js` | 284 |  |
| `static/js/cctv-player.js` | 347 |  |
| `static/js/cctv-preview.js` | 74 |  |
| `static/js/cctv_alarm.js` | 438 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/motion.js` | 93 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/obico_power.js` | 77 |  |
| `static/js/powerline.js` | 132 |  |
| `static/js/scripts.js` | 6219 |  |
| `static/js/solar_alarms.js` | 96 |  |
| `static/js/solar_health.js` | 238 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2393 | RM OPi Control Panel |
| `tests/app_harness.py` | 62 |  |
| `tests/app_setup.test.js` | 31 |  |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/enroll_escaping.test.js` | 70 |  |
| `tests/enroll_scan.test.js` | 59 |  |
| `tests/printers_tab.test.js` | 43 |  |
| `tests/test_access_control.py` | 190 |  |
| `tests/test_cctv_alarm.py` | 343 |  |
| `tests/test_elegoo_mqtt.py` | 109 |  |
| `tests/test_goodwe_local.py` | 68 |  |
| `tests/test_no_private_ips.py` | 19 |  |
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


## templates/index.html (2393 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 148 | `member-panel-tab` |
| 423 | `relay-control-tab` |
| 435 | `james-watt-tab` |
| 562 | `solar-tab` |
| 754 | `alerts-tab` |
| 936 | `tts-tab` |
| 1095 | `nas-tab` |
| 1287 | `cctv-tab` |
| 1396 | `printers-tab` |
| 1758 | `mikrotik-tab` |
| 1807 | `backup-tab` |
| 1817 | `unraid-tab` |
| 1834 | `settings-tab` |
| 2002 | `info-tab` |
| 2033 | `enroll-devices-tab` |
| 2108 | `wifi-codes-tab` |
| 2127 | `hotlines-tab` |

**Landmark comments**

- 46 <!-- PWA Settings -->
- 146 <!-- 1. MEMBER TAB -->
- 322 <!-- 2. SYSTEM RESOURCES TAB -->
- 326 <!-- 3. TUYA DEVICES TAB -->
- 339 <!-- 4. FAN SETTINGS TAB -->
- 342 <!-- 1. CPU FAN BOX -->
- 376 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 422 <!-- 5. MANUAL RELAY TAB -->
- 429 <!-- Empty container for JavaScript to populate safely -->
- 433 <!-- 6. JAMES WATT TAB -->
- 469 <!-- NEW: AUTO CHARGE SETTINGS -->
- 500 <!-- DISCHARGE CONTROL SECTION -->
- 560 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 599 <!-- Solar health: cleaning, strings, inverter, grid, battery (solar_health -->
- 643 <!-- Inverter and battery alarms (solar_alarms.js) -->
- 658 <!-- Expanded 8-Card Detailed Telemetry -->
- 706 <!-- Chart Toggle Chips -->
- 740 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 752 <!-- 8. ALERTS TAB -->
- 758 <!-- Alert Toggles -->
- 843 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 862 <!-- Added Column Header -->
- 867 <!-- Dynamic schedule rows load here -->
- 883 <!-- NEW LED STATUS INDICATOR -->
- 930 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 934 <!-- 10. SPEAKER TAB -->
- 944 <!-- Hidden Native HTML5 Audio Player Element -->
- 947 <!-- Voice Selector (Multilingual English/Taglish + Filipino) -->
- 979 <!-- Dedicated TTS Tab Volume Control Slider -->
- 988 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 1001 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 1017 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 1023 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 1039 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 1047 <!-- ADD SAVED PHRASE MODAL -->
- 1093 <!-- 11. NAS TAB -->
- 1119 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1285 <!-- 12. CCTV TAB -->
- 1395 <!-- 12.5 3D PRINTER CAM TAB -->
- 1406 <!-- Snapmaker U1 Card -->
- 1530 <!-- Elegoo Centauri Carbon 2 Card -->
- 1639 <!-- Tapo C100 Stream & Timelapse -->
- 1659 <!-- Recording Indicator Badge -->
- 1668 <!-- Live Stream Screen -->
- 1679 <!-- Action Controls with Auto-Stop Timer -->
- 1721 <!-- Saved Recordings & Timelapses Explorer -->
- 1754 <!-- 13. MIKROTIK TAB -->
- 1756 <!-- 13. MIKROTIK TAB -->
- 1761 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1771 <!-- Priority Scripts Box -->
- 1779 <!-- Other Scripts Box -->
- 1787 <!-- System Telemetry -->
- 1795 <!-- Backups Section -->
- 1804 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1815 <!-- 15. UNRAID TAB -->
- 1832 <!-- 16. SETTINGS TAB -->
- 1870 <!-- Spotify on the Nest Hub -->
- 1927 <!-- DITO Mobile Data Budget Config -->
- 1981 <!-- Restart: one button, then a dialog asks what to restart (admin only) -->
- 2000 <!-- 17. ENERGY MONITOR TAB -->
- 2031 <!-- 18. ENROLL DEVICE TAB -->
- 2058 <!-- Primary Detected New IoT Devices Table -->
- 2078 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2107 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2126 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2177 <!-- VIEW 2: In-Page Detail View -->
- 2213 <!-- QR Code & Link Modal -->
- 2221 <!-- QR Code Container -->
- 2224 <!-- Action Buttons Row -->
- 2245 <!-- App setup window (app_setup.js sets the download links for the device) -->
- 2294 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2305 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 1048 modal `tts-phrase-modal`
- 2194 modal `safety-modal`
- 2198 modal `modal-filename`
- 2214 modal `qr-modal`
- 2239 modal `modal-toast-msg`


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


## static/js/scripts.js (6219 lines)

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
- 2142 section: 17. CONSOLIDATED MASTER INIT
- 2145 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2495 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2630 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2722 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3456 section: UNIFIED GLANCE TELEMETRY WORKER
- 3943 section: 20. GOODWE SOLAR GRAPH
- 4645 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4893 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5459 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5636 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5731 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 6013 section: URL Hash Tab Router & Refresh Persistence
- 6034 section: James Watt Ideal Diode Discharge Control
- 6155 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 1679 `loadAlertCacheStatus()`
- 1702 `cacheAlertPhrasesNow()`
- 1745 `loadSavedTtsPhrases()`
- 1754 `renderSavedTtsPhrases()`
- 1798 `openAddPhraseModal()`
- 1817 `closeAddPhraseModal()`
- 1822 `saveNewTtsPhrase()`
- 1860 `playSavedTtsPhrase()`
- 1904 `deleteSavedTtsPhrase()`
- 1912 `adjustTtsTabVolume()`
- 1928 `dispatchTtsAnnouncement()`
- 1938 `toggleSfxOutputRoute()`
- 1968 `loadDynamicSoundboardButtons()`
- 1990 `renderSoundboardGrid()`
- 2017 `sendPhoneTTS()`
- 2082 `triggerSoundEffect()`
- 2127 `stopAllActiveAudio()`
- 2147 `_parseHashAndCam()`
- 2160 `getRequestedHashTab()`
- 2254 `initDashboardUI()`
- 2354 `runDashboardInitialization()`
- 2363 `scheduleIdlePrefetch()`
- 2364 `runPrefetch()`
- 2501 `loadDashWifiCodes()`
- 2524 `copyDashCode()`
- 2566 `copyModalLinkOnly()`
- 2576 `legacyCopyFallback()`
- 2590 `triggerWebShare()`
- 2603 `showModalToast()`
- 2618 `closeQrModal()`
- 2632 `saveNetworkConfig()`
- 2654 `loadNetworkSettings()`
- 2679 `populateTuyaSelector()`
- 2727 `addCctvMappingRow()`
- 2772 `prebuildTuyaDropdownCache()`
- 2872 `fireCctvOverlayAction()`
- 2884 `hydrateCctvOverlayButtons()`
- 2908 `fetchCctvMappings()`
- 2909 `hydrateCctvOnly()`
- 3019 `enterFullscreen()`
- 3080 `renderMemberTuyaGrid()`
- 3104 `toggleMemberTuya()`
- 3115 `launchApp()`
- 3157 `rescanPowerMeters()`
- 3167 `pollPowerData()`
- 3229 `loadPowerGraph()`
- 3346 `updatePldtIcmp()`
- 3384 `updateDitoTelemetry()`
- 3416 `loadDitoSettings()`
- 3431 `updateIspStatus()`
- 3458 `updateDashboardGlance()`
- 3542 `loadHotspotProfileStatus()`
- 3588 `toggleHotspotProfile()`
- 3616 `setEnrollButtonsUi()`
- 3636 `updateEnrollTimerDisplay()`
- 3651 `startLocalEnrollCountdown()`
- 3663 `stopLocalEnrollCountdown()`
- 3671 `toggleFilteredDevicesDrawer()`
- 3691 `syncEnrollmentStateFromRouter()`
- 3718 `startHotspotEnrollScan()`
- 3757 `stopHotspotEnrollScan()`
- 3786 `escapeHtml()`
- 3792 `renderEnrollRow()`
- 3832 `pollHotspotEnrollCandidates()`
- 3880 `confirmHotspotEnroll()`
- 3949 `solarTimeTick()`
- 3954 `loadSolarGraph()`
- 4083 `toggleSolarDataset()`
- 4091 `applySolarPayloadToUI()`
- 4094 `setTxt()`
- 4170 `setSolarStatusBadges()`
- 4205 `updateSolarDashboard()`
- 4211 `setTxt()`
- 4293 `updateSolarLiveCards()`
- 4297 `loadAlertSettings()`
- 4344 `saveAlertSettings()`
- 4387 `testAlertAudio()`
- 4394 `addMuteScheduleRow()`
- 4428 `sendPtzCmd()`
- 4438 `initRelayGrid()`
- 4442 `renderRow()`
- 4472 `loadAutomatedCctvGrid()`
- 4503 `renderCctvFrames()`
- 4589 `launchICSeeApp()`
- 4627 `toggleCctvStreamQuality()`
- 4649 `destroyAllCctvStreams()`
- 4677 `parkCctvStreams()`
- 4683 `closeCctvModal()`
- 4696 `openCctvConsoleWithTimeout()`
- 4741 `setLoginState()`
- 4753 `handleGoogleAuthResponse()`
- 4804 `loadEarthquakeSettings()`
- 4830 `saveEarthquakeSettings()`
- 4847 `stopEarthquakeAlarm()`
- 4854 `testEarthquakeTrigger()`
- 4860 `testFireTrigger()`
- 4872 `pollEmergencyStatus()`
- 5131 `showHotlineDetails()`
- 5207 `backToHotlineCategories()`
- 5215 `confirmDial()`
- 5221 `triggerMenuNudge()`
- 5229 `setupMenuNudgeCancellation()`
- 5235 `killAnimation()`
- 5250 `setupSwipeTabNavigation()`
- 5260 `navigateTabs()`
- 5308 `isZoomed()`
- 5309 `swipeBlocked()`
- 5379 `submitTvQuickConnect()`
- 5418 `initSwipeHint()`
- 5440 `dismissSwipeHint()`
- 5464 `initCam3dTab()`
- 5489 `teardownCam3dTab()`
- 5502 `checkCam3dStatus()`
- 5550 `triggerCam3dTimelapse()`
- 5580 `renderVideoList()`
- 5606 `toggleSelectAllVideos()`
- 5610 `deleteSelectedVideos()`
- 5640 `initPrinterTelemetry()`
- 5647 `togglePrinterMonitoring()`
- 5661 `powerOffPrinter()`
- 5690 `powerOnPrinter()`
- 5733 `populatePrinterDropdownsFromCctvCache()`
- 5767 `fetchPrinterStatus()`
- 5939 `savePrinterRule()`
- 6015 `initHashTabRouter()`
- 6036 `updateJwDischargeBadge()`
- 6048 `initJwDischargeUI()`
- 6070 `saveJwDischargeConfig()`
- 6080 `jwDischargeAction()`
- 6116 `changeCctvStreamMode()`
- 6126 `forceAutoplayCctvIframe()`
- 6130 `kickVideo()`
- 6159 `togglePrinterCamera()`
- 6182 `pullFrame()`
- 6211 `switchElegooCamSource()`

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

