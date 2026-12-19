# Code index (generated, do not edit by hand)

Made by `python3 scripts/codemap.py`. Line numbers are exact as of the last run.
Use it with grep: `grep -n solar docs/CODEMAP.generated.md`, then read only that line range in the source.
Feature-level map: `docs/CODEMAP.md`.

## access_control.py (267 lines)

**Other top-level functions**

- 137 `level_for()`
- 144 `same_origin()`
- 155 `_token_ok()`
- 165 `_grace_group()`
- 173 `_home_page_origin()`
- 185 `_log_grace()`
- 193 `_deny()`
- 197 `_check_device()`
- 218 `check_access()`
- 238 `add_security_headers()`
- 264 `init_app()`


## alert_routes.py (221 lines)

**Other top-level functions**

- 165 `_run_all()`
- 175 `setup()`
- 183 `_admin_only()`
- 189 `alert_routes()`
- 202 `alert_routes_test()`

**Background threads started**

- 160 thread `_run_all`


## app.py (6640 lines)

**Sections**

| Lines | Section |
| --- | --- |
| 64-134 | 1. HARDWARE CORE & INITIALIZATION (WiringPi & Relays) |
| 136-496 | 2. FLASK APP CONFIGURATION & SYSTEM LOGGER |
| 498-654 | 3. CORE TELEMETRY PARSERS & INFRASTRUCTURE DATA LOADER CONFIGS |
| 656-1237 | 4. FLASK ROUTINGS MODULE & WEB HANDLERS (All Dashboard Endpoints Restored) |
| 1239-1417 | 5. UNRAID CORE NODES & SYSTEM BACKUP MANAGEMENT (NAS Endpoints Restored) |
| 1419-1944 | 6. MIKROTIK CORE CONTROLLERS & DHCP BRIDGES (Networking Paths Restored) |
| 1946-2891 | 7. INDEPENDENT SOLIS/GOODWE SOLAR ENGINE & JAMES WATT (All Graphs Restored) |
| 2893-3152 | 8. LIVE TELEMETRY SWITCH OVERLAYS (CCTV Map Actions) |
| 3154-3369 | 9. POWER MONITORING GLOBALS |
| 3371-3455 | 10. OTHERS |
| 3457-3492 | BUNDLED TELEMETRY GLANCE ENDPOINT (Consolidates Member & Live Telemetry) |
| 3494-4927 | 11. DITO TELEMETRY & PERSISTENT ROLLING DATA ENGINE |
| 4929-5026 | EARTHQUAKE EMERGENCY ALARM INTERFACE & CONTROLS |
| 5028-5195 | 10.5 TUYA SMOKE ALARM LOCAL DAEMON (DUAL MULTI-ROOM) |
| 5197-5209 | 12. MIKROTIK HOTSPOT SYNC DATA EXPORT ENDPOINT |
| 5211-5225 | 12.5 DAILY WI-FI CODE DELIVERY & DASHBOARD ROUTES |
| 5227-5349 | 12.6 REDTOP BOARDER VOUCHER GENERATOR & CONSUMER API |
| 5351-5395 | REDTOP MIKROTIK AUDIT RECONCILER (via Paramiko SSH) |
| 5397-5494 | 14. JELLYFIN/immich login |
| 5496-5681 | 13.5 TAPO C100 3D PRINTER CAMERA & TIMELAPSE ENGINE |
| 5683-6334 | 14. APPLICATION ENTRYPOINT (Thread Initialization Sync) |
| 6336-6640 | 3D PRINTERS SAFETY RULES API |

**Routes**

| Line | Path | Methods | Function |
| --- | --- | --- | --- |
| 659 | `/robots.txt` | GET | `robots_txt` |
| 666 | `/` | GET | `home` |
| 675 | `/tv` | GET | `tv_page` |
| 684 | `/save_fan_settings` | POST | `save_fan_settings_route` |
| 693 | `/restart` | POST | `restart` |
| 716 | `/system_resources` | GET | `system_resources` |
| 726 | `/load_devices` | GET | `load_devices` |
| 735 | `/run_wizard` | POST | `run_wizard` |
| 754 | `/send_tuya_command` | POST | `send_tuya_command` |
| 774 | `/command` | GET,POST | `handle_command` |
| 829 | `/toggle_relay` | POST | `relay_control` |
| 862 | `/get_cpu_temp` | GET | `get_cpu_temp` |
| 872 | `/control_relay` | POST | `control_relay` |
| 913 | `/relay_status` | GET | `relay_status` |
| 924 | `/battery/<int:bid>/start` | POST | `start_battery` |
| 931 | `/battery/<int:bid>/stop` | POST | `stop_battery` |
| 938 | `/battery/<int:bid>/status` | GET | `battery_status` |
| 950 | `/battery/<int:bid>/set` | POST | `set_battery_settings` |
| 959 | `/get_fan_settings` | GET | `get_fan_settings` |
| 975 | `/get_inv_fan_settings` | GET | `get_inv_fan_settings` |
| 982 | `/save_inv_fan_settings` | POST | `save_inv_fan_settings_route` |
| 991 | `/api/inv_fan_state` | GET | `get_inv_fan_state` |
| 1022 | `/battery_settings` | GET | `get_all_battery_settings` |
| 1026 | `/battery_settings` | POST | `update_all_battery_settings` |
| 1039 | `/login` | POST | `google_oauth_login` |
| 1082 | `/logout` | POST | `backend_logout` |
| 1104 | `/api/app_settings` | GET,POST | `handle_app_settings` |
| 1129 | `/api/spotify/play` | POST | `spotify_play` |
| 1148 | `/api/spotify/commands` | GET | `spotify_commands` |
| 1154 | `/api/spotify/control` | POST | `spotify_control` |
| 1167 | `/api/spotify/now` | GET | `spotify_now` |
| 1176 | `/api/spotify/settings` | GET,POST | `spotify_settings` |
| 1200 | `/api/spotify/wake_login` | GET | `spotify_wake_login` |
| 1207 | `/api/spotify/wake_connect` | POST | `spotify_wake_connect` |
| 1217 | `/spotify/login` | GET | `spotify_login` |
| 1226 | `/spotify/callback` | GET | `spotify_callback` |
| 1247 | `/nas/control` | POST | `nas_control` |
| 1273 | `/nas/health` | GET | `nas_health_check` |
| 1299 | `/nas_status` | GET | `nas_status` |
| 1312 | `/nas/disk_status` | GET | `nas_disk_status` |
| 1344 | `/nas/wake_disk` | POST | `nas_wake_disk` |
| 1365 | `/nas/work_mode` | POST | `nas_work_mode` |
| 1394 | `/nas/work_mode/status` | GET | `nas_work_mode_status` |
| 1400 | `/get_tuya_gui_devices` | GET | `get_tuya_gui_devices` |
| 1407 | `/save_tuya_gui_devices` | POST | `save_tuya_gui_devices` |
| 1422 | `/mikrotik_scripts` | GET | `mikrotik_scripts` |
| 1467 | `/mikrotik_run_script` | POST | `mikrotik_run_script` |
| 1577 | `/api/stamp_lan_ip` | POST | `api_stamp_lan_ip` |
| 1589 | `/api/hotspot/profile` | GET,POST | `hotspot_profile` |
| 1697 | `/mikrotik_info` | GET | `mikrotik_info` |
| 1723 | `/mikrotik_command` | POST | `mikrotik_command` |
| 1751 | `/mikrotik_backups` | GET | `list_backups` |
| 1764 | `/download_backup/<path:filename>` | GET | `download_backup` |
| 1768 | `/upload_backup_to_mt` | POST | `upload_backup_to_mt` |
| 1847 | `/rclone_status` | GET | `get_rclone_status` |
| 1859 | `/nas/onedrive_backup/status` | GET | `nas_onedrive_backup_status` |
| 1872 | `/nas/onedrive_backup/log` | GET | `nas_onedrive_backup_log` |
| 1883 | `/nas/onedrive_backup/run` | POST | `nas_onedrive_backup_run` |
| 1891 | `/unraid/scripts` | GET | `list_unraid_scripts` |
| 1907 | `/unraid/run_script` | POST | `run_unraid_script` |
| 1927 | `/restart_flask` | POST | `restart_flask` |
| 2094 | `/jw/flush` | POST | `jw_flush_ram` |
| 2099 | `/jw/settings` | GET,POST | `handle_jw_settings` |
| 2114 | `/bms/update` | GET,POST | `jw_realtime_update` |
| 2193 | `/bms/graph_data` | GET | `get_bms_graph_data` |
| 2223 | `/bms/history` | GET | `get_bms_history` |
| 2252 | `/jw/control` | POST | `jw_control` |
| 2272 | `/jw/discharge` | POST | `jw_discharge_control` |
| 2304 | `/jw/network_settings` | GET,POST | `handle_network_settings` |
| 2326 | `/static/<path:filename>` | GET | `custom_static` |
| 2822 | `/api/toggle_solar` | POST | `toggle_solar` |
| 2828 | `/solar/live` | GET | `get_solar_live_data` |
| 2832 | `/solar/graph_data` | GET | `get_solar_graph_data` |
| 2934 | `/api/cctv_auth` | GET,HEAD | `api_cctv_auth` |
| 2943 | `/cctv/<path:subpath>` | GET,HEAD,OPTIONS | `proxy_cctv_mediamtx` |
| 2983 | `/api/cctv_tuya/config` | GET,POST | `handle_cctv_tuya_config` |
| 2999 | `/api/cctv_tuya/action` | POST | `handle_cctv_tuya_action` |
| 3071 | `/api/cctv_frame/<cam_id>` | GET | `api_cctv_frame` |
| 3091 | `/api/cctv_alarm/status` | GET | `api_cctv_alarm_status` |
| 3100 | `/api/cctv_alarm/arm` | POST | `api_cctv_alarm_arm` |
| 3112 | `/api/cctv_alarm/config` | POST | `api_cctv_alarm_config` |
| 3122 | `/api/cctv_alarm/test` | POST | `api_cctv_alarm_test` |
| 3142 | `/api/speak` | POST | `manual_speak` |
| 3349 | `/power/live` | GET | `power_live` |
| 3354 | `/power/rescan` | POST | `power_rescan` |
| 3359 | `/power/graph` | GET | `power_graph` |
| 3380 | `/api/isp_status` | GET,POST | `update_isp` |
| 3447 | `/api/get_isp_status` | GET | `get_isp` |
| 3459 | `/api/glance` | GET | `get_dashboard_glance` |
| 3644 | `/api/dito/settings` | GET,POST | `handle_dito_settings` |
| 3661 | `/api/dito/telemetry` | GET | `get_dito_telemetry` |
| 3788 | `/api/pldt_icmp` | GET | `get_pldt_icmp` |
| 4021 | `/api/hotspot/status` | GET | `hotspot_status` |
| 4067 | `/api/hotspot/enroll/start` | POST | `hotspot_enroll_start` |
| 4135 | `/api/hotspot/enroll/stop` | POST | `hotspot_enroll_stop` |
| 4146 | `/api/hotspot/enroll/candidates` | GET | `hotspot_enroll_candidates` |
| 4290 | `/api/hotspot/enroll/confirm` | POST | `hotspot_enroll_confirm` |
| 4398 | `/api/get_guest_codes` | GET | `proxy_wifi_codes` |
| 4658 | `/api/alerts` | GET,POST | `handle_alerts` |
| 4681 | `/api/tts/cache` | GET,POST | `tts_cache_endpoint` |
| 4694 | `/api/tts/phrases` | GET,POST | `tts_phrases_endpoint` |
| 4716 | `/api/tts/phrases/<phrase_id>/play` | POST | `play_tts_phrase_endpoint` |
| 4741 | `/api/tts/phrases/<phrase_id>` | DELETE | `delete_tts_phrase_endpoint` |
| 4750 | `/api/alerts/test` | POST | `test_alert` |
| 4833 | `/api/phone_speak` | POST | `phone_speak` |
| 4861 | `/api/list_sfx` | GET | `list_sfx` |
| 4877 | `/api/play_sfx` | POST | `play_sfx_endpoint` |
| 4919 | `/api/stop_audio` | POST | `stop_audio_endpoint` |
| 4951 | `/api/earthquake/settings` | GET,POST | `handle_eq_settings` |
| 4961 | `/api/stop_earthquake` | POST | `stop_earthquake_alert` |
| 4973 | `/api/webhook/earthquake` | POST | `earthquake_emergency_fixed_time` |
| 5157 | `/api/webhook/smoke_alarm` | POST | `smoke_alarm_webhook` |
| 5191 | `/api/emergency_status` | GET | `get_emergency_status` |
| 5199 | `/api/sync/local_users` | GET | `get_sync_local_users` |
| 5215 | `/api/get_daily_wifi_codes` | GET | `get_daily_wifi_codes` |
| 5249 | `/api/vouchers/generate` | POST | `api_generate_vouchers` |
| 5310 | `/api/vouchers/consume` | GET,POST | `api_consume_voucher` |
| 5341 | `/api/guestvoucher` | GET | `get_guest_voucher` |
| 5353 | `/api/mikrotik/redtop_active_codes` | GET | `get_redtop_mikrotik_active_codes` |
| 5412 | `/api/jellyfin/quick_connect` | POST | `jellyfin_quick_connect` |
| 5487 | `/launch/immich` | GET | `launch_immich_seamless` |
| 5491 | `/launch/jellyfin` | GET | `launch_jellyfin_seamless` |
| 5521 | `/api/camera/stream` | GET | `camera_stream` |
| 5525 | `/api/camera/snapshot` | GET | `camera_snapshot` |
| 5564 | `/api/camera/timelapse` | POST | `manage_timelapse` |
| 5622 | `/api/camera/timelapse_status` | GET | `timelapse_status` |
| 5661 | `/api/camera/download/<path:filename>` | GET | `download_3drecord` |
| 5667 | `/api/camera/delete` | POST | `delete_3drecords` |
| 6149 | `/api/printers/obico-mode` | POST | `api_printers_obico_mode` |
| 6160 | `/api/printers/power-on` | POST | `api_printers_power_on` |
| 6176 | `/api/printers/power-off` | POST | `api_printers_power_off` |
| 6209 | `/api/printers/camera/<printer_key>` | GET | `api_printer_camera_frame` |
| 6261 | `/api/printers/status` | GET | `api_printers_status` |
| 6301 | `/api/printers/toggle-monitoring` | POST | `api_printers_toggle_monitoring` |
| 6312 | `/api/printers/settings` | POST | `api_printers_settings` |
| 6338 | `/api/printers/rules` | GET,POST | `api_printer_rules` |
| 6376 | `/api/mikrotik/init_globals` | GET,POST | `api_mikrotik_init_globals` |
| 6608 | `/nas/lifepo4_shutdown` | GET,POST | `nas_lifepo4_shutdown_route` |

**Other top-level functions**

- 88 `_parse_pairs()`
- 99 `get_api()`
- 126 `cleanup_gpio()`
- 158 `_gzip_static_file()`
- 181 `compress_response()`
- 229 `_cache_get()`
- 238 `_cache_set()`
- 244 `_cache_invalidate()`
- 267 `enforce_auth_session()`
- 284 `enforce_proxy_host_fallback()`
- 314 `load_inv_fan_settings()`
- 334 `save_inv_fan_settings()`
- 340 `monitor_inverter_fan()`
- 371 `trigger_inv_tuya_device()`
- 400 `load_fan_settings()`
- 431 `save_fan_settings()`
- 440 `monitor_fan()`
- 503 `get_nas_work_mode()`
- 512 `set_nas_work_mode()`
- 519 `get_cached_cpu_temp()`
- 526 `get_system_resources()`
- 557 `save_battery_settings()`
- 569 `load_battery_settings()`
- 586 `log_event()`
- 589 `start_charger()`
- 599 `stop_charger()`
- 605 `timer_thread()`
- 626 `wake_on_lan()`
- 642 `load_app_settings()`
- 651 `save_app_settings()`
- 1508 `get_hotspot_user_for_client()`
- 1562 `is_pldt_active()`
- 1791 `_legacy_sync_blocked()`
- 1801 `_scripts_needing_missing_mount()`
- 1824 `check_sync_log()`
- 1982 `_save_jw_settings()`
- 1994 `load_jw_config()`
- 2023 `jw_timer_thread()`
- 2044 `_jw_relay_on()`
- 2047 `_jw_mark_stopped()`
- 2056 `_jw_telemetry_fresh()`
- 2060 `_jw_apply_charge_control()`
- 2087 `_jw_periodic_charge_check()`
- 2371 `flush_solar_pending()`
- 2392 `solar_watchdog_thread()`
- 2430 `solar_notice()`
- 2435 `temperature_push()`
- 2439 `_solar_alarm_channels()`
- 2454 `clean_pf_val()`
- 2462 `solar_polling_thread()`
- 2898 `load_cctv_mappings()`
- 2905 `save_cctv_mappings()`
- 2911 `execute_trickle_pulse()`
- 2930 `_cctv_signed_in()`
- 3023 `_cctv_clip_telegram()`
- 3035 `_cctv_emergency_telegram()`
- 3047 `prewarm_cctv_tts_phrases()`
- 3054 `get_cctv_alarm_manager()`
- 3166 `scan_for_power_meters()`
- 3199 `power_polling_thread()`
- 3505 `load_dito_settings()`
- 3518 `save_dito_settings()`
- 3527 `get_dito_yearly_file()`
- 3532 `load_dito_history()`
- 3542 `append_dito_hourly_delta()`
- 3566 `get_dito_hw_bytes()`
- 3601 `sync_dito_usage_delta()`
- 3630 `dito_hourly_sync_daemon()`
- 3725 `dito_reminder_thread()`
- 3901 `_normalize_mac()`
- 3904 `_is_globally_unique_mac()`
- 3910 `_classify_iot_vendor()`
- 3921 `_ros_time_to_seconds()`
- 3933 `_save_enroll_disk_state()`
- 3949 `_load_enroll_disk_state()`
- 3966 `_sync_mt_enroll_globals()`
- 4004 `_read_mt_enroll_globals()`
- 4426 `_is_env_configured()`
- 4430 `send_pushover_notification()`
- 4451 `send_cctv_pushover()`
- 4454 `get_cctv_telegram_config()`
- 4459 `get_cctv_channel_status()`
- 4470 `fetch_cctv_snapshot()`
- 4516 `_shrink_snapshot_for_telegram()`
- 4538 `_tg_extract_migrated_id()`
- 4543 `send_ntfy_cctv()`
- 4553 `send_telegram_notification()`
- 4630 `load_alert_settings()`
- 4756 `say()`
- 4938 `load_eq_settings()`
- 4947 `save_eq_settings()`
- 5046 `run_fire_sequence()`
- 5099 `smoke_alarm_local_thread()`
- 5127 `smoke_alert_is_real()`
- 5231 `load_boarder_vouchers()`
- 5241 `save_boarder_vouchers()`
- 5509 `gen_tapo_stream()`
- 5540 `is_ffmpeg_running()`
- 5558 `scheduled_timelapse_stop()`
- 5732 `save_printer_settings()`
- 5743 `_fmt_duration_hms()`
- 5752 `_fmt_est_finish()`
- 5761 `_trigger_tuya_poweroff()`
- 5774 `_elegoo_mqtt_worker()`
- 5975 `_printer_monitor_worker()`
- 6136 `_obico_alert()`
- 6416 `_flush_ram_on_exit()`
- 6435 `_flush_jw_ram_on_exit()`
- 6444 `_sigterm_handler()`
- 6452 `_sync_jw_breaker_hardware_state()`
- 6482 `_seed_jw_from_log_and_start_watchdog()`
- 6541 `load_nas_lifepo4_shutdown()`
- 6560 `save_nas_lifepo4_shutdown()`
- 6565 `_evaluate_nas_lifepo4_shutdown()`

**Background threads started**

- 597 thread `timer_thread`
- 711 thread `do_reboot`
- 848 thread `jw_timer_thread`
- 890 thread `jw_timer_thread`
- 1941 thread `do_exit`
- 2085 thread `jw_timer_thread`
- 2266 thread `jw_timer_thread`
- 2404 thread `solar_watchdog_thread`
- 2820 thread `solar_polling_thread`
- 3013 thread `execute_trickle_pulse`
- 3346 thread `power_polling_thread`
- 3642 thread `dito_hourly_sync_daemon`
- 4002 thread `_bg_ssh_sync`
- 4830 thread `run_tts`
- 4908 thread `run_sfx_player`
- 5021 thread `run_siren_sequence`
- 5121 thread `run_fire_sequence`
- 5165 thread `lambda`
- 5188 thread `hybrid_verify_and_trigger`
- 6132 thread `_printer_monitor_worker`
- 6133 thread `_elegoo_mqtt_worker`
- 6533 thread `_jw_stale_watchdog`
- 6623 thread `monitor_fan`
- 6636 thread `monitor_fan`


## auth_sessions.py (94 lines)


## backup_config.py (22 lines)

**Other top-level functions**

- 11 `load()`


## cctv_alarm.py (577 lines)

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
- 554 `status_for_role()`


## cctv_audio.py (173 lines)

**Other top-level functions**

- 40 `_member()`
- 44 `stream_names()`
- 59 `caps_for()`
- 64 `api_caps()`
- 70 `_known()`
- 75 `api_listen()`
- 104 `_clean_clips()`
- 113 `play_on_camera()`
- 122 `api_talk()`
- 153 `api_clip()`
- 168 `setup()`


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


## cctv_clip.py (181 lines)

**Other top-level functions**

- 34 `_env_flag()`
- 41 `_env_seconds()`
- 49 `build_ssh_command()`
- 61 `nas_ssh_argv()`
- 78 `clip_link_suffix()`
- 88 `_one_line()`
- 92 `telegram_stdin()`
- 97 `_default_runner()`

**Background threads started**

- 150 thread `self`


## cctv_emergency.py (199 lines)

**Other top-level functions**

- 39 `_env_cams()`
- 45 `build_command()`
- 68 `caption_for()`
- 73 `_default_runner()`

**Background threads started**

- 113 thread `self`


## cctv_ptz.py (216 lines)

**Other top-level functions**

- 47 `_cam_lock()`
- 52 `_dvrip_param()`
- 61 `dvrip_session()`
- 95 `nudge_dvrip()`
- 107 `_onvif_post()`
- 115 `nudge_onvif()`
- 130 `_tapo_has_ptz()`
- 142 `has_ptz()`
- 158 `nudge()`
- 170 `api_cctv_ptz()`
- 203 `api_cctv_ptz_cams()`
- 212 `setup()`


## cctv_ptz_home.py (162 lines)

**Other top-level functions**

- 35 `_load()`
- 44 `_save()`
- 55 `note_move()`
- 60 `home_ids()`
- 64 `run_preset()`
- 77 `tick()`
- 100 `_loop()`
- 110 `api_cctv_ptz_home()`
- 148 `setup()`

**Background threads started**

- 161 thread `_loop`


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


## movies_gate.py (86 lines)

**Other top-level functions**

- 31 `safe_next()`
- 40 `setup()`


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


## ntfy_alerts.py (183 lines)

**Other top-level functions**

- 149 `setup()`
- 157 `_admin_only()`
- 163 `ntfy_settings()`
- 176 `ntfy_test()`

**Background threads started**

- 119 thread `self`
- 138 thread `run`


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


## tests/test_access_control.py (205 lines)

**Other top-level functions**

- 26 `routes()`


## tests/test_cctv_alarm.py (357 lines)


## tests/test_cctv_audio.py (136 lines)


## tests/test_cctv_clip.py (188 lines)


## tests/test_cctv_emergency.py (167 lines)

**Other top-level functions**

- 36 `make()`
- 42 `run_sync()`


## tests/test_cctv_nas_scripts.py (123 lines)


## tests/test_cctv_ptz.py (135 lines)

**Other top-level functions**

- 16 `make_client()`


## tests/test_cctv_ptz_home.py (136 lines)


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


## tests/test_movies_gate.py (99 lines)

**Other top-level functions**

- 19 `make_app()`


## tests/test_no_private_ips.py (19 lines)


## tests/test_ntfy_alerts.py (139 lines)


## tests/test_ntfy_hooks.py (180 lines)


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


## tests/test_tv_route.py (42 lines)


## File inventory

| File | Lines | Page title |
| --- | --- | --- |
| `access_control.py` | 267 |  |
| `alert_routes.py` | 221 |  |
| `app.py` | 6640 |  |
| `auth_sessions.py` | 94 |  |
| `backup_config.py` | 22 |  |
| `backup_to_nas.sh` | 113 |  |
| `cctv_alarm.py` | 577 |  |
| `cctv_audio.py` | 173 |  |
| `cctv_clients.py` | 352 |  |
| `cctv_clip.py` | 181 |  |
| `cctv_emergency.py` | 199 |  |
| `cctv_ptz.py` | 216 |  |
| `cctv_ptz_home.py` | 162 |  |
| `generate_daily_codes.py` | 102 |  |
| `goodwe_local.py` | 210 |  |
| `hotspot_sync.py` | 359 |  |
| `hub_wake.py` | 123 |  |
| `jw_charge.py` | 88 |  |
| `make_system_backup.sh` | 90 |  |
| `movies_gate.py` | 86 |  |
| `nas_backup_status.py` | 118 |  |
| `net_monitor.py` | 106 |  |
| `ntfy_alerts.py` | 183 |  |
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
| `nas/cctv_clip.sh` | 86 |  |
| `nas/cctv_clips_mover.sh` | 34 |  |
| `nas/cctv_emergency.sh` | 125 |  |
| `py/make_backup.py` | 185 |  |
| `static/input.css` | 2 |  |
| `static/sw.js` | 43 |  |
| `static/css/alert_routes.css` | 35 |  |
| `static/css/app_setup.css` | 74 |  |
| `static/css/bg_pattern.css` | 40 |  |
| `static/css/cctv_audio.css` | 56 |  |
| `static/css/cctv_clips.css` | 94 |  |
| `static/css/cctv_ptz.css` | 80 |  |
| `static/css/christmas.css` | 57 |  |
| `static/css/custom.css` | 265 |  |
| `static/css/home.css` | 427 |  |
| `static/css/lite.css` | 31 |  |
| `static/css/motion.css` | 73 |  |
| `static/css/nav.css` | 114 |  |
| `static/css/ntfy_alerts.css` | 16 |  |
| `static/css/pages.css` | 143 |  |
| `static/css/printers.css` | 257 |  |
| `static/css/settings_subtabs.css` | 29 |  |
| `static/css/solar_health.css` | 55 |  |
| `static/css/theme.css` | 292 |  |
| `static/css/theme_light.css` | 103 |  |
| `static/css/tts_speak.css` | 42 |  |
| `static/css/tuya_tab.css` | 90 |  |
| `static/css/tv.css` | 117 |  |
| `static/css/unraid.css` | 79 |  |
| `static/js/alert_routes.js` | 163 |  |
| `static/js/app_setup.js` | 88 |  |
| `static/js/cctv-mse.js` | 284 |  |
| `static/js/cctv-player.js` | 347 |  |
| `static/js/cctv-preview.js` | 74 |  |
| `static/js/cctv_alarm.js` | 461 |  |
| `static/js/cctv_audio.js` | 188 |  |
| `static/js/cctv_clips.js` | 193 |  |
| `static/js/cctv_clips_model.js` | 99 |  |
| `static/js/cctv_clips_player.js` | 107 |  |
| `static/js/cctv_ptz.js` | 184 |  |
| `static/js/christmas.js` | 158 |  |
| `static/js/lite_mode.js` | 62 |  |
| `static/js/motion.js` | 95 |  |
| `static/js/nas_backup.js` | 180 |  |
| `static/js/nav.js` | 49 |  |
| `static/js/ntfy_alerts.js` | 79 |  |
| `static/js/obico_power.js` | 77 |  |
| `static/js/powerline.js` | 134 |  |
| `static/js/reveal.js` | 9 |  |
| `static/js/scripts.js` | 6192 |  |
| `static/js/settings_subtabs.js` | 61 |  |
| `static/js/solar_alarms.js` | 96 |  |
| `static/js/solar_health.js` | 238 |  |
| `static/js/spotify_hub.js` | 270 |  |
| `static/js/spotify_player.js` | 154 |  |
| `static/js/spotify_voice.js` | 60 |  |
| `static/js/tab_groups.js` | 34 |  |
| `static/js/tts_speak.js` | 86 |  |
| `static/js/tuya_tab.js` | 173 |  |
| `static/js/tv.js` | 184 |  |
| `static/js/tv_idle.js` | 113 |  |
| `static/js/tv_redirect.js` | 31 |  |
| `templates/index.html` | 2460 | RM OPi Control Panel |
| `templates/movies_denied.html` | 72 | Not allowed · RM Movies |
| `templates/tv.html` | 92 | RM OPi · TV |
| `tests/app_harness.py` | 62 |  |
| `tests/app_setup.test.js` | 31 |  |
| `tests/cctv_clips_model.test.js` | 74 |  |
| `tests/cctv_mse.test.js` | 49 |  |
| `tests/christmas.test.js` | 22 |  |
| `tests/enroll_escaping.test.js` | 70 |  |
| `tests/enroll_scan.test.js` | 59 |  |
| `tests/lite_mode.test.js` | 33 |  |
| `tests/printers_tab.test.js` | 43 |  |
| `tests/tab_groups.test.js` | 24 |  |
| `tests/test_access_control.py` | 205 |  |
| `tests/test_cctv_alarm.py` | 357 |  |
| `tests/test_cctv_audio.py` | 136 |  |
| `tests/test_cctv_clip.py` | 188 |  |
| `tests/test_cctv_emergency.py` | 167 |  |
| `tests/test_cctv_nas_scripts.py` | 123 |  |
| `tests/test_cctv_ptz.py` | 135 |  |
| `tests/test_cctv_ptz_home.py` | 136 |  |
| `tests/test_elegoo_mqtt.py` | 109 |  |
| `tests/test_goodwe_local.py` | 68 |  |
| `tests/test_med_admin.py` | 100 |  |
| `tests/test_med_engine.py` | 215 |  |
| `tests/test_med_schedule.py` | 100 |  |
| `tests/test_movies_gate.py` | 99 |  |
| `tests/test_no_private_ips.py` | 19 |  |
| `tests/test_ntfy_alerts.py` | 139 |  |
| `tests/test_ntfy_hooks.py` | 180 |  |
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
| `tests/test_tv_route.py` | 42 |  |
| `tests/tv.test.js` | 49 |  |
| `tests/tv_idle.test.js` | 20 |  |
| `tests/tv_redirect.test.js` | 31 |  |


## med_reminder/templates/admin.html (63 lines)


## med_reminder/templates/med_form.html (99 lines)


## med_reminder/templates/now.html (75 lines)


## templates/index.html (2460 lines)

**Tabs** (start line of each `<div id="...-tab">`; it ends just before the next one)

| Line | Tab id |
| --- | --- |
| 178 | `member-panel-tab` |
| 362 | `relay-control-tab` |
| 396 | `solar-tab` |
| 592 | `tts-tab` |
| 744 | `nas-tab` |
| 952 | `cctv-tab` |
| 997 | `printers-tab` |
| 1359 | `mikrotik-tab` |
| 1408 | `backup-tab` |
| 1418 | `unraid-tab` |
| 1444 | `settings-tab` |
| 1604 | `alerts-tab` |
| 1927 | `james-watt-tab` |
| 2069 | `info-tab` |
| 2100 | `enroll-devices-tab` |
| 2175 | `wifi-codes-tab` |
| 2194 | `hotlines-tab` |

**Landmark comments**

- 82 <!-- PWA Settings -->
- 176 <!-- 1. MEMBER TAB -->
- 357 <!-- 2. SYSTEM RESOURCES TAB -->
- 361 <!-- 5. MANUAL RELAY TAB -->
- 368 <!-- Empty container for JavaScript to populate safely -->
- 372 <!-- 3. TUYA DEVICES TAB -->
- 394 <!-- 7. SOLAR TAB (Full Hardware & Telemetry Details) -->
- 433 <!-- Solar health: cleaning, strings, inverter, grid, battery (solar_health -->
- 477 <!-- Inverter and battery alarms (solar_alarms.js) -->
- 492 <!-- Expanded 8-Card Detailed Telemetry -->
- 540 <!-- Chart Toggle Chips -->
- 574 <!-- INVERTER & BMS HEALTH METRICS GRAPH -->
- 586 <!-- 9.  EMERGENCY SETTINGS TAB -->
- 590 <!-- 10. SPEAKER TAB -->
- 600 <!-- Hidden Native HTML5 Audio Player Element -->
- 603 <!-- Output target (also used by saved phrases and the soundboard) -->
- 616 <!-- Main actions: Stop + Speak -->
- 626 <!-- Adjust voice (collapsed by default; tts_speak.js) -->
- 667 <!-- Below the fold: saved phrases + soundboard -->
- 669 <!-- SAVED PHRASES (INSTANT CACHED ANNOUNCEMENTS) -->
- 685 <!-- SEPARATE DYNAMIC SOUNDBOARD BOX FRAME SECTION WITH INTEGRATED ROUTING  -->
- 697 <!-- Dynamic audio soundboard target buttons populate here natively -->
- 705 <!-- ADD SAVED PHRASE MODAL -->
- 742 <!-- 11. NAS TAB -->
- 768 <!-- OneDrive Backup Upload (static/js/nas_backup.js, /nas/onedrive_backup/ -->
- 873 <!-- Disk 2 removed (failed drive). Set DISK2_INSTALLED = True in app.py wh -->
- 950 <!-- 12. CCTV TAB -->
- 996 <!-- 12.5 3D PRINTER CAM TAB -->
- 1007 <!-- Snapmaker U1 Card -->
- 1131 <!-- Elegoo Centauri Carbon 2 Card -->
- 1240 <!-- Tapo C100 Stream & Timelapse -->
- 1260 <!-- Recording Indicator Badge -->
- 1269 <!-- Live Stream Screen -->
- 1280 <!-- Action Controls with Auto-Stop Timer -->
- 1322 <!-- Saved Recordings & Timelapses Explorer -->
- 1355 <!-- 13. MIKROTIK TAB -->
- 1357 <!-- 13. MIKROTIK TAB -->
- 1362 <!-- Router Switcher Pill Toggle Inside Tab -->
- 1372 <!-- Priority Scripts Box -->
- 1380 <!-- Other Scripts Box -->
- 1388 <!-- System Telemetry -->
- 1396 <!-- Backups Section -->
- 1405 <!-- 14. BACKUP TAB (legacy rclone bisync; shown only when SHOW_LEGACY_CLOU -->
- 1416 <!-- 15. UNRAID TAB -->
- 1442 <!-- 16. SETTINGS TAB -->
- 1490 <!-- Spotify on the Nest Hub -->
- 1547 <!-- DITO Mobile Data Budget Config -->
- 1601 <!-- Restart: one button, then a dialog asks what to restart (admin only) -->
- 1602 <!-- 8. ALERTS (Settings → Alerts sub-tab; group in tab_groups.js) -->
- 1606 <!-- Where each alert goes (alert_routes.js) -->
- 1658 <!-- NEW: MULTI-TIME DAYTIME MUTE SCHEDULER MATRIX -->
- 1677 <!-- Added Column Header -->
- 1682 <!-- Dynamic schedule rows load here -->
- 1693 <!-- Phone notifications (ntfy_alerts.js) -->
- 1705 <!-- NEW LED STATUS INDICATOR -->
- 1752 <!-- CCTV alarm settings (Settings → Camera alarm sub-tab; cctv_alarm.js).  -->
- 1823 <!-- 4. FAN SETTINGS TAB -->
- 1826 <!-- 1. CPU FAN BOX -->
- 1860 <!-- 2. INVERTER SMART TUYA FAN BOX -->
- 1925 <!-- 6. JAMES WATT TAB (shown inside the Power group, see tab_groups.js) -->
- 1961 <!-- Settings: hidden until the ⚙ Settings button is pressed -->
- 2067 <!-- 17. ENERGY MONITOR TAB -->
- 2098 <!-- 18. ENROLL DEVICE TAB -->
- 2125 <!-- Primary Detected New IoT Devices Table -->
- 2145 <!-- Show More Toggle for Filtered / Pre-Existing / Randomized Devices -->
- 2174 <!-- 19. REVISED WI-FI CODES TAB (GUEST & HELPER ONLY) -->
- 2193 <!-- 20. EMERGENCY HOTLINES TAB -->
- 2244 <!-- VIEW 2: In-Page Detail View -->
- 2280 <!-- QR Code & Link Modal -->
- 2288 <!-- QR Code Container -->
- 2291 <!-- Action Buttons Row -->
- 2312 <!-- App setup window (app_setup.js sets the download links for the device) -->
- 2361 <!-- Mobile Swipe Hint Overlay (Solid Yellow) -->
- 2372 <!-- Translucent Floating Edge Navigation Buttons -->

**Modals**

- 706 modal `tts-phrase-modal`
- 2261 modal `safety-modal`
- 2265 modal `modal-filename`
- 2281 modal `qr-modal`
- 2306 modal `modal-toast-msg`


## templates/movies_denied.html (72 lines)


## templates/tv.html (92 lines)


## static/js/alert_routes.js (163 lines)

**Functions**

- 9 `call()`
- 18 `say()`
- 24 `el()`
- 31 `box()`
- 45 `audience()`
- 65 `row()`
- 83 `render()`
- 96 `load()`
- 109 `save()`
- 135 `test()`
- 154 `check()`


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


## static/js/cctv_alarm.js (461 lines)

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
- 150 `renderBar()`
- 188 `renderForm()`
- 268 `renderEvents()`
- 287 `apiJson()`
- 300 `fetchStatus()`
- 313 `setCctvAlarmMode()`
- 327 `saveCctvAlarmConfig()`
- 376 `testCctvAlarmChannel()`
- 396 `openCctvAlarmSettings()`
- 401 `toggleCctvAlarmDrawer()`
- 405 `watchSettingsPage()`
- 409 `check()`
- 425 `startCctvAlarmPolling()`
- 437 `stopCctvAlarmPolling()`


## static/js/cctv_audio.js (188 lines)

**Functions**

- 13 `signedIn()`
- 17 `loadCaps()`
- 27 `pickMime()`
- 32 `makeBtn()`
- 42 `buildListen()`
- 46 `stop()`
- 65 `buildTalk()`
- 69 `send()`
- 80 `finish()`
- 86 `start()`
- 119 `end()`
- 128 `buildBar()`
- 134 `say()`
- 147 `teardown()`
- 157 `sync()`
- 159 `full()`
- 169 `init()`


## static/js/cctv_clips.js (193 lines)

**Functions**

- 15 `el()`
- 22 `getJson()`
- 30 `build()`
- 68 `stateLine()`
- 79 `dayLabel()`
- 88 `render()`
- 118 `loadMore()`
- 136 `reload()`
- 171 `tryPending()`


## static/js/cctv_clips_model.js (99 lines)

**Functions**

- 19 `parseClipName()`
- 30 `parseListing()`
- 38 `mergeDays()`
- 48 `camNum()`
- 49 `fullName()`
- 52 `buildIndex()`
- 74 `filterEvents()`
- 80 `parseClipParam()`
- 87 `clipUrl()`
- 88 `sdName()`
- 89 `listUrl()`
- 90 `kindLabel()`


## static/js/cctv_clips_player.js (107 lines)

**Functions**

- 7 `create()`
- 8 `el()`
- 41 `setMode()`
- 58 `failed()`


## static/js/cctv_ptz.js (184 lines)

**Functions**

- 11 `isAdmin()`
- 15 `setStatus()`
- 21 `nudge()`
- 32 `homeAction()`
- 43 `addHomeButtons()`
- 57 `run()`
- 82 `bindButton()`
- 84 `run()`
- 92 `start()`
- 100 `stop()`
- 108 `buildPad()`
- 147 `loadPtzCams()`
- 157 `sync()`
- 168 `init()`

**Warning, defined more than once (the last one wins):** `run`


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


## static/js/lite_mode.js (62 lines)

**Functions**

- 10 `autoLite()`
- 18 `decide()`
- 27 `modernSyntax()`
- 31 `showTooOld()`
- 43 `apply()`


## static/js/motion.js (95 lines)

**Functions**

- 12 `tint()`
- 20 `ring()`
- 38 `num()`
- 40 `tick()`
- 53 `flash()`
- 76 `on()`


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


## static/js/powerline.js (134 lines)

**Functions**

- 7 `syncLine()`
- 21 `tickClock()`
- 31 `num()`
- 39 `describeFlow()`
- 49 `syncLine1()`
- 97 `syncPower()`
- 114 `applyTheme()`


## static/js/reveal.js (9 lines)

**Functions**

- 3 `toggleReveal()`


## static/js/scripts.js (6192 lines)

**Sections**

- 57 section: 1. AUTHENTICATION
- 59 section: List of all tabs in your system
- 211 section: 2. TABS LOGIC
- 261 section: 3. SYSTEM RESOURCES & VISIBILITY HELPERS
- 355 section: 4. FAN SETTINGS
- 523 section: 6. RESTART
- 561 section: 7. RELAY CONTROL
- 625 section: 8. NAS CONTROL & HEALTH
- 832 section: 9. MIKROTIK SCRIPTS & BACKUPS
- 1005 section: 10. BATTERY TIMERS
- 1046 section: 11. BACKUP MONITORING
- 1128 section: 12. MANUAL RCLONE SCRIPT FIREWALL DISPATCHER
- 1152 section: 13. UNRAID SCRIPTS
- 1269 section: 14. HDD SPIN STATUS LOGIC
- 1337 section: 15. JAMES WATT / BMS
- 2159 section: 17. CONSOLIDATED MASTER INIT
- 2162 section: SC_CENTRAL SYNCHRONIZATION AND RUNTIME BOOT
- 2518 section: 17.5 REVISED WI-FI CODES LOGIC (NATIVE SHARE & DIRECT LINK COPY)
- 2653 section: 18. WIFI CREDS FOR ESP32 (VANILLA JS - NO JQUERY)
- 2745 section: CCTV TUYA MAPPING AUTOMATION ENGINE (NICKNAMES)
- 3479 section: UNIFIED GLANCE TELEMETRY WORKER
- 3972 section: 20. GOODWE SOLAR GRAPH
- 4614 section: CCTV LIVE LIFECYCLE & TIMEOUT CONTROLLER
- 4862 section: 21. EMERGENCY HOTLINE DIRECTORY ENGINE (COMPLETE DIRECTORY)
- 5428 section: 3D PRINTER CAMERA & TIMELAPSE CONTROLLER
- 5605 section: 3D PRINTER TELEMETRY & AUTO-SHUTDOWN CLIENT
- 5700 section: 3D PRINTERS TUYA SWITCH ENGINE (CCTV COMPLIANT)
- 5986 section: URL Hash Tab Router & Refresh Persistence
- 6007 section: James Watt Ideal Diode Discharge Control
- 6128 section: 3D PRINTER LOW-OVERHEAD CAMERA FEED CONTROLLER

**Functions**

- 4 `returnToLogin()`
- 30 `getLocalLANIP()`
- 91 `logout()`
- 122 `populateSettingsMenu()`
- 151 `saveAppSettings()`
- 204 `showControlPanel()`
- 213 `showTab()`
- 263 `isPanelActive()`
- 270 `canSeeTab()`
- 277 `isTabVisible()`
- 284 `loadScriptOnce()`
- 295 `ensureChartJs()`
- 297 `ensureQrCodeJs()`
- 301 `ensureHlsJs()`
- 308 `refreshSystemResources()`
- 321 `setTxt()`
- 346 `formatBytes()`
- 357 `loadFanSettings()`
- 370 `setCpuFanLed()`
- 378 `populateFanSettings()`
- 409 `fetchCpuTemp()`
- 443 `getTuyaDevices()`
- 457 `loadInvFanSettings()`
- 527 `openRestartDialog()`
- 531 `confirmRestart()`
- 537 `restartOrangePi()`
- 542 `restartFlaskServer()`
- 563 `toggleRelay()`
- 576 `updateRelayIndicators()`
- 627 `sendNasCommand()`
- 656 `confirmNasAction()`
- 662 `updateNasStatus()`
- 708 `toggleSafetyMode()`
- 725 `updateServiceHealth()`
- 780 `toggleWorkMode()`
- 811 `fetchWorkModeStatus()`
- 840 `toggleMikrotikRouter()`
- 861 `updateMTInfo()`
- 873 `loadMikroTikScripts()`
- 920 `runMikroTikScript()`
- 940 `loadBackups()`
- 960 `openUploadModal()`
- 984 `closeModal()`
- 989 `executeUpload()`
- 1007 `saveTime()`
- 1015 `updateBattery()`
- 1048 `updateBackupStatus()`
- 1130 `triggerManualBackup()`
- 1154 `_urEl()`
- 1161 `_urStatus()`
- 1169 `_urMessage()`
- 1181 `_urHidden()`
- 1190 `loadUnraidScripts()`
- 1233 `runUnraidScript()`
- 1238 `done()`
- 1271 `updateDiskStatus()`
- 1304 `wakeDisk()`
- 1325 `setDiskWakingUI()`
- 1343 `getChartConfig()`
- 1394 `loadBMSGraph()`
- 1433 `switchJwUi()`
- 1439 `saveJwConfig()`
- 1487 `jwAction()`
- 1495 `pollJw()`
- 1551 `sendTTS()`
- 1589 `parseRateNum()`
- 1595 `formatRateParam()`
- 1600 `updateRateLabel()`
- 1609 `syncRateSliders()`
- 1623 `changeTtsRate()`
- 1632 `syncVoiceDropdowns()`
- 1643 `changeTtsVoice()`
- 1652 `saveVoiceSetting()`
- 1690 `loadAlertCacheStatus()`
- 1713 `cacheAlertPhrasesNow()`
- 1756 `loadSavedTtsPhrases()`
- 1765 `renderSavedTtsPhrases()`
- 1815 `openAddPhraseModal()`
- 1834 `closeAddPhraseModal()`
- 1839 `saveNewTtsPhrase()`
- 1877 `playSavedTtsPhrase()`
- 1921 `deleteSavedTtsPhrase()`
- 1929 `adjustTtsTabVolume()`
- 1945 `dispatchTtsAnnouncement()`
- 1955 `toggleSfxOutputRoute()`
- 1985 `loadDynamicSoundboardButtons()`
- 2007 `renderSoundboardGrid()`
- 2034 `sendPhoneTTS()`
- 2099 `triggerSoundEffect()`
- 2144 `stopAllActiveAudio()`
- 2164 `_parseHashAndCam()`
- 2177 `getRequestedHashTab()`
- 2275 `initDashboardUI()`
- 2376 `runDashboardInitialization()`
- 2386 `scheduleIdlePrefetch()`
- 2387 `runPrefetch()`
- 2524 `loadDashWifiCodes()`
- 2547 `copyDashCode()`
- 2589 `copyModalLinkOnly()`
- 2599 `legacyCopyFallback()`
- 2613 `triggerWebShare()`
- 2626 `showModalToast()`
- 2641 `closeQrModal()`
- 2655 `saveNetworkConfig()`
- 2677 `loadNetworkSettings()`
- 2702 `populateTuyaSelector()`
- 2750 `addCctvMappingRow()`
- 2795 `prebuildTuyaDropdownCache()`
- 2895 `fireCctvOverlayAction()`
- 2907 `hydrateCctvOverlayButtons()`
- 2931 `fetchCctvMappings()`
- 2932 `hydrateCctvOnly()`
- 3042 `enterFullscreen()`
- 3103 `renderMemberTuyaGrid()`
- 3127 `toggleMemberTuya()`
- 3138 `launchApp()`
- 3180 `rescanPowerMeters()`
- 3190 `pollPowerData()`
- 3252 `loadPowerGraph()`
- 3369 `updatePldtIcmp()`
- 3407 `updateDitoTelemetry()`
- 3439 `loadDitoSettings()`
- 3454 `updateIspStatus()`
- 3481 `updateDashboardGlance()`
- 3565 `loadHotspotProfileStatus()`
- 3617 `toggleHotspotProfile()`
- 3645 `setEnrollButtonsUi()`
- 3665 `updateEnrollTimerDisplay()`
- 3680 `startLocalEnrollCountdown()`
- 3692 `stopLocalEnrollCountdown()`
- 3700 `toggleFilteredDevicesDrawer()`
- 3720 `syncEnrollmentStateFromRouter()`
- 3747 `startHotspotEnrollScan()`
- 3786 `stopHotspotEnrollScan()`
- 3815 `escapeHtml()`
- 3821 `renderEnrollRow()`
- 3861 `pollHotspotEnrollCandidates()`
- 3909 `confirmHotspotEnroll()`
- 3978 `solarTimeTick()`
- 3983 `loadSolarGraph()`
- 4112 `toggleSolarDataset()`
- 4120 `applySolarPayloadToUI()`
- 4123 `setTxt()`
- 4199 `setSolarStatusBadges()`
- 4234 `updateSolarDashboard()`
- 4240 `setTxt()`
- 4322 `updateSolarLiveCards()`
- 4326 `loadAlertSettings()`
- 4365 `saveAlertSettings()`
- 4400 `testAlertAudio()`
- 4407 `addMuteScheduleRow()`
- 4445 `initRelayGrid()`
- 4449 `renderRow()`
- 4479 `loadAutomatedCctvGrid()`
- 4510 `renderCctvFrames()`
- 4596 `toggleCctvStreamQuality()`
- 4618 `destroyAllCctvStreams()`
- 4646 `parkCctvStreams()`
- 4652 `closeCctvModal()`
- 4665 `openCctvConsoleWithTimeout()`
- 4710 `setLoginState()`
- 4722 `handleGoogleAuthResponse()`
- 4773 `loadEarthquakeSettings()`
- 4799 `saveEarthquakeSettings()`
- 4816 `stopEarthquakeAlarm()`
- 4823 `testEarthquakeTrigger()`
- 4829 `testFireTrigger()`
- 4841 `pollEmergencyStatus()`
- 5100 `showHotlineDetails()`
- 5176 `backToHotlineCategories()`
- 5184 `confirmDial()`
- 5190 `triggerMenuNudge()`
- 5198 `setupMenuNudgeCancellation()`
- 5204 `killAnimation()`
- 5219 `setupSwipeTabNavigation()`
- 5229 `navigateTabs()`
- 5277 `isZoomed()`
- 5278 `swipeBlocked()`
- 5348 `submitTvQuickConnect()`
- 5387 `initSwipeHint()`
- 5409 `dismissSwipeHint()`
- 5433 `initCam3dTab()`
- 5458 `teardownCam3dTab()`
- 5471 `checkCam3dStatus()`
- 5519 `triggerCam3dTimelapse()`
- 5549 `renderVideoList()`
- 5575 `toggleSelectAllVideos()`
- 5579 `deleteSelectedVideos()`
- 5609 `initPrinterTelemetry()`
- 5616 `togglePrinterMonitoring()`
- 5630 `powerOffPrinter()`
- 5659 `powerOnPrinter()`
- 5702 `populatePrinterDropdownsFromCctvCache()`
- 5736 `fetchPrinterStatus()`
- 5912 `savePrinterRule()`
- 5988 `initHashTabRouter()`
- 6009 `updateJwDischargeBadge()`
- 6021 `initJwDischargeUI()`
- 6043 `saveJwDischargeConfig()`
- 6053 `jwDischargeAction()`
- 6089 `changeCctvStreamMode()`
- 6099 `forceAutoplayCctvIframe()`
- 6103 `kickVideo()`
- 6132 `togglePrinterCamera()`
- 6155 `pullFrame()`
- 6184 `switchElegooCamSource()`

**Warning, defined more than once (the last one wins):** `setTxt`


## static/js/settings_subtabs.js (61 lines)

**Functions**

- 12 `root()`
- 14 `select()`
- 40 `onShow()`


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


## static/js/tab_groups.js (34 lines)

**Functions**

- 19 `resolve()`
- 20 `members()`
- 23 `visibleMembers()`
- 27 `anyAllowed()`


## static/js/tts_speak.js (86 lines)

**Functions**

- 8 `isAdmin()`
- 10 `rateText()`
- 16 `voiceName()`
- 22 `updateSummary()`
- 31 `setRate()`
- 37 `applyRole()`
- 44 `applyDefaults()`


## static/js/tuya_tab.js (173 lines)

**Functions**

- 5 `_ttEl()`
- 12 `_ttSwitchLabel()`
- 21 `_ttStatus()`
- 26 `_ttCount()`
- 32 `filterTuyaDevices()`
- 40 `_ttMessage()`
- 53 `_ttSwitchRow()`
- 71 `_ttCard()`
- 104 `loadDevices()`
- 135 `runWizard()`
- 150 `sendTuyaCommand()`
- 155 `finish()`


## static/js/tv.js (184 lines)

**Functions**

- 9 `moveFocus()`
- 20 `solarView()`
- 37 `ispView()`
- 53 `setTile()`
- 58 `renderClock()`
- 64 `renderGlance()`
- 90 `pollGlance()`
- 101 `loadFrame()`
- 120 `switchCam()`
- 127 `startTimers()`
- 135 `stopTimers()`
- 140 `tiles()`
- 141 `cols()`
- 144 `openCamera()`
- 149 `closeCamera()`
- 154 `onKey()`
- 170 `init()`


## static/js/tv_idle.js (113 lines)

**Functions**

- 12 `shouldIdle()`
- 16 `driftPosition()`
- 34 `copy()`
- 36 `refresh()`
- 54 `drift()`
- 62 `enter()`
- 76 `exit()`
- 86 `onInput()`
- 103 `init()`


## static/js/tv_redirect.js (31 lines)

**Functions**

- 7 `isTvAgent()`
- 11 `decide()`
- 19 `maybeGo()`


## tests/app_setup.test.js (31 lines)


## tests/cctv_clips_model.test.js (74 lines)

**Functions**

- 5 `f()`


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


## tests/lite_mode.test.js (33 lines)


## tests/printers_tab.test.js (43 lines)

**Functions**

- 11 `openPrintersTab()`


## tests/tab_groups.test.js (24 lines)


## tests/tv.test.js (49 lines)


## tests/tv_idle.test.js (20 lines)


## tests/tv_redirect.test.js (31 lines)

