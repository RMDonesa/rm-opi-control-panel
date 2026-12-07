#!/usr/bin/env python3
import glob, os, shutil, subprocess, sys, tarfile, tempfile
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import backup_config  # noqa: E402  (backup_paths.conf in the flask folder)

CONF = backup_config.load()
BACKUP_DIR = os.path.join(CONF["LOCAL_BACKUP_DIR"], "flask")  # pushed to NAS opi/flask/ by backup_to_nas.sh
KEEP = int(CONF["BACKUP_KEEP"])
ARCHIVE_PATH = os.path.join(BACKUP_DIR, f"home_opi_backup_{datetime.now():%Y%m%d_%H%M%S}.tar.gz")
TMP_ARCHIVE = os.path.join(BACKUP_DIR, ".home_opi_backup.tar.gz.tmp")

README_TEXT = """========================================================================
HOME ORANGE PI (10.0.100.40) - FRESH OS DISASTER RECOVERY GUIDE
========================================================================

1. FLASH FRESH OS & INSTALL BASE PREREQUISITES
   Flash Armbian / Orange Pi OS onto the new microSD card, boot up, and run:
     sudo apt-get update && sudo apt-get install -y python3 git curl
     curl -fsSL https://get.docker.com | sudo sh
     curl -fsSL https://tailscale.com/install.sh | sh
     sudo tailscale up

   (Optional - install log2ram to protect the new microSD card):
     echo "deb [signed-by=/usr/share/keyrings/azlux-archive-keyring.gpg] http://packages.azlux.fr/debian/ bookworm main" | sudo tee /etc/apt/sources.list.d/azlux.list
     sudo wget -O /usr/share/keyrings/azlux-archive-keyring.gpg https://azlux.fr/repo.gpg
     sudo apt-get update && sudo apt-get install -y log2ram

2. UNPACK THIS BACKUP & RUN RESTORE.PY
   Copy the newest home_opi_backup_<date>.tar.gz (NAS: /mnt/main_data/backups/opi/flask/)
   to /home/orangepi/ and run:
     cd /home/orangepi
     tar -xzf home_opi_backup_<date>.tar.gz
     cd home_opi_snapshot
     sudo python3 restore.py

3. APPLY MICROSD WEAR PROTECTION TO /ETC/FSTAB (DO NOT OVERWRITE UUID!)
   Because a new microSD card has a different disk UUID, restore.py does NOT
   overwrite /etc/fstab automatically. Instead, add "noatime,commit=600" to
   your root (/) partition options manually:
     sudo nano /etc/fstab
   Example line:
     UUID=<your-new-sd-uuid>  /  ext4  defaults,noatime,commit=600,errors=remount-ro  0  1
   (Reference copy of old fstab is saved in: home_opi_snapshot/host_configs/fstab)

4. REBOOT & VERIFY
     sudo reboot
   After reboot, verify everything is running:
     docker ps                          # Should show rm_opi_dashboard (Up)
     systemctl status bms-monitor       # Should show active (running)
     systemctl status onvif-scanner     # Should show active (running)
     tailscale status                   # Should show connected to tailnet
========================================================================
"""

RESTORE_SCRIPT = """#!/usr/bin/env python3
import os, shutil, subprocess, sys

if os.geteuid() != 0:
    print("Run as root: sudo python3 restore.py")
    sys.exit(1)

BASE = os.path.dirname(os.path.abspath(__file__))

print("[1/6] Restoring /home/orangepi/flask and host scripts...")
os.makedirs("/home/orangepi", exist_ok=True)
if os.path.exists("/home/orangepi/flask"):
    shutil.rmtree("/home/orangepi/flask")
shutil.copytree(os.path.join(BASE, "flask"), "/home/orangepi/flask", symlinks=True)

host_dir = os.path.join(BASE, "host_configs")
for fn in ["bms_monitor.py", "onvif_api.py"]:
    src = os.path.join(host_dir, fn)
    if os.path.exists(src):
        shutil.copy2(src, f"/home/orangepi/{fn}")

if os.path.exists(os.path.join(host_dir, "tailscale-watchdog.sh")):
    shutil.copy2(os.path.join(host_dir, "tailscale-watchdog.sh"), "/usr/local/bin/tailscale-watchdog.sh")
    os.chmod("/usr/local/bin/tailscale-watchdog.sh", 0o755)

if os.path.exists(os.path.join(host_dir, "orangepi_ssh")):
    shutil.copytree(os.path.join(host_dir, "orangepi_ssh"), "/home/orangepi/.ssh", dirs_exist_ok=True)
    subprocess.run(["chown", "-R", "orangepi:orangepi", "/home/orangepi/.ssh"], check=False)
    os.chmod("/home/orangepi/.ssh", 0o700)

print("[2/6] Restoring OS & Docker configs...")
os.makedirs("/etc/docker", exist_ok=True)
for cfg, dst in [("daemon.json", "/etc/docker/daemon.json"), ("log2ram.conf", "/etc/log2ram.conf"), ("asound.conf", "/etc/asound.conf")]:
    src = os.path.join(host_dir, cfg)
    if os.path.exists(src):
        shutil.copy2(src, dst)
subprocess.run(["systemctl", "restart", "docker"], check=False)

print("[3/6] Restoring systemd services & crontab...")
for svc in ["bms-monitor.service", "onvif-scanner.service"]:
    src = os.path.join(host_dir, svc)
    if os.path.exists(src):
        shutil.copy2(src, f"/etc/systemd/system/{svc}")
subprocess.run(["systemctl", "daemon-reload"], check=False)
subprocess.run(["systemctl", "enable", "--now", "bms-monitor.service", "onvif-scanner.service"], check=False)

cron_file = os.path.join(host_dir, "root_crontab.txt")
if os.path.exists(cron_file):
    subprocess.run(["crontab", cron_file], check=False)

print("[4/6] Setting permissions...")
subprocess.run(["chown", "-R", "orangepi:orangepi", "/home/orangepi/flask"], check=False)
os.makedirs("/home/orangepi/backups", exist_ok=True)

print("[5/6] Rebuilding and starting rm_opi_dashboard container...")
subprocess.run(["docker", "compose", "-f", "/home/orangepi/flask/docker/docker-compose.yml", "up", "-d", "--build"], check=True)

print("[6/6] Restore complete! Read README_RESTORE.txt for the final /etc/fstab UUID step.")
"""

def main():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    with open("/home/orangepi/RESTORE_GUIDE.txt", "w") as gf:
        gf.write(README_TEXT.lstrip())

    with tempfile.TemporaryDirectory() as tmpdir:
        snap_root = os.path.join(tmpdir, "home_opi_snapshot")
        os.makedirs(snap_root, exist_ok=True)

        # 1. Copy entire /home/orangepi/flask tree
        shutil.copytree(
            "/home/orangepi/flask",
            os.path.join(snap_root, "flask"),
            symlinks=True,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".git*", ".duckversions*", "backup", ".agents")  # .agents = AI skill files
        )

        # 2. Export live host scripts, services, configs, and crontab
        host_dir = os.path.join(snap_root, "host_configs")
        os.makedirs(host_dir, exist_ok=True)
        files_to_grab = [
            "/home/orangepi/bms_monitor.py",
            "/home/orangepi/onvif_api.py",
            "/usr/local/bin/tailscale-watchdog.sh",
            "/etc/systemd/system/bms-monitor.service",
            "/etc/systemd/system/onvif-scanner.service",
            "/etc/docker/daemon.json",
            "/etc/fstab",
            "/etc/log2ram.conf",
            "/etc/asound.conf",
        ]
        for f in files_to_grab:
            if os.path.exists(f):
                shutil.copy2(f, os.path.join(host_dir, os.path.basename(f)))

        if os.path.exists("/home/orangepi/.ssh"):
            shutil.copytree("/home/orangepi/.ssh", os.path.join(host_dir, "orangepi_ssh"), dirs_exist_ok=True)

        cron = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        if cron.returncode == 0:
            with open(os.path.join(host_dir, "root_crontab.txt"), "w") as cf:
                cf.write(cron.stdout)

        # 3. Write README_RESTORE.txt and self-contained restore.py at archive root
        with open(os.path.join(snap_root, "README_RESTORE.txt"), "w") as tf:
            tf.write(README_TEXT.lstrip())

        restore_path = os.path.join(snap_root, "restore.py")
        with open(restore_path, "w") as rf:
            rf.write(RESTORE_SCRIPT)
        os.chmod(restore_path, 0o755)

        # 4. Build atomic tar.gz
        with tarfile.open(TMP_ARCHIVE, "w:gz") as tar:
            tar.add(snap_root, arcname="home_opi_snapshot")
        os.replace(TMP_ARCHIVE, ARCHIVE_PATH)

    size_mb = os.path.getsize(ARCHIVE_PATH) / (1024 * 1024)
    print(f"[{datetime.now()}] Created {ARCHIVE_PATH} ({size_mb:.2f} MB)")

    # Retention: keep the newest KEEP archives (the NAS copy mirrors this set)
    archives = sorted(glob.glob(os.path.join(BACKUP_DIR, "home_opi_backup_*.tar.gz")), key=os.path.getmtime, reverse=True)
    for old in archives[KEEP:]:
        os.remove(old)
        print(f"[{datetime.now()}] Pruned {old}")

if __name__ == "__main__":
    main()
