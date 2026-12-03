#!/bin/sh
# Used by root cron: load secrets from .env, then run the given command.
set -a
. /home/orangepi/flask/.env
set +a
exec "$@"
