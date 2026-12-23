"""Stamp the real logo into the blank white labels the artist drew: the cap front label and the chest patch.
Each label is found as a white blob, its four corners are fitted, and the logo is warped into that shape,
so it follows the drawing's own angle and perspective.
usage: stamp_logo.py <in.png> <out.png>"""
import io, sys, numpy as np
try: import cairosvg  # vector render (Linux); Windows falls back to the 2400 px PNG of the same logo
except Exception: cairosvg = None
from PIL import Image
from scipy import ndimage as ndi
SS = 4
def logo_img(w):
    if cairosvg: return Image.open(io.BytesIO(cairosvg.svg2png(url='assets/brand/apat_logo.svg', output_width=int(w), output_height=int(w/4.54)))).convert('RGBA')
    return Image.open('assets/brand/apat_logo_2400.png').convert('RGBA').resize((int(w), int(w/4.54)), Image.LANCZOS)
def corners(mask):
    ys, xs = np.nonzero(mask); pts = np.stack([xs, ys], 1).astype(float); c = pts.mean(0)
    _, _, vt = np.linalg.svd(pts - c, full_matrices=False); u = vt[0] if vt[0][0] >= 0 else -vt[0]; v = np.array([-u[1], u[0]])
    a, b = (pts - c) @ u, (pts - c) @ v; a /= a.std(); b /= b.std()
    return [tuple(pts[np.argmax(s)]) for s in (-a - b, a - b, a + b, -a + b)]  # TL, TR, BR, BL
def coeffs(dst, src):
    A = []; B = []
    for (x, y), (X, Y) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -X*x, -X*y], [0, 0, 0, x, y, 1, -Y*x, -Y*y]]; B += [X, Y]
    return np.linalg.solve(np.array(A, float), np.array(B, float))
def stamp(im, mask, inset=0.10):
    q = corners(mask); w = max(np.hypot(q[1][0]-q[0][0], q[1][1]-q[0][1]), 8); h = max(np.hypot(q[3][0]-q[0][0], q[3][1]-q[0][1]), 4)
    W = int(w*SS); Hh = int(h*SS); card = Image.new('RGBA', (W, Hh), (255, 255, 255, 255))
    lw = W*(1-2*inset); lg = logo_img(lw)
    if lg.height > Hh*(1-2*inset): lg = lg.resize((int(lg.width*Hh*(1-2*inset)/lg.height), int(Hh*(1-2*inset))), Image.LANCZOS)
    card.alpha_composite(lg, ((W-lg.width)//2, (Hh-lg.height)//2))
    big = im.resize((im.width*SS, im.height*SS), Image.LANCZOS); dst = [(x*SS, y*SS) for x, y in q]
    warped = card.transform(big.size, Image.PERSPECTIVE, tuple(coeffs(dst, [(0, 0), (W, 0), (W, Hh), (0, Hh)])), Image.BICUBIC)
    m = Image.fromarray((ndi.binary_fill_holes(mask)*255).astype(np.uint8)).resize(big.size, Image.LANCZOS)  # keep the artist's label outline
    wa = np.array(warped); wa[..., 3] = np.minimum(wa[..., 3], np.array(m)); big.alpha_composite(Image.fromarray(wa, 'RGBA'))
    return big.resize(im.size, Image.LANCZOS), [tuple(int(v) for v in p) for p in q]
def blob(white, lo, hi, minw, ok):
    H, W = white.shape; w = white.copy(); w[:int(H*lo)] = False; w[int(H*hi):] = False; lab, n = ndi.label(w); best = None
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        hh, ww = sl[0].stop-sl[0].start, sl[1].stop-sl[1].start; m = lab == i
        if ww > H*minw and 1.3 < ww/hh < 6 and m[sl].mean() > 0.55 and ok(m) and (best is None or m.sum() > best.sum()): best = m
    return best
def run(src, out):
    im = Image.open(src).convert('RGBA'); a = np.array(im).astype(int); op = a[..., 3] > 200
    white = (a[..., :3].min(axis=2) > 225) & op
    hsv = np.array(im.convert('RGB').convert('HSV')).astype(int)
    yellow = (hsv[..., 0] > 26) & (hsv[..., 0] < 50) & (hsv[..., 1] > 130) & (hsv[..., 2] > 170) & op
    near_cap = ndi.binary_dilation(yellow, iterations=6)
    cap = blob(white, 0.0, 0.16, 0.06, lambda m: (near_cap & ndi.binary_dilation(m, iterations=3) & ~m).sum() > 0.5*(ndi.binary_dilation(m, iterations=3) & ~m).sum())
    if cap is not None: im, q = stamp(im, cap, 0.07); print(' cap label', q)
    else: print(' no cap label')
    # the chest patch sits on the light-blue shirt; white teeth (ringed by lips and skin) can fall in the same band on a
    # figure wearing a hat, or when a hand hides the real patch, so a blob counts only when the shirt surrounds it
    shirt = (a[..., 2] > a[..., 0] + 25) & op
    def on_shirt(m):
        ring = ndi.binary_dilation(m, iterations=4) & ~m; return (shirt & ring).sum() > 0.5 * ring.sum()
    chest = blob(white, 0.30, 0.50, 0.03, on_shirt)
    if chest is not None: im, q = stamp(im, chest, 0.06); print(' chest patch', q)
    else: print(' no chest patch')
    im.save(out)
if __name__ == '__main__': run(sys.argv[1], sys.argv[2])
