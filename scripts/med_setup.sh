#!/bin/bash
# One-time setup for the medication reminder. Run on the Mac:
#   bash scripts/med_setup.sh
# It asks for two passwords, creates the ntfy logins on the NAS and writes the
# MED_* secrets into the Pi's .env. No secret is printed. Safe to run again.
set -Eeuo pipefail
trap 'echo "Stopped at line $LINENO. Fix the problem and run it again; that is safe." >&2' ERR
NAS=${NAS:-nas} OPI=${OPI:-opi} BOX=${BOX:-ntfy}
ENV_FILE=/home/orangepi/flask/.env
APP=med-app

ntfy_cmd() { ssh "$NAS" "docker exec -i $BOX ntfy $*"; }
# The password goes through stdin, so it never shows up in a process list.
with_password() { printf '%s\n' "$1" | ssh "$NAS" "docker exec -i $BOX sh -c 'IFS= read -r NTFY_PASSWORD; export NTFY_PASSWORD; exec ntfy $2'"; }
set_user() { # name role password
  with_password "$3" "user add --ignore-exists --role=$2 $1"
  with_password "$3" "user change-pass $1"
}
ask() { # prompt -> REPLY_PW
  local again
  while true; do
    read -rsp "$1 (at least 10 characters): " REPLY_PW; echo
    read -rsp "Type it again: " again; echo
    if [ "$REPLY_PW" != "$again" ]; then echo "They do not match."
    elif [ ${#REPLY_PW} -lt 10 ]; then echo "Too short."
    else return 0; fi
  done
}

read -rp "ntfy login name for the patient's phones [patient]: " PATIENT
PATIENT=$(printf '%s' "${PATIENT:-patient}" | tr '[:upper:]' '[:lower:]')
[[ "$PATIENT" =~ ^[a-z0-9_-]+$ ]] || { echo "Use letters, digits, - or _ (no spaces)." >&2; exit 1; }
# Never take over an existing login: that would change its password and log its phones out.
case "$PATIENT" in
  rey|family|opi-panel|"$APP")
    echo "'$PATIENT' is already used by another ntfy login. Pick the patient's own name, e.g. tatay." >&2
    exit 1 ;;
esac
if ntfy_cmd user list 2>&1 | grep -qE "^user $PATIENT( |$)"; then
  read -rp "ntfy login '$PATIENT' already exists. Reset its password and topics? [y/N] " yn
  [[ "$yn" =~ ^[Yy]$ ]] || { echo "Stopped; nothing changed."; exit 1; }
fi
TOPIC=${TOPIC:-med-$(openssl rand -hex 3)}
CARE=${CARE:-med-caregiver}

ask "Password for the Medicines web page (you, admin)"; admin_pw=$REPLY_PW
ask "ntfy password for '$PATIENT' (typed into each of his phones)"; patient_pw=$REPLY_PW

set_user "$PATIENT" user "$patient_pw"
set_user "$APP" user "$(openssl rand -hex 24)"
unset patient_pw

# Patient reads only his topic. The app may only send to med-* topics.
# Your admin login (rey) already reads every topic, including the caregiver one.
ntfy_cmd access --reset "$PATIENT" >/dev/null 2>&1 || true
ntfy_cmd access "$PATIENT" "$TOPIC" read-only >/dev/null
# ntfy keeps one login per server on a phone, so his login also reads the house alerts.
for topic in isp solar earthquake fire other cctv; do
  ntfy_cmd access "$PATIENT" "$topic" read-only >/dev/null
done
ntfy_cmd access --reset "$APP" >/dev/null 2>&1 || true
ntfy_cmd access "$APP" "'med-*'" write-only >/dev/null

for old in $(ntfy_cmd token list "$APP" 2>&1 | grep -oE 'tk_[a-z0-9]+' || true); do
  ntfy_cmd token remove "$APP" "$old" >/dev/null 2>&1
done
token=$(ntfy_cmd token add --label=med-reminder "$APP" 2>&1 | grep -oE 'tk_[a-z0-9]+' | head -1)
[ -n "$token" ] || { echo "ntfy gave no token; .env was not changed." >&2; exit 1; }

# Write the secrets into the Pi's .env through stdin (replacing old MED_ lines).
printf 'MED_ADMIN_PASSWORD=%s\nMED_SECRET_KEY=%s\nMED_NTFY_TOKEN=%s\nMED_NTFY_URL=http://10.0.100.5:8095\n' \
  "$admin_pw" "$(openssl rand -hex 32)" "$token" | ssh "$OPI" "
    set -e; new=\$(cat)
    sed -i '/^MED_ADMIN_PASSWORD=/d; /^MED_SECRET_KEY=/d; /^MED_NTFY_TOKEN=/d; /^MED_NTFY_URL=/d' $ENV_FILE
    [ -z \"\$(tail -c1 $ENV_FILE)\" ] || echo >> $ENV_FILE
    printf '%s\n' \"\$new\" >> $ENV_FILE
    mkdir -p /home/orangepi/flask/data/med"
unset admin_pw token REPLY_PW

cat <<EOF

Done. Now:
 1. Recreate the container so it reads .env:
      ssh $OPI "cd /home/orangepi/flask/docker && docker compose up -d --build med-reminder"
 2. Open https://med.rmdonesa.com/admin/settings and enter:
      Patient topic:   $TOPIC
      Caregiver topic: $CARE
 3. On each of his phones (ntfy app): server https://ntfy.rmdonesa.com,
    login '$PATIENT', subscribe to '$TOPIC' with Instant delivery ON.
 4. On your phone (login rey): subscribe to '$CARE'.
EOF
