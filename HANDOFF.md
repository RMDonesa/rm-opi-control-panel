# HANDOFF

**Date:** 2026-12-17

**Current branch:** main (all work merged and pushed; `feat/disable-disk2` also pushed)

**Last AI used:** Claude Code desktop, Claude Opus 5.5

**Completed & verified**
- Checked: NAS tab "Spin Up Disk 2" was never tied to `/mnt/risk_backup`; it is a generic read-only `dd` wake of `/dev/sdc`. `risk_backup` only remains as the safety guard that hides/refuses User Scripts needing that mount (`LEGACY_MOUNT` in app.py).
- New flag `DISK2_INSTALLED = False` in app.py (above `/nas/disk_status`):
  - Disk 2 card greyed out (dashed border, "No disk installed", disabled button); "Wake Both Disks" hidden.
  - `/nas/disk_status` only queries `/dev/sdb`; Disk 2 reports `absent`.
  - `/nas/wake_disk` refuses target `2`; `both` wakes only Disk 1.
- Deployed: merged to main (c9b4151), pushed, Pi pulled, `rm_opi_dashboard` restarted, no log errors; served page contains the "No disk installed" card.

**Files modified**
- `app.py` (flag + disk_status/wake_disk + passes `disk2_installed` to index render)
- `templates/index.html` (Disk 2 card / Wake Both wrapped in `{% if disk2_installed %}`)

**Not verified / risks**
- Wake refusal for Disk 2 not exercised live (route needs login; in-container test was blocked).
- Not looked at on the phone; template Jinja not parsed locally (jinja2 not installed on Mac).
- Disks are still addressed by letter (`/dev/sdb`, `/dev/sdc`); letters can shift when drives change.

**Current bug / blocker:** none. NAS was unreachable from the Mac during the session (likely asleep).

**Exact next step:** When a replacement disk is installed, set `DISK2_INSTALLED = True` in app.py and switch both disks to `/dev/disk/by-id/...` paths, then deploy.

**Suggested model for next step:** Sonnet 5.5 (small, routine change).
