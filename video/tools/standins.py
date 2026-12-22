"""Cut rough stand-in art for the parity spec out of the reference video.

Backgrounds: the reference frame at a time, with the heading band and the caption band blurred (title/outro: from the level tag down).
Props/characters: a rectangle from a frame with feathered alpha edges.
Backgrounds go to public/assets/bg/ref_<name>.jpg, crops to public/assets/ref/<name>.png. Rerunnable; existing files are overwritten.

Usage: .venv/bin/python tools/standins.py
"""
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

VIDEO = Path(__file__).resolve().parent.parent
REF = Path('/home/administrator/Documents/KAIZEN/inputs/ref/smart-start-v2.mp4')
ASSETS = VIDEO / 'public/assets'
TMP = VIDEO / 'out/standins-frames'

# name: (time, blur_bottom)
BACKGROUNDS = {
    'exterior': (0.0, True),
    'exterior_zoom': (6.9, False),
    'cnc_aisle': (9.0, False),
    'cnc_part': (13.5, False),
    'ceiling': (21.6, False),
    'cnc_wave': (26.5, False),
    'bench_fan': (33.6, False),
    'cnc_think': (38.2, False),
    'ceiling_lamp': (41.6, False),
    'fan_only': (46.4, False),
    'tap': (48.3, False),
    'pipe': (50.2, False),
    'bench_sign': (54.2, False),
    'cnc_two': (57.2, False),
    'break_lean': (64.8, False),
    'break_fan': (69.2, False),
    'break_peek': (72.8, False),
    'break_note': (76.9, False),
    'break_talk': (79.9, False),
    'break_sign': (84.6, False),
    'result_two': (93.7, False),
    'board': (98.6, False),
    'cnc_process': (128.8, False),
    'tools_far': (132.4, False),
    'toolboard': (139.0, False),
    'toolboard_point': (145.6, False),
    'toolboard_two': (153.2, False),
    'training': (159.8, False),
    'training_think': (164.5, False),
    'caliper': (166.8, False),
    'drawing': (170.6, False),
    'magnifier': (172.2, False),
    'wi_book': (177.4, False),
    'wi_book2': (180.7, False),
    'training_ask': (182.9, False),
    'training_two': (187.4, False),
    'cnc_walk': (199.0, False),
    'bench_check': (202.1, False),
    'toolboard_end': (204.4, False),
    'training_end': (207.7, False),
    'exterior_wave': (211.7, False),
}

# name: (time, box x0, y0, x1, y1, feather)
CROPS = {
    'l1_walk': (2.4, 230, 960, 450, 1440, 18),
    'lead_walk': (2.4, 830, 1060, 1050, 1440, 18),
    'l1_think': (32.0, 110, 580, 450, 1500, 20),
    'hero_bolt': (20.0, 330, 540, 770, 1150, 50),
    'hero_trophy': (118.0, 270, 600, 850, 1270, 50),
    'hero_globe': (126.0, 230, 590, 870, 1210, 50),
    'l1_outro': (220.0, 170, 950, 410, 1440, 18),
    'lead_outro': (220.0, 670, 940, 930, 1440, 18),
}


def frame(t: float) -> Image.Image:
    TMP.mkdir(parents=True, exist_ok=True)
    path = TMP / f'{t:.2f}.png'
    if not path.exists():
        subprocess.run(
            ['npx', 'remotion', 'ffmpeg', '-v', 'error', '-y', '-ss', f'{t}', '-i', str(REF), '-frames:v', '1', str(path)],
            cwd=VIDEO,
            check=True,
        )
    return Image.open(path).convert('RGB')


def blur_band(im: Image.Image, y0: int, y1: int) -> None:
    band = im.crop((0, y0, im.width, y1)).filter(ImageFilter.GaussianBlur(28))
    mask = Image.new('L', band.size, 0)
    ImageDraw.Draw(mask).rectangle((0, 30, band.width, band.height - 30), fill=255)
    im.paste(band, (0, y0), mask.filter(ImageFilter.GaussianBlur(14)))


def feathered(im: Image.Image, feather: int) -> Image.Image:
    mask = Image.new('L', im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((feather, feather, im.width - feather, im.height - feather), radius=feather, fill=255)
    out = im.convert('RGBA')
    out.putalpha(mask.filter(ImageFilter.GaussianBlur(feather / 2)))
    return out


def main() -> None:
    (ASSETS / 'bg').mkdir(parents=True, exist_ok=True)
    (ASSETS / 'ref').mkdir(parents=True, exist_ok=True)
    for name, (t, bottom) in BACKGROUNDS.items():
        im = frame(t)
        blur_band(im, 110, 530)
        blur_band(im, 1360 if bottom else 1440, 1920)
        im.save(ASSETS / 'bg' / f'ref_{name}.jpg', quality=88)
    for name, (t, x0, y0, x1, y1, f) in CROPS.items():
        feathered(frame(t).crop((x0, y0, x1, y1)), f).save(ASSETS / 'ref' / f'{name}.png')
    print(f'{len(BACKGROUNDS)} backgrounds, {len(CROPS)} crops -> {ASSETS}')


if __name__ == '__main__':
    main()
