# Code map: RM OPi Control Panel

Read this first in every session, instead of scanning the code. Each feature below lists its tab, backend, frontend and data. To get exact line numbers, grep the generated index, then read **only** that line range:

```
grep -n -i "solar" docs/CODEMAP.generated.md
```
Then, for example, read app.py lines 1947-2010 only. Never read app.py (5.6k lines) or scripts.js (5.7k lines) whole.

## Where things live
- **Backend:** `app.py`, one Flask file in numbered sections (`# 7. ... SOLAR ENGINE`). Helper modules: `sems_client.py` (GoodWe SEMS API), `net_monitor.py`.
- **Frontend:** `templates/index.html`. Each tab is a `<div id="<name>-tab" class="tab">`. Logic is in `static/js/scripts.js` (plus `static/js/powerline.js`, `nav.js` tab motion, `motion.js` tap rings/value ticks/relay flash with `static/css/motion.css`, `christmas.js` Dec 1 to Jan 6 decorations with `static/css/christmas.css`; test: `node --test tests/christmas.test.js`). Styling is Tailwind classes inline, with custom styles in `static/css/custom.css`. Never edit `tailwind.min.css`, `chart.min.js` or `qrcode.min.js`.
- **App shell:** `showTab()`, `initHashTabRouter()`, `navigateTabs()`, `setupSwipeTabNavigation()`. Polling loops start in `runDashboardInitialization()`. PWA: `static/sw.js`, `static/manifest.json`.
- **Cron scripts on the host** (not the web app): `hotspot_sync.py`, `generate_daily_codes.py`, `backup_to_nas.sh`, `py/make_backup.py`, `make_system_backup.sh` (backup paths: `backup_paths.conf`).
- **Runtime data** (gitignored, on the Pi only, never read): `config/`, `tuya/`, `mikrotik/`, `solar/`, `data/`, `logs/`, `timelapse/`.

## Feature map
Search terms are starting points for `grep -n`. ⚠ = controls real hardware: ask before changing it.

| Feature | HTML tab id | Backend (app.py) | Frontend (scripts.js) | Runtime data |
| --- | --- | --- | --- | --- |
| Home / member glance | `member-panel-tab` | `/api/glance`, `/api/isp_status` | `updateDashboardGlance`, `renderMemberTuyaGrid`, `toggleMemberTuya`, `launchApp` | — |
| Spotify on Nest Hub ⚠ (Tuya ON) | `member-panel-tab` (play box `#sp-query`); card in `settings-tab` | `/api/spotify/play`, `/api/spotify/control`, `/api/spotify/now` (`spotify_controls.py`, JS `static/js/spotify_player.js`, voice `static/js/spotify_voice.js`, idle auto-off + voice auto-on `spotify_idle.py` + `data/spotify_idle.json`), `/api/spotify/settings`, `/api/spotify/wake_login`, `/api/spotify/wake_connect`, `/spotify/login`, `/spotify/callback`; logic in `spotify_hub.py`, `hub_wake.py`, `spotify_desktop.py`, `tuya_power.py` | `static/js/spotify_hub.js`: `spotifyPlay`, `spotifyControl`, `loadSpotifySettings`, `saveSpotifySettings`, `startSpotifyWake`, `finishSpotifyWake` | `config/spotify_hub.json`, `data/spotify_token.json`, `data/spotify_desktop_token.json`, `data/spotify_pending_logins.json` |
| Relays ⚠ | `relay-control-tab` | §1 hardware/WiringPi; `/toggle_relay`, `/control_relay`, `/relay_status` | `toggleRelay`, `updateRelayIndicators`, `initRelayGrid` | — |
| James Watt battery and BMS ⚠ | `james-watt-tab` | §7: `/jw/*`, `/bms/*`; §4: `/battery/<id>/*`, `/battery_settings` | `pollJw`, `jwAction`, `saveJwConfig`, `loadBMSGraph`, `jwDischarge*` | `solar/jw_config.json`, `solar/james_watt_*` |
| Solar (GoodWe) | `solar-tab` | §7 solar engine: `/solar/live`, `/solar/graph_data`, `/api/toggle_solar`; threads `solar_polling_thread`, `solar_watchdog_thread`; `sems_client.py` | JS section "GOODWE SOLAR GRAPH": `loadSolarGraph`, `updateSolarDashboard`, `applySolarPayloadToUI`, `updateSolarLiveCards`, `toggleSolarDataset` | `solar/solar_data.csv` |
| Power meters | `info-tab` | §9: `/power/live`, `/power/rescan`, `/power/graph` | `pollPowerData`, `loadPowerGraph`, `rescanPowerMeters`, `powerline.js` | `tuya/power_history.json` |
| Alerts and Pushover | `alerts-tab` | `/api/alerts`, `/api/alerts/test`; "PUSHOVER & ESCALATION" | `loadAlertSettings`, `saveAlertSettings`, `testAlertAudio`, `addMuteScheduleRow` | `config/alert_settings.json` |
| Earthquake and smoke ⚠ | `alerts-tab` (settings); alarm banner on `member-panel-tab` | "EARTHQUAKE EMERGENCY ALARM"; §10.5 smoke daemon; `/api/webhook/earthquake`, `/api/webhook/smoke_alarm`, `/api/emergency_status` | `loadEarthquakeSettings`, `pollEmergencyStatus`, `testFireTrigger`, `stopEarthquakeAlarm` | `config/earthquake_settings.json` |
| TTS and soundboard | `tts-tab` | `/api/speak`, `/api/phone_speak`, `/api/tts/cache`, `/api/tts/phrases/*`, `/api/list_sfx`, `/api/play_sfx`, `/api/stop_audio`; `tts_engine.py`, `tts_phrases.py` | `sendTTS`, `sendPhoneTTS`, `changeTtsVoice`, `saveVoiceSetting`, `cacheAlertPhrasesNow`, `loadSavedTtsPhrases`, `playSavedTtsPhrase`, `renderSoundboardGrid`, `triggerSoundEffect`, `stopAllActiveAudio` | `audio/sounds/`, `audio/tts_cache/`, `audio/tts_phrases/`, `config/tts_phrases.json` |
| NAS (Unraid) ⚠ | `nas-tab` | §5: `/nas/*`, `/nas_status`, `/nas/lifepo4_shutdown` | `sendNasCommand`, `updateNasStatus`, `updateDiskStatus`, `wakeDisk`, `toggleWorkMode` | `config/nas_state.json`, `config/nas_lifepo4_shutdown.json` |
| OneDrive Backup Upload card | `nas-tab` (`#od-card`) | `/nas/onedrive_backup/status` (60 s cache, sizes 10 min), `/nas/onedrive_backup/log`, `/nas/onedrive_backup/run` (starts NAS script `backups-to-onedrive`); logic in `nas_backup_status.py` | `static/js/nas_backup.js`: `loadOneDriveBackupCard`, `toggleOneDriveLog`, `runOneDriveUploadNow` | NAS `.../rclone/logs/backups_to_onedrive.{status.json,log}`, `data/opi_backup_status.json` |
| Unraid scripts | `unraid-tab` | `/unraid/scripts`, `/unraid/run_script` | `loadUnraidScripts`, `runUnraidScript` | — |
| Orange Pi backups → NAS | host cron (no tab) | `backup_to_nas.sh` (rsync `-a --delete` per category to NAS `opi/<category>/`, keep 4), `py/make_backup.py` (flask snapshot, Sat 02:30), `make_system_backup.sh` (system snapshot, Sat 02:45: Pi-hole teleporter, MariaDB dump, Homebridge, obico/OctoEverywhere, LIRC, nginx, systemd units, keys); categories `flask redtop system`; all paths in `backup_paths.conf` via `backup_config.py` | status shown on the OneDrive card | `/home/orangepi/backups/<category>/`, `data/opi_backup_status.json` |
| Legacy cloud sync (hidden) | `backup-tab`, only rendered when `SHOW_LEGACY_CLOUD_SYNC = True` in app.py | `/rclone_status` (404 while off); `_legacy_sync_blocked` guards `/unraid/scripts` + `/unraid/run_script` | `updateBackupStatus`, `triggerManualBackup` | — |
| CCTV & Person Alarm | `cctv-tab` (`#cctv-alarm-bar`, `#cctv-alarm-drawer`) | §8: `/cctv/<path>` (pooled MediaMTX proxy), `/api/cctv_tuya/*`, `/api/cctv_alarm/{status,arm,config,test}`, `fetch_cctv_snapshot`, `send_telegram_notification` (supergroup auto-migrate); `cctv_clients.py` (DVRIP + Tapo gSOAP ONVIF), `cctv_alarm.py` (per-cam schedules/filters + TTS auto-cache via `tts_engine.prewarm_phrases_async`) | `loadAutomatedCctvGrid`, `renderCctvFrames` (`?cam=<id>#cctv-tab` fullscreen focus + `hydrateCctvOverlayButtons`), `attachCctvHls`, `fireCctvOverlayAction`, `sendPtzCmd`; `static/js/cctv-player.js`, `static/js/cctv_alarm.js` | `tuya/cctv_tuya_mappings.json`, `config/cctv_alarm.json` |
| 3D printers and Tapo cam ⚠ | `printers-tab` | `/api/printers/*`; §13.5 `/api/camera/*`; threads `_printer_monitor_worker`, `_elegoo_mqtt_worker` | `fetchPrinterStatus`, `savePrinterRule`, `initCam3dTab`, `triggerCam3dTimelapse` | `config/printer_*.json`, `timelapse/` |
| MikroTik router ⚠ | `mikrotik-tab` | §6: `/mikrotik_*`, `/api/mikrotik/*`, `/mikrotik_backups`, `/upload_backup_to_mt` | `loadMikroTikScripts`, `runMikroTikScript`, `updateMTInfo`, `loadBackups`, `toggleMikrotikRouter` | `mikrotik/` |
| Hotspot IoT enrollment ⚠ | `enroll-devices-tab` | "MIKROTIK MAIN-HOTSPOT IOT ENROLLMENT": `/api/hotspot/*` | `startHotspotEnrollScan`, `pollHotspotEnrollCandidates`, `confirmHotspotEnroll`, `renderEnrollRow` | `mikrotik/mikrotik_data/` |
| Wi-Fi codes and vouchers | `wifi-codes-tab` | §12.5/§12.6: `/api/get_daily_wifi_codes`, `/api/vouchers/*`, `/api/guestvoucher`, `/api/mikrotik/redtop_active_codes`; cron `generate_daily_codes.py`, `hotspot_sync.py` | `loadDashWifiCodes`, `copyDashCode` | `mikrotik/daily_wifi_codes.json`, `mikrotik/Vouchers.json` |
| ISP status and DITO data | status cards on `member-panel-tab`; DITO budget in `settings-tab` | `/api/isp_status`, `/api/pldt_icmp`; §11 `/api/dito/*` | `updateIspStatus`, `updatePldtIcmp`, `updateDitoTelemetry`, `loadDitoSettings` | `config/isp_status.json`, `data/dito/` |
| Settings | `settings-tab` | `/api/app_settings`, fan routes, `/jw/network_settings`, `/api/dito/settings` | `populateSettingsMenu`, `saveAppSettings`, `loadFanSettings`, `loadInvFanSettings`, `saveNetworkConfig` | `config/app_settings.json`, `config/fan_settings.json` |
| Hotlines | `hotlines-tab` | none (frontend only) | `showHotlineDetails`, `confirmDial` | — |
| Login (Google) | grep `login` | `/login`, `/logout` (JSON POST only), `enforce_auth_session` before_request; "GOOGLE OAUTH SECURITY WHITELIST"; `auth_sessions.py` (sid registry, per-request Secure cookie) | `handleGoogleAuthResponse`, `setLoginState`, `logout`; `.login*` in `home.css`; `sw.js` network-only | `data/auth_sessions.json` |
| Jellyfin and Immich | setup modal near the end of index.html (grep `Instructions`) | §14: `/api/jellyfin/quick_connect`, `/launch/*` | `submitTvQuickConnect`, `launchApp`, `openInstructionsModal` | — |

## Rules when changing code
- A new Flask route goes in the matching app.py section. A new UI tab is a `<div id="<name>-tab" class="tab hidden ...">`, plus a menu entry and a `showTab` hook.
- A new `.py` module must also be added to `volumes:` in `docker/docker-compose.yml`, or the container won't see it.
- After adding, moving or renaming a feature, route, tab or function: run `python3 scripts/codemap.py`, and update the feature map above if a row changed. The `/handoff` skill does this.
