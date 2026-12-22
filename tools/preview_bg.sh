#!/bin/bash
# Look at a background with two cast members standing in it (two-person size), and the areas kept calm for text
# (dashed boxes: header at the top, captions at the bottom). usage: tools/preview_bg.sh <bg name> [who1,who2] [out.png]
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; B="$1"; W="${2:-non,ton}"; OUT="${3:-$ROOT/output/preview_bg/$B.png}"
mkdir -p "$(dirname "$OUT")"; cd "$ROOT/video"
J=$(echo "$W" | sed 's/,/","/g')
npx remotion still src/index.ts bg-preview "$OUT" --frame=0 --gl=swangle --log=error --props="{\"bg\":\"$B\",\"who\":[\"$J\"]}" < /dev/null
echo "saved: $OUT"
