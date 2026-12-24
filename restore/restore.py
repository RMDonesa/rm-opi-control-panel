#!/usr/bin/env python3
"""Restores the control panel on a fresh OS. Runs from an unpacked home_opi_snapshot folder."""
import os
import shutil
import subprocess
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
HOST = os.path.join(BASE, "host_configs")
FLASK = "/home/orangepi/flask"
WARNINGS = []


def run(*cmd, **kw):
    """Runs a command; a failure is listed at the end instead of stopping the restore."""
    try:
        ok = subprocess.run(cmd, check=False, **kw).returncode == 0
    except FileNotFoundError:
        ok = False
    if not ok:
        WARNINGS.append(" ".join(cmd))
    return ok


def copy(name, dst, mode=None):
    src = os.path.join(HOST, name)
    if os.path.exists(src):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst)
        if mode:
            os.chmod(dst, mode)


def main():
    if os.geteuid() != 0:
        sys.exit("Run as root: sudo python3 restore.py")

    print("[1/7] User and time zone...")
    if subprocess.run(["id", "orangepi"], capture_output=True).returncode != 0:
        run("useradd", "-m", "-s", "/bin/bash", "orangepi")
    run("timedatectl", "set-timezone", "Asia/Manila")  # cron times depend on it

    print("[2/7] Panel files and host scripts...")
    if os.path.exists(FLASK):
        shutil.rmtree(FLASK)
    shutil.copytree(os.path.join(BASE, "flask"), FLASK, symlinks=True)
    for name in ("bms_monitor.py", "onvif_api.py"):
        copy(name, f"/home/orangepi/{name}")
    copy("tailscale-watchdog.sh", "/usr/local/bin/tailscale-watchdog.sh", 0o755)
    if os.path.exists(os.path.join(HOST, "orangepi_ssh")):
        shutil.copytree(os.path.join(HOST, "orangepi_ssh"), "/home/orangepi/.ssh", dirs_exist_ok=True)
        os.chmod("/home/orangepi/.ssh", 0o700)
        run("chown", "-R", "orangepi:orangepi", "/home/orangepi/.ssh")
    run("chown", "-R", "orangepi:orangepi", FLASK)
    os.makedirs("/home/orangepi/backups", exist_ok=True)

    print("[3/7] Python packages for the host scripts...")
    run("apt-get", "install", "-y", "python3-pip", "rsync", "alsa-utils", "bluez")
    # After the installs: bluez creates the bluetooth group
    for group in ("docker", "dialout", "bluetooth", "netdev"):
        run("usermod", "-aG", group, "orangepi")
    # Newer systems refuse system-wide pip installs without this setting; older pip ignores it.
    env = dict(os.environ, PIP_BREAK_SYSTEM_PACKAGES="1")
    run("python3", "-m", "pip", "install", "-r", os.path.join(BASE, "host_requirements.txt"), env=env)

    print("[4/7] OS and Docker configs...")
    copy("daemon.json", "/etc/docker/daemon.json")
    copy("log2ram.conf", "/etc/log2ram.conf")
    copy("asound.conf", "/etc/asound.conf")
    run("systemctl", "restart", "docker")

    print("[5/7] Services and crontab...")
    for svc in ("bms-monitor.service", "onvif-scanner.service"):
        copy(svc, f"/etc/systemd/system/{svc}")
    run("systemctl", "daemon-reload")
    run("systemctl", "enable", "--now", "bms-monitor.service", "onvif-scanner.service")
    if os.path.exists(os.path.join(HOST, "root_crontab.txt")):
        run("crontab", os.path.join(HOST, "root_crontab.txt"))

    print("[6/7] Building and starting the containers (this takes a while)...")
    run("docker", "compose", "-f", f"{FLASK}/docker/docker-compose.yml", "up", "-d", "--build")

    print("[7/7] Done. Continue with step 4 of README_RESTORE.txt.")
    if WARNINGS:
        print("These commands FAILED, run them again by hand:")
        for cmd in WARNINGS:
            print("  -", cmd)
        sys.exit(1)


if __name__ == "__main__":
    main()
