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
  `local=/opi.rmdonesa.com/` + `address=/opi.rmdonesa.com/10.0.100.5`, same for `nas.rmdonesa.com`
- Why not a Pi-hole "Local DNS Record": it only overrides the A record. Cloudflare's AAAA and HTTPS (ECH) records still pass through, so Chrome/Safari try Cloudflare-only ECH against the NAS and fail. `local=` stops forwarding, so AAAA/HTTPS come back empty.
- `player.rmdonesa.com` is still a plain Local DNS Record (`dns.hosts`) pointing at the NAS, but NPM has no HTTPS host/cert for it, so `https://player…` fails at home (works via Cloudflare). Fix: remove the local record or add an NPM host.
- Away from home: Tailscale clients use Pi-hole and reach `10.0.100.0/24` via the Pi's subnet route; everyone else uses Cloudflare as before.
- Rollback: `ssh opi 'pihole-FTL --config misc.dnsmasq_lines "[]" && pihole restartdns'` (backups: `/etc/pihole/pihole.toml.bak-20261210-*`).
