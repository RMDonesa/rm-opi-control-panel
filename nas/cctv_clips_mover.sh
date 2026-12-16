#!/bin/bash
# Daily CCTV clip mover (runs on the NAS, Unraid User Scripts "CCTV_Clips_Mover", 03:30).
# Moves finished clips from the SSD cache to the HDD and prunes clips older than KEEP_DAYS.
# If there is nothing to move, the HDD is not touched (it stays spun down).
set -u
SRC="${CCTV_CLIP_ROOT:-/mnt/cache_drive/cctv_clips}"
DST="${CCTV_CLIP_ARCHIVE:-/mnt/main_data/Backup/cctv_clips}"
KEEP_DAYS="${CCTV_CLIP_KEEP_DAYS:-30}"
log() { echo "$(date '+%F %T') $*"; logger -t cctv_clips_mover "$*"; }

[[ -d "$SRC" ]] || { log "no $SRC yet"; exit 0; }
# Leftover partial files from a crash, and an SSD safety cap if the move keeps failing.
find "$SRC" -type f -name '*.part' -mmin +60 -delete
find "$SRC" -type f -name '*.mp4' -mtime +"$KEEP_DAYS" -delete

COUNT=$(find "$SRC" -type f -name '*.mp4' -mmin +10 | wc -l)
if (( COUNT == 0 )); then
    log "nothing to move"
    exit 0
fi

mkdir -p "$DST"
cd "$SRC" || exit 1
if find . -type f -name '*.mp4' -mmin +10 -print0 \
    | rsync -a --from0 --files-from=- --remove-source-files ./ "$DST/"; then
    log "moved $COUNT clip(s) to $DST"
else
    log "ERROR: rsync failed; clips kept on SSD"
fi
find "$SRC" -mindepth 1 -type d -empty -not -name .locks -delete
find "$DST" -type f -name '*.mp4' -mtime +"$KEEP_DAYS" -delete
find "$DST" -mindepth 1 -type d -empty -delete
log "pruned clips older than $KEEP_DAYS days"
