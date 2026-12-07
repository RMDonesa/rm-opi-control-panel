# RM OPi Control Panel

A self-hosted home automation dashboard that runs on an **Orange Pi Zero 3**. It's a single Flask app in Docker that brings my homelab, solar system, smart-home devices and network gear together on one page, usable from a phone as a PWA.

> Built for my own house, so some parts assume my hardware. It's published as a portfolio piece and a reference. It isn't a plug-and-play product.

## What it does

- **Solar & battery monitoring:** live GoodWe hybrid inverter data (via the SEMS portal API) and LiFePO4 BMS readings, with smart charge control
- **GPIO relay control:** an 8-channel relay board driven straight from the Orange Pi's GPIO pins
- **Smart home:** local Tuya control with TinyTuya, plus smoke-alarm and earthquake alert webhooks with push notifications (Pushover / Telegram)
- **Network:** MikroTik RouterOS integration over SSH for hotspot user enrollment, daily guest codes and network health monitoring
- **Homelab:** NAS status, Wake-on-LAN, safe NAS shutdown, Immich and Jellyfin integration (Jellyfin Quick Connect for family accounts)
- **Media:** Spotify playback control for a Nest Hub
- **3D printing:** print-completion monitoring with automatic printer shutdown
- **Access control:** Google Sign-In with an email allow-list and admin/member roles

## Stack

Python · Flask · Paramiko · TinyTuya · Docker / Docker Compose · vanilla JS · Orange Pi Zero 3 (Armbian) · MikroTik RouterOS · Cloudflare Tunnel

## Project layout

```
app.py               Flask app: routes and integrations
sems_client.py       GoodWe SEMS API client
hotspot_sync.py      MikroTik hotspot user sync
generate_daily_codes.py  Daily guest/helper hotspot codes
net_monitor.py       Network health checks
jw_charge.py         Battery charge logic
spotify_*.py         Spotify / Nest Hub control
tuya_power.py        Local Tuya relay helpers
templates/ static/   Dashboard UI (PWA)
docker/              Dockerfile + compose file for the Orange Pi
tests/               pytest / JS tests
```

## Running it

```bash
cp .env.example .env        # fill in your own values
cd docker
docker compose up -d --build
```

The compose file mounts host devices (`/dev`, `/sys`) and runs privileged so the app can reach the GPIO pins, which means it expects an Orange Pi or similar SBC. Every credential, device key and account comes from `.env`. Nothing secret is stored in the code.

## Security notes

- Secrets live only in `.env`, which is git-ignored. `.env.example` lists every variable the app uses.
- The dashboard is exposed through a Cloudflare Tunnel and sits behind Google Sign-In. No ports are opened on the router.

## License

MIT

---

Maintained by Rey Maurice Donesa: Systems, Network, IoT & Solar Automation in General Santos City (https://rmdonesa.com/builds/solar-inverter-cooling-dashboard/).
