#!/bin/bash
# usage: review_sheets.sh <id> [step_seconds=4.6]   -> video/out/review/<id>/sheet_N.jpg (7x4 thumbnails with timestamps)
set -e
id=$1; step=${2:-4.6}
cd /home/administrator/Documents/KAIZEN/video
d=out/review/$id; rm -rf $d; mkdir -p $d/f
npx remotion ffmpeg -v error -y -i out/$id.mp4 -r 1/$step -s 270x480 -q:v 4 $d/f/%04d.jpg < /dev/null
/home/administrator/Documents/KAIZEN/.venv/bin/python - "$d" "$step" <<'PY'
import sys, glob
from PIL import Image, ImageDraw
d, step = sys.argv[1], float(sys.argv[2])
fs = sorted(glob.glob(d + '/f/*.jpg'))
for s in range(0, len(fs), 28):
    ch = fs[s:s+28]; rows = (len(ch) + 6) // 7
    sh = Image.new('RGB', (7*270, rows*480))
    for i, f in enumerate(ch):
        im = Image.open(f); t = (s + i) * step
        dr = ImageDraw.Draw(im); dr.rectangle([0, 0, 64, 16], fill='black'); dr.text((3, 2), f"{int(t//60)}:{t%60:04.1f}", fill='yellow')
        sh.paste(im, ((i % 7)*270, (i // 7)*480))
    sh.save(f"{d}/sheet_{s//28}.jpg", quality=82); print(f"{d}/sheet_{s//28}.jpg")
PY
rm -rf $d/f
