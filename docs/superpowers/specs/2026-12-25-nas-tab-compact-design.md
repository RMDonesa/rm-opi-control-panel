# Compact NAS tab

Approved by the user on 2026-12-25. Goal: check the NAS at a glance on a phone; details behind arrows, like Home > Network details.

- **Order:** status and Work mode, resources, main services, OneDrive backup, controls, battery auto-shutdown.
- **Resources:** CPU load and temperature, memory, fan, SSD and HDD (use, free, temperature, spin state). Every 10 s while the tab is open. Amber/red limits. Old numbers are dimmed and dated when the NAS stops answering.
- **Services:** 7 main ones always visible, red when down. All containers in a dropdown; stopped ones are grey because some are off on purpose.
- **Backup:** state and errors always visible; sizes, log and Run now in the dropdown.
- **Controls:** same commands and unlock switch. Power on shows only when the NAS is offline.
- **Approach:** one read-only SSH call per refresh (`/nas/overview`). Rejected: one route per value (more SSH calls), and an agent on the NAS (more to maintain).
- **Not included:** Stop array still does nothing on Unraid 7.4.1 (see HANDOFF.md).
