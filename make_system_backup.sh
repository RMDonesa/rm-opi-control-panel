#!/bin/bash
# Builds $LOCAL_BACKUP_DIR/system/system_backup_<ts>.tar.gz: host services that live outside
# the flask snapshot (Pi-hole, MariaDB, Homebridge, printer bridges, LIRC, nginx, keys).
# backup_to_nas.sh pushes it to NAS opi/system/. The archive holds keys and passwords, so it
# is written with mode 600. Missing items are skipped with a warning.
# Exit codes: 0 ok (warnings allowed), 1 archive could not be written.
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=backup_paths.conf
source "${SCRIPT_DIR}/backup_paths.conf"

DEST_DIR="${LOCAL_BACKUP_DIR}/system"
ARCHIVE="${DEST_DIR}/system_backup_$(date +%Y%m%d_%H%M%S).tar.gz"
WORK="$(mktemp -d)"
trap 'rm -rf "${WORK}"' EXIT
umask 077

log() { echo "[$(date '+%F %T')] $*"; }

SNAP="${WORK}/system_snapshot"
mkdir -p "${SNAP}/dumps" "${DEST_DIR}"

# Pi-hole v6: teleporter zip (settings, lists, DHCP leases; not the query history)
if command -v pihole-FTL >/dev/null 2>&1; then
    (cd "${SNAP}/dumps" && pihole-FTL --teleporter >/dev/null 2>&1) \
        && log "Pi-hole teleporter export done." || log "WARNING: Pi-hole teleporter export failed."
fi

# MariaDB: all databases incl. users/grants (root logs in through the unix socket)
if command -v mysqldump >/dev/null 2>&1; then
    if mysqldump --all-databases --single-transaction --routines --events > "${SNAP}/dumps/mariadb_all.sql" 2>"${WORK}/mysqldump.err"; then
        log "MariaDB dump done ($(du -h "${SNAP}/dumps/mariadb_all.sql" | cut -f1))."
    else
        log "WARNING: mysqldump failed: $(head -c 300 "${WORK}/mysqldump.err")"
        rm -f "${SNAP}/dumps/mariadb_all.sql"
    fi
fi

# Obico: which version runs, our local change to it and its Python packages (the program
# itself is downloaded again by restore/restore_system.sh)
OBICO=/opt/obico-u1
if [ -d "${OBICO}/moonraker-obico/.git" ]; then
    ogit() { git -c safe.directory="${OBICO}/moonraker-obico" -C "${OBICO}/moonraker-obico" "$@"; }
    if ogit rev-parse HEAD > "${SNAP}/dumps/obico_commit.txt" \
        && ogit diff HEAD > "${SNAP}/dumps/obico_local.patch" \
        && "${OBICO}/moonraker-obico-env/bin/pip" freeze --local > "${SNAP}/dumps/obico_requirements.txt" \
        && "${OBICO}/moonraker-obico-env/bin/python" -c '
import sys
from importlib.metadata import version
sys.path.append("/home/orangepi/octoeverywhere-env/lib/python3.10/site-packages")  # as the bridge does
for name in ("aiohttp", "paho-mqtt"):  # used by the Elegoo bridge, installed outside the venv
    print(f"{name}=={version(name)}")' >> "${SNAP}/dumps/obico_requirements.txt"; then
        log "Obico version info saved."
    else
        log "WARNING: Obico version info is incomplete."
    fi
fi

cat > "${SNAP}/README_RESTORE.txt" <<'EOF'
SYSTEM BACKUP (home Orange Pi 10.0.100.40) - host services outside the flask snapshot
Restore: unpack the newest home_opi_backup_<date>.tar.gz (NAS opi/flask/) and follow its
README_RESTORE.txt; restore_system.sh in that folder installs what is in this archive.
Files here keep their absolute paths (etc/, var/, opt/, home/, root/).
EOF

# Absolute paths to keep (missing ones are skipped)
CANDIDATES=(
    /var/lib/homebridge
    /etc/hb-service
    /opt/obico-cc2/config
    /opt/obico-cc2/elegoo_moonraker_bridge.py
    /opt/obico-cc2/device-token.env
    /opt/obico-u1/config
    /home/orangepi/.octoeverywhere-elegoo
    /etc/lirc
    /etc/nginx
    /home/orangepi/go2rtc.yaml
    /home/orangepi/.secrets
    /root/.ssh
)
PATHS=()
for p in "${CANDIDATES[@]}"; do
    if [ -e "${p}" ]; then PATHS+=("${p#/}"); else log "Skipping missing ${p}"; fi
done
for svc in /etc/systemd/system/*.service; do [ -f "${svc}" ] && PATHS+=("${svc#/}"); done

TMP="${DEST_DIR}/.system_backup.tmp"
tar -czf "${TMP}" \
    --exclude='var/lib/homebridge/node_modules' \
    --exclude='var/lib/homebridge/homebridge.log' \
    --exclude='home/orangepi/.octoeverywhere-elegoo/logs' \
    -C / "${PATHS[@]}" \
    -C "${WORK}" system_snapshot
rc=$?
# tar exit 1 = a live file changed while being read (still a usable archive)
if [ "${rc}" -gt 1 ] || [ ! -s "${TMP}" ]; then
    rm -f "${TMP}"
    log "ERROR: could not write the system archive (tar exit ${rc})."
    exit 1
fi
chmod 600 "${TMP}"
mv "${TMP}" "${ARCHIVE}"
log "Created ${ARCHIVE} ($(du -h "${ARCHIVE}" | cut -f1))."

# Retention: keep the newest $BACKUP_KEEP (the NAS copy mirrors this set)
ls -1t "${DEST_DIR}"/system_backup_*.tar.gz 2>/dev/null | tail -n +$((BACKUP_KEEP + 1)) | xargs -r -d '\n' rm -f --
