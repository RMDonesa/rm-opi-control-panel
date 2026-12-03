# Session Handoff
- **Current branch:** chore/env-credentials
- **Last AI used:** Claude (Opus 5.5)
- **Completed & verified:** hardcoded creds moved to os.environ.get in app.py, hotspot_sync.py,
  generate_daily_codes.py, test_sems*.py, probe_endpoints.py, patch_goodwe.py, backup_to_nas.sh.
  Real values written to .env (chmod 600, gitignored). docker-compose has env_file: ../.env.
  AGENTS.md has the secrets rule. Non-app.py scripts pass py_compile / bash -n.
- **Files modified:** above + docker/docker-compose.yml, AGENTS.md
- **Not verified:** app.py not compiled or run (privacy hook blocks tooling on it).
- **Current bug / blocker:**
  - .env.example blocked by a permission deny rule; template at scratchpad env.example, user to copy.
  - patch_goodwe.py has 3 pre-existing U+00A0 chars -> SyntaxError (pre-existing, untouched).
  - Host cron scripts (hotspot_sync, generate_daily_codes, backup_to_nas.sh) don't load .env
    themselves; outside Docker they need the vars exported.
- **Exact next step:** run app in container, confirm MikroTik/SEMS/Tuya/Pushover still work; decide
  whether to commit the (previously untracked) app files.
