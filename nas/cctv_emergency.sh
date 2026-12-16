#!/bin/bash
# CCTV emergency recorder (runs on the NAS). Installed at
# /mnt/cache_drive/appdata/cctv_clips/cctv_emergency.sh; called by the Pi (cctv_emergency.py):
#   cctv_emergency.sh start <kind> <cap_seconds> [tg] <cam_id>...  -> "started <dir>", returns at once
#   cctv_emergency.sh stop                                    -> ends every recording now
# Records one continuous <cam>_high file per camera from go2rtc into the SSD cache (same
# folders as alarm clips, so the daily mover archives them). Each recording ends on "stop"
# or after <cap_seconds>, whichever comes first. Separate lock from alarm clips, so motion
# clips keep working during an emergency.
# Each camera also gets a small H.264 copy of <cam>_low for the whole recording (<name>_sd.mp4),
# so the panel's clip gallery can play HEVC cameras on any browser.
# With "tg": reads 3 lines on stdin (bot token, chat id, caption; never stored on disk) and also
# records the first TG_SECS of each camera as a small H.264 copy (<cam>_low), sent to Telegram
# one by one with sendVideo. In the caption "{cam}" becomes the camera id and "{clip}" the
# camera's "<day>/<file>" (panel link). A failed upload never touches the full recordings.
# Exit codes: 0 ok, 2 bad arguments, 3 already recording.
set -u
ROOT="${CCTV_CLIP_ROOT:-/mnt/cache_drive/cctv_clips}"
GO2RTC="${GO2RTC_URL:-http://127.0.0.1:1984}"
TG_SECS="${CCTV_EMERGENCY_TG_SECS:-90}"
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
*) echo "usage: $0 start <kind> <cap_seconds> [tg] <cam_id>... | stop"; exit 2 ;;
esac

KIND="${2:-}"; CAP="${3:-}"
shift 3 2>/dev/null || { echo "bad arguments"; exit 2; }
TG=""; [[ "${1:-}" == "tg" ]] && { TG="tg"; shift; }
[[ "$KIND" =~ ^[a-z]{1,12}$ ]] || { echo "bad kind"; exit 2; }
[[ "$CAP" =~ ^[0-9]{2,4}$ ]] && (( CAP >= 60 && CAP <= 7200 )) || { echo "bad cap"; exit 2; }
(( $# >= 1 && $# <= 16 )) || { echo "bad camera list"; exit 2; }
for CAM in "$@"; do [[ "$CAM" =~ ^cam_[0-9]{1,4}$ ]] || { echo "bad camera id"; exit 2; }; done

if [[ "$MODE" == "start" ]]; then
    ( flock -n 9 ) 9>"$LOCK" || { echo "busy"; exit 3; }
    TG_TOKEN=""; TG_CHAT=""; TG_CAPTION=""
    if [[ -n "$TG" ]]; then
        read -r -t 3 TG_TOKEN; read -r -t 3 TG_CHAT; read -r -t 3 TG_CAPTION
        [[ "$TG_TOKEN" =~ ^[0-9]+:[A-Za-z0-9_-]+$ && "$TG_CHAT" =~ ^(-?[0-9]+|@[A-Za-z0-9_]+)$ ]] \
            || { TG_TOKEN=""; TG_CHAT=""; echo "note: telegram details missing, recording only"; }
    fi
    export TG_TOKEN TG_CHAT TG_CAPTION="${TG_CAPTION:0:400}"
    setsid nohup "$0" run "$KIND" "$CAP" "$@" >/dev/null 2>&1 < /dev/null &
    echo "started $ROOT/$(date +%F)"
    exit 0
fi

# run: hold the lock while every camera records, then keep only files with real video.
TG_TOKEN="${TG_TOKEN:-}"; TG_CHAT="${TG_CHAT:-}"; TG_CAPTION="${TG_CAPTION:-}"
send_short_clips() {
    # Small copies first (all cameras at once), then one upload per camera.
    local cam small resp cap
    for cam in "$@"; do
        curl -sS --fail --max-time $((TG_SECS + 30)) -o "$LOCKS/emerg_${cam}_tg.mp4" \
            "$GO2RTC/api/stream.mp4?src=${cam}_low&video=h264&duration=${TG_SECS}" &
    done
    wait
    for cam in "$@"; do
        small="$LOCKS/emerg_${cam}_tg.mp4"
        cap="${TG_CAPTION//\{cam\}/$cam}"
        [[ "$TG_CAPTION" == *"{cam}"* ]] || cap="$cap · $cam"
        cap="${cap//\{clip\}/$(basename "$DIR")/${cam}_${STAMP}_${KIND}.mp4}"
        if [[ -s "$small" ]] && (( $(stat -c %s "$small") > 20000 )); then
            # Token goes to curl on stdin (-K -), so it never shows in the process list.
            resp=$(printf 'url = "https://api.telegram.org/bot%s/sendVideo"\n' "$TG_TOKEN" \
                | curl -sS --max-time 120 -K - --form-string "chat_id=$TG_CHAT" \
                    --form-string "caption=$cap" --form-string "supports_streaming=true" \
                    -F "video=@$small;type=video/mp4")
            if [[ "$resp" == *'"ok":true'* ]]; then logger -t cctv_emergency "telegram sent $cam"
            else logger -t cctv_emergency "telegram failed $cam"; fi
        else
            logger -t cctv_emergency "telegram skipped $cam: no short clip"
        fi
        rm -f "$small"
    done
}
exec 9>"$LOCK"
flock -n 9 || exit 3
DIR="$ROOT/$(date +%F)"; STAMP="$(date +%H%M%S)"
mkdir -p "$DIR"
: > "$PIDS"
FILES=()
for CAM in "$@"; do
    TMP="$DIR/${CAM}_${STAMP}_${KIND}.part"
    SD_TMP="$DIR/${CAM}_${STAMP}_${KIND}_sd.part"
    FILES+=("$TMP" "$SD_TMP")
    curl -sS --fail --max-time "$CAP" -o "$TMP" "$GO2RTC/api/stream.mp4?src=${CAM}_high" &
    echo $! >> "$PIDS"
    curl -sS --fail --max-time "$CAP" -o "$SD_TMP" "$GO2RTC/api/stream.mp4?src=${CAM}_low&video=h264" &
    echo $! >> "$PIDS"
done
logger -t cctv_emergency "recording $# cameras ($KIND, cap ${CAP}s) into $DIR"
[[ -n "$TG_TOKEN" ]] && send_short_clips "$@" &
wait
rm -f "$PIDS"
for TMP in "${FILES[@]}"; do
    MIN=50000; [[ "$TMP" == *_sd.part ]] && MIN=20000
    if [[ -s "$TMP" ]] && (( $(stat -c %s "$TMP") > MIN )); then
        mv -f "$TMP" "${TMP%.part}.mp4"
        logger -t cctv_emergency "saved ${TMP%.part}.mp4 ($(stat -c %s "${TMP%.part}.mp4") bytes)"
    else
        rm -f "$TMP"
        logger -t cctv_emergency "failed $(basename "$TMP"): empty"
    fi
done
exit 0
