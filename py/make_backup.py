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

FLASK_DIR = "/home/orangepi/flask"
# Restore guide and scripts, copied to the archive root
RESTORE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "restore")
RESTORE_FILES = ("README_RESTORE.txt", "restore.py", "restore_system.sh", "host_requirements.txt")


def main():
    os.makedirs(BACKUP_DIR, exist_ok=True)
    shutil.copyfile(os.path.join(RESTORE_DIR, "README_RESTORE.txt"), "/home/orangepi/RESTORE_GUIDE.txt")

    with tempfile.TemporaryDirectory() as tmpdir:
        snap_root = os.path.join(tmpdir, "home_opi_snapshot")
        os.makedirs(snap_root, exist_ok=True)

        # 1. Copy entire /home/orangepi/flask tree
        shutil.copytree(
            FLASK_DIR,
            os.path.join(snap_root, "flask"),
            symlinks=True,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".git*", ".duckversions*", "backup", ".agents")  # .agents = AI skill files
        )

        # .git is left out; restore_system.sh links the folder to git again at this commit
        commit = subprocess.run(["git", "-c", f"safe.directory={FLASK_DIR}", "-C", FLASK_DIR, "rev-parse", "HEAD"],
                                capture_output=True, text=True)
        if commit.returncode == 0:
            with open(os.path.join(snap_root, "flask", "RESTORED_COMMIT"), "w") as cf:
                cf.write(commit.stdout)
        else:
            print("WARNING: could not read the git commit; the git link must be restored by hand.")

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

        # 3. Restore guide and scripts at the archive root
        for name in RESTORE_FILES:
            shutil.copy2(os.path.join(RESTORE_DIR, name), os.path.join(snap_root, name))

        # 4. Build atomic tar.gz
        os.close(os.open(TMP_ARCHIVE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600))
        os.chmod(TMP_ARCHIVE, 0o600)  # it holds .env and keys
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
