# Device tokens: rollout

Devices cannot sign in with Google, so each group sends its own secret in a header:
`X-Device-Token: <secret>`. Never put it in the URL, because URLs end up in logs.

| Group | Device to update | Routes | Change |
| --- | --- | --- | --- |
| `SMOKE` | Home MikroTik smoke script (confirm it is the sender) | `/api/webhook/smoke_alarm` | Add the header |
| `EARTHQUAKE` | MacroDroid phone | `/api/webhook/earthquake` | HTTP Request action: add the header |
| `MIKROTIK` | Home MikroTik ISP script and hotspot login script | `/api/isp_status`, `/api/vouchers/consume`, `/api/mikrotik/init_globals` | Add the header, and change GET to POST |
| `BMS` | Battery ESP32 | `/bms/update` | Add the header in the firmware |
| `SYNC` | Redtop OPi (offline now) | `/api/sync/local_users` | Same `DEVICE_TOKEN_SYNC` in its `.env`, plus the new `hotspot_sync.py` |
| `NAS_WEB` | Redtop pages on the NAS: voucher generator and viewer | `/api/vouchers/*`, `/api/guestvoucher`, `/api/mikrotik/redtop_active_codes` | PHP sends the header. The generator calls from the browser today, so it needs a small PHP page in between: a token in page JavaScript is public |

MikroTik example (address and query as they are now):
`/tool fetch url="http://10.0.100.40:5000/api/isp_status?active=pldt" http-method=post http-header-field="X-Device-Token: $OpiToken" output=none`

If a script already has `http-header-field`, add the token to it with a comma.

## Grace period
`DEVICE_TOKEN_GRACE` in `.env` lists groups that may still call without a token. Only calls made straight to the
Pi count. Anything that came through the proxy, so all internet traffic, always needs the token.
**If the variable is missing, every device without a token is refused, alarms included.** Set it before deploying.

Each tokenless call is logged once an hour per caller in `logs/error.logs`: `[ACCESS] no token yet: ...`.
Until a group leaves the list, any device on the home network can call its routes, as it can today.

## Steps
1. On the Pi, add the six `DEVICE_TOKEN_*` values and the full `DEVICE_TOKEN_GRACE` line to `.env` (see
   `.env.example`). Make each secret with `openssl rand -hex 24`.
2. Deploy in the daytime with nothing printing or charging. This is a rebuild (new modules), and restarting the app
   switches all the Pi's relays off.
3. Check on the home network: login, CCTV, battery readings, alerts, a voucher.
4. Paste `docs/npm/opi-host8-advanced.conf` into NPM (removes `/wifi_api/`).
5. Check from the public address, without login: `/load_devices`, `/jw/network_settings`, `/mikrotik_backups`,
   `/mikrotik_scripts`, `/api/sync/local_users` must all answer 401. Then run HostedScan without a login.
6. Update one device at a time: add the header, trigger it once, then take its group out of `DEVICE_TOKEN_GRACE` and
   run `docker compose up -d` (a plain restart does not re-read `.env`). Trigger it again to prove the token works.
   Do `SMOKE` last, with a real test alarm.
7. Change the secrets that were public: battery Wi-Fi password, Tuya keys (pair the devices again), and any
   passwords inside the MikroTik backups and scripts.

Rollback: `git reset --hard <old commit>` on the Pi, then rebuild. No data files change format.
