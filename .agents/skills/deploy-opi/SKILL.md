---
name: deploy-opi
description: Deploy this repo to the Orange Pi. Use when the user types /deploy-opi or asks to deploy/push changes to the Pi. Pulls main on the Pi and restarts or rebuilds the rm_opi_dashboard container.
disable-model-invocation: true
---

# Deploy to Orange Pi

1. Confirm the work is merged to `main` and pushed (`git status -sb` shows no ahead/behind). If not, stop and tell the user.
2. Show what will deploy: `ssh opi "cd /home/orangepi/flask && git fetch -q && git diff --stat HEAD origin/main"`.
3. Decide the restart type from the changed files:
   - only app.py, other mounted .py, templates/, static/ → restart
   - docker/Dockerfile, docker/requirements.txt, docker/docker-compose.yml, or a NEW .py module → rebuild (and the new module must be in compose volumes)
4. Ask the user to confirm, naming the restart type. This touches live hardware.
5. Run one of:
   - restart: `ssh opi "cd /home/orangepi/flask && git pull --ff-only origin main && docker restart rm_opi_dashboard"`
   - rebuild: `ssh opi "cd /home/orangepi/flask && git pull --ff-only origin main && cd docker && docker compose up -d --build"`
6. Check: `ssh opi "docker ps --filter name=rm_opi_dashboard --format '{{.Status}}' && docker logs --tail 30 rm_opi_dashboard"`. Report errors briefly.
7. Rollback if broken: `ssh opi "cd /home/orangepi/flask && git reset --hard HEAD@{1} && docker restart rm_opi_dashboard"`, then tell the user.
