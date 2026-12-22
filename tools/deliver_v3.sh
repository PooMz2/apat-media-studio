#!/bin/bash
# Refresh every place a finished v3 clip is kept, from video/out/v3-<clip>.mp4: full file, web copy, LINE copy, office share.
# The web page (artifact) is updated separately. usage: tools/deliver_v3.sh [clip...]
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT/video" || exit 1
case "$(uname -s)" in
  MINGW*|MSYS*|CYGWIN*) SHARE="//192.168.0.6/activity/APAT_สื่อ" ;;   # Windows (Git Bash): the UNC path
  *) SHARE="/run/user/$(id -u)/gvfs/smb-share:server=192.168.0.6,share=activity/APAT_สื่อ" ;;
esac
SHARE_URI="smb://192.168.0.6/activity/APAT_สื่อ"
declare -A NAME; while IFS== read -r k v; do NAME[$k]=$v; done < <("$ROOT/tools/py" -c "import json;[print(f'{k}={v}') for k,v in json.load(open('$ROOT/assets/clips_v3.json')).items() if not k.startswith('_')]")
mkdir -p ../output/V3 ../output/V3-LINE ../output/web_v3
for c in "${@:-${!NAME[*]}}"; do for c in $c; do
  n=${NAME[$c]}; src=out/v3-$c.mp4; [ -s "$src" ] || { echo "$c: no render found"; continue; }
  full=../output/V3/APAT-$n-Story-v3.mp4; line=../output/V3-LINE/APAT-$n-v3-LINE.mp4
  cp "$src" "$full"
  npx remotion ffmpeg -v error -y -i "$src" -vf scale=720:1280 -r 30 -c:v libx264 -preset medium -b:v 400k -maxrate 450k -bufsize 900k -pix_fmt yuv420p -c:a aac -b:a 64k -movflags +faststart ../output/web_v3/$c.mp4 < /dev/null
  npx remotion ffmpeg -v error -y -i "$src" -vf scale=720:1280 -r 30 -c:v libx264 -preset slow -crf 26 -maxrate 1200k -bufsize 2400k -pix_fmt yuv420p -profile:v high -c:a aac -b:a 96k -ac 2 -movflags +faststart "$line" < /dev/null
  if [ -d "$SHARE" ]; then
    mkdir -p "$SHARE/V3" "$SHARE/V3-LINE"
    for p in "$full:V3" "$line:V3-LINE"; do f=${p%%:*}; d="$SHARE/${p##*:}/$(basename "$f")"; cp "$f" "$d" && [ "$(sha256sum < "$f")" = "$(sha256sum < "$d")" ] && echo "$c: share copy ok ${p##*:}" || echo "$c: SHARE COPY FAILED ${p##*:}"; done
  elif command -v gio >/dev/null && gio list "$SHARE_URI" >/dev/null 2>&1; then   # mounted, but the gvfs folder view is not working
    for p in "$full:V3" "$line:V3-LINE"; do f=${p%%:*}; d="$SHARE_URI/${p##*:}/$(basename "$f")"; gio copy -p "$f" "$d" < /dev/null >/dev/null && [ "$(sha256sum < "$f")" = "$(gio cat "$d" | sha256sum)" ] && echo "$c: share copy ok ${p##*:} (gio)" || echo "$c: SHARE COPY FAILED ${p##*:}"; done
  else echo "$c: share not connected, local copies only"; fi
done; done
