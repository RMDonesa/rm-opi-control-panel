#!/bin/bash
# Printer timelapse videos on the NAS (run by the Pi over SSH, see printer_videos.py).
#
#   printer_video.sh fetch <printer> <name> <size>   stdin: line 1 video URL, line 2 thumbnail URL (may be empty)
#   printer_video.sh rm    <printer> <name>          deletes <name>.mp4 and <name>.jpg
#
# fetch downloads straight from the printer (the video never passes through the Pi) into
# $PRINTER_VIDEOS_DIR/<printer>/<name>.mp4, checks the byte count, then renames it into place.
# Prints "ok <bytes>" (or "ok exists <bytes>") and exits 0; anything else is a failure.
# URLs come on stdin and go to curl through -K, so the Elegoo access code never shows in ps.
set -u

ROOT="${PRINTER_VIDEOS_DIR:-/mnt/main_data/Backup/printer_videos}"
ACTION="${1:-}"; PRINTER="${2:-}"; NAME="${3:-}"; SIZE="${4:-0}"

die() { echo "error $2"; exit "$1"; }

[[ "$PRINTER" =~ ^(snapmaker_u1|elegoo_cc2)$ ]] || die 2 "bad printer"
[[ "$NAME" =~ ^[A-Za-z0-9][A-Za-z0-9._+()-]{0,150}$ ]] || die 2 "bad name"
DIR="$ROOT/$PRINTER"

case "$ACTION" in
  rm)
    rm -f -- "$DIR/$NAME.mp4" "$DIR/$NAME.jpg"
    echo "ok removed"; exit 0 ;;
  fetch) ;;
  *) die 2 "bad action" ;;
esac

[[ "$SIZE" =~ ^[0-9]{1,12}$ ]] || die 2 "bad size"
IFS= read -r VURL || VURL=""
IFS= read -r TURL || TURL=""
lan_url() { [[ "$1" =~ ^http://10\.0\.100\.[0-9]{1,3}(:[0-9]{1,5})?/[^\"[:space:]]*$ ]]; }
lan_url "$VURL" || die 2 "bad url"

mkdir -p "$DIR" || die 5 "mkdir"
FINAL="$DIR/$NAME.mp4"
fsize() { stat -c %s "$1" 2>/dev/null || echo 0; }

if [ -f "$FINAL" ] && { [ "$SIZE" = 0 ] || [ "$(fsize "$FINAL")" = "$SIZE" ]; }; then
  echo "ok exists $(fsize "$FINAL")"; exit 0
fi

TMP="$DIR/.$NAME.mp4.part"
trap 'rm -f "$TMP" "$DIR/.$NAME.jpg.part"' EXIT
printf 'url = "%s"\n' "$VURL" | curl -sS --fail --max-time 900 -o "$TMP" -K - || die 3 "download failed"
GOT="$(fsize "$TMP")"
[ "$GOT" -gt 0 ] || die 4 "empty file"
if [ "$SIZE" != 0 ] && [ "$GOT" != "$SIZE" ]; then die 4 "size $GOT != $SIZE"; fi
mv -f "$TMP" "$FINAL" || die 5 "rename"

if [ -n "$TURL" ] && lan_url "$TURL"; then
  printf 'url = "%s"\n' "$TURL" | curl -sS --fail --max-time 60 -o "$DIR/.$NAME.jpg.part" -K - \
    && mv -f "$DIR/.$NAME.jpg.part" "$DIR/$NAME.jpg"
fi
echo "ok $GOT"
