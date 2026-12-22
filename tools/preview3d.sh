#!/bin/bash
# Look at a three.js model as a v3 prop before using it: stills at 0.3 s (entering), 1.5 s and 2.8 s (swaying), at
# two prop sizes over a v3 background, joined into one picture. usage: tools/preview3d.sh <model> [background.jpg] [out.png]
set -eu
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; M="$1"; BG="${2:-office.jpg}"; OUT="${3:-$ROOT/output/preview3d/$M.png}"
mkdir -p "$(dirname "$OUT")"; cd "$ROOT/video"; T=$(mktemp -d)
for f in 18 90 168; do npx remotion still src/index.ts model3d-preview "$T/$f.png" --frame=$f --gl=swangle --log=error --props="{\"model\":\"$M\",\"bg\":\"$BG\"}" < /dev/null; done
"$ROOT/tools/py" -c "
import sys; from PIL import Image
ims=[Image.open(f'$T/{f}.png') for f in (18,90,168)]; w,h=ims[0].size; o=Image.new('RGB',(w,h*3))
for i,im in enumerate(ims): o.paste(im,(0,h*i))
o.resize((w//2,h*3//2)).save('$OUT')"
rm -rf "$T"; echo "saved: $OUT"
