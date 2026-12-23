"""Make talking frames that change ONLY the mouth: take one held pose and paste the mouth area from other frames
of the same sheet (heads are aligned by slice_sheet). usage: mouth_variants.py <frames_dir> <pose index> <out_dir> <src,src,...> [x0,y0,x1,y1]"""
import os, sys, numpy as np
from PIL import Image, ImageFilter, ImageDraw
def face_top(a, op, top, hgt):
    """Where the face starts: the first row with skin under any hat (MOUTH_FACE=1, for skins wearing a hat, whose
    top is the hat and not the head). Skin is warm and light; a red hat and white fur are not."""
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    skin = op & (r > 200) & (g > 140) & (g < 215) & (b > 100) & (b < 185) & (r - b > 45)
    rows = np.nonzero(skin[top:top + int(hgt * 0.45)].sum(1) > hgt * 0.05)[0]
    return top + int(rows[0]) if len(rows) else top
def mouth_box(im):
    a = np.array(im).astype(int); op = a[..., 3] > 200; ys = np.nonzero(op.any(axis=1))[0]; top, hgt = ys.min(), ys.max()-ys.min()
    if os.environ.get('MOUTH_FACE'):   # measure from the forehead as if there were no hat (head is ~0.2 of the height above it)
        f = face_top(a, op, top, hgt); hgt = ys.max() - f + int(hgt * 0.05); top = ys.max() - hgt
    head = op[top:top+int(hgt*0.2)]; hx = np.nonzero(head.any(axis=0))[0]; cx = (hx.min()+hx.max())//2
    if os.environ.get('MOUTH_FACE'):   # a hat tip flopping to one side moves the outline's centre: use the face skin instead
        r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
        skin = op & (r_ > 200) & (g_ > 140) & (g_ < 215) & (b_ > 100) & (b_ < 185) & (r_ - b_ > 45)
        band = skin[top+int(hgt*0.12):top+int(hgt*0.18)]; sx = np.nonzero(band.sum(0) > 2)[0]
        if len(sx): cx = int(np.median(np.nonzero(band)[1]))
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    red = (r > 140) & (g < 110) & (b < 110) & op      # lips and the inside of the mouth; cheeks are far paler
    red[:top+int(hgt*0.19)] = False; red[top+int(hgt*0.31):] = False; red[:, :cx-int(hgt*0.07)] = False; red[:, cx+int(hgt*0.09):] = False
    lab, n = __import__('scipy.ndimage', fromlist=['label']).label(red)
    if n > 1:   # keep the biggest red blob: the mouth
        sizes = [(lab == i).sum() for i in range(1, n+1)]; red = lab == (int(np.argmax(sizes))+1)
    ys, xs = np.nonzero(red); return xs.min(), ys.min(), xs.max(), ys.max()
def face_offset(base, im, R=16):
    """Where the face of im sits relative to base. The head aligner in slice_sheet uses the outline, which a raised
    arm (wave, cheer) throws off by up to 10 px, and a mouth copied from a shifted face lands off-centre."""
    x0, y0, x1, y1 = mouth_box(base); fx0, fy0, fx1, fy1 = x0-50, y0-90, x1+50, y0-8   # eyes and nose, above the mouth
    B = np.array(base.convert('L')).astype(float)[fy0:fy1, fx0:fx1]; I = np.array(im.convert('L')).astype(float)
    return min(((np.abs(I[fy0+dy:fy1+dy, fx0+dx:fx1+dx]-B).mean(), dx, dy) for dy in range(-R, R+1) for dx in range(-R, R+1)))[1:]
def align(base, im):
    dx, dy = face_offset(base, im)
    if (dx, dy) == (0, 0): return im
    o = Image.new('RGBA', im.size, (0, 0, 0, 0)); o.paste(im, (-dx, -dy)); return o
def run(d, pose, out, srcs, box=None):
    os.makedirs(out, exist_ok=True); base = Image.open(f'{d}/{pose}.png').convert('RGBA')
    ims = [align(base, Image.open(f'{d}/{s}.png').convert('RGBA')) for s in srcs]
    if box is None:
        bs = [mouth_box(i) for i in ims + [base]]; p = 5
        box = (min(b[0] for b in bs)-p, min(b[1] for b in bs)-p, max(b[2] for b in bs)+p, max(b[3] for b in bs)+p)
    m = Image.new('L', base.size, 0); ImageDraw.Draw(m).rounded_rectangle(box, radius=5, fill=255); m = m.filter(ImageFilter.GaussianBlur(1.5))
    for k, im in enumerate(ims):
        # copy only where both drawings are solid face: a wide mouth box can reach past the jaw line, and pasting there leaves specks on the outline
        solid = np.minimum(np.array(base.getchannel('A').filter(ImageFilter.MinFilter(7))), np.array(im.getchannel('A').filter(ImageFilter.MinFilter(7)))) > 250
        mk = Image.fromarray((np.array(m) * solid).astype('uint8'))
        o = base.copy(); o.paste(im, (0, 0), mk); o.save(f'{out}/{k}.png')
    print(out, len(ims), 'mouths, box', tuple(int(v) for v in box))
if __name__ == '__main__':
    v = sys.argv; run(v[1], v[2], v[3], v[4].split(','), tuple(int(x) for x in v[5].split(',')) if len(v) > 5 else None)
