"""Make eyes-closed and mouth-closed variants of a pose image by repainting only the eyes / mouth.
usage: face_variants.py <in.png> <out_prefix> x0 y0 x1 y1   (face box in image pixels: below the helmet brim to the chin)"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
def hull_mask(mask, grow):
    ys, xs = np.nonzero(mask)
    if len(xs) < 3: return np.zeros_like(mask), None
    pts = sorted(set(zip(xs.tolist(), ys.tolist())))
    def half(p):
        h = []
        for q in p:
            while len(h) >= 2 and (h[-1][0]-h[-2][0])*(q[1]-h[-2][1]) - (h[-1][1]-h[-2][1])*(q[0]-h[-2][0]) <= 0: h.pop()
            h.append(q)
        return h
    hull = half(pts)[:-1] + half(pts[::-1])[:-1]
    im = Image.new("L", mask.shape[::-1], 0); ImageDraw.Draw(im).polygon(hull, fill=255)
    m = ndi.binary_dilation(np.array(im) > 0, iterations=grow)
    return m, (xs.min(), ys.min(), xs.max(), ys.max())
def run(src, out, box):
    im = Image.open(src).convert("RGBA"); a = np.array(im).astype(int); x0, y0, x1, y1 = box
    f = a[y0:y1, x0:x1]; r, g, b, al = f[..., 0], f[..., 1], f[..., 2], f[..., 3]
    skin_px = (r > 215) & (g > 150) & (g < 215) & (b > 105) & (b < 185) & (al > 250)
    skin = np.median(f[skin_px][:, :3], axis=0).astype(int)
    white = (np.minimum(np.minimum(r, g), b) > 222) & (al > 250)
    H = y1 - y0
    def comps(mask, lo, hi, n, minarea):
        m = mask.copy(); m[:int(H*lo)] = False; m[int(H*hi):] = False
        lab, k = ndi.label(m); 
        if not k: return []
        areas = ndi.sum(m, lab, range(1, k+1)); order = np.argsort(areas)[::-1][:n]
        return [lab == (i+1) for i in order if areas[i] >= minarea]
    report = {}
    R, G, B = a[..., 0], a[..., 1], a[..., 2]
    dark = (R + G + B) < 330
    def paint(regions, arc, grow, name, keep_dark):
        o = a.copy(); soft = np.zeros(a.shape[:2], bool); boxes = []
        for reg in regions:
            full = np.zeros(a.shape[:2], bool); full[y0:y1, x0:x1] = reg
            m, bb = hull_mask(full, grow); soft |= m; boxes.append(bb)
        o[soft, :3] = skin
        back = soft & keep_dark(soft)
        o[back] = a[back]
        res = Image.fromarray(o.astype("uint8"), "RGBA"); d = ImageDraw.Draw(res)
        for (bx0, by0, bx1, by1) in boxes: arc(d, bx0, by0, bx1, by1)
        # keep everything outside the repainted area identical to the source
        keep = Image.fromarray((ndi.binary_dilation(soft, iterations=8) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
        final = Image.composite(res, im, keep); final.save(f"{out}_{name}.png"); report[name] = boxes
    pupil = (b - g > 16) & ((r + g + b) < 360) & (al > 250)
    eyes = []
    for w in comps(white, 0.0, 0.62, 2, 120):
        near = ndi.binary_dilation(w, iterations=16)
        lab, k = ndi.label(pupil & near)
        touch = np.zeros_like(w)
        for i in range(1, k+1):
            c = lab == i
            if (ndi.binary_dilation(c, iterations=3) & w).any() and c.sum() < 4 * w.sum(): touch |= c
        eyes.append(w | touch)
    frame = dark & (B - G < 14)
    def eye_arc(d, bx0, by0, bx1, by1):
        h = by1 - by0; cy = by0 + h*0.50
        d.arc([bx0-2, cy - h*0.55, bx1+2, cy + h*0.30], 15, 165, fill=(38, 44, 78, 255), width=max(4, int(h*0.11)))
    paint(eyes, eye_arc, 5, "blink", lambda soft: frame)
    red = (r > 135) & (g < 115) & (b < 120) & (al > 250)
    teeth = white.copy(); teeth[:int(H*0.55)] = False
    mm = red | teeth; mm[:int(H*0.55)] = False
    lab, k = ndi.label(ndi.binary_dilation(mm, iterations=3))
    if k:
        areas = ndi.sum(mm, lab, range(1, k+1)); big = lab == (int(np.argmax(areas)) + 1)
        def mouth_arc(d, bx0, by0, bx1, by1):
            w = bx1 - bx0; cy = (by0 + by1) / 2
            d.arc([bx0 + w*0.10, cy - w*0.34, bx1 - w*0.10, cy + w*0.22], 25, 155, fill=(120, 52, 48, 255), width=max(4, int(w*0.07)))
        paint([big & mm], mouth_arc, 5, "shut", lambda soft: dark & (B > R))
    print(src.split('/')[-1], "skin", skin.tolist(), {k: [tuple(int(v) for v in b) for b in bs if b] for k, bs in report.items()})
if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3:7]])
