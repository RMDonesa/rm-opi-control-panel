# Compact MikroTik tab

Approved by the user on 2026-12-25. Goal: check a router and run its main scripts at a glance on a phone; details behind arrows, like the NAS tab.

- **Order:** status and uptime, Home/Redtop switch, numbers, priority scripts, other scripts, router details, backups.
- **Numbers:** CPU, memory, temperature, devices online (active hotspot users). Amber/red limits.
- **Router details:** model, RouterOS version, free storage, DHCP devices, admin logins, and each port with its link and traffic now.
- **Refresh:** every 60 s while the tab is open, over the router API (not SSH). Each read is a login in the router's log, so it is not faster. Old numbers are dimmed and dated when the router stops answering.
- **Approach:** extend `/mikrotik_info` with `mikrotik_overview.py`, one API connection per refresh. Rejected: one route per value (more logins on the router), and SSH (1.5-2 s).
- **Fixed on the way:** an offline router looked online with 0% CPU; a late answer could show one router's scripts under the other (each script button now keeps its own router); failed requests left "Loading" or "Uploading" on screen.
- **Not changed, known:** To Router uses password-only SSH, which the Home router probably refuses; it always sends to Home (the label now says so); the backup list shows every file in the folder; scripts run on one tap.
