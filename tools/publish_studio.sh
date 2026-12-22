#!/bin/bash
# Export the parts of this project another machine needs to make APAT v3 clips in our style
# (engine, tools, characters, backgrounds, props, music, voice tracks of the 5 approved clips, briefs, manual)
# into the apat-media-studio repo, then commit there. Pushing is a separate, confirmed step.
# usage: tools/publish_studio.sh [studio_dir]        (default ~/Documents/apat-media-studio)
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; DST="${1:-$HOME/Documents/apat-media-studio}"; cd "$ROOT"
LIST=$(mktemp)
git -c core.quotepath=off ls-files -- video tools assets audio_v3/music scripts_v3 docs requirements.txt .gitignore \
 | grep -vE '^video/public/audio/[^/]+\.wav$|^video/public/assets/(actor|char)/|^assets/raw/|^scripts_v3/(_before_lively|check)/|^docs/STUDIO_README\.md$' > "$LIST"
[ "$(cd "$DST" 2>/dev/null && pwd)" = "$ROOT" ] && { echo "refusing to export into the project itself"; exit 1; }
mkdir -p "$DST"; [ -d "$DST/.git" ] || git -C "$DST" init -q -b main
# the studio folder is a pure export: clear everything but its history, then copy the list fresh
[ "$DST" != "/" ] && find "$DST" -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
rsync -a --files-from="$LIST" ./ "$DST"/
cp docs/STUDIO_README.md "$DST/README.md"
cd "$DST"; git add -A
if git diff --cached --quiet; then echo "studio: nothing changed"; else
  git -c user.name="$(git -C "$ROOT" config user.name)" -c user.email="$(git -C "$ROOT" config user.email)" commit -qm "Studio kit from KAIZEN $(git -C "$ROOT" rev-parse --short HEAD)"
  echo "studio: committed $(git rev-parse --short HEAD), $(wc -l < "$LIST") files, $(du -sh --exclude=.git . | cut -f1)"
fi
rm -f "$LIST"
