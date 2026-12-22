"""Side-by-side parity check: reference frame (left) vs our `start` render (right) at the same seconds.

Usage: ../.venv/bin/python tools/compare.py [sec ...]     (defaults to the parity moments below)
       ../.venv/bin/python tools/compare.py --strip <name> <sec> [sec ...]
The first form writes out/compare/cmp_<sec>.jpg (ref | ours | abs diff) and prints a per-region mean abs diff.
The strip form writes out/compare/strip_<name>.jpg: a row of reference thumbnails over a row of ours, for motion.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

VIDEO = Path(__file__).resolve().parent.parent
REF = Path('/home/administrator/Documents/KAIZEN/inputs/ref/smart-start-v2.mp4')
OUT = VIDEO / 'out/compare'
DEFAULT = ['1.5', '4.0', '7.5', '10.0', '14.5', '18.5', '23.0', '28.0', '34.5', '55.0', '60.5', '64.0', '66.5', '89.5', '92.0',
           '100.5', '104.8', '109.0', '112.5', '118.0', '150.5', '195.0', '214.0', '220.0']

# name: (y0, y1) bands of the 1080x1920 frame
REGIONS = {'heading': (140, 520), 'stage': (520, 1300), 'caption': (1480, 1700), 'progress': (1705, 1730), 'footer': (1750, 1795)}


def ref_frame(sec: str) -> Image.Image:
    path = OUT / f'ref_{sec}.png'
    if not path.exists():
        subprocess.run(['npx', 'remotion', 'ffmpeg', '-v', 'error', '-y', '-ss', sec, '-i', str(REF), '-frames:v', '1', str(path)],
                       cwd=VIDEO, check=True)
    return Image.open(path).convert('RGB')


def render(secs: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run(['node', 'tools/stills.mjs', 'start', str(OUT), *secs], cwd=VIDEO, check=True, stdout=subprocess.DEVNULL)


def strip(name: str, secs: list[str]) -> None:
    render(secs)
    w, h = 216, 384
    sheet = Image.new('RGB', (w * len(secs), 2 * h + 40), 'white')
    draw = ImageDraw.Draw(sheet)
    for i, sec in enumerate(secs):
        sheet.paste(ref_frame(sec).resize((w, h)), (i * w, 20))
        sheet.paste(Image.open(OUT / f'start_{sec}.png').convert('RGB').resize((w, h)), (i * w, h + 40))
        draw.text((i * w + 4, 4), f'ref {sec}s', fill='black')
        draw.text((i * w + 4, h + 24), f'ours {sec}s', fill='black')
    sheet.save(OUT / f'strip_{name}.jpg', quality=85)


def main() -> None:
    if sys.argv[1:2] == ['--strip']:
        strip(sys.argv[2], sys.argv[3:])
        return
    secs = sys.argv[1:] or DEFAULT
    render(secs)
    for sec in secs:
        ref = ref_frame(sec)
        ours = Image.open(OUT / f'start_{sec}.png').convert('RGB')
        a, b = np.asarray(ref).astype(int), np.asarray(ours).astype(int)
        diff = np.abs(a - b).mean(2)
        scores = '  '.join(f'{k} {diff[y0:y1].mean():5.1f}' for k, (y0, y1) in REGIONS.items())
        print(f'{sec:>6}s  {scores}')
        heat = Image.fromarray(np.clip(diff * 3, 0, 255).astype(np.uint8)).convert('RGB')
        w, h = 540, 960
        sheet = Image.new('RGB', (w * 3, h + 30), 'white')
        for i, (im, label) in enumerate([(ref, 'reference'), (ours, 'ours'), (heat, 'abs diff x3')]):
            sheet.paste(im.resize((w, h)), (i * w, 30))
            ImageDraw.Draw(sheet).text((i * w + 8, 8), f'{label}  t={sec}s', fill='black')
        sheet.save(OUT / f'cmp_{sec}.jpg', quality=88)


if __name__ == '__main__':
    main()
