---
name: handoff
description: End-of-session handoff. Use when the user types /handoff, says "wrap up", "switching to Gemini/Claude", or a usage limit is near. Updates HANDOFF.md and commits a checkpoint so the next session (Claude or Gemini) continues without re-reading everything.
---

# Handoff

1. Run `git branch --show-current`, `git status --short` and `git diff --stat`. Do not print full diffs.
2. Rewrite `HANDOFF.md` (max 35 lines) with exactly these fields:
   - **Date**
   - **Current branch**
   - **Last AI used** (tool + model)
   - **Completed & verified** (what was tested and how)
   - **Files modified**
   - **Not verified / risks**
   - **Current bug / blocker**
   - **Exact next step** (one concrete action)
   - **Suggested model for next step** (routine UI/CSS: Sonnet 5.5 or a fast Gemini; planning/hard bugs: Opus 5.5 or the strongest Gemini available)
3. Never write secret values. Refer to secrets only by their `.env` variable names.
4. Stage with `git add -A`, then check `git diff --cached --name-only`. If `.env`, `tuya/`, `mikrotik/`, `logs/` or key files appear, unstage them and warn the user.
5. If on `main` and code changed, ask before committing. Otherwise commit as `handoff: <AI> to next session`. Do not push unless asked.
6. Reply in at most 3 lines: what's done, the next step, the suggested model. Then tell the user to start a New session.
