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

## Pending (Part 7: deploy via git)
1. Copy `.env` to the Pi: `scp .env opi:/home/orangepi/flask/.env` then `chmod 600`.
2. Prefix the root cron jobs (hotspot_sync.py, generate_daily_codes.py, backup_to_nas.sh) with `/home/orangepi/flask/run_with_env.sh` so they get the .env values.
3. Turn `/home/orangepi/flask` into a git checkout of this repo (read-only deploy key), keeping runtime folders untouched.
4. Recreate the container once so it picks up `env_file`: `cd docker && docker compose up -d`.
5. Verify MikroTik, SEMS/GoodWe, Tuya, Pushover, Jellyfin features after the switch.
6. Known issue: `patch_goodwe.py` has non-breaking spaces (SyntaxError); one-off script, not used by the app.
