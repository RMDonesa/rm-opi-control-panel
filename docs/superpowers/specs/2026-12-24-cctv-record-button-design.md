# CCTV record button (approved in chat 2026-12-24)

**Why:** alarms start recordings by themselves; members want to keep something they see live.

**Goals**
- ● button on every camera (grid and fullscreen), all signed-in members. Tap = start, tap = stop.
- Red REC timer. State is shared: same on every device and after a reload. Several cameras at once.
- Stops by itself after 10 minutes. "Starting…", then "Saved" with a link to the clip, or a clear error.
- Saved on the NAS as `cam_XX_HHMMSS_manual.mp4` (+ `_sd`), "Manual" chip in 🎞 Clips, kept 30 days.
- Alarm and emergency recording are untouched and still work during a manual recording (own lock).

**Not in scope:** Telegram copy, longer retention, recording on the phone, go2rtc config or ports.

**Approaches**
1. *NAS records go2rtc's stream over SSH (chosen):* full quality, survives closing the app, reuses the gallery.
2. Phone records the video it plays: instant file, but view quality, stops with the screen, poor on iPhone.
3. Pi records: loads the Pi and its disk for nothing.

**My calls:** button sits top-right (bottom corners hold talk and joystick in fullscreen); the NAS is the
source of truth, so a panel restart does not lose a running recording; when the NAS cannot be reached
the timer shows a "?" (stale) instead of pretending; no blinking.
