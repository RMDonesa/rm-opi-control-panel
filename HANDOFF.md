# Session Handoff
- **Date:** 2026-12-15
- **Current branch:** `chore/handoff-tts` (this file, code map and `docs/ntfy/README.md` only). All code is merged to `main`, pushed and live: Pi at `ce5ab9b`.
- **Last AI used:** Claude Code desktop (Opus 5.5)
- **Completed & verified:**
  - Speak tab redesign (`feat/speak-tab-compact`): message box, Play-on switch, Stop + Speak side by side, collapsible
    "Adjust voice" panel with a one-line summary (voice · speed · volume) and a "custom" tag. Phrases + soundboard in a second card below.
  - Saved voice (Alerts tab > Save Voice) is now the default for every role; before, only admins loaded it. Speak-tab voice/speed
    picks are page-only ("Use default" resets). Admins get "Set as default"; members see Pi speaker volume as admin only.
  - Fixed: the Speak button lost its label spans after speaking, so the Play-on switch stopped updating it.
  - 8 new voices (`feat/more-tts-voices`): William (AU multilingual), Rosa, James (en-PH), Jenny, Aria, Christopher, Guy, Roger.
    `tts_engine.TTS_VOICES` (+ `TTS_VOICE_GROUPS`) is the only list; the `voice_options` Jinja macro in index.html renders the
    Speak, Alerts and Add Phrase dropdowns (CCTV dropdown already came from the same list via the API).
  - ntfy phone alerts (live since `22b93c8`, look update `6751f13`): one topic per category, emoji per category, fire and
    earthquake repeat 5 times a minute apart until STOP. Rey's iPhone pops up after fixing its notification settings; the
    server and ntfy.sh wake-up were checked in debug logs. iPhone checklist in `docs/ntfy/README.md`.
  - Checked: static mock at 375px and desktop (layout, panel, defaults, reset); template rendered with jinja2 (14 options in all 3
    dropdowns); 223 Python + 21 JS tests pass; Pi container restarted clean, live page contains the new voices.
- **Files modified:** `templates/index.html`, `static/js/scripts.js`, `static/js/tts_speak.js` (new), `static/css/tts_speak.css` (new),
  `tts_engine.py`, `app.py` (render_template passes the voice list), `docs/CODEMAP.md`.
- **Not verified / risks:**
  - Not seen on Rey's phone; no real Speak sent from a member account; new voices never played on the Pi speaker.
  - Non-multilingual voices (Jenny, Aria, Christopher, Guy, Roger) mispronounce Tagalog; Rosa/James are better.
  - Changing the alert voice re-caches all alert phrases (needs internet; slow Pi uplink).
  - Earlier sessions (still open): ntfy never seen on a real event (nor the 5 repeats), family phones not set up yet; Google sign-in with the new opener header; real enrollment scan;
    Wi-Fi QR on a phone; detector-to-siren test; `DEVICE_TOKEN_GRACE=EARTHQUAKE,SYNC` still on; `spool`/`redtop` from outside.
- **Current bug / blocker:** none new. `bms-monitor.service` on the Pi kept restarting (not rechecked; probably safe to disable, ask Rey).
- **Exact next step:** ask Rey to open Speak on the phone, try Rosa and James with a Taglish line on the Pi speaker, and confirm a
  member account gets the saved default voice.
- **Suggested model for next step:** Sonnet 5.5 (checks and small UI tweaks); Opus 5.5 for sign-in or enrollment failures.
