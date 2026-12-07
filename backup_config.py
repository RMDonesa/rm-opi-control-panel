"""Reads backup_paths.conf, the one place backup paths are defined.

Used by py/make_backup.py (host cron) and nas_backup_status.py (dashboard).
backup_to_nas.sh sources the same file directly.
"""
import os

CONF_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "backup_paths.conf")


def load(path=CONF_PATH):
    """Returns the KEY=value pairs as a dict (quotes stripped, comments skipped)."""
    conf = {}
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            conf[key.strip()] = value.strip().strip('"').strip("'")
    return conf
