#!/bin/bash
# CCTV manual recorder (runs on the NAS). Installed at
# /mnt/cache_drive/appdata/cctv_clips/cctv_record.sh; called by the Pi (cctv_record.py) over SSH
# when somebody taps the record button on a camera:
#   cctv_record.sh start <cam_id> <cap_seconds>  -> "started <day>/<file>" once video arrives
#   cctv_record.sh stop <cam_id>                 -> "saved <day>/<file>", "failed ..." or "not recording"
#   cctv_record.sh status                        -> "active <cam> <elapsed_s> <day>/<file>" and
#                                                   "last <cam> saved|failed <day>/<file>" lines
# Records <cam>_high plus a small H.264 copy of <cam>_low (<name>_sd.mp4) from go2rtc into the SSD
# cache, next to the alarm clips, so the daily mover and the clip gallery handle them too.
# Stops on "stop" or after <cap_seconds>. Own lock per camera (rec_<cam>), so alarm clips and
# emergency recordings keep working meanwhile.
# Exit codes: 0 ok, 2 bad arguments, 3 already recording, 4 no video from the camera.
set -u
ROOT="${CCTV_CLIP_ROOT:-/mnt/cache_drive/cctv_clips}"
GO2RTC="${GO2RTC_URL:-http://127.0.0.1:1984}"
WAIT_STEPS="${CCTV_RECORD_WAIT_STEPS:-40}"   # x 0.2 s: how long "start" waits for the first video
# Reads an MP4 on stdin, writes a smaller one on stdout (ffmpeg inside the go2rtc container)
SHRINK="${CCTV_RECORD_SHRINK:-docker exec -i go2rtc nice -n 19 ffmpeg -v error -threads 2 -i pipe:0 -c:v libx264 -preset veryfast -crf 28 -g 48 -pix_fmt yuv420p -c:a copy -f mp4 -movflags frag_keyframe+empty_moov pipe:1}"
MIN_BYTES=20000
LOCKS="$ROOT/.locks"
mkdir -p "$LOCKS"

MODE="${1:-}"; CAM="${2:-}"; CAP="${3:-}"
usage() { echo "usage: $0 start <cam_id> <cap_seconds> | stop <cam_id> | status"; exit 2; }
free() { ( flock -n 8 ) 8>>"$LOCKS/rec_$1.lock"; }   # true if this camera is not recording
size() { stat -c %s "$1" 2>/dev/null || echo 0; }

if [[ "$MODE" == "status" ]]; then
    for LOCK in "$LOCKS"/rec_cam_*.lock; do
        [[ -e "$LOCK" ]] || continue
        CAM="$(basename "$LOCK" .lock)"; CAM="${CAM#rec_}"
        if ! free "$CAM" && read -r T0 REL < "$LOCKS/rec_$CAM.info"; then
            echo "active $CAM $(( $(date +%s) - T0 )) $REL"
        elif [[ -s "$LOCKS/rec_$CAM.last" ]]; then
            echo "last $CAM $(cat "$LOCKS/rec_$CAM.last")"
        fi
    done
    exit 0
fi

[[ "$CAM" =~ ^cam_[0-9]{1,4}$ ]] || { echo "bad camera id"; exit 2; }
LOCK="$LOCKS/rec_$CAM.lock"; INFO="$LOCKS/rec_$CAM.info"
LAST="$LOCKS/rec_$CAM.last"; PIDS="$LOCKS/rec_$CAM.pids"

if [[ "$MODE" == "stop" ]]; then
    if ! free "$CAM"; then
        while read -r pid; do
            [[ "$pid" =~ ^[0-9]+$ ]] || continue
            [[ "$(cat /proc/"$pid"/comm 2>/dev/null)" == "curl" ]] && kill -TERM "$pid" 2>/dev/null
        done < "$PIDS"
        flock -w 8 "$LOCK" true || { echo "still recording"; exit 1; }
    fi
    if [[ -s "$LAST" ]]; then cat "$LAST"; else echo "not recording"; fi
    exit 0
fi

[[ "$MODE" == "start" || "$MODE" == "run" ]] || usage
[[ "$CAP" =~ ^[0-9]{1,4}$ ]] && (( CAP >= 2 && CAP <= 3600 )) || { echo "bad cap"; exit 2; }

if [[ "$MODE" == "start" ]]; then
    # Up to 1 s: a status check holds the lock for a moment, which is not a recording
    if ! ( flock -w 1 8 ) 8>>"$LOCK"; then
        read -r _ REL < "$INFO"; echo "busy ${REL:-}"; exit 3
    fi
    REL="$(date +%F)/${CAM}_$(date +%H%M%S)_manual.mp4"
    rm -f "$LAST"
    setsid nohup "$0" run "$CAM" "$CAP" "$REL" >/dev/null 2>&1 < /dev/null &
    TMP="$ROOT/${REL%.mp4}.part"
    for (( i = 0; i < WAIT_STEPS; i++ )); do
        sleep 0.2
        if [[ -s "$LAST" ]]; then
            read -r RESULT _ < "$LAST"
            [[ "$RESULT" == "failed" ]] && { echo "failed $REL"; exit 4; }
            break
        fi
        [[ -s "$TMP" ]] && break
    done
    read -r _ NOW < "$INFO"
    if [[ ! -s "$TMP" && "${NOW:-}" != "$REL" ]] && ! free "$CAM"; then   # another start won: leave it alone
        echo "busy ${NOW:-}"; exit 3
    fi
    if [[ ! -s "$TMP" && ! -s "$LAST" ]]; then   # connected to nothing: do not leave it hanging
        "$0" stop "$CAM" >/dev/null
        echo "failed $REL"; exit 4
    fi
    echo "started $REL"
    exit 0
fi

# run: hold the camera's lock for the whole recording, then keep only files with real video.
REL="${4:-}"
[[ "$REL" =~ ^[0-9-]{10}/${CAM}_[0-9]{6}_manual\.mp4$ ]] || { echo "bad file"; exit 2; }
exec 9>>"$LOCK"
flock -w 2 9 || exit 3   # wait out a status check
OUT="$ROOT/$REL"; TMP="${OUT%.mp4}.part"; SD="${OUT%.mp4}_sd.mp4"; SD_TMP="${SD%.mp4}.part"
mkdir -p "$(dirname "$OUT")"
echo "$(date +%s) $REL" > "$INFO"
curl -sS --fail --max-time "$CAP" -o "$TMP" "$GO2RTC/api/stream.mp4?src=${CAM}_high" &
HD_PID=$!
curl -sS --fail --max-time "$CAP" -o "$SD_TMP" "$GO2RTC/api/stream.mp4?src=${CAM}_low&video=h264" &
SD_PID=$!
printf '%s\n' "$HD_PID" "$SD_PID" > "$PIDS"
wait "$HD_PID"
kill -TERM "$SD_PID" 2>/dev/null   # the full recording ended: the small copy ends with it
wait "$SD_PID"
if (( $(size "$SD_TMP") > MIN_BYTES )); then mv -f "$SD_TMP" "$SD"; else rm -f "$SD_TMP"; fi
if (( $(size "$TMP") > MIN_BYTES )); then
    mv -f "$TMP" "$OUT"; RESULT="saved"
else
    rm -f "$TMP" "$SD"; RESULT="failed"
fi
rm -f "$PIDS"
echo "$RESULT $REL" > "$LAST"
logger -t cctv_record "$RESULT $REL ($(size "$OUT") bytes)"
exec 9>&-   # the recording is done: the rest must not keep the camera busy

# go2rtc's live H.264 is quick but big. Make the small copy really small; if anything fails, or it
# does not get smaller, the first one stays. The page can play it meanwhile.
if [[ -s "$SD" ]]; then
    if timeout 900 $SHRINK < "$SD" > "$SD_TMP" 2>/dev/null \
        && (( $(size "$SD_TMP") > MIN_BYTES && $(size "$SD_TMP") < $(size "$SD") )) && [[ -e "$SD" ]]; then
        mv -f "$SD_TMP" "$SD"
        logger -t cctv_record "small copy of $REL: $(size "$SD") bytes"
    else
        rm -f "$SD_TMP"
    fi
fi
exit 0
