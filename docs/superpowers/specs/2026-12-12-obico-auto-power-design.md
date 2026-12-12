# Obico auto on/off (approved 2026-12-12)

**Why:** Obico holds ~1 GB of NAS RAM (no swap) while printers run only every week or so.

**Behaviour**
- Start when the dashboard's printer power button is pressed, or either printer is seen online.
- Stop after both printers have been offline for 10 minutes straight, however they were switched off.
- Modes: `auto` (default) and `on` (Always on), switched from the Printers tab.
- Printer monitoring paused = printer state unknown = leave Obico alone. App restart = countdown restarts.
- If a printer is online and Obico is not ready within 5 minutes: one Telegram alert, keep retrying.
- Stop with `docker stop` and a 60 s grace period (SQLite database), never `docker kill`.

**Non-goals:** Spoolman stays on (126 MB, useful with printers off). No change to auto-shutdown rules,
GPIO, `go2rtc` or the Obico agents on the Pi.

**Approaches:** (1) worker inside the dashboard, over its existing NAS SSH key - picked, it already knows
printer state and button presses; (2) script on the NAS - would have to detect printers separately and
would miss button presses; (3) manual button only - simplest, but easy to forget before a print.

**Parts:** `obico_power.py` (logic + worker), thin wiring in `app.py`, `static/js/obico_power.js`,
a card on the Printers tab, `tests/test_obico_power.py`. Mode is kept in `config/obico_power.json`.
