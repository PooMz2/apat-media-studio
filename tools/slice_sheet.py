"""Cut a keyed sprite sheet into aligned frames: <out_dir>/0.png .. n.png on a common canvas, feet on the bottom edge,
head centred horizontally so the body does not jitter. usage: slice_sheet.py <sheet.png> <out_dir> [canvas_w canvas_h] [level]"""
import os, shutil, sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
def run(sheet, out, cw=460, ch=560, level=None):
    w = Image.open(sheet).convert('RGBA'); a = np.array(w); op = a[..., 3] > 128
    lab, n = ndi.label(ndi.binary_dilation(op, iterations=6))
    boxes = [s for i, s in enumerate(ndi.find_objects(lab), 1) if (lab[s] == i).sum() > 12000]
    rows = sorted(boxes, key=lambda s: s[0].start); mid = a.shape[0]*0.4
    boxes.sort(key=lambda s: (s[0].start > mid and len(boxes) > 4, s[1].start))
    shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
    for i, s in enumerate(boxes):
        ys = np.nonzero(op[s].any(axis=1))[0]; xs = np.nonzero(op[s].any(axis=0))[0]
        f = w.crop((s[1].start+xs.min(), s[0].start+ys.min(), s[1].start+xs.max()+1, s[0].start+ys.max()+1)); fa = np.array(f)
        head = fa[:int(f.height*0.30), :, 3] > 128; cx = int(np.nonzero(head)[1].mean())
        c = Image.new('RGBA', (cw, ch), (0, 0, 0, 0)); c.paste(f, (cw//2-cx, ch-f.height), f); p = f'{out}/{i}.png'; c.save(p)
        if level:
            import cap_colour; cap_colour.run(p, p, level, top=0.42)
    print(out, len(boxes), 'frames')
if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    v = sys.argv; run(v[1], v[2], int(v[3]) if len(v) > 4 else 460, int(v[4]) if len(v) > 4 else 560, v[5] if len(v) > 5 else None)
