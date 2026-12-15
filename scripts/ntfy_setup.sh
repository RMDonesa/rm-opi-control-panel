#!/bin/bash
# Creates the ntfy logins on the NAS and gives the panel its send-only token. Run on the Mac, once:
#   bash scripts/ntfy_setup.sh
# You type the passwords; they are never printed or saved here. Safe to run again (it then changes the passwords
# and replaces the panel's token). Afterwards the panel container must be recreated to read .env.
set -Eeuo pipefail
trap 'echo "Stopped at line $LINENO. Fix the problem and run it again; that is safe." >&2' ERR
NAS=${NAS:-nas} OPI=${OPI:-opi} BOX=${BOX:-ntfy}
ENV_FILE=/home/orangepi/flask/.env
ADMIN=rey FAMILY=family PANEL=opi-panel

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

ask "Password for '$ADMIN' (sees everything)"; admin_pw=$REPLY_PW
ask "Password for '$FAMILY' (all house alerts)"; family_pw=$REPLY_PW
set_user "$ADMIN" admin "$admin_pw"
set_user "$FAMILY" user "$family_pw"
set_user "$PANEL" user "$(openssl rand -hex 24)"
unset admin_pw family_pw REPLY_PW

ntfy_cmd access --reset "$FAMILY" >/dev/null 2>&1
for topic in isp solar earthquake fire other cctv; do ntfy_cmd access "$FAMILY" "$topic" read-only >/dev/null 2>&1; done
ntfy_cmd access --reset "$PANEL" >/dev/null 2>&1
# admin: admin-only alerts (alert_routes.py); only the admin login reads it
for topic in isp solar earthquake fire other cctv admin; do ntfy_cmd access "$PANEL" "$topic" write-only >/dev/null 2>&1; done

# Changing the panel's password does not remove old tokens, so remove them first.
for old in $(ntfy_cmd token list "$PANEL" 2>&1 | grep -oE 'tk_[a-z0-9]+' || true); do
  ntfy_cmd token remove "$PANEL" "$old" >/dev/null 2>&1
done
token=$(ntfy_cmd token add --label=opi-panel "$PANEL" 2>&1 | grep -oE 'tk_[a-z0-9]+' | head -1)
[ -n "$token" ] || { echo "ntfy gave no token; .env was not changed." >&2; exit 1; }

if [ "${SKIP_ENV:-}" != 1 ]; then
  printf 'NTFY_URL=http://10.0.100.5:8095\nNTFY_TOKEN=%s\n' "$token" | ssh "$OPI" "
    set -e; new=\$(cat)
    sed -i '/^NTFY_URL=/d; /^NTFY_TOKEN=/d' $ENV_FILE
    [ -z \"\$(tail -c1 $ENV_FILE)\" ] || echo >> $ENV_FILE
    printf '%s\n' \"\$new\" >> $ENV_FILE"
fi
echo "Done. Logins: $ADMIN, $FAMILY. Server address for the phone app: https://ntfy.rmdonesa.com"
