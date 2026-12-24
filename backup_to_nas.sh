#!/bin/bash
# Pushes Orange Pi backups to the NAS. Paths and retention live in backup_paths.conf.
#   Local: $LOCAL_BACKUP_DIR/<category>/*.tar.gz   (newest $BACKUP_KEEP kept)
#   NAS:   $NAS_USER@$NAS_HOST:$OPI_NAS_DIR/<category>/   (rsync -a --delete mirror)
# The NAS uploads its backups folder to OneDrive itself; this script never calls rclone.
# Exit codes: 0 ok, 2 NAS unreachable, 3 a push failed. A failed push never deletes
# local backups. Result is written to $OPI_PUSH_STATUS_FILE for the dashboard.
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=backup_paths.conf
source "${SCRIPT_DIR}/backup_paths.conf"

REDTOP_IPS=("10.0.0.40" "100.124.31.92")
NAS="${NAS_USER}@${NAS_HOST}"
SSH_CMD="ssh -o BatchMode=yes -o ConnectTimeout=10 -o StrictHostKeyChecking=accept-new -i ${NAS_SSH_KEY}"

log() { echo "[$(date '+%F %T')] $*"; }

# write_status <ok|error> <message>: one line of JSON, written atomically
write_status() {
    local last_success="" tmp="${OPI_PUSH_STATUS_FILE}.tmp" msg="${2//\"/\'}"
    if [ -f "${OPI_PUSH_STATUS_FILE}" ]; then
        last_success=$(grep -o '"last_success":"[^"]*"' "${OPI_PUSH_STATUS_FILE}" | cut -d'"' -f4)
    fi
    [ "$1" = "ok" ] && last_success=$(date -Iseconds)
    mkdir -p "$(dirname "${OPI_PUSH_STATUS_FILE}")"
    printf '{"last_run":"%s","state":"%s","message":"%s","last_success":"%s"}\n' \
        "$(date -Iseconds)" "$1" "${msg}" "${last_success}" > "${tmp}" && mv "${tmp}" "${OPI_PUSH_STATUS_FILE}"
}

stamp_of() { date -d "@$(stat -c %Y "$1")" +%Y%m%d_%H%M%S; }

# prune <dir>: keep the newest $BACKUP_KEEP archives
prune() {
    ls -1t "$1"/*.tar.gz 2>/dev/null | tail -n +$((BACKUP_KEEP + 1)) | xargs -r -d '\n' rm -f --
}

for c in ${BACKUP_CATEGORIES}; do mkdir -p "${LOCAL_BACKUP_DIR}/${c}"; done

# One-time move of the old single-file layout (backups/<node>_backup.tar.gz) into categories.
for pair in "home_opi:flask" "redtop_opi:redtop"; do
    old="${LOCAL_BACKUP_DIR}/${pair%%:*}_backup.tar.gz"
    if [ -f "${old}" ]; then
        mv "${old}" "${LOCAL_BACKUP_DIR}/${pair##*:}/${pair%%:*}_backup_$(stamp_of "${old}").tar.gz"
        log "Moved $(basename "${old}") into ${pair##*:}/."
    fi
done

# redtop: pull the redtop Orange Pi's archive; keep it only if it is a new one.
log "Pulling redtop_opi_backup.tar.gz from redtop opi..."
INCOMING="${LOCAL_BACKUP_DIR}/redtop/.incoming.tmp"
PULLED=0
for IP in "${REDTOP_IPS[@]}"; do
    # Time limit: Tailscale SSH can wait forever for a browser approval, which would block the NAS push
    if timeout 300 scp -p -o BatchMode=yes -o ConnectTimeout=8 -o StrictHostKeyChecking=no -i "${NAS_SSH_KEY}" \
        "root@${IP}:/home/orangepi/backups/redtop_opi_backup.tar.gz" "${INCOMING}" 2>/dev/null; then
        DEST="${LOCAL_BACKUP_DIR}/redtop/redtop_opi_backup_$(stamp_of "${INCOMING}").tar.gz"
        if [ -f "${DEST}" ]; then
            rm -f "${INCOMING}"
            log "redtop archive unchanged ($(basename "${DEST}"))."
        else
            mv "${INCOMING}" "${DEST}"
            log "Pulled $(basename "${DEST}") from ${IP}."
        fi
        PULLED=1
        break
    fi
done
if [ "${PULLED}" -eq 0 ]; then
    rm -f "${INCOMING}"
    log "WARNING: could not pull from redtop opi; keeping existing copies."
fi

# flask: make one now if the weekly make_backup.py run has not produced any yet.
if ! ls "${LOCAL_BACKUP_DIR}"/flask/*.tar.gz >/dev/null 2>&1; then
    python3 "${SCRIPT_DIR}/py/make_backup.py" || log "ERROR: make_backup.py failed."
fi
# system: same for the weekly make_system_backup.sh run.
if ! ls "${LOCAL_BACKUP_DIR}"/system/*.tar.gz >/dev/null 2>&1; then
    bash "${SCRIPT_DIR}/make_system_backup.sh" || log "ERROR: make_system_backup.sh failed."
fi

for c in ${BACKUP_CATEGORIES}; do prune "${LOCAL_BACKUP_DIR}/${c}"; done

REMOTE_DIRS=""
for c in ${BACKUP_CATEGORIES}; do REMOTE_DIRS="${REMOTE_DIRS} '${OPI_NAS_DIR}/${c}'"; done
if ! ${SSH_CMD} "${NAS}" "mkdir -p ${REMOTE_DIRS}"; then
    log "ERROR: NAS ${NAS_HOST} unreachable; local backups kept in ${LOCAL_BACKUP_DIR}."
    write_status error "NAS ${NAS_HOST} unreachable; local backups kept"
    exit 2
fi

FAILED=""
for c in ${BACKUP_CATEGORIES}; do
    src="${LOCAL_BACKUP_DIR}/${c}/"
    if ! ls "${src}"*.tar.gz >/dev/null 2>&1; then
        log "Skipping ${c}: no local archives (NAS copy left as is)."
        continue
    fi
    log "Pushing ${c} -> ${NAS}:${OPI_NAS_DIR}/${c}/"
    if ! rsync -a --delete --exclude='.*' -e "${SSH_CMD}" "${src}" "${NAS}:${OPI_NAS_DIR}/${c}/"; then
        FAILED="${FAILED} ${c}"
        log "ERROR: push failed for ${c}; local copies kept."
    fi
done

if [ -n "${FAILED}" ]; then
    write_status error "Push failed for:${FAILED}"
    exit 3
fi
write_status ok "Pushed ${BACKUP_CATEGORIES}"
log "All NAS pushes complete."
