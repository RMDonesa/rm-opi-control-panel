"""OneDrive Backup Upload card (NAS tab): reads NAS state over SSH.

Reads, never writes: the status file and log kept by the NAS User Script
`backups-to-onedrive`, sizes under NAS_BACKUP_ROOT, and the Orange Pi push status
written by backup_to_nas.sh. The only NAS action is run_upload_now() ("Run now").
Paths come from backup_paths.conf via backup_config.py. Caching is done in app.py.

Status file format (one line of JSON, written by the NAS script):
  {"last_run": ISO8601, "state": "running"|"ok"|"error", "message": str,
   "exit_code": int, "last_success": ISO8601}
"""
import json
import shlex
import subprocess

import backup_config

CONF = backup_config.load()


def _ssh(cmd, timeout=12):
    """Runs cmd on the NAS. Returns stdout, or None if the NAS can't be reached."""
    argv = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5",
            "-o", "StrictHostKeyChecking=no", "-i", CONF["NAS_SSH_KEY"],
            f'{CONF["NAS_USER"]}@{CONF["NAS_HOST"]}', cmd]
    try:
        r = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    except (subprocess.TimeoutExpired, OSError):
        return None
    if r.returncode == 255:  # ssh itself failed (host down, auth refused)
        return None
    return r.stdout


def upload_status():
    """{"reachable": bool, "status": dict|None}. status None = no status file yet."""
    out = _ssh(f"cat {shlex.quote(CONF['ONEDRIVE_UPLOAD_STATUS'])} 2>/dev/null; true")
    if out is None:
        return {"reachable": False, "status": None}
    text = out.strip()
    if not text:
        return {"reachable": True, "status": None}
    try:
        status = json.loads(text.splitlines()[-1])
    except ValueError:
        status = {"state": "error", "message": "Status file is not valid JSON"}
    return {"reachable": True, "status": status}


# Prints TOTAL|bytes, DIR|name|bytes per top-level folder, and
# OPI|category|bytes|file_count|newest_epoch|newest_name per opi/ subfolder.
_SIZES_SH = r'''
root=%(root)s; opi=%(opi)s
echo "TOTAL|$(du -sb "$root" 2>/dev/null | cut -f1)"
for d in "$root"/*/; do [ -d "$d" ] && echo "DIR|$(basename "$d")|$(du -sb "$d" 2>/dev/null | cut -f1)"; done
for d in "$opi"/*/; do
  [ -d "$d" ] || continue
  n=$(ls -1t "$d" 2>/dev/null | head -n 1); t=""
  [ -n "$n" ] && t=$(stat -c %%Y "$d$n")
  echo "OPI|$(basename "$d")|$(du -sb "$d" | cut -f1)|$(ls -1 "$d" | wc -l)|$t|$n"
done
true
'''


def _int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def backup_sizes():
    """Sizes of NAS_BACKUP_ROOT, its top-level folders and the opi/ categories."""
    script = _SIZES_SH % {"root": shlex.quote(CONF["NAS_BACKUP_ROOT"]),
                          "opi": shlex.quote(CONF["OPI_NAS_DIR"])}
    out = _ssh(script, timeout=30)
    if out is None:
        return None
    result = {"root": CONF["NAS_BACKUP_ROOT"], "total": None, "folders": [], "opi": []}
    for line in out.splitlines():
        parts = line.split("|")
        if parts[0] == "TOTAL" and len(parts) >= 2:
            result["total"] = _int(parts[1])
        elif parts[0] == "DIR" and len(parts) >= 3:
            result["folders"].append({"name": parts[1], "size": _int(parts[2])})
        elif parts[0] == "OPI" and len(parts) >= 6:
            result["opi"].append({"name": parts[1], "size": _int(parts[2]), "count": _int(parts[3]),
                                  "newest_epoch": _int(parts[4]), "newest_name": "|".join(parts[5:])})
    return result


def upload_log(lines=60):
    """Last `lines` lines of the upload log, or None if the NAS can't be reached."""
    return _ssh(f"tail -n {int(lines)} {shlex.quote(CONF['ONEDRIVE_UPLOAD_LOG'])} 2>&1")


def run_upload_now():
    """Starts the NAS upload script in the background. Returns (ok, message)."""
    current = upload_status()
    if not current["reachable"]:
        return False, "NAS unreachable"
    if (current["status"] or {}).get("state") == "running":
        return False, "Upload is already running"
    script = shlex.quote(CONF["ONEDRIVE_UPLOAD_SCRIPT"])
    if _ssh(f"nohup bash {script} >/dev/null 2>&1 &", timeout=15) is None:
        return False, "NAS unreachable"
    return True, "OneDrive upload started on the NAS"


def opi_push_status():
    """Last result of backup_to_nas.sh on this Pi, or None if it has not run yet."""
    try:
        with open(CONF["OPI_PUSH_STATUS_FILE"]) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None
