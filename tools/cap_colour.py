"""Recolour a character's yellow cap to the colour of an employee level (company notice 028/2566).
usage: cap_colour.py <in.png> <out.png> <L1..L11>"""
import sys, numpy as np
from PIL import Image
# level -> (name, hue 0-255 or None to keep, saturation scale, value scale)
LEVEL = {1: 'yellow', 2: 'blue', 3: 'green', 4: 'sky', 5: 'grey', 6: 'grey', 7: 'gold', 8: 'white', 9: 'white', 10: 'white', 11: 'white'}
TONE = {'yellow': (None, 1.0, 1.0), 'blue': (158, 0.95, 0.62), 'green': (100, 0.62, 0.62), 'sky': (140, 0.50, 1.0),
        'grey': (150, 0.07, 0.70), 'gold': (27, 0.78, 0.80), 'white': (150, 0.03, 1.08)}
def run(src, out, level, top=0.20):
    name = LEVEL[int(str(level).lstrip('Ll'))]; hue, ks, kv = TONE[name]
    im = Image.open(src).convert('RGBA'); a = np.array(im); hsv = np.array(im.convert('RGB').convert('HSV')).astype(float); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    cap = (h > 24) & (h < 52) & (s > 70) & (v > 120) & (a[..., 3] > 0); cap[int(a.shape[0]*top):] = False
    if hue is not None: h[cap] = hue
    s[cap] = np.clip(s[cap]*ks, 0, 255); v[cap] = np.clip(v[cap]*kv, 0, 255)
    a[..., :3] = np.array(Image.fromarray(hsv.astype(np.uint8), 'HSV').convert('RGB')); Image.fromarray(a, 'RGBA').save(out); print(out, name, int(cap.sum()), 'px')
if __name__ == '__main__': run(*sys.argv[1:4])
