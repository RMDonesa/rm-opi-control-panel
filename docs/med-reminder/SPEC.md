# Medication Reminder — Design Spec (draft, 2026-12-15)

A small, separate app that stores each prescription, reminds the patient through ntfy until
every dose is confirmed, and alerts the caregiver (Rey) when a dose is missed. This is a
reminder aid, not medical advice: what the doctor or pharmacist says always wins.

## 1. Goals / non-goals
**Goals**
- Rey enters or changes prescriptions after each checkup from a phone or a desktop browser.
- The patient gets one clear reminder per time slot, with buttons, on every phone he uses.
- Tapping a button on one phone clears the reminder on all of them.
- The app keeps reminding until he confirms, raises the priority over time, then alerts Rey.
- A "Now" page shows what is due now, what is next and what was missed.
- A dose history to show the doctor at the next checkup.

**Non-goals (v1):** drug-interaction checks, more than a few patients, native apps, SMS.

## 2. Devices (patient: Huawei, no Google services)
- The ntfy app **does not need Google services** for a self-hosted server. It keeps its own
  connection open (instant delivery) to `https://ntfy.rmdonesa.com`. GBox is not needed.
- Install ntfy on **all 2–3 phones**, each logged in as the same patient user and
  subscribed to the same topic. All phones ring, and the first tap wins (§6.3).
- Install the APK from F-Droid or ntfy's GitHub releases. Use a version recent enough to
  support updating and deleting notifications.
- **Huawei battery settings (required on every phone, or EMUI kills ntfy):**
  Settings → Battery → App launch → ntfy → *Manage manually*: Auto-launch, Secondary launch
  and Run in background all ON. Ignore battery optimisation for ntfy. Lock ntfy in the
  Recent apps screen. In ntfy, subscribe with *Instant delivery* ON.
- Server: `binwiederhier/ntfy:v2.38.4` on the NAS. Notification update, clear and delete
  arrived in v2.16, so no server upgrade is needed.

## 3. Data model (SQLite, `data/med/med.db`)
```
patient(id, name, ntfy_topic, caregiver_topic, tz='Asia/Manila', quiet_start, quiet_end)
anchor(id, patient_id, key, label, time)        -- breakfast 07:00, lunch 12:00,
                                               -- dinner 18:00, bedtime 21:30, custom
medication(id, patient_id, generic_name, brand_name, nickname, strength, form,
           dose_qty, dose_unit, route, instructions_verbatim, prescriber,
           rx_date, start_date, end_date, active,
           meal_rule,            -- none | before | after | with | empty_stomach
           meal_offset_min,      -- after: wait after "I ate" (default 30)
                                 -- before: lead before meal (default 30)
           missed_cutoff_min,    -- default: half the dosing interval
           is_prn, prn_min_interval_h, prn_max_per_day,
           stock_qty, refill_alert_days, photo_path, notes)
schedule(id, medication_id, kind,               -- anchor | clock | interval
         anchor_key, clock_time, every_h, first_time, days_mask)
dose_group(id, patient_id, slot_key, due_at, phase, seq_id, nag_count,
           next_action_at, ate_at, closed_at)   -- one per patient per slot per day
dose(id, group_id, medication_id, due_at, state, acted_at, acted_by_device)
event(id, at, dose_id, group_id, kind, detail)  -- append-only audit/adherence log
token(id, group_id, action, expires_at, used_at) -- signed single-use button tokens
```
Frequency presets in the UI create `schedule` rows: QD, BID, TID, QID, q6h, q8h, q12h,
HS (bedtime), AC (before meals), PC (after meals), PRN (no schedule).
Doses tied to an anchor follow anchor edits automatically.

## 4. Dose states
`scheduled → due → (snoozed ↺) → taken | skipped | missed`
Group phases: `waiting_meal → waiting_offset → waiting_take → done | missed`.
Every change writes an `event` row. Rows are never deleted, so history survives
prescription changes (old medications get `active=0`).

## 5. Flows
### 5.1 After meal (PC)
1. At the meal anchor: "🍽️ Lunch meds (2). Have you eaten?"
   Buttons: **[Ate ✓] [Snooze 15m] [Open]**
2. Ate → phase `waiting_offset`. The reminder updates in place to "OK, reminder in 30 min".
3. At ate_at + `meal_offset_min` (the largest offset in the group): "💊 Take now:
   Metformin 500mg 'Sugar pill' ×1, Losartan 50mg ×1". Buttons: **[Took all ✓] [Snooze 10m] [Open]**
4. Took all → every dose in the group is `taken`. The notification is deleted on all phones.
   To take only some, use **Open** (Now page, one button per medicine).
### 5.2 Before meal (AC)
1. At anchor − `meal_offset_min`: "💊 Take Omeprazole before lunch". [Took ✓] [Snooze 10m] [Open]
2. Took → at taken + offset: "🍽️ You can eat now" (priority 3, no buttons, auto-deleted after 1 h).
### 5.3 No meal rule / empty stomach / clock / interval
Straight to the "Take now" step at the scheduled time.
### 5.4 PRN (as needed)
No reminders. The Now page has a **Log dose** button that enforces
`prn_min_interval_h` and `prn_max_per_day` and shows "next allowed at HH:MM".
### 5.5 Grouping
Doses due within ±15 min of each other, with the same meal rule, join one `dose_group` →
one notification. Fewer alerts is the main defence against the patient ignoring them.

## 6. Escalation and ntfy
### 6.1 Nag ladder (per group, all times configurable)
| Since step started | Action | Priority |
|---|---|---|
| 0 | first reminder | 3 default |
| +10 min | update same notification ("2nd reminder") | 4 high |
| +20 min | update | 4 |
| +30 min | update, tag 🚨 | 5 max |
| +45 min | **caregiver alert** to Rey: "Dad hasn't confirmed lunch meds (2)" | 4 |
| every +15 min | update | 5 |
| missed cutoff | doses `missed`; patient: "Lunch dose missed. **Skip it, do not double up.**"; caregiver: missed alert | 4 |
The meal question uses the same ladder. With no "Ate" by the cutoff, Rey is alerted.
Quiet hours only delay reminders for meds not due then; a due dose always rings.

### 6.2 Publish format (JSON POST to `https://ntfy.rmdonesa.com/`)
```json
{ "topic": "<patient topic>", "sequence_id": "g<group_id>",
  "title": "💊 Lunch meds (2)", "message": "Metformin 500mg 'Sugar pill' ×1 …",
  "priority": 3, "tags": ["pill"], "click": "https://med.rmdonesa.com/now?k=<device link>",
  "actions": [
    {"action":"http","label":"Took all ✓","method":"POST",
     "url":"https://med.rmdonesa.com/api/act/<token>","clear":true},
    {"action":"http","label":"Snooze 10m","method":"POST",
     "url":"https://med.rmdonesa.com/api/act/<token>","clear":true},
    {"action":"view","label":"Open","url":"https://med.rmdonesa.com/now?k=<device link>"}]}
```
- **The same `sequence_id` for the whole life of a group**, so each nag *replaces* the
  notification instead of stacking up.
- Auth: the app publishes with its own ntfy user (write-only on the patient and caregiver
  topics). Credentials live in `.env` (`MED_NTFY_USER`, `MED_NTFY_PASS`) with placeholders in `.env.example`.

### 6.3 Clearing on every phone ("first tap wins")
On any confirm, the server sends `DELETE https://ntfy.rmdonesa.com/<topic>/g<group_id>`.
Every subscribed phone removes the notification, including a phone that was offline,
when it reconnects and catches up. `"clear": true` on the button closes it at once on
the phone that was tapped. A second tap from another phone finds the token used or the
group closed, does nothing and returns 200.

### 6.4 Button security
`<token>` = random 128-bit id stored in `token` (single use, expires at the missed cutoff),
with an HMAC over `group_id|action|expiry` using `MED_TOKEN_SECRET` (.env). Medication
names stay off URLs. The patient topic is access-controlled. Never use public ntfy.sh.

## 7. Web app
- **Admin** (`/admin`, login, Rey only): patients, anchor times, medications (form with
  generic/brand/nickname, frequency preset, meal rule, offsets, stock, photo), a
  "new prescription" wizard that ends old medications and starts new ones on a date, and
  a **review screen that must be confirmed** before a change goes live (typo guard).
- **Now** (`/now`, opened from notifications through a per-device link): big cards for
  *Due now*, *Next*, *Missed today*; per-medicine Taken/Skip; PRN Log dose. Mobile-first,
  works at 375 px, dark mode, large text.
- **History** (`/admin/history`): adherence % per medicine, 7/30-day calendar, CSV export.
- Stock: `stock_qty` drops by one on each `taken`. When fewer than `refill_alert_days`
  of doses remain, Rey gets a refill alert.

## 8. Engine (restart-safe)
- One worker loop every 30 s: create today's groups (once a day at 00:05 and on edits),
  then run every group where `next_action_at <= now`. All state lives in SQLite, so a
  container restart loses nothing and resumes the ladder.
- Times are stored in UTC and shown in `Asia/Manila`.
- **Watchdog:** the loop writes a heartbeat. The dashboard's existing health checks (or
  NAS cron) alert Rey through ntfy if it is more than 5 min old. Every night at 21:00 Rey
  gets a summary ("Today 6/7 taken, 1 missed").

## 9. Deployment
- New compose service `med_reminder` (Flask + SQLite, same stack as the dashboard, its own
  container so a dashboard restart or bug never stops reminders). Code under `med_reminder/`,
  files under 250 lines each. Data in `data/med/` (gitignored, included in the NAS backup).
- Public URL `https://med.rmdonesa.com` on the existing Cloudflare tunnel. `/admin` also
  behind Cloudflare Access; `/api/act/*` and `/now` are reachable only with valid
  tokens or device links, because the ntfy buttons cannot pass an Access login.

## 10. Test plan
- Unit: schedule expansion (presets, anchors, intervals), grouping, ladder timing, missed
  cutoff, PRN limits, token single-use and expiry, stock countdown.
- Integration with a fake clock: full PC flow, AC flow, double tap from two "phones",
  restart mid-ladder.
- On the real phones: all 2–3 Huawei phones get the message at once, buttons work,
  priority 5 breaks through, one tap clears all, a phone offline for 1 h clears on
  reconnect, and the app survives a night with the screen off (battery settings).

## 11. Build phases
1. Data model + admin medication form + schedule expansion (no notifications).
2. Engine + ntfy publish/update/delete + buttons + Now page.
3. Escalation, caregiver alerts, missed handling, watchdog, nightly summary.
4. History, refills, photos, CSV.

## 12. Open questions
- Exact delays per medicine (30 min after a meal is a default only; ask the pharmacist).
- Missed cutoff per medicine (some must never be skipped or taken late).
- Is there a second caregiver who should also get alerts?
- The patient's language for messages (English / Filipino / both).
