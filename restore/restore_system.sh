#!/bin/bash
# Restores the host services saved by make_system_backup.sh. Run restore.py first.
#   sudo bash restore_system.sh --check <system_backup.tar.gz>   only checks the archive
#   sudo bash restore_system.sh <system_backup.tar.gz>           restores over current data
# Exit codes: 0 ok, 1 a step failed or a file is missing (listed at the end), 2 wrong use.
set -uo pipefail

CHECK=0
if [ "${1:-}" = "--check" ]; then CHECK=1; shift; fi
ARCHIVE="${1:-}"
[ -f "${ARCHIVE}" ] || { echo "Usage: restore_system.sh [--check] <system_backup.tar.gz>"; exit 2; }

FLASK=/home/orangepi/flask
OBICO=/opt/obico-u1
REPO_URL=git@github.com:RMDonesa/rm-opi-control-panel.git
OBICO_URL=https://github.com/TheSpaghettiDetective/moonraker-obico.git
OBICO_UNITS="elegoo-obico-bridge moonraker-obico-elegoo-cc2 moonraker-obico-snapmaker-u1"
REQUIRED="system_snapshot/dumps/mariadb_all.sql
system_snapshot/dumps/obico_commit.txt
system_snapshot/dumps/obico_local.patch
system_snapshot/dumps/obico_requirements.txt
var/lib/homebridge/config.json
var/lib/homebridge/package.json
opt/obico-cc2/elegoo_moonraker_bridge.py
opt/obico-cc2/device-token.env
opt/obico-cc2/config/moonraker-obico.cfg
opt/obico-u1/config/moonraker-obico.cfg
etc/systemd/system/elegoo-obico-bridge.service
etc/systemd/system/moonraker-obico-elegoo-cc2.service
etc/systemd/system/moonraker-obico-snapmaker-u1.service
etc/lirc/lircd.conf
root/.ssh/github_deploy"

check_archive() {
    local names missing=0 f
    names="$(tar -tzf "${ARCHIVE}")" || { echo "Archive is damaged."; return 1; }
    for f in ${REQUIRED}; do
        grep -qxF "${f}" <<<"${names}" || { echo "MISSING: ${f}"; missing=1; }
    done
    grep -q '^system_snapshot/dumps/.*teleporter.*\.zip$' <<<"${names}" \
        || { echo "MISSING: Pi-hole teleporter zip"; missing=1; }
    return "${missing}"
}

if [ "${CHECK}" -eq 1 ]; then
    check_archive || exit 1
    echo "Archive is complete."
    exit 0
fi
[ "$(id -u)" -eq 0 ] || { echo "Run as root: sudo bash restore_system.sh ..."; exit 2; }
check_archive || echo "WARNING: some files are missing; restoring what is there."

WORK="$(mktemp -d)"
trap 'rm -rf "${WORK}"' EXIT
tar -xzf "${ARCHIVE}" -C "${WORK}" || exit 1
DUMPS="${WORK}/system_snapshot/dumps"

restore_keys() {
    mkdir -p /root/.ssh && chmod 700 /root/.ssh || return 1
    # Keep the login keys already on the new system and add the old ones.
    if [ -f "${WORK}/root/.ssh/authorized_keys" ]; then
        touch /root/.ssh/authorized_keys
        { echo; cat "${WORK}/root/.ssh/authorized_keys"; } >> /root/.ssh/authorized_keys
        sort -u -o /root/.ssh/authorized_keys /root/.ssh/authorized_keys
        chmod 600 /root/.ssh/authorized_keys
        rm -f "${WORK}/root/.ssh/authorized_keys"
    fi
    cp -a "${WORK}/root/.ssh/." /root/.ssh/ || return 1
    if [ -d "${WORK}/home/orangepi/.secrets" ]; then
        mkdir -p /home/orangepi/.secrets
        cp -a "${WORK}/home/orangepi/.secrets/." /home/orangepi/.secrets/ || return 1
        chown -R orangepi:orangepi /home/orangepi/.secrets
    fi
}

# The panel backup has no .git folder. Without this, updates (git pull) do not work.
restore_git() {
    [ -f "${FLASK}/RESTORED_COMMIT" ] || [ ! -d "${FLASK}/.git" ] || return 0
    local commit
    commit="$(cat "${FLASK}/RESTORED_COMMIT")" || return 1
    git config --global --add safe.directory "${FLASK}"
    git -C "${FLASK}" init -q || return 1
    git -C "${FLASK}" symbolic-ref HEAD refs/heads/main
    git -C "${FLASK}" remote add origin "${REPO_URL}" 2>/dev/null
    git -C "${FLASK}" fetch -q origin || return 1
    git -C "${FLASK}" reset -q "${commit}" || return 1
    git -C "${FLASK}" branch -q --set-upstream-to=origin/main main
    # Files the backup leaves out on purpose (.gitignore, backup/, .agents/)
    (cd "${FLASK}" && git ls-files -d -z | xargs -0 -r git checkout -q --) || return 1
    rm -f "${FLASK}/RESTORED_COMMIT"
}

restore_lirc() {
    apt-get install -y lirc || return 1
    cp -a "${WORK}/etc/lirc/." /etc/lirc/ && systemctl enable --now lircd && systemctl restart lircd
}

restore_mariadb() {
    apt-get install -y mariadb-server || return 1
    mysql < "${DUMPS}/mariadb_all.sql" && mysql -e "FLUSH PRIVILEGES"
}

restore_homebridge() {
    if [ ! -x /opt/homebridge/bin/node ]; then
        apt-get install -y gpg curl || return 1
        curl -fsSL https://repo.homebridge.io/KEY.gpg \
            | gpg --dearmor --yes -o /usr/share/keyrings/homebridge.gpg || return 1
        echo "deb [signed-by=/usr/share/keyrings/homebridge.gpg] https://repo.homebridge.io stable main" \
            > /etc/apt/sources.list.d/homebridge.list
        apt-get update && apt-get install -y homebridge || return 1
    fi
    systemctl stop homebridge
    cp -a "${WORK}/var/lib/homebridge/." /var/lib/homebridge/ || return 1
    chown -R homebridge:homebridge /var/lib/homebridge
    # package.json lists the plugins
    (cd /var/lib/homebridge && sudo -u homebridge env HOME=/var/lib/homebridge \
        PATH="/opt/homebridge/bin:${PATH}" npm install --omit=dev) || return 1
    systemctl enable --now homebridge
}

restore_obico() {
    local u src="${OBICO}/moonraker-obico" env="${OBICO}/moonraker-obico-env"
    apt-get install -y python3-venv git || return 1
    mkdir -p "${OBICO}/logs" /opt/obico-cc2/logs
    if [ ! -d "${src}" ]; then
        git clone -q "${OBICO_URL}" "${WORK}/obico" || return 1
        git -C "${WORK}/obico" checkout -q "$(cat "${DUMPS}/obico_commit.txt")" || return 1
        if [ -s "${DUMPS}/obico_local.patch" ]; then
            git -C "${WORK}/obico" apply "${DUMPS}/obico_local.patch" || return 1
        fi
        mv "${WORK}/obico" "${src}" || return 1
    fi
    [ -x "${env}/bin/pip" ] || python3 -m venv "${env}" || return 1
    "${env}/bin/pip" install -r "${DUMPS}/obico_requirements.txt" || return 1
    cp -a "${WORK}/opt/obico-u1/." "${OBICO}/" || return 1
    cp -a "${WORK}/opt/obico-cc2/." /opt/obico-cc2/ || return 1
    for u in ${OBICO_UNITS}; do
        cp "${WORK}/etc/systemd/system/${u}.service" /etc/systemd/system/ || return 1
    done
    # shellcheck disable=SC2086
    systemctl daemon-reload && systemctl enable --now ${OBICO_UNITS}
}

restore_pihole() {
    if ! command -v pihole-FTL >/dev/null 2>&1; then
        echo "Pi-hole is not installed: do step 4 of the guide, then import this file in its"
        echo "web page (Settings > Teleporter): system_snapshot/dumps/*teleporter*.zip"
        return 1
    fi
    local zip
    zip="$(find "${DUMPS}" -name '*teleporter*.zip' | head -1)"
    [ -n "${zip}" ] && pihole-FTL --teleporter "${zip}" && systemctl restart pihole-FTL || return 1
    sleep 5  # DNS must answer before the download
    pihole -g  # the import brings the list addresses only; this downloads the blocked domains
}

FAILED=""
for step in keys git lirc mariadb homebridge obico pihole; do
    echo "=== ${step}"
    "restore_${step}" || { FAILED="${FAILED} ${step}"; echo "FAILED: ${step}"; }
done
if [ -n "${FAILED}" ]; then echo "Finished, but these steps FAILED:${FAILED}"; exit 1; fi
echo "All services restored. Continue with step 6 of README_RESTORE.txt."
