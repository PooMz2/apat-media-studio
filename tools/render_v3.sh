#!/bin/bash
# Render v3 clips, skipping any clip whose render is already up to date, so an interrupted run can simply be started again.
# A clip is up to date when out/v3-<clip>.mp4 exists and out/v3-<clip>.stamp matches the clip's inputs
# (timeline, staging, renderer source, voice files, character art). usage: tools/render_v3.sh [--force|--dry] [clip...]   (--dry only says which clips need rendering)
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; cd "$ROOT/video" || exit 1
FORCE=0; DRY=0; [ "${1:-}" = "--force" ] && { FORCE=1; shift; }; [ "${1:-}" = "--dry" ] && { DRY=1; shift; }
stamp() {  # one hash over everything the clip is made from
  { cat src/v3/timeline_$1.json src/v3/stage_$1.json src/v3/*.tsx src/*.tsx src/*.json 2>/dev/null
    find public/audio/v3/$1 public/audio/v3/*.mp3 public/audio/v3/*.wav public/assets -type f -printf '%p %s %T@\n' 2>/dev/null | sort; } | sha1sum | cut -c1-40
}
export TMPDIR="$ROOT/.tmp_v3render"; [ $DRY = 1 ] || mkdir -p "$TMPDIR" out
ALL=$("$ROOT/tools/py" -c "import json;print(' '.join(k for k in json.load(open('$ROOT/assets/clips_v3.json')) if not k.startswith('_')))")
for c in ${@:-$ALL}; do
  want=$(stamp $c)
  if [ $FORCE = 0 ] && [ -s out/v3-$c.mp4 ] && [ "$(cat out/v3-$c.stamp 2>/dev/null)" = "$want" ]; then echo "$c: up to date, skipped"; continue; fi
  [ $DRY = 1 ] && { echo "$c: needs render"; continue; }
  s=$(date +%s); rm -f out/v3-$c.stamp out/v3-$c.part.mp4
  npx remotion render src/index.ts v3-$c out/v3-$c.part.mp4 --codec=h264 --gl=swangle --log=error < /dev/null 2>&1 | tail -2
  if [ -s out/v3-$c.part.mp4 ]; then mv out/v3-$c.part.mp4 out/v3-$c.mp4; echo "$want" > out/v3-$c.stamp; echo "$c: rendered in $(( $(date +%s) - s )) s"
  else echo "$c: RENDER FAILED"; fi
done
rm -rf "$TMPDIR"
