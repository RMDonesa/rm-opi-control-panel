#!/bin/bash
# CCTV emergency recorder (runs on the NAS). Installed at
# /mnt/cache_drive/appdata/cctv_clips/cctv_emergency.sh; called by the Pi (cctv_emergency.py):
#   cctv_emergency.sh start <kind> <cap_seconds> <cam_id>...  -> "started <dir>", returns at once
#   cctv_emergency.sh stop                                    -> ends every recording now
# Records one continuous <cam>_high file per camera from go2rtc into the SSD cache (same
# folders as alarm clips, so the daily mover archives them). Each recording ends on "stop"
# or after <cap_seconds>, whichever comes first. Separate lock from alarm clips, so motion
# clips keep working during an emergency.
# Exit codes: 0 ok, 2 bad arguments, 3 already recording.
set -u
ROOT="${CCTV_CLIP_ROOT:-/mnt/cache_drive/cctv_clips}"
GO2RTC="${GO2RTC_URL:-http://127.0.0.1:1984}"
LOCKS="$ROOT/.locks"
LOCK="$LOCKS/emergency.lock"
PIDS="$LOCKS/emergency.pids"
mkdir -p "$LOCKS"

MODE="${1:-}"
case "$MODE" in
stop)
    if [[ -s "$PIDS" ]]; then
        while read -r pid; do
            [[ "$pid" =~ ^[0-9]+$ ]] || continue
            [[ "$(cat /proc/"$pid"/comm 2>/dev/null)" == "curl" ]] && kill -TERM "$pid" 2>/dev/null
        done < "$PIDS"
        echo "stopped"
    else
        echo "not recording"
    fi
    exit 0
    ;;
start|run) ;;
*) echo "usage: $0 start <kind> <cap_seconds> <cam_id>... | stop"; exit 2 ;;
esac

KIND="${2:-}"; CAP="${3:-}"
shift 3 2>/dev/null || { echo "bad arguments"; exit 2; }
[[ "$KIND" =~ ^[a-z]{1,12}$ ]] || { echo "bad kind"; exit 2; }
[[ "$CAP" =~ ^[0-9]{2,4}$ ]] && (( CAP >= 60 && CAP <= 7200 )) || { echo "bad cap"; exit 2; }
(( $# >= 1 && $# <= 16 )) || { echo "bad camera list"; exit 2; }
for CAM in "$@"; do [[ "$CAM" =~ ^cam_[0-9]{1,4}$ ]] || { echo "bad camera id"; exit 2; }; done

if [[ "$MODE" == "start" ]]; then
    ( flock -n 9 ) 9>"$LOCK" || { echo "busy"; exit 3; }
    setsid nohup "$0" run "$KIND" "$CAP" "$@" >/dev/null 2>&1 < /dev/null &
    echo "started $ROOT/$(date +%F)"
    exit 0
fi

# run: hold the lock while every camera records, then keep only files with real video.
exec 9>"$LOCK"
flock -n 9 || exit 3
DIR="$ROOT/$(date +%F)"; STAMP="$(date +%H%M%S)"
mkdir -p "$DIR"
: > "$PIDS"
FILES=()
for CAM in "$@"; do
    TMP="$DIR/${CAM}_${STAMP}_${KIND}.part"
    FILES+=("$TMP")
    curl -sS --fail --max-time "$CAP" -o "$TMP" "$GO2RTC/api/stream.mp4?src=${CAM}_high" &
    echo $! >> "$PIDS"
done
logger -t cctv_emergency "recording $# cameras ($KIND, cap ${CAP}s) into $DIR"
wait
rm -f "$PIDS"
for TMP in "${FILES[@]}"; do
    if [[ -s "$TMP" ]] && (( $(stat -c %s "$TMP") > 50000 )); then
        mv -f "$TMP" "${TMP%.part}.mp4"
        logger -t cctv_emergency "saved ${TMP%.part}.mp4 ($(stat -c %s "${TMP%.part}.mp4") bytes)"
    else
        rm -f "$TMP"
        logger -t cctv_emergency "failed $(basename "$TMP"): empty"
    fi
done
exit 0
