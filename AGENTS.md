# Project Rules & Stack (RM OPi Control Panel)
- **Local Hardware:** Orange Pi Zero 3 + NAS (`10.0.100.5` running `go2rtc`—never modify `go2rtc` ports).
- **Domain:** `rmdonesa.com` (n8n + Flask webhooks).
- **Safety Rule:** Never hardcode API keys or passwords. Output compiled/encrypted builds to `dist/` (ignored in `.gitignore`) so `main` stays unencrypted and reversible.
- **Secrets Rule:** Never read, print or commit `.env`, `tuya/`, `mikrotik/` or `logs/` (they hold keys and passwords). `config/` may be read only when its structure is needed; never paste its values. New secrets go in `.env` + a placeholder line in `.env.example`.
- **Coding Style:** Keep new files modular (under 250 lines). Explain all changes clearly.

## Project map
- **Start every task with `docs/CODEMAP.md`** (short feature map: tab, routes, JS functions and data for each feature). For exact lines, run `grep -n -i "<keyword>" docs/CODEMAP.generated.md`, then read only that range. Do not scan or read whole files to find things.
- `app.py` (~5.5k lines, Flask, all routes). Locate code first (`grep -n "@app.route" app.py`, or grep a function name), then read only that line range. Never read the whole file.
- UI: `templates/index.html`, `static/js/scripts.js`, `static/css/custom.css` (+ prebuilt `tailwind.min.css`), PWA: `static/sw.js`, `static/manifest.json`.
- Host cron scripts (run by root cron outside Docker via `run_with_env.sh`, see `backup/host_configs/root_crontab.txt`): `hotspot_sync.py`, `generate_daily_codes.py`, `backup_to_nas.sh`.
- `docker/`: `Dockerfile`, `docker-compose.yml` (container `rm_opi_dashboard`), `requirements.txt`.
- Runtime data, gitignored, lives only on the Pi: `config/ tuya/ mikrotik/ solar/ data/ logs/ timelapse/`.

## Deploy facts
- Pi: `ssh opi` (root@10.0.100.40), app path `/home/orangepi/flask`. NAS: `ssh nas` (root@10.0.100.5).
- Code is bind-mounted file by file (see compose `volumes`). Changed app.py/templates/static → `docker restart rm_opi_dashboard`. A NEW .py module must also be added to compose `volumes`. Changed Dockerfile/requirements/compose → `cd /home/orangepi/flask/docker && docker compose up -d --build`.
- Secrets reach the container via `env_file: ../.env`. Cron scripts must source `.env` themselves.
- Never edit files directly on the Pi: change here → commit → push → deploy with the `/deploy-opi` skill. Ask before any ssh command that restarts services or touches relays.

## Hardware safety
- Ask before changing GPIO relay, MikroTik enrollment, or smoke/earthquake webhook code; they control real devices.
- Work on a feature branch, never directly on main. Commit small working checkpoints.

## UI rules
- Keep the current stack (Flask + vanilla HTML/CSS/JS + Tailwind) unless a change is agreed first.
- Mobile-first: must work at 375px wide and on desktop. Use CSS variables; support dark mode.
- Live data (solar, battery, relays) must show loading, error and stale states.
- New UI must also work in lite mode (`html.lite`, old/low-end phones): keep heavy effects out of it via `static/css/lite.css` or `window.liteMode.on`. Assess and advise the user; `/deploy-opi` checks this before each deploy.

## Token efficiency (user is on Claude Pro)
- Targeted reads only: CODEMAP first, then grep -n, then read line ranges. Don't re-read files already read this session.
- One task per session. When the task is done or the context is getting long, run `/handoff` and tell the user to start a New session.
- Keep replies short; show diffs, not whole files.

## Relay protocol (Claude <-> Gemini)
- Session start: read `HANDOFF.md`, then `git log --oneline -n 10`.
- Session end or near a usage limit: run the `/handoff` skill.
- Setup history and pending infra work: `docs/SETUP.md` (read only when relevant).

## Model roles (Claude Code only, other AIs skip this)
- **Opus in the main session plans and checks. The `executor` subagent (Sonnet) makes the edits. The `scout` subagent (Haiku) does long searches, test runs and logs.**
- Main session on Opus: read what is needed, decide everything, then give `executor` one complete brief: goal, exact files and line ranges, the change in each, what not to touch, checks to run. It can't see this conversation.
- When it reports back, read `git diff` for the changed files only, and check it against the plan. Small slip: fix it here. Bigger: send the same executor one follow-up. Failed twice: Opus takes over.
- Do it directly, with no subagent, when the change is small (about 30 lines or less in files already read), or when the main session is not on Opus.
- Opus writes the code itself for hard bugs and for anything touching money, logins, firewall, relays or alarms.
- One executor at a time. Never use a fork to save usage: a fork runs on the same model as this session. Don't use `superpowers:subagent-driven-development` unless the owner asks; it adds a reviewer for every task.
- Commits, pushes, deploys, ssh and questions to the owner stay in the main session.
