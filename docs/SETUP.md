# Setup log (Dec 3, 2026)

## Repos (all private, github.com/RMDonesa)
- `mikrotik-saas`: template repo; source for `~/projects/new-project.sh`.
- `rm-opi-control-panel`: this repo (Flask dashboard on the Orange Pi).
- `rmdonesa-website`: empty; website code still to be imported from the NAS.
- New repo with the same AI setup: `~/projects/new-project.sh <name>` (copies .agents, .claude, AGENTS.md, .gitignore, skills-lock.json; creates a private GitHub repo).

## AI tooling
- Skills live once in `.agents/skills/` (Antigravity reads it); `.claude/skills/` holds symlinks for Claude.
- Installed: grill-me, grilling, caveman, karpathy-guidelines, impeccable, frontend-design, web-design-guidelines, n8n-*, plus local `handoff`.
- Local skills: `/handoff` (end of session), `/deploy-opi` (deploy to the Pi, after Part 7).
- Add more: `npx -y skills@latest add <owner/repo> --skill <name> -a claude-code -a antigravity -y`
- `CLAUDE.md` is a symlink to `AGENTS.md`. `.claude/settings.json` denies reading secrets.

## Access
- Mac `~/.ssh/config`: `opi` = root@10.0.100.40, `nas` = root@10.0.100.5 (key auth).
- GitHub CLI `gh` logged in as RMDonesa (HTTPS).

## Secrets migration
- First import accidentally pushed secrets; that GitHub repo was deleted and recreated clean.
- 21 credentials moved from code into `.env` (names in `.env.example`); compose loads `env_file: ../.env`.
- Gitignored runtime/secret paths: see `.gitignore` (tuya/, mikrotik/, config/, logs/, SSH keys, fstab, old .duckversions copies).
- Optional hardening: replace the Pi's old `id_rsa` and the NAS SMB password (they were briefly in a private repo).

## Deploy via git (Part 7, done 2026-12-03)
- `/home/orangepi/flask` on the Pi is a git checkout of this repo (read-only deploy key `/root/.ssh/github_deploy`, used via `/root/.ssh/config`).
- `.env` copied to the Pi (chmod 600); the container loads it through `env_file`, verified with `docker exec`.
- Root cron jobs run through `run_with_env.sh` (generate_daily_codes, hotspot_sync x3, py/make_backup.py, backup_to_nas.sh). Previous crontab: `/root/crontab.bak` on the Pi.
- Pre-git backup of the whole folder: `/home/orangepi/flask-backup-before-git.tgz` on the Pi (delete after a week of stable running).
- Future deploys: `/deploy-opi` skill (git pull + restart or rebuild).
- Known issue: `patch_goodwe.py` has non-breaking spaces (SyntaxError); one-off script, not used by the app.

## Still to do
- Import the website from the NAS into `rmdonesa-website` (same flow: rsync dry run, secret scan, commit).
- Optional: replace the Pi's old `id_rsa` and the NAS SMB password.

## LAN DNS for opi.rmdonesa.com (Pi-hole, 2026-12-10)
- Home devices reach the dashboard directly via NAS Nginx Proxy Manager (`10.0.100.5`, proxy host 8, Let's Encrypt cert `npm-6`) instead of hairpinning through Cloudflare (~0.45 s → ~0.03 s per CCTV request).
- Pi-hole (on the Pi, v6) `misc.dnsmasq_lines`, one `local=` + `address=` pair per name:
  `local=/opi.rmdonesa.com/` + `address=/opi.rmdonesa.com/10.0.100.5`, same for `nas.rmdonesa.com`, `photos.rmdonesa.com` (Immich, NPM host 4) and `media.rmdonesa.com` (Jellyfin, NPM host 5; added 2026-12-11); also `dns`, `movies`, `redtop`, `spool`, `n8n` (added 2026-12-11; ~0.5 s via Cloudflare → ~0.05 s local)
- Left on Cloudflare on purpose: `ai` (Cloudflare Access login required even at home; NPM returns 502 locally), `printer` (NPM host 15 uses cert `npm-9`, which only covers print./spool., so local HTTPS fails; add printer to a cert first), apex `rmdonesa.com` (`local=/rmdonesa.com/` would also capture every subdomain), `momocute.fyi` (different domain, served on NAS :8087).
- Cloudflare Access: `nas`, `redtop`, `dns` have a bypass policy for the home public IPs, so going local changes no login at home. Tailscale clients away from home also skip the Access login for these names (they resolve via Pi-hole).
- Set in the web UI: Settings → All settings (Expert mode) → Miscellaneous → `misc.dnsmasq_lines`, or `pihole-FTL --config misc.dnsmasq_lines` (replaces the whole list). Only add a name that has an NPM proxy host with HTTPS; test first with `curl --resolve <name>:443:10.0.100.5 https://<name>/`.
- Why not a Pi-hole "Local DNS Record": it only overrides the A record. Cloudflare's AAAA and HTTPS (ECH) records still pass through, so Chrome/Safari try Cloudflare-only ECH against the NAS and fail. `local=` stops forwarding, so AAAA/HTTPS come back empty.
- `player.rmdonesa.com` has no local record (removed 2026-12-10). It is a leftover: still a route in the Cloudflare tunnel (`OrangePi-Web` → `http://10.0.100.5:80`) and a name on NPM cert `npm-2`, but NPM has no proxy host for it, so it only shows NPM's "Default Site" page. Nothing in this repo uses it. Either delete the tunnel route + DNS record, or add an NPM proxy host for whatever it should serve, then a `local=`/`address=` pair.
- Away from home: Tailscale clients use Pi-hole and reach `10.0.100.0/24` via the Pi's subnet route; everyone else uses Cloudflare as before.
- Rollback: `ssh opi 'pihole-FTL --config misc.dnsmasq_lines "[]" && pihole restartdns'` (backups: `/etc/pihole/pihole.toml.bak-20261210-*`).

## Camera streams behind dashboard sign-in (2026-12-11)
- NPM host 8 `/cctv/` (MediaMTX), `/cctv-ws` (go2rtc) and `/onvif-api/` use nginx `auth_request` to Flask `/api/cctv_auth` (204 signed in, 401 not). Flask's own `/cctv/` proxy checks the session too.
- The host 8 Advanced config lives in [`docs/npm/opi-host8-advanced.conf`](npm/opi-host8-advanced.conf); paste it in the NPM UI (never edit `8.conf`). Deploy Flask first.
- Still open on the LAN without login: MediaMTX `10.0.100.5:8888` and go2rtc `:1984` directly (not through NPM).

## Camera conversion on the NAS graphics chip (2026-12-26)
- Cameras 54, 79 and 93 send only HEVC on their low stream (79 and 93 cannot send H.264), so go2rtc converts them to H.264 all day. The Intel N100 graphics chip now does it: all camera work fell from about 32% to 8% of one CPU core.
- Two parts, both needed: the Unraid `go2rtc` template has Extra Parameters `--device=/dev/dri:/dev/dri`, and `go2rtc.yaml` uses `ffmpeg:<cam>_low#video=h264#hardware=vaapi` with an `h264/vaapi` line under `ffmpeg:` (keyframe every 12 frames, about 1 s). Without the device, these three cameras have no live video.
- Cameras added from Settings get the same source (`_h264_copy` in `cctv_probe.py`).
- Rollback on the NAS: copy `go2rtc.yaml.bak-20261226-vaapi` (same folder) over `go2rtc.yaml` and `/boot/config/plugins/dockerMan/my-go2rtc.xml.bak-20261226-vaapi` over `templates-user/my-go2rtc.xml`, then run `/usr/local/emhttp/plugins/dynamix.docker.manager/scripts/rebuild_container go2rtc`. This also undoes any camera added since.

## NAS hard disk sleeps except on disk days, Wed and Sun (2026-12-26)
- Goal: `main_data` (the 12 TB hard disk) is not woken every night. Spin-down delay is 3 hours (was the 9-hour default), so the Wednesday jobs from 01:15 to 04:50 need one spin-up. Checked 2026-12-26 with a 1-hour delay: it spun down 1 hour after its last use and stayed down for the 20 minutes watched; then set to 3 hours.
- Every day, SSD only: billing database 03:30, 3D shop 02:40 and `Daily_OneDrive_Backup` 03:45 write to `/mnt/cache_drive/backups/daily` and upload from there with `rclone copy`. Snapshot of `cache_drive/appdata` 01:15.
- Wed and Sun: `nas-tools/disk_day_mirror.sh` copies that folder to `main_data/backups` (no delete; billing copies older than 14 days and shop zips older than 30 are removed). Also `main_data` snapshots, `CCTV_Clips_Mover` 03:35, `Immich_OneDrive_Upload` 04:30, `Redtop_Backup_Age_Check` 04:50.
- Sun 03:00 `backups-to-onedrive` runs the mirror first; without it, old hard disk copies would replace newer ones on OneDrive. It is the only job that removes old files there (limit 40 per run).
- Trade-off: new Immich photos can wait up to 4 days for their OneDrive copy.
- Still wakes the disk: opening Jellyfin, saved clips or full-size photos, new Immich photos, app updates of the shop or billing app, the weekly Redtop and Mac backups arriving, the scrub on the 8th.
- Immich integrity checks (missing files, untracked files, checksums) run Wed 04:45. Jellyfin scans its library Sun 05:00; its Trickplay and Chapter Images tasks have no schedule (run them by hand).
- User Scripts keeps two schedule files, `/boot/config/plugins/user.scripts/schedule.json` and `/tmp/user.scripts/schedule.json`. Change both, plus `customSchedule.cron`, then run `update_cron`; a stale copy can drop jobs when Apply is clicked.
- Rollback on the NAS: `/boot/config/plugins/user.scripts.bak-20261226/` (scripts, `schedule.json`, `customSchedule.cron`), `/boot/config/main_data.cfg.bak-20261226` (the live file is `/boot/config/pools/main_data.cfg`). Jellyfin: in `/mnt/cache_drive/appdata/Jellyfin/config/ScheduledTasks/` delete `64f5f44c-*.js` and `4e6637c8-*.js`, restore `7738148f-*.js` from `../ScheduledTasks.bak-20261226/`, then restart Jellyfin.

## Billing behind dashboard sign-in (built 2026-12-26, NOT live yet)
- `redtop.rmdonesa.com` works like movies (next section), with its own rules: `billing_gate.py`, config [`docs/npm/redtop-advanced.conf`](npm/redtop-advanced.conf).
- `.env` on the Pi: `BILLING_USERS="a@example.com,b@example.com"`. The same emails must also be in `WHITELISTED_USERS`. Empty = nobody. After a change run `docker compose up -d` in the `docker` folder on the Pi: "Restart Flask" keeps the OLD list, so a removed person would keep access. Then check it.
- Each device stays signed in for 1 year after its last use (`data/billing_devices.json`), also after a dashboard logout. Remove one, or all of a person (lost phone), in Settings, System, Billing devices; that also ends the person's dashboard logins.
- Order: deploy Flask and set `BILLING_USERS` first, then in one NPM save paste the config and set Access List to "Publicly Accessible". Before that save, check in the generated host file that "Cache Assets" adds no location of its own. Undoing the Flask side needs `docker compose up -d --build`, not a plain restart: the container mounts `billing_gate.py`. Back, or if the Pi is down: empty the box and select the password list, in one save.

## Movies behind dashboard sign-in (2026-12-15)
- NPM host 10 (`movies.rmdonesa.com`) asks Flask on every request (`auth_request` → `/api/movies_auth`). Config: [`docs/npm/movies-host10-advanced.conf`](npm/movies-host10-advanced.conf), paste in the NPM UI after deploying Flask and after copying [`docs/npm/movies-http-top.conf`](npm/movies-http-top.conf) to NPM's `data/nginx/custom/http_top.conf` (cache zone; a "yes" is cached 60 s, so logout locks movies within a minute).
- Not signed in → `opi.rmdonesa.com/movies/go`: whitelisted login gets a 2-minute ticket → `movies.rmdonesa.com/_gate/enter` sets a 30-day `movies_pass` cookie; otherwise the "Not allowed" page. Logout or whitelist removal revokes it (code: `movies_gate.py`).
- Cloudflare Access app "Movies" deleted 2026-12-15 (the dashboard login replaces it; settings saved outside the repo in `~/cf-backups/`). Zone cache rule "movies.rmdonesa.com: never cache" keeps Cloudflare from serving a cached file past the gate; keep it while the gate exists.
- Still open on the LAN without login: the NAS nginx directly on `10.0.100.5:8085`.

## Tapo video always on, on the NAS (2026-12-26)

`cam_91_low` in `/mnt/cache_drive/appdata/mediamtx/mediamtx.yml` runs all day like the other `_low` streams, also in 3D printer mode. It was on demand for part of 2026-12-26, but the first picture took 7.3 s (the Tapo sends a keyframe only about every 3.4 s); now 0.05 s, measured on the NAS. Extra load: under 1% of one CPU core, a few MB of RAM.
Back to on demand: `cat mediamtx.yml.bak-20261226-tapo-ondemand > mediamtx.yml` in that folder (write in place, the file is mounted by itself; this also undoes any later camera change), then `docker restart MediaMTX`. All cameras pause a few seconds.
