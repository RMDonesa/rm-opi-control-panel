# Quick controls: show on/off state

**Why:** the Home buttons only send commands, so nobody can see what is on. The user approved this design on 2026-12-26.

**Goal:** ON lights green when the device is on, OFF lights red when it is off, both grey when it does not answer. The state is read from the device, so wall switches and other phones show too.

**Not goals:** no change to `/send_tuya_command`, the Tuya tab or the CCTV buttons.

**Approaches**
- Colour the last button tapped: simple, but wrong after a wall switch. Rejected.
- Tuya cloud: slower, has a quota, needs internet. Rejected.
- Read each device over the LAN (picked): one short read per device.

**Design**
- `quick_controls.py`: `GET /api/quick_controls` (members), only the devices in `member_tuya_devices`. Replies `{states: [{id, dp, on}]}`, `on` = true, false or null (no answer). Readings are shared for 8 s, "no answer" for 30 s. `?fresh=<id>` re-reads one device after a tap. It never switches anything.
- `static/js/quick_controls.js`: draws the rows, checks every 10 s while Home is visible. After a tap the button pulses, then the device is read again (once more after 1.2 s if it has not changed yet). A reading that started before a tap is dropped.
- Rows say "Checking…", "No answer", "Command failed" or "Did not switch". `aria-pressed` carries the state for screen readers.
