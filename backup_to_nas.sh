#!/bin/bash
set -euo pipefail

NAS_IP="${NAS_IP:-10.0.100.5}"
REDTOP_IPS=("10.0.0.40" "100.124.31.92")
SSH_KEY="${NAS_SSH_KEY:-/home/orangepi/.ssh/id_rsa}"
LOCAL_BACKUP_DIR="/home/orangepi/backups"
REMOTE_DIR="/mnt/risk_backup/RM_OneDrive/backup/flask"
TIMESTAMP=$(date +'%Y%m%d_%H%M%S')

mkdir -p "${LOCAL_BACKUP_DIR}"

echo "[$(date)] Pulling latest redtop_opi_backup.tar.gz from redtop opi..."
PULLED=0
for IP in "${REDTOP_IPS[@]}"; do
    if scp -o BatchMode=yes -o ConnectTimeout=8 -o StrictHostKeyChecking=no -i "${SSH_KEY}" \
        "root@${IP}:/home/orangepi/backups/redtop_opi_backup.tar.gz" "${LOCAL_BACKUP_DIR}/redtop_opi_backup.tar.gz.tmp" 2>/dev/null; then
        mv "${LOCAL_BACKUP_DIR}/redtop_opi_backup.tar.gz.tmp" "${LOCAL_BACKUP_DIR}/redtop_opi_backup.tar.gz"
        echo "[$(date)] Pulled redtop_opi_backup.tar.gz from ${IP}."
        PULLED=1
        break
    fi
done

if [ "${PULLED}" -eq 0 ]; then
    rm -f "${LOCAL_BACKUP_DIR}/redtop_opi_backup.tar.gz.tmp"
    echo "[$(date)] WARNING: Could not pull from redtop opi; using existing local copy if available."
fi

# Ensure home_opi_backup.tar.gz exists
if [ ! -f "${LOCAL_BACKUP_DIR}/home_opi_backup.tar.gz" ]; then
    python3 /home/orangepi/flask/py/make_backup.py
fi

ssh -o StrictHostKeyChecking=no -i "${SSH_KEY}" "root@${NAS_IP}" "mkdir -p '${REMOTE_DIR}'"

for NODE in home_opi redtop_opi; do
    SRC="${LOCAL_BACKUP_DIR}/${NODE}_backup.tar.gz"
    if [ -f "${SRC}" ]; then
        DEST="${REMOTE_DIR}/${NODE}_backup_${TIMESTAMP}.tar.gz"
        echo "[$(date)] Uploading ${SRC} -> ${NAS_IP}:${DEST}..."
        cat "${SRC}" | ssh -o StrictHostKeyChecking=no -i "${SSH_KEY}" "root@${NAS_IP}" "cat > '${DEST}'"
        ssh -o StrictHostKeyChecking=no -i "${SSH_KEY}" "root@${NAS_IP}" \
            "cd '${REMOTE_DIR}' && ls -t ${NODE}_backup_*.tar.gz 2>/dev/null | tail -n +11 | xargs -r rm -f"
    fi
done

echo "[$(date)] All NAS backups complete."
