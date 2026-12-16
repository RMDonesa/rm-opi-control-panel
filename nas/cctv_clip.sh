#!/bin/bash
# CCTV alarm clip recorder (runs on the NAS). Installed at
# /mnt/cache_drive/appdata/cctv_clips/cctv_clip.sh; called by the Pi (cctv_clip.py) over SSH:
#   cctv_clip.sh start <cam_id> <seconds> <kind> [tg]   -> prints "started <file>" and returns at once
# Pulls <cam_id>_high from go2rtc on localhost (no ffmpeg needed) into the SSD cache.
# With "tg": reads 3 lines on stdin (bot token, chat id, caption; never stored on disk), records a
# small H.264 copy of <cam_id>_low at the same time and sends it to Telegram (sendVideo).
# A failed upload never touches the saved full clip.
# Exit codes: 0 started, 2 bad arguments, 3 camera already recording.
set -u
ROOT="${CCTV_CLIP_ROOT:-/mnt/cache_drive/cctv_clips}"
GO2RTC="${GO2RTC_URL:-http://127.0.0.1:1984}"

MODE="${1:-}"; CAM="${2:-}"; SECS="${3:-}"; KIND="${4:-motion}"; TG="${5:-}"
[[ "$MODE" == "start" || "$MODE" == "run" ]] || { echo "usage: $0 start <cam_id> <seconds> <kind>"; exit 2; }
[[ "$CAM" =~ ^cam_[0-9]{1,4}$ ]] || { echo "bad camera id"; exit 2; }
[[ "$SECS" =~ ^[0-9]{1,3}$ ]] && (( SECS >= 5 && SECS <= 300 )) || { echo "bad seconds"; exit 2; }
[[ "$KIND" =~ ^[a-z]{1,12}$ ]] || KIND="motion"

mkdir -p "$ROOT/.locks"
LOCK="$ROOT/.locks/$CAM.lock"

if [[ "$MODE" == "start" ]]; then
    # Quick check so the caller hears "busy" now; the run step takes the lock for real.
    ( flock -n 9 ) 9>"$LOCK" || { echo "busy $CAM"; exit 3; }
    OUT="$ROOT/$(date +%F)/${CAM}_$(date +%H%M%S)_${KIND}.mp4"
    TG_TOKEN=""; TG_CHAT=""; TG_CAPTION=""
    if [[ "$TG" == "tg" ]]; then
        read -r -t 3 TG_TOKEN; read -r -t 3 TG_CHAT; read -r -t 3 TG_CAPTION
        [[ "$TG_TOKEN" =~ ^[0-9]+:[A-Za-z0-9_-]+$ && "$TG_CHAT" =~ ^(-?[0-9]+|@[A-Za-z0-9_]+)$ ]] \
            || { TG_TOKEN=""; TG_CHAT=""; echo "note: telegram details missing, clip only"; }
    fi
    export TG_TOKEN TG_CHAT TG_CAPTION="${TG_CAPTION:0:200}"
    setsid nohup "$0" run "$CAM" "$SECS" "$KIND" "$OUT" >/dev/null 2>&1 < /dev/null &
    echo "started $OUT"
    exit 0
fi

# run: record in the background, holding the per-camera lock for the whole clip.
OUT="${5:-$ROOT/$(date +%F)/${CAM}_$(date +%H%M%S)_${KIND}.mp4}"
TG_TOKEN="${TG_TOKEN:-}"; TG_CHAT="${TG_CHAT:-}"; TG_CAPTION="${TG_CAPTION:-}"
exec 9>"$LOCK"
flock -n 9 || exit 3
mkdir -p "$(dirname "$OUT")"
TMP="${OUT%.mp4}.part"
SMALL="$ROOT/.locks/${CAM}_tg.mp4"
SMALL_PID=""
if [[ -n "$TG_TOKEN" ]]; then
    rm -f "$SMALL"
    curl -sS --fail --max-time $((SECS + 30)) -o "$SMALL" \
        "$GO2RTC/api/stream.mp4?src=${CAM}_low&video=h264&duration=${SECS}" &
    SMALL_PID=$!
fi
curl -sS --fail --max-time $((SECS + 30)) -o "$TMP" \
    "$GO2RTC/api/stream.mp4?src=${CAM}_high&duration=${SECS}"
[[ -n "$SMALL_PID" ]] && wait "$SMALL_PID"
send_telegram() {
    [[ -n "$TG_TOKEN" && -s "$SMALL" ]] && (( $(stat -c %s "$SMALL") > 20000 )) || return 1
    # Token goes to curl on stdin (-K -), so it never shows in the process list.
    local resp
    resp=$(printf 'url = "https://api.telegram.org/bot%s/sendVideo"\n' "$TG_TOKEN" \
        | curl -sS --max-time 120 -K - --form-string "chat_id=$TG_CHAT" \
            --form-string "caption=$TG_CAPTION" --form-string "supports_streaming=true" \
            -F "video=@$SMALL;type=video/mp4")
    [[ "$resp" == *'"ok":true'* ]]
}
# Keep anything with real video in it (curl may end with a timeout after writing a usable file).
if [[ -s "$TMP" ]] && (( $(stat -c %s "$TMP") > 50000 )); then
    mv -f "$TMP" "$OUT"
    logger -t cctv_clip "saved $OUT ($(stat -c %s "$OUT") bytes)"
    RC=0
else
    rm -f "$TMP"
    logger -t cctv_clip "failed $CAM: empty clip"
    RC=1
fi
if [[ -n "$TG_TOKEN" ]]; then
    if send_telegram; then logger -t cctv_clip "telegram sent $CAM"; else logger -t cctv_clip "telegram failed $CAM"; fi
    rm -f "$SMALL"
fi
exit $RC
