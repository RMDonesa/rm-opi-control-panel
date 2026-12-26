# Tapo camera: CCTV or 3D printer (design and plan)

Approved by the user on 2026-12-26 ("Yes, build it").

**Why:** the Tapo (cam_91) is moved between the living room and the 3D printer, never both. Its CCTV
video is pulled all day by the NAS, and opening the Printers tab opens a second connection. Save resources.

**What:** Settings → CCTV → Cameras gets "Tapo camera used for: CCTV | 3D printer" (admin, for everyone).

| | CCTV (default) | 3D printer |
|---|---|---|
| CCTV tab, TV page, listen/talk/record | shown | hidden, `/api/cctv_frame` answers 409 |
| Person alarm, earthquake/fire recording | on | off for cam_91 |
| Printers tab: live view, timelapse form, "Tapo C100" source | hidden, server answers 409 | shown |
| Finished timelapse videos | shown | shown |

- No switch to CCTV while a timelapse records or its video is being made (409 with a message).
- Name, order, alarm settings and schedules are kept. Alarm settings still list the camera, marked
  "At the 3D printer", because hiding it there would rewrite schedules made for it.
- NAS, once, after the user's OK: `sourceOnDemand: yes` for `cam_91_low` in `mediamtx.yml` + restart.

**Approaches:** (1) picked: one saved mode, NAS video on demand; switching touches only the Pi.
(2) remove/add the camera on the NAS at each switch: interrupts all cameras each time.
(3) hide in the pages only: saves almost nothing.

**Changed later the same day:** NAS video is always on again, because on demand opened in 7.3 s (see `docs/SETUP.md`).

**Not included:** automatic switching; on-demand video for the other cameras.

## Plan

1. `cctv_cameras.py`: `tapo_use()`, `set_tapo_use(use)`, `in_use(cam_id)`, saved as `tapo_use`. Test `tests/test_tapo_use.py`.
2. `cctv_alarm.py`: no worker, no alarm, `away` in the status for a camera not in use.
3. `cctv_cameras_admin.py`: `POST /api/cctv_cameras/tapo`; `cams` = in use, admins also get `all`.
4. `app.py`, `printer_timelapse.py` (`busy()`), `access_control.py`: gates, emergency list.
5. Pages: `cctv_cameras.js`, `cctv_alarm.js`, `scripts.js` (Printers), `tv.js` (reload the list on a failed frame).
6. Checks: Python and JavaScript tests, 375px and desktop, dark, light and lite.
