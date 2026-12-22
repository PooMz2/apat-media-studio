"""Draw the two growth icons the image quota could not deliver: a glossy orange gear (hero_gear) and the
2x2 mission tile (hero_four, built from the leaf, gear, AI and book icons). Writes video/public/assets/growth/.
usage: .venv/bin/python tools/growth_icons.py"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

OUT = Path(__file__).resolve().parent.parent / 'video/public/assets/growth'
S = 4  # supersampling


def radial(size, c0, c1, center, radius):
    """RGBA image filled with a radial gradient from c0 at center to c1 at radius."""
    h, w = size[1], size[0]
    yy, xx = np.mgrid[0:h, 0:w]
    d = np.clip(np.hypot(xx - center[0], yy - center[1]) / radius, 0, 1)[..., None]
    rgb = np.array(c0, float) * (1 - d) + np.array(c1, float) * d
    return Image.fromarray(np.dstack([rgb, np.full((h, w), 255.0)]).astype(np.uint8), 'RGBA')


def gear_mask(n, cx, cy, r_out, r_in, r_hole, size):
    m = Image.new('L', size, 0)
    d = ImageDraw.Draw(m)
    pts = []
    for k in range(n):
        a0 = 2 * math.pi * k / n
        step = 2 * math.pi / n
        for frac, r in ((0.0, r_in), (0.12, r_out), (0.42, r_out), (0.54, r_in)):
            a = a0 + frac * step
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=255)
    d.ellipse([cx - r_in * 0.98, cy - r_in * 0.98, cx + r_in * 0.98, cy + r_in * 0.98], fill=255)
    d.ellipse([cx - r_hole, cy - r_hole, cx + r_hole, cy + r_hole], fill=0)
    return m.filter(ImageFilter.GaussianBlur(S * 1.2))


def gear(px=900):
    W = px * S
    size = (W, W)
    cx = cy = W / 2
    r_out, r_in, r_hole = W * 0.46, W * 0.37, W * 0.0
    mask = gear_mask(10, cx, cy, r_out, r_in, r_hole, size)
    body = radial(size, (255, 196, 92), (214, 92, 28), (cx - W * 0.16, cy - W * 0.2), W * 0.62)
    img = Image.new('RGBA', size, (0, 0, 0, 0))
    img.paste(body, (0, 0), mask)
    # bevel: dark rim at the lower right, light rim at the upper left
    edge = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(int(S * 9) | 1)))
    shade = Image.new('RGBA', size, (150, 50, 10, 0))
    shade.putalpha(ImageChops.multiply(edge, Image.linear_gradient('L').rotate(-45).resize(size)))
    img = Image.alpha_composite(img, shade)
    # inner disc
    rd = W * 0.27
    disc = Image.new('L', size, 0)
    ImageDraw.Draw(disc).ellipse([cx - rd, cy - rd, cx + rd, cy + rd], fill=255)
    disc = disc.filter(ImageFilter.GaussianBlur(S * 1.5))
    img.paste(radial(size, (255, 236, 205), (247, 160, 70), (cx - rd * 0.4, cy - rd * 0.5), rd * 1.6), (0, 0), disc)
    ring = ImageChops.subtract(disc.filter(ImageFilter.MaxFilter(int(S * 7) | 1)), disc)
    img.paste((190, 72, 18, 255), (0, 0), ring)
    # arrow up
    a = Image.new('L', size, 0)
    d = ImageDraw.Draw(a)
    aw, ah = rd * 0.95, rd * 1.25
    top = cy - ah * 0.55
    d.polygon([(cx, top), (cx + aw * 0.55, top + ah * 0.45), (cx + aw * 0.2, top + ah * 0.45), (cx + aw * 0.2, top + ah),
               (cx - aw * 0.2, top + ah), (cx - aw * 0.2, top + ah * 0.45), (cx - aw * 0.55, top + ah * 0.45)], fill=255)
    a = a.filter(ImageFilter.GaussianBlur(S * 1.2))
    sh = Image.new('RGBA', size, (150, 60, 10, 0))
    sh.putalpha(a.point(lambda v: v * 0.5).filter(ImageFilter.GaussianBlur(S * 6)))
    img = Image.alpha_composite(img, ImageChops.offset(sh, int(S * 6), int(S * 10)))
    img.paste(radial(size, (255, 255, 255), (255, 232, 200), (cx, top), ah), (0, 0), a)
    # gloss: soft white highlight over the upper-left half
    g = Image.new('L', size, 0)
    ImageDraw.Draw(g).ellipse([cx - W * 0.42, cy - W * 0.45, cx + W * 0.12, cy - W * 0.02], fill=120)
    g = ImageChops.multiply(g.filter(ImageFilter.GaussianBlur(W * 0.05)), mask)
    hl = Image.new('RGBA', size, (255, 255, 255, 0))
    hl.putalpha(g)
    img = Image.alpha_composite(img, hl)
    return img.resize((px, px), Image.LANCZOS)


def tile(color, icon, px):
    W = px * S
    t = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    m = Image.new('L', (W, W), 0)
    ImageDraw.Draw(m).rounded_rectangle([W * 0.04, W * 0.04, W * 0.96, W * 0.96], radius=W * 0.2, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(S))
    hi = tuple(min(255, int(c * 1.25 + 30)) for c in color)
    lo = tuple(int(c * 0.7) for c in color)
    t.paste(radial((W, W), hi, lo, (W * 0.3, W * 0.25), W * 1.0), (0, 0), m)
    g = Image.new('L', (W, W), 0)
    ImageDraw.Draw(g).rounded_rectangle([W * 0.1, W * 0.08, W * 0.9, W * 0.42], radius=W * 0.15, fill=70)
    gl = Image.new('RGBA', (W, W), (255, 255, 255, 0))
    gl.putalpha(ImageChops.multiply(g.filter(ImageFilter.GaussianBlur(W * 0.04)), m))
    t = Image.alpha_composite(t, gl).resize((px, px), Image.LANCZOS)
    ic = Image.open(icon).convert('RGBA')
    ic.thumbnail((int(px * 0.68), int(px * 0.68)), Image.LANCZOS)
    t.alpha_composite(ic, ((px - ic.width) // 2, (px - ic.height) // 2))
    return t


def four(px=900):
    cell = px // 2
    out = Image.new('RGBA', (px, px), (0, 0, 0, 0))
    spec = [((52, 196, 140), 'hero_leaf.png'), ((240, 130, 40), 'hero_gear.png'),
            ((50, 140, 230), 'hero_ai.png'), ((140, 80, 210), 'hero_book.png')]
    for k, (col, ic) in enumerate(spec):
        t = tile(col, OUT / ic, cell - 16)
        sh = Image.new('RGBA', t.size, (10, 10, 30, 0))
        sh.putalpha(t.getchannel('A').point(lambda v: v * 0.45).filter(ImageFilter.GaussianBlur(10)))
        x, y = (k % 2) * cell + 8, (k // 2) * cell + 8
        out.alpha_composite(sh, (x + 6, y + 12))
        out.alpha_composite(t, (x, y))
    return out


if __name__ == '__main__':
    gear().save(OUT / 'hero_gear.png')
    four().save(OUT / 'hero_four.png')
    print('ok')
