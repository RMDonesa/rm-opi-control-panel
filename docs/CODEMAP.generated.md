# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## app.py (6488 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 52-122 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 124-483 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 485-641 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 643-1197 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1199-1364 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1366-1891 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1893-2794 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2796-3031 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3033-3247 | 9. POWER MONITORING GLOBALS |
| 3249-3328 | 10. OTHERS |
| 3330-3365 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3367-4784 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4786-4877 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 4879-5038 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5040-5052 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5054-5068 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5070-5190 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5192-5236 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5238-5332 | 14. JELLYFIN/immich login |
| 5334-5519 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5521-6183 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6185-6488 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 646 | `/` | GET | `home` |
| 655 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 664 | `/restart` | POST | `restart` |
| 687 | `/system_resources` | GET | `system_resources` |
| 697 | `/load_devices` | GET | `load_devices` |
| 706 | `/run_wizard` | GET | `run_wizard` |
| 724 | `/send_tuya_command` | POST | `send_tuya_command` |
| 742 | `/command` | GET | `handle_command` |
| 791 | `/toggle_relay` | POST | `relay_control` |
| 824 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 834 | `/control_relay` | GET | `control_relay` |
| 875 | `/relay_status` | GET | `relay_status` |
| 886 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 893 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 900 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 912 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 921 | `/get_fan_settings` | GET | `get_fan_settings` |
| 937 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 944 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 953 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 984 | `/battery_settings` | GET | `get_all_battery_settings` |
| 988 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1001 | `/login` | POST | `google_oauth_login` |
| 1044 | `/logout` | POST | `backend_logout` |
| 1066 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1089 | `/api/spotify/play` | POST | `spotify_play` |
| 1108 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1114 | `/api/spotify/control` | POST | `spotify_control` |
| 1127 | `/api/spotify/now` | GET | `spotify_now` |
| 1136 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1160 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1167 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1177 | `/spotify/login` | GET | `spotify_login` |
| 1186 | `/spotify/callback` | GET | `spotify_callback` |
| 1207 | `/nas/control` | POST | `nas_control` |
| 1233 | `/nas/health` | GET | `nas_health_check` |
| 1259 | `/nas_status` | GET | `nas_status` |
| 1268 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1299 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1318 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1347 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1353 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1360 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1369 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1414 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1524 | `/api/stamp_lan_ip` | GET,POST | `api_stamp_lan_ip` |
| 1536 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1644 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1670 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1698 | `/mikrotik_backups` | GET | `list_backups` |
| 1711 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1715 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1794 | `/rclone_status` | GET | `get_rclone_status` |
| 1806 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1819 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1830 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1838 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1854 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1874 | `/restart_flask` | POST | `restart_flask` |
| 2041 | `/jw/flush` | POST,GET | `jw_flush_ram` |
| 2048 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2063 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2142 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2172 | `/bms/history` | GET | `get_bms_history` |
| 2201 | `/jw/control` | POST | `jw_control` |
| 2221 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2253 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2267 | `/static/<path:filename>` | GET | `custom_static` |
| 2725 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2731 | `/solar/live` | GET | `get_solar_live_data` |
| 2735 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2837 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2846 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2886 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2902 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 2950 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 2970 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 2979 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 2991 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 3001 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3021 | `/api/speak` | POST | `manual_speak` |
| 3228 | `/power/live` | GET | `power_live` |
| 3232 | `/power/rescan` | POST | `power_rescan` |
| 3237 | `/power/graph` | GET | `power_graph` |
| 3258 | `/api/isp_status` | GET | `update_isp` |
| 3320 | `/api/get_isp_status` | GET | `get_isp` |
| 3332 | `/api/glance` | GET | `get_dashboard_glance` |
| 3517 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3534 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3661 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 3894 | `/api/hotspot/status` | GET | `hotspot_status` |
| 3940 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 4008 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 4019 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4163 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4271 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4520 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4542 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4555 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4575 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4600 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4607 | `/api/alerts/test` | POST | `test_alert` |
| 4690 | `/api/phone_speak` | POST | `phone_speak` |
| 4718 | `/api/list_sfx` | GET | `list_sfx` |
| 4734 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4776 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4807 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4817 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4828 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 4976 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5034 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5042 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5058 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5092 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5151 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5182 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5194 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5253 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5325 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5329 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5359 | `/api/camera/stream` | GET | `camera_stream` |
| 5363 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5402 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5460 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5499 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5505 | `/api/camera/delete` | POST | `delete_3drecords` |
| 5998 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 6009 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6025 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6058 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6110 | `/api/printers/status` | GET | `api_printers_status` |
| 6150 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6161 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6187 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6225 | `/api/mikrotik/init_globals` | GET | `api_mikrotik_init_globals` |
| 6457 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 76 `_parse_pairs()`
- 87 `get_api()`
- 114 `cleanup_gpio()`
- 146 `_gzip_static_file()`
- 169 `add_cors_headers()`
- 220 `_cache_get()`
- 229 `_cache_set()`
- 235 `_cache_invalidate()`
- 258 `enforce_auth_session()`
- 271 `enforce_proxy_host_fallback()`
- 301 `load_inv_fan_settings()`
- 321 `save_inv_fan_settings()`
- 327 `monitor_inverter_fan()`
- 358 `trigger_inv_tuya_device()`
- 387 `load_fan_settings()`
- 418 `save_fan_settings()`
- 427 `monitor_fan()`
- 490 `get_nas_work_mode()`
- 499 `set_nas_work_mode()`
- 506 `get_cached_cpu_temp()`
- 513 `get_system_resources()`
- 544 `save_battery_settings()`
- 556 `load_battery_settings()`
- 573 `log_event()`
- 576 `start_charger()`
- 586 `stop_charger()`
- 592 `timer_thread()`
- 613 `wake_on_lan()`
- 629 `load_app_settings()`
- 638 `save_app_settings()`
- 1455 `get_hotspot_user_for_client()`
- 1509 `is_pldt_active()`
- 1738 `_legacy_sync_blocked()`
- 1748 `_scripts_needing_missing_mount()`
- 1771 `check_sync_log()`
- 1929 `_save_jw_settings()`
- 1941 `load_jw_config()`
- 1970 `jw_timer_thread()`
- 1991 `_jw_relay_on()`
- 1994 `_jw_mark_stopped()`
- 2003 `_jw_telemetry_fresh()`
- 2007 `_jw_apply_charge_control()`
- 2034 `_jw_periodic_charge_check()`
- 2312 `flush_solar_pending()`
- 2333 `solar_watchdog_thread()`
- 2349 `_solar_alarm_channels()`
- 2371 `clean_pf_val()`
- 2379 `solar_polling_thread()`
- 2801 `load_cctv_mappings()`
- 2808 `save_cctv_mappings()`
- 2814 `execute_trickle_pulse()`
- 2833 `_cctv_signed_in()`
- 2928 `prewarm_cctv_tts_phrases()`
- 2935 `get_cctv_alarm_manager()`
- 3045 `scan_for_power_meters()`
- 3078 `power_polling_thread()`
- 3378 `load_dito_settings()`
- 3391 `save_dito_settings()`
- 3400 `get_dito_yearly_file()`
- 3405 `load_dito_history()`
- 3415 `append_dito_hourly_delta()`
- 3439 `get_dito_hw_bytes()`
- 3474 `sync_dito_usage_delta()`
- 3503 `dito_hourly_sync_daemon()`
- 3598 `dito_reminder_thread()`
- 3774 `_normalize_mac()`
- 3777 `_is_globally_unique_mac()`
- 3783 `_classify_iot_vendor()`
- 3794 `_ros_time_to_seconds()`
- 3806 `_save_enroll_disk_state()`
- 3822 `_load_enroll_disk_state()`
- 3839 `_sync_mt_enroll_globals()`
- 3877 `_read_mt_enroll_globals()`
- 4299 `_is_env_configured()`
- 4303 `send_pushover_notification()`
- 4324 `send_cctv_pushover()`
- 4327 `get_cctv_telegram_config()`
- 4332 `get_cctv_channel_status()`
- 4342 `fetch_cctv_snapshot()`
- 4388 `_shrink_snapshot_for_telegram()`
- 4410 `_tg_extract_migrated_id()`
- 4415 `send_telegram_notification()`
- 4492 `load_alert_settings()`
- 4613 `say()`
- 4794 `load_eq_settings()`
- 4803 `save_eq_settings()`
- 4897 `run_fire_sequence()`
- 4948 `smoke_alarm_local_thread()`
- 5074 `load_boarder_vouchers()`
- 5084 `save_boarder_vouchers()`
- 5347 `gen_tapo_stream()`
- 5378 `is_ffmpeg_running()`
- 5396 `scheduled_timelapse_stop()`
- 5570 `save_printer_settings()`
- 5581 `_fmt_duration_hms()`
- 5590 `_fmt_est_finish()`
- 5599 `_trigger_tuya_poweroff()`
- 5612 `_elegoo_mqtt_worker()`
- 5813 `_printer_monitor_worker()`
- 5974 `_obico_alert()`
- 6265 `_flush_ram_on_exit()`
- 6284 `_flush_jw_ram_on_exit()`
- 6293 `_sigterm_handler()`
- 6301 `_sync_jw_breaker_hardware_state()`
- 6331 `_seed_jw_from_log_and_start_watchdog()`
- 6390 `load_nas_lifepo4_shutdown()`
- 6409 `save_nas_lifepo4_shutdown()`
- 6414 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 584 thread `timer_thread`
- 682 thread `do_reboot`
- 810 thread `jw_timer_thread`
- 852 thread `jw_timer_thread`
- 1888 thread `do_exit`
- 2032 thread `jw_timer_thread`
- 2215 thread `jw_timer_thread`
- 2345 thread `solar_watchdog_thread`
- 2723 thread `solar_polling_thread`
- 2916 thread `execute_trickle_pulse`
- 3225 thread `power_polling_thread`
- 3515 thread `dito_hourly_sync_daemon`
- 3875 thread `_bg_ssh_sync`
- 4687 thread `run_tts`
- 4765 thread `run_sfx_player`
- 4875 thread `run_siren_sequence`
- 4970 thread `run_fire_sequence`
- 5031 thread `hybrid_verify_and_trigger`
- 5970 thread `_printer_monitor_worker`
- 5971 thread `_elegoo_mqtt_worker`
- 6382 thread `_jw_stale_watchdog`
- 6472 thread `monitor_fan`
- 6484 thread `monitor_fan`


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


## goodwe_local.py (210 lines)

**Other top-level functions**

- 33 `crc16()`
- 42 `build_request()`
- 47 `payload()`
- 57 `battery_watts()`
- 62 `status_text()`
- 67 `parse()`
- 104 `discover()`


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


## obico_power.py (179 lines)

**Other top-level functions**

- 28 `make_ssh()`
- 41 `make_http_ready()`

**Background threads started**

- 95 thread `self`


## patch_goodwe.py (23 lines)


## patch_worker.py (1 lines)


## probe_endpoints.py (55 lines)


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


## solar_alarms.py (141 lines)

**Other top-level functions**

- 46 `active_alarms()`
- 65 `is_warning()`
- 70 `describe()`
- 75 `_clock()`
- 117 `send_all()`
- 136 `background_alert()`

**Background threads started**

- 139 thread `lambda`


## solar_daily.py (89 lines)

**Other top-level functions**

- 15 `_present()`
- 19 `energy_kwh()`
- 28 `clear_index()`
- 47 `_shares()`
- 54 `_outside()`
- 58 `summarise_day()`


## solar_health.py (211 lines)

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
- 154 `solar_trend()`
- 172 `_trend_row()`
- 185 `solar_cleanings()`
- 205 `delete_solar_cleaning()`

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


## tests/test_elegoo_mqtt.py (109 lines)

**Other top-level functions**

- 18 `_load_code()`
- 77 `run()`


## tests/test_goodwe_local.py (68 lines)


## tests/test_obico_power.py (153 lines)


## tests/test_solar_alarms.py (109 lines)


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


## tests/test_tts_engine.py (143 lines)


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `app.py` | 6488 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 557 |  |
| `cctv_clients.py` | 352 |  |
| `generate_daily_codes.py` | 101 |  |
| `goodwe_local.py` | 210 |  |
| `hotspot_sync.py` | 358 |  |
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
| `sems_client.py` | 264 |  |
| `sniff.py` | 24 |  |
| `sniff_elegoo.py` | 23 |  |
| `solar_advisor.py` | 161 |  |
| `solar_alarms.py` | 141 |  |
| `solar_daily.py` | 89 |  |
| `solar_health.py` | 211 |  |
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
| `static/css/home.css` | 433 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 103 |  |
| `static/css/pages.css` | 147 |  |
| `static/css/printers.css` | 253 |  |
| `static/css/solar_health.css` | 55 |  |
| `static/css/theme.css` | 292 |  |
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
| `static/js/scripts.js` | 6230 |  |
| `static/js/solar_alarms.js` | 96 |  |
| `static/js/solar_health.js` | 238 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `templates/index.html` | 2401 | RM OPi Control Panel |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/printers_tab.test.js` | 43 |  |
| `tests/test_cctv_alarm.py` | 343 |  |
| `tests/test_elegoo_mqtt.py` | 109 |  |
| `tests/test_goodwe_local.py` | 68 |  |
| `tests/test_obico_power.py` | 153 |  |
| `tests/test_solar_alarms.py` | 109 |  |
| `tests/test_solar_api.py` | 69 |  |
| `tests/test_solar_health.py` | 114 |  |
| `tests/test_solar_recorder.py` | 65 |  |
| `tests/test_solar_source.py` | 96 |  |
| `tests/test_solar_watchdog.py` | 98 |  |
| `tests/test_spotify_controls.py` | 116 |  |
| `tests/test_spotify_hub.py` | 314 |  |
| `tests/test_spotify_idle.py` | 102 |  |
| `tests/test_spotify_wake.py` | 183 |  |
| `tests/test_tts_engine.py` | 143 |  |


## templates/index.html (2401 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 146 | `member-panel-tab` |
| 421 | `relay-control-tab` |
| 433 | `james-watt-tab` |
| 560 | `solar-tab` |
| 752 | `alerts-tab` |
| 934 | `tts-tab` |
| 1093 | `nas-tab` |
| 1285 | `cctv-tab` |
| 1394 | `printers-tab` |
| 1758 | `mikrotik-tab` |
| 1807 | `backup-tab` |
| 1817 | `unraid-tab` |
| 1834 | `settings-tab` |
| 2002 | `info-tab` |
| 2033 | `enroll-devices-tab` |
| 2108 | `wifi-codes-tab` |
| 2127 | `hotlines-tab` |

**Landmark comments**

- 44 <!-- PWA Settings -->
- 144 <!-- 1. MEMBER TAB -->
- 320 <!-- 2. SYSTEM RESOURCES TAB -->
- 324 <!-- 3. TUYA DEVICES TAB -->
- 337 <!-- 4. FAN SETTINGS TAB -->
- 340 <!-- 1. CPU FAN BOX -->
- 374 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 420 <!-- 5. MANUAL RELAY TAB -->
- 427 <!-- Empty container for JavaScript to populate safely -->
- 431 <!-- 6. JAMES WATT TAB -->
- 467 <!-- NEW: AUTO CHARGE SETTINGS -->
- 498 <!-- DISCHARGE CONTROL SECTION -->
- 558 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 597 <!-- Solar health: cleaning, strings, inverter, grid, battery (solar_health -->
- 641 <!-- Inverter and battery alarms (solar_alarms.js) -->
- 656 <!-- Expanded 8-Card Detailed Telemetry -->
- 704 <!-- Chart Toggle Chips -->
- 738 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 750 <!-- 8. ALERTS TAB -->
- 756 <!-- Alert Toggles -->
- 841 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 860 <!-- Added Column Header -->
- 865 <!-- Dynamic schedule rows load here -->
- 881 <!-- NEW LED STATUS INDICATOR -->
- 928 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 932 <!-- 10. SPEAKER TAB -->
- 942 <!-- Hidden Native HTML5 Audio Player Element -->
- 945 <!-- Voice Selector (Multilingual English/Taglish + Filipino) -->
- 977 <!-- Dedicated TTS Tab Volume Control Slider -->
- 986 <!-- UNIVERSAL KILL SWITCH BUTTON ROW -->
- 999 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 1015 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 1021 <!-- TARGET ROUTING TOGGLE SWITCH (Defaults to checked/Pi Speaker) -->
- 1037 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 1045 <!-- ADD SAVED PHRASE MODAL -->
- 1091 <!-- 11. NAS TAB -->
- 1117 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 1283 <!-- 12. CCTV TAB -->
- 1393 <!-- 12.5 3D PRINTER CAM TAB -->
- 1404 <!-- Snapmaker U1 Card -->
- 1529 <!-- Elegoo Centauri Carbon 2 Card -->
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
- 2245 <!-- Clean App Setup Guide Modal -->
- 2255 <!-- Immich Setup Card -->
- 2277 <!-- Jellyfin Setup Card -->
- 2303 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2314 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 1046 modal `tts-phrase-modal`
- 2194 modal `safety-modal`
- 2198 modal `modal-filename`
- 2214 modal `qr-modal`
- 2239 modal `modal-toast-msg`
- 2246 modal `instructions-modal`
- 2259 modal `modal-immich-store`
- 2281 modal `modal-jellyfin-store`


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


## static/js/scripts.js (6230 lines)

**Sections**

- 29 section: 1. AUTHENTICATION
- 31 section: List of all tabs in your system
- 183 section: 2. TABS LOGIC
- 224 section: 3. SYSTEM RESOURCES & VISIBILITY HELPERS
- 310 section: 4. FAN SETTINGS
- 475 section: 5. TUYA DEVICES
- 538 section: 6. RESTART
- 576 section: 7. RELAY CONTROL
- 640 section: 8. NAS CONTROL & HEALTH
- 847 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 1020 section: 10. BATTERY TIMERS
- 1061 section: 11. BACKUP MONITORING
- 1143 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1167 section: 13. UNRAID SCRIPTS
- 1232 section: 14. HDD SPIN STATUS LOGIC
- 1300 section: 15. JAMES WATT / BMS
- 2114 section: 17. CONSOLIDATED MASTER INIT
- 2117 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2474 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2607 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2694 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3429 section: UNIFIED GLANCE TELEMETRY WORKER
- 3908 section: 20. GOODWE SOLAR GRAPH
- 4610 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4856 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5326 section: USER APP SETUP INSTRUCTIONS & STORE LINKS
- 5470 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5647 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5742 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 6024 section: URL Hash Tab Router & Refresh Persistence
- 6045 section: James Watt Ideal Diode Discharge Control
- 6166 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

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
- 252 `ensureQrCodeJs()`
- 256 `ensureHlsJs()`
- 263 `refreshSystemResources()`
- 276 `setTxt()`
- 301 `formatBytes()`
- 312 `loadFanSettings()`
- 325 `setCpuFanLed()`
- 333 `populateFanSettings()`
- 364 `fetchCpuTemp()`
- 398 `getTuyaDevices()`
- 411 `loadInvFanSettings()`
- 477 `runWizard()`
- 491 `loadDevices()`
- 528 `sendTuyaCommand()`
- 542 `openRestartDialog()`
- 546 `confirmRestart()`
- 552 `restartOrangePi()`
- 557 `restartFlaskServer()`
- 578 `toggleRelay()`
- 591 `updateRelayIndicators()`
- 642 `sendNasCommand()`
- 671 `confirmNasAction()`
- 677 `updateNasStatus()`
- 723 `toggleSafetyMode()`
- 740 `updateServiceHealth()`
- 795 `toggleWorkMode()`
- 826 `fetchWorkModeStatus()`
- 855 `toggleMikrotikRouter()`
- 876 `updateMTInfo()`
- 888 `loadMikroTikScripts()`
- 935 `runMikroTikScript()`
- 955 `loadBackups()`
- 975 `openUploadModal()`
- 999 `closeModal()`
- 1004 `executeUpload()`
- 1022 `saveTime()`
- 1030 `updateBattery()`
- 1063 `updateBackupStatus()`
- 1145 `triggerManualBackup()`
- 1169 `loadUnraidScripts()`
- 1203 `runUnraidScript()`
- 1234 `updateDiskStatus()`
- 1267 `wakeDisk()`
- 1288 `setDiskWakingUI()`
- 1306 `getChartConfig()`
- 1357 `loadBMSGraph()`
- 1396 `switchJwUi()`
- 1402 `saveJwConfig()`
- 1450 `jwAction()`
- 1458 `pollJw()`
- 1514 `sendTTS()`
- 1552 `parseRateNum()`
- 1558 `formatRateParam()`
- 1563 `updateRateLabel()`
- 1572 `syncRateSliders()`
- 1586 `changeTtsRate()`
- 1595 `syncVoiceDropdowns()`
- 1606 `changeTtsVoice()`
- 1615 `saveVoiceSetting()`
- 1651 `loadAlertCacheStatus()`
- 1674 `cacheAlertPhrasesNow()`
- 1717 `loadSavedTtsPhrases()`
- 1726 `renderSavedTtsPhrases()`
- 1770 `openAddPhraseModal()`
- 1789 `closeAddPhraseModal()`
- 1794 `saveNewTtsPhrase()`
- 1832 `playSavedTtsPhrase()`
- 1876 `deleteSavedTtsPhrase()`
- 1884 `adjustTtsTabVolume()`
- 1900 `dispatchTtsAnnouncement()`
- 1910 `toggleSfxOutputRoute()`
- 1940 `loadDynamicSoundboardButtons()`
- 1962 `renderSoundboardGrid()`
- 1989 `sendPhoneTTS()`
- 2054 `triggerSoundEffect()`
- 2099 `stopAllActiveAudio()`
- 2119 `_parseHashAndCam()`
- 2132 `getRequestedHashTab()`
- 2232 `initDashboardUI()`
- 2334 `runDashboardInitialization()`
- 2343 `scheduleIdlePrefetch()`
- 2344 `runPrefetch()`
- 2479 `loadDashWifiCodes()`
- 2501 `copyDashCode()`
- 2543 `copyModalLinkOnly()`
- 2553 `legacyCopyFallback()`
- 2567 `triggerWebShare()`
- 2580 `showModalToast()`
- 2595 `closeQrModal()`
- 2609 `saveNetworkConfig()`
- 2629 `loadNetworkSettings()`
- 2650 `populateTuyaSelector()`
- 2699 `addCctvMappingRow()`
- 2744 `prebuildTuyaDropdownCache()`
- 2845 `fireCctvOverlayAction()`
- 2857 `hydrateCctvOverlayButtons()`
- 2881 `fetchCctvMappings()`
- 2882 `hydrateCctvOnly()`
- 2992 `enterFullscreen()`
- 3053 `renderMemberTuyaGrid()`
- 3077 `toggleMemberTuya()`
- 3088 `launchApp()`
- 3130 `rescanPowerMeters()`
- 3140 `pollPowerData()`
- 3202 `loadPowerGraph()`
- 3319 `updatePldtIcmp()`
- 3357 `updateDitoTelemetry()`
- 3389 `loadDitoSettings()`
- 3404 `updateIspStatus()`
- 3431 `updateDashboardGlance()`
- 3515 `loadHotspotProfileStatus()`
- 3561 `toggleHotspotProfile()`
- 3588 `setEnrollButtonsUi()`
- 3608 `updateEnrollTimerDisplay()`
- 3623 `startLocalEnrollCountdown()`
- 3635 `stopLocalEnrollCountdown()`
- 3643 `toggleFilteredDevicesDrawer()`
- 3663 `syncEnrollmentStateFromRouter()`
- 3690 `startHotspotEnrollScan()`
- 3729 `stopHotspotEnrollScan()`
- 3757 `renderEnrollRow()`
- 3797 `pollHotspotEnrollCandidates()`
- 3845 `confirmHotspotEnroll()`
- 3914 `solarTimeTick()`
- 3919 `loadSolarGraph()`
- 4048 `toggleSolarDataset()`
- 4056 `applySolarPayloadToUI()`
- 4059 `setTxt()`
- 4135 `setSolarStatusBadges()`
- 4170 `updateSolarDashboard()`
- 4176 `setTxt()`
- 4258 `updateSolarLiveCards()`
- 4262 `loadAlertSettings()`
- 4309 `saveAlertSettings()`
- 4352 `testAlertAudio()`
- 4359 `addMuteScheduleRow()`
- 4393 `sendPtzCmd()`
- 4403 `initRelayGrid()`
- 4407 `renderRow()`
- 4437 `loadAutomatedCctvGrid()`
- 4468 `renderCctvFrames()`
- 4554 `launchICSeeApp()`
- 4592 `toggleCctvStreamQuality()`
- 4614 `destroyAllCctvStreams()`
- 4642 `parkCctvStreams()`
- 4648 `closeCctvModal()`
- 4661 `openCctvConsoleWithTimeout()`
- 4706 `setLoginState()`
- 4718 `handleGoogleAuthResponse()`
- 4769 `loadEarthquakeSettings()`
- 4795 `saveEarthquakeSettings()`
- 4812 `stopEarthquakeAlarm()`
- 4819 `testEarthquakeTrigger()`
- 4825 `testFireTrigger()`
- 4835 `pollEmergencyStatus()`
- 5094 `showHotlineDetails()`
- 5170 `backToHotlineCategories()`
- 5178 `confirmDial()`
- 5184 `triggerMenuNudge()`
- 5192 `setupMenuNudgeCancellation()`
- 5198 `killAnimation()`
- 5213 `setupSwipeTabNavigation()`
- 5223 `navigateTabs()`
- 5328 `copyModalUrl()`
- 5330 `finish()`
- 5347 `updateInstructionsButtonState()`
- 5358 `openInstructionsModal()`
- 5384 `closeInstructionsModal()`
- 5390 `submitTvQuickConnect()`
- 5429 `initSwipeHint()`
- 5451 `dismissSwipeHint()`
- 5475 `initCam3dTab()`
- 5500 `teardownCam3dTab()`
- 5513 `checkCam3dStatus()`
- 5561 `triggerCam3dTimelapse()`
- 5591 `renderVideoList()`
- 5617 `toggleSelectAllVideos()`
- 5621 `deleteSelectedVideos()`
- 5651 `initPrinterTelemetry()`
- 5658 `togglePrinterMonitoring()`
- 5672 `powerOffPrinter()`
- 5701 `powerOnPrinter()`
- 5744 `populatePrinterDropdownsFromCctvCache()`
- 5778 `fetchPrinterStatus()`
- 5950 `savePrinterRule()`
- 6026 `initHashTabRouter()`
- 6047 `updateJwDischargeBadge()`
- 6059 `initJwDischargeUI()`
- 6081 `saveJwDischargeConfig()`
- 6091 `jwDischargeAction()`
- 6127 `changeCctvStreamMode()`
- 6137 `forceAutoplayCctvIframe()`
- 6141 `kickVideo()`
- 6170 `togglePrinterCamera()`
- 6193 `pullFrame()`
- 6222 `switchElegooCamSource()`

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


## tests/cctv_mse.test.js (49 lines)


## tests/christmas.test.js (22 lines)


## tests/printers_tab.test.js (43 lines)

**Functions**

- 11 `openPrintersTab()`

