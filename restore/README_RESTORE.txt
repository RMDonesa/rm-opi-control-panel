========================================================================
HOME ORANGE PI (10.0.100.40) - FRESH OS DISASTER RECOVERY GUIDE
========================================================================
You need TWO archives, the newest of each (NAS, or OneDrive NAS-Backups/opi/):
  /mnt/main_data/backups/opi/flask/home_opi_backup_<date>.tar.gz    panel, .env, cron
  /mnt/main_data/backups/opi/system/system_backup_<date>.tar.gz     other host services
Both hold passwords: do not share them.
Tested 2026-12-25 on a blank Ubuntu 22.04 virtual machine: steps 1 and 3 to 5 worked. Not
tested there: booting the Pi, relays, Bluetooth (BMS), infrared, printers, Tailscale.

1. FLASH THE OS AND INSTALL THE BASICS
   Use the Orange Pi OS image based on Ubuntu 22.04 (same as before; the panel needs its
   /etc/orangepi-release file). Boot it, then run:
     sudo apt-get update && sudo apt-get install -y python3 python3-pip git curl
     curl -fsSL https://get.docker.com | sudo sh
     curl -fsSL https://tailscale.com/install.sh | sh
     sudo tailscale up
   (Optional, protects the microSD card: install log2ram, https://github.com/azlux/log2ram)

2. GIVE THE PI ITS OLD ADDRESS
   The Pi gets its address by DHCP. A different board has a new MAC address, so update the
   DHCP reservation for 10.0.100.40 in the router, then reconnect the network cable.

3. RESTORE THE PANEL
   Copy both archives to /home/orangepi/ and run:
     cd /home/orangepi
     sudo tar -xzf home_opi_backup_<date>.tar.gz
     cd home_opi_snapshot
     sudo python3 restore.py

4. INSTALL PI-HOLE (it asks questions; its saved settings are imported in step 5)
     curl -sSL https://install.pi-hole.net | sudo bash

5. RESTORE THE OTHER SERVICES
     sudo bash restore_system.sh --check ../system_backup_<date>.tar.gz
     sudo bash restore_system.sh ../system_backup_<date>.tar.gz
   Restores SSH keys, the panel's git link (needed for updates), LIRC, MariaDB, Homebridge,
   the Obico printer bridges and Pi-hole settings. It ends with a list of any failed steps.
   Run it again only on a fresh system: it puts the backup's data over the current data.
   Not restored because they were switched off: nginx, cloudflared, tuya_server,
   OctoEverywhere. Their settings are in the system archive.

6. MICROSD WEAR PROTECTION (DO NOT COPY THE OLD FSTAB: the new card has another UUID)
     sudo nano /etc/fstab
   Add noatime,commit=600 to the options of the / line. Example:
     UUID=<your-new-sd-uuid>  /  ext4  defaults,noatime,commit=600,errors=remount-ro  0  1
   Copy the /mnt/unraid_logs line from host_configs/fstab too, and install cifs-utils.

7. REBOOT AND CHECK
     sudo reboot
     docker ps                                  # rm_opi_dashboard and med_reminder are Up
     systemctl status bms-monitor onvif-scanner homebridge pihole-FTL
     systemctl status elegoo-obico-bridge moonraker-obico-elegoo-cc2 moonraker-obico-snapmaker-u1
     tailscale status
     sudo crontab -l
========================================================================
