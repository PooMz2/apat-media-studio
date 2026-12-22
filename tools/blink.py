"""Make closed-eye copies of frames using an artist-drawn closed-eye picture of the same pose.
The drawn picture is scaled and shifted until its head matches the frame's head, then only the eye area is copied across,
so glasses, mouth and everything else stay exactly as in the frame.
usage: blink.py <closed_eye_drawing.png> <reference_frame.png> <frame.png> [<frame.png> ...]   (writes <frame>b.png)"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
def eye_boxes(a):
    boxes, top, hgt = _eye_boxes(a, 0)
    if len(boxes) != 2: boxes, top, hgt = _eye_boxes(a, 3)   # thin glasses frame joined to an iris: erase thin lines and look again
    return boxes, top, hgt
def _eye_boxes(a, thin):
    H, W = a.shape[:2]; op = a[..., 3] > 200; ys = np.nonzero(op.any(axis=1))[0]; top, hgt = ys.min(), ys.max()-ys.min()
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; white = (a[..., :3].min(axis=2) > 228) & op
    iris = (b-r > 40) & (b > 75) & (r < 90) & op; iris[:top+int(hgt*0.13)] = False; iris[top+int(hgt*0.27):] = False
    if thin: iris = ndi.binary_opening(iris, iterations=thin)
    lab, n = ndi.label(ndi.binary_closing(iris, iterations=2)); cand = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        m = lab == i; hh, ww = sl[0].stop-sl[0].start, sl[1].stop-sl[1].start
        if ww < hgt*0.09 and hh < hgt*0.10 and m.sum() > hgt*hgt*0.00003 and (ndi.binary_dilation(m, iterations=4) & white).sum() > 3: cand.append([sl[1].start, sl[0].start, sl[1].stop, sl[0].stop])
    merged = []
    for b_ in sorted(cand):
        if merged and b_[0] < merged[-1][2]+3: merged[-1] = [min(merged[-1][0], b_[0]), min(merged[-1][1], b_[1]), max(merged[-1][2], b_[2]), max(merged[-1][3], b_[3])]
        else: merged.append(b_)
    return sorted(sorted(merged, key=lambda b_: -(b_[2]-b_[0])*(b_[3]-b_[1]))[:2]), top, hgt
def bare_mask(fa, la, boxes):
    """Copy only the open eye of the frame (iris, white, lashes: everything around the iris that is not skin) and the closed-lid
    line of the drawing, each grown a little. Eyebrows are separated from the eye by skin, so they are left as they are."""
    H, W = fa.shape[:2]; out = np.zeros((H, W), bool)
    for x0, y0, x1, y1 in boxes:
        w, h = x1-x0, y1-y0; X0, X1, Y0, Y1 = max(0, int(x0-w*1.0)), min(W, int(x1+w*1.0)), max(0, int(y0-h*0.9)), min(H, int(y1+h*0.9))
        def nonskin(a):
            reg = a[Y0:Y1, X0:X1, :3]; ring = np.concatenate([reg[:, :3].reshape(-1, 3), reg[:, -3:].reshape(-1, 3)]); skin = np.median(ring, axis=0)
            return (np.abs(reg-skin).sum(axis=2) > 70) & (a[Y0:Y1, X0:X1, 3] > 200)
        fl, n = ndi.label(nonskin(fa)); keep = np.zeros_like(fl, bool)
        for i in set(np.unique(fl[max(0, y0-Y0):y1-Y0, max(0, x0-X0):x1-X0])) - {0}: keep |= fl == i
        ll, n = ndi.label(nonskin(la)); cy = (y0+y1)/2-Y0
        for i, sl in enumerate(ndi.find_objects(ll), 1):
            if sl is not None and abs((sl[0].start+sl[0].stop)/2-cy) < h*0.6 and sl[1].stop > x0-X0-w*0.3 and sl[1].start < x1-X0+w*0.3: keep |= ll == i
        keep[:max(0, int(y0-h*0.45)-Y0)] = False   # never reach the eyebrow, even when hair or lashes join it to the eye
        out[Y0:Y1, X0:X1] |= ndi.binary_dilation(keep, iterations=4) & (np.arange(Y1-Y0)[:, None] >= int(y0-h*0.55)-Y0)
    m = Image.fromarray((out*255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    return Image.fromarray(np.minimum(np.array(m), (la[..., 3] > 0)*255).astype('uint8'))
def grey(im): return np.array(im.convert('RGBA').convert('L')).astype(float)
def run(drawing, ref, frames, limit=17.0, bare=False):
    """bare: the character wears no glasses, so no frame hides the rim of the open eye; copy a wider area around each eye."""
    base = Image.open(ref).convert('RGBA'); a = np.array(base).astype(int); boxes, top, hgt = eye_boxes(a)
    if len(boxes) != 2: print('eyes found:', len(boxes), '- skipped'); return False
    d = Image.open(drawing).convert('RGBA'); da = np.array(d); dys = np.nonzero((da[..., 3] > 200).any(axis=1))[0]; s0 = hgt/(dys.max()-dys.min())
    hx0, hx1 = min(b[0] for b in boxes), max(b[2] for b in boxes); ew = hx1-hx0; hy0, hy1 = top+int(hgt*0.11), top+int(hgt*0.30); X0, X1 = max(0, hx0-ew), min(base.width, hx1+ew)   # hy0 skips the cap: compare the face only, the cap may be another colour than in the drawing
    target = grey(base)[hy0:hy1, X0:X1]; tm = np.array(base)[hy0:hy1, X0:X1, 3] > 200; best = None
    for s in np.linspace(s0*0.96, s0*1.04, 17):   # find the scale and shift where the drawn head sits on the frame's head
        dd = d.resize((int(d.width*s), int(d.height*s)), Image.LANCZOS); g = np.pad(grey(dd), 200); al = np.array(dd)[..., 3] > 200
        dxs = np.nonzero(al[:int(dd.height*0.3)].any(axis=0))[0]; bxs = np.nonzero((np.array(base)[top:hy1, :, 3] > 200).any(axis=0))[0]
        ox0 = int((bxs.min()+bxs.max())/2-(dxs.min()+dxs.max())/2); oy0 = top-int(np.nonzero(al.any(axis=1))[0].min())
        for oy in range(oy0-5, oy0+6):
            for ox in range(ox0-8, ox0+9):
                y0, x0 = hy0-oy+200, X0-ox+200
                if y0 < 0 or x0 < 0 or y0+target.shape[0] > g.shape[0] or x0+target.shape[1] > g.shape[1]: continue
                c = g[y0:y0+target.shape[0], x0:x0+target.shape[1]]; e = (np.abs(c-target)*tm).sum()/tm.sum()
                if best is None or e < best[0]: best = (e, s, ox, oy)
    if best is None or best[0] > limit: print(ref, 'head does not match the closed-eye drawing (error', None if best is None else round(best[0], 1), ') - no blink made'); return False
    e, s, ox, oy = best; dd = d.resize((int(d.width*s), int(d.height*s)), Image.LANCZOS); layer = Image.new('RGBA', base.size, (0, 0, 0, 0)); layer.paste(dd, (ox, oy))
    m = Image.new('L', base.size, 0); dr = ImageDraw.Draw(m)
    for x0, y0, x1, y1 in boxes:
        w, h = x1-x0, y1-y0; px, pt, pb = (0.85, 0.45, 0.50) if bare else (0.45, 0.35, 0.40)
        dr.ellipse([x0-w*px, y0-h*pt, x1+w*px, y1+h*pb], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.5)); m = Image.fromarray(np.minimum(np.array(m), np.array(layer)[..., 3]))
    from mouth_variants import face_offset
    for f in frames:
        # each frame's face may sit a few pixels away from the reference frame's (a raised arm throws off the head aligner): follow it
        o = Image.open(f).convert('RGBA'); dx, dy = face_offset(base, o)
        if bare:   # no glasses hide the eye's rim, and a wide ellipse would reach eyebrows that sit lower in this frame than in the drawing
            sh = Image.new('RGBA', o.size, (0, 0, 0, 0)); sh.paste(layer, (dx, dy)); oa = np.array(o).astype(int); own = eye_boxes(oa)[0]   # this frame's own eyes: the eyes may look elsewhere than in the reference frame
            mk = bare_mask(oa, np.array(sh).astype(int), own if len(own) == 2 else [[b[0]+dx, b[1]+dy, b[2]+dx, b[3]+dy] for b in boxes])
            o.paste(sh, (0, 0), mk)
        else: o.paste(layer, (dx, dy), m)
        o.save(f[:-4]+'b.png')
    print(ref, 'head match error', round(e, 1), 'scale', round(s/s0, 3), len(frames), 'frames'); return True
if __name__ == '__main__': run(sys.argv[1], sys.argv[2], sys.argv[3:])
