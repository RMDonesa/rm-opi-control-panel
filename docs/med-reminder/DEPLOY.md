# Medication reminder: deploy and phone setup

Container `med_reminder` on the Pi, port 5055, public at `https://med.rmdonesa.com`
(Cloudflare tunnel `OrangePi-Web` straight to `http://10.0.100.40:5055`, like ntfy, with no NPM hop).
Data: `/home/orangepi/flask/data/med/med.db` (inside `data/`, so it is in the NAS backup).

## First deploy
1. Merge to `main`, push, and on the Pi: `git pull --ff-only origin main`.
2. On the Mac: `bash scripts/med_setup.sh`. It asks for the web password and the patient's
   ntfy password, creates ntfy logins `<patient>` (reads his topic) and `med-app` (sends to
   `med-*`), writes `MED_*` into the Pi's `.env`, and prints the topic names.
3. `ssh opi "cd /home/orangepi/flask/docker && docker compose up -d --build med-reminder"`
   (builds only this service; the dashboard is not touched).
4. Check: `ssh opi "docker logs --tail 20 med_reminder"` shows `reminder worker started`.
5. `https://med.rmdonesa.com/admin/settings`: enter the topics, Save, then *Send a test notification*.

## Later code changes
`git pull` on the Pi, then `docker restart med_reminder` (code is bind-mounted read-only).
`med_reminder/requirements.txt` or `Dockerfile` changes need step 3 again.

## Each of his Huawei phones (no Google services needed)
1. Install ntfy from F-Droid or the ntfy GitHub releases (APK). GBox is not needed.
2. ntfy → Settings → Default server `https://ntfy.rmdonesa.com`; Users → add the patient login.
3. Subscribe to his topic. Turn **Instant delivery** ON.
4. Phone Settings → Battery → App launch → ntfy → *Manage manually*: Auto-launch,
   Secondary launch, Run in background all ON. Also ignore battery optimisation for ntfy.
5. Open Recent apps, pull down on ntfy's card to lock it.
6. Settings → Notifications → ntfy: allow, banners, lock screen, sound; allow it to break
   through Do Not Disturb.
7. From the admin Settings page, send a test. Every phone should ring. Tap the notification and
   save the Now page to the home screen.

## Test before relying on it
- Add a test medicine due in 2 minutes. Press **Took all ✓** on one phone: the
  notification must vanish from the other phones too.
- Turn one phone's data off, confirm on another, turn data back on: the old notification
  should clear when it reconnects.
- Leave a phone screen-off for a night: if a morning reminder is late or missing, the
  battery settings above are not right.
