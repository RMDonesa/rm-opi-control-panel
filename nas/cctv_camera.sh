#!/bin/bash
# Adds or removes one camera in go2rtc and MediaMTX (runs on the NAS). Installed at
# /mnt/cache_drive/appdata/cctv_clips/cctv_camera.sh; called by the Pi (cctv_cameras_admin.py):
#   cctv_camera.sh add <cam_id>     stdin: one "<suffix> <source>" per line -> "added <cam_id>"
#                                   suffix = high | low | audio | talk; "low" may have two lines
#   cctv_camera.sh add-remote <cam_id>  the same, for a camera at another place: MediaMTX pulls both
#                                   videos only while someone watches, and waits longer for the first picture
#   cctv_camera.sh remove <cam_id>  -> "removed <cam_id>"
# Sources hold camera passwords, so they come on stdin only and are never printed.
# go2rtc: through its API, which also saves go2rtc.yaml (no restart, ports untouched).
# MediaMTX: two paths at the end of mediamtx.yml, then a container restart (a few seconds): it
# cannot see changes to a file that is mounted by itself.
# Each file is copied to <file>.bak-panel first. An existing camera is never overwritten.
# Exit codes: 0 ok, 2 bad arguments, 3 already there, 4 go2rtc refused, 5 mediamtx.yml unexpected.
set -u
GO2RTC="${GO2RTC_URL:-http://127.0.0.1:1984}"
GO_YML="${GO2RTC_YML:-/mnt/cache_drive/appdata/go2rtc/go2rtc.yaml}"
MTX_YML="${MEDIAMTX_YML:-/mnt/cache_drive/appdata/mediamtx/mediamtx.yml}"
MTX_RESTART="${MEDIAMTX_RESTART:-docker restart MediaMTX}"
RTSP_BASE="${GO2RTC_RTSP:-rtsp://10.0.100.5:8556}"

MODE="${1:-}"; CAM="${2:-}"
[[ "$MODE" == "add" || "$MODE" == "add-remote" || "$MODE" == "remove" ]] || { echo "usage: $0 add|add-remote|remove <cam_id>"; exit 2; }
[[ "$CAM" =~ ^cam_[0-9]{1,3}$ ]] || { echo "bad camera id"; exit 2; }

drop_streams() {
    for s in high low audio talk; do
        curl -sf -m 10 -o /dev/null -X DELETE "$GO2RTC/api/streams?src=${CAM}_$s"
    done
}

# Written in place (cat >), never replaced: both files are mounted into containers by inode.
drop_paths() {
    local out
    out="$(awk -v a="  ${CAM}_high:" -v b="  ${CAM}_low:" '
        $0 == a || $0 == b { skip = 1; next }
        skip && /^    / { next }
        { skip = 0; print }' "$MTX_YML")" || return 1
    [[ -n "$out" ]] && printf '%s\n' "$out" > "$MTX_YML"
}

if [[ "$MODE" == "remove" ]]; then
    cp "$GO_YML" "$GO_YML.bak-panel"; cp "$MTX_YML" "$MTX_YML.bak-panel"
    drop_streams; drop_paths || exit 5
    $MTX_RESTART >/dev/null 2>&1
    echo "removed $CAM"; exit 0
fi

grep -qE "^  ${CAM}_(high|low):" "$GO_YML" "$MTX_YML" && { echo "camera already there"; exit 3; }
[[ "$(grep -E '^[A-Za-z]' "$MTX_YML" | tail -1)" =~ ^paths: ]] || { echo "mediamtx.yml: paths is not last"; exit 5; }

SRC_high=""; SRC_low=""; SRC_audio=""; SRC_talk=""
while IFS=' ' read -r suffix src; do
    [[ -z "$suffix" ]] && continue
    [[ "$suffix" =~ ^(high|low|audio|talk)$ && -n "$src" && "$src" != *[\"\\[:space:]]* ]] || { echo "bad source line"; exit 2; }
    v="SRC_$suffix"; printf -v "$v" '%sdata-urlencode = "src=%s"\n' "${!v}" "$src"
done
[[ -n "$SRC_high" && -n "$SRC_low" ]] || { echo "high and low are required"; exit 2; }

cp "$GO_YML" "$GO_YML.bak-panel"; cp "$MTX_YML" "$MTX_YML.bak-panel"
for s in high low audio talk; do
    v="SRC_$s"; [[ -n "${!v}" ]] || continue
    # curl reads the sources from a pipe, so passwords never show in the process list
    if ! printf 'url = "%s/api/streams"\nget\nrequest = "PUT"\ndata-urlencode = "name=%s_%s"\n%s' \
            "$GO2RTC" "$CAM" "$s" "${!v}" | curl -sf -m 10 -o /dev/null -K -; then
        drop_streams; echo "go2rtc refused ${CAM}_$s"; exit 4
    fi
done
HIGH_Q=""; LOW_MORE=""; WAIT=""
if [[ "$MODE" == "add-remote" ]]; then
    HIGH_Q="?video=h264"; WAIT=$'\n    sourceOnDemandStartTimeout: 30s'
    LOW_MORE=$'\n    sourceOnDemand: yes'"$WAIT"
fi
[[ -n "$(tail -c1 "$MTX_YML")" ]] && echo >> "$MTX_YML"
cat >> "$MTX_YML" <<EOF
  ${CAM}_high:
    source: $RTSP_BASE/${CAM}_high$HIGH_Q
    rtspTransport: tcp
    sourceOnDemand: yes$WAIT
  ${CAM}_low:
    source: $RTSP_BASE/${CAM}_low?video=h264
    rtspTransport: tcp$LOW_MORE
EOF
$MTX_RESTART >/dev/null 2>&1 || { echo "added $CAM, but MediaMTX did not restart"; exit 0; }
echo "added $CAM"
