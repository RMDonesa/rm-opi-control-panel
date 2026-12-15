# ntfy phone alerts

- Server: container `ntfy` on the NAS, port 8095. Settings `server.yml` (copy in this folder) at
  `/mnt/cache_drive/appdata/ntfy/etc/`; Unraid template `my-ntfy.xml`. Data (logins, stored alerts): `../data/`.
- Public: `https://ntfy.rmdonesa.com`, Cloudflare tunnel `OrangePi-Web` straight to port 8095. Do not put Cloudflare
  Access in front of it: the phone apps cannot pass that login. ntfy itself refuses anyone without a login.
- Logins: run `bash scripts/ntfy_setup.sh` on the Mac. Then recreate the panel container (a restart does not re-read `.env`).

| Login | Can read | Can send |
| --- | --- | --- |
| `rey` (admin) | everything | everything |
| `family` | all six topics | nothing |
| `papa` | all six topics + his medicine topic `med-f42f35` | nothing |
| `med-app` | nothing | `med-*` topics (medication reminder) |
| `opi-panel` | nothing | all six topics + `admin` |

Topics: `isp`, `solar`, `earthquake`, `fire`, `other`, `cctv`, plus `admin` for alerts set to "Admin only"
on the Alerts tab (`alert_routes.py`). Only `rey` reads `admin`; subscribe to it on the admin phone.
Which alerts go to ntfy at all is set per alert on the Alerts tab; the old per-topic switches are no longer used.

## Phone
1. Install the ntfy app. In its settings set the default server to `https://ntfy.rmdonesa.com` and add your login.
2. Subscribe to each topic by name. Each topic can have its own sound or be muted in the app.
3. Earthquake and fire come as priority 5. On the phone, allow ntfy to break through Do Not Disturb / Focus.

### iPhone: messages in the app but no pop-up
Checked 2026-12-15: the server and the wake-up signal worked; the iPhone settings were hiding it.
- Settings > Notifications > ntfy: Allow Notifications, Lock Screen + Notification Center + Banners, Banner Style
  Persistent, Sounds, Time Sensitive. If ntfy is not listed, reinstall the app and tap Allow.
- Not in Scheduled Summary; allowed in every Focus. No banner shows while the ntfy app is open.
- Server side check: add `log-level: debug` to server.yml, `docker kill -s HUP ntfy`, send a test. Look for
  "Publishing poll request to https://ntfy.sh/..." and, seconds later, the phone's `GET /<topic>/json?poll=1&id=...`.
  Remove the line and send HUP again afterwards.

## Change who receives what
The ntfy app keeps **one login per server** on a phone, so a phone that needs house alerts and
medicine reminders uses one login that can read both (that is why `papa` also reads the house topics).
The source of truth is the NAS; these scripts set the same rules again on a re-run:
`scripts/ntfy_setup.sh` (`family`, `opi-panel`) and `scripts/med_setup.sh` (patient, `med-app`).
Change a script too when you change access by hand, or a later re-run undoes it.
On the NAS: `docker exec ntfy ntfy access family isp read-only` (or `deny` to remove). `docker exec ntfy ntfy access` lists it.
Another person: `docker exec -it ntfy ntfy user add NAME`, then give topics the same way.
