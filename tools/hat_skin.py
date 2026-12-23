"""Make a hat skin of a cast member for one clip: every frame of <who> (all poses, talking mouths, blinks, walk, turn)
gets a hat picture laid over the head, and is written as a new skin <who>-<hat> (e.g. non-santa). The approved frames
are not touched; a stage file uses the skin with "skins": {"non": "non-santa"}. No renderer change.
The frames have almost no room above the head, so each frame is padded on top and scaled back to its size: the
character comes out about 7% smaller in that clip, feet on the same ground line.
  usage: tools/py tools/hat_skin.py <hat picture.png> <hat name> <who> [<who> ...]
The hat picture must be seen from the front with its brim band at the bottom; BAND says where that band is.
If <hat>_34.png (three-quarter) and <hat>_side.png (side) sit beside it, drawn with the tip flopping LEFT, frames
that face right use them: every walk frame and turn frame 0 take the side view, turn frames 1-2 the three-quarter
view, so the hat turns with the head. Their band is found from the white fur at the bottom."""
import glob, json, os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f'{ROOT}/video/public/assets/char_v3/'
PAD = 0.075          # extra headroom, as a share of frame height (frames shrink by 1/(1+PAD), about 7%)
BAND = (20, 1005, 950)   # santa_hat.png: brim band left x, right x, bottom y
HAT_W = 1.0         # band width / head width
BAND_DOWN = {'may': 0.56, 'tonbare': 0.5}   # band bottom below the crown, in head widths; default 0.6 covers the cap brim
NO_CAP = {'may'}     # drawn without a cap (also every <who>bare skin): nothing is cleared, the hat sits on the hair
SQUASH = 0.8         # the hat is drawn this much shorter than its picture

def anchor(a):
    """Crown row, head centre x (from the crown) and the character's height, near the frame's middle column."""
    h, w = a.shape
    mid = a[:, w // 2 - w // 15: w // 2 + w // 15]
    top = int(np.where(mid.any(1))[0][0])
    y = min(h - 1, top + 12); xs = np.where(a[y, w // 2 - w // 6: w // 2 + w // 6])[0] + w // 2 - w // 6
    return top, float(xs.mean()), h - top

def head_width(a, top):
    """Head width at 80 px under the crown in a front-facing standing frame (the reference)."""
    row = a[top + 80]; x = a.shape[1] // 2
    l = x; r = x
    while l > 0 and row[l - 1]: l -= 1
    while r < len(row) - 1 and row[r + 1]: r += 1
    return r - l + 1

def find_band(hat):
    """Left x, right x and bottom y of the white fur band at the bottom of a hat picture."""
    x = np.array(hat).astype(int); a = x[:, :, 3] > 128
    white = a & (x[:, :, 0] > 200) & (x[:, :, 1] > 190) & (x[:, :, 2] > 170) & (x[:, :, 0] - x[:, :, 2] < 60)
    ys = np.where(a.any(1))[0]; bot = int(ys.max()); top = int(bot - 0.3 * (bot - ys.min()))
    xs = np.where(white[top:bot + 1].any(0))[0]
    return int(xs.min()), int(xs.max()), bot - round(0.01 * hat.height)

def view(src):
    """Which way the head faces in this frame: front, 34 or side (walk and turn drawings face right)."""
    d = os.path.basename(os.path.dirname(src)); n = os.path.basename(src).split('.')[0].rstrip('b')
    if d.startswith('walk_'): return 'side'
    if d.startswith('turn_'): return {'0': 'side', '1': '34', '2': '34'}.get(n, 'front')
    return 'front'

def bend(hs, drop):
    """Curve the hat so its band follows the round head: the sides sit lower than the middle."""
    a = np.array(hs); h, w = a.shape[:2]; d = int(np.ceil(drop)); out = np.zeros((h + d, w, 4), a.dtype)
    for c in range(w):
        s = int(round(drop * (2 * c / max(1, w - 1) - 1) ** 2)); out[s:s + h, c] = a[:, c]
    return Image.fromarray(out)

def cap_colour(rim, rt):
    """The cap's own colour: coloured (or mid-grey) pixels of the crown, leaving out the white logo patch."""
    c = rim.shape[1] // 2
    reg = rim[rt + 5: rt + 70, c - 90: c + 90].reshape(-1, 4).astype(int); reg = reg[reg[:, 3] > 200][:, :3]
    mx, mn = reg.max(1), reg.min(1)
    return np.median(reg[(mx - mn > 25) | ((mx < 200) & (mx > 100))], 0).astype(int)

def dress(src, hats, out, ref, down, cap=None):
    im = Image.open(src).convert('RGBA'); w, h = im.size
    v = view(src) if view(src) in hats else 'front'; hat, band = hats[v]
    a = np.array(im)[:, :, 3] > 128
    top, cx, tall = anchor(a)
    if os.path.basename(os.path.dirname(src)).startswith(('walk_', 'turn_')): down += 0.14 if cap is not None else 0.04   # the brim sits lower in these drawings
    hw = ref[0] * tall / ref[1]          # head width scaled by how tall the character is drawn in this frame
    if v != 'front':   # seen from the side the head is deeper than it is wide: fit the band to the hair outline
        y = min(h - 1, round(top + (down - 0.06) * hw)); xs = np.where(a[y, max(0, round(cx - 1.2 * hw)): round(cx + 1.2 * hw)])[0]   # head width where the band sits
        if len(xs): cx = max(0, round(cx - 1.2 * hw)) + (xs.min() + xs.max()) / 2; fit = (xs.max() - xs.min() + 1) * 1.04
    else: fit = HAT_W * hw
    if cap is not None:   # put the band's lower edge just under this frame's cap brim (its lit or shaded colour)
        rgb = np.array(im)[:, :, :3].astype(int); xa, xb = max(0, round(cx - 0.6 * hw)), min(w, round(cx + 0.6 * hw))
        reg = rgb[top: top + round(1.0 * hw), xa:xb]; al = a[top: top + round(1.0 * hw), xa:xb]
        capish = (al & (np.abs(reg - cap).sum(2) < 80)).sum(1) >= 4
        last = None   # the cap runs down from the crown without a break; stop where it ends
        for y in range(len(capish)):
            if capish[y]: last = y
            elif last is not None and y - last > 6: break
        if last is not None: down = min(max(down, (last + 0.04 * hw) / hw), down + 0.1)
    k = fit / (band[1] - band[0])
    hs = hat.resize((max(1, round(hat.width * k)), max(1, round(hat.height * k * SQUASH))), Image.LANCZOS)
    # the cap under the hat would peek out beside it (and its brim in side views): clear the head above the band.
    # A bare head (no cap) keeps all its hair: the hat simply sits on it.
    bb = round(top + down * hw); px = np.array(im)
    if cap is not None:
        x0 = max(0, round(cx - 0.75 * hw)); x1 = min(w, round(cx + 0.75 * hw)); px[:max(0, bb - 2), x0:x1, 3] = 0
        # beside the band (outside its width) the brim tip can hang a little lower: clear a few more rows there
        bl = round(cx - HAT_W * hw / 2); br = round(cx + HAT_W * hw / 2); low = bb + round(0.12 * hw)
        for c0, c1 in ((max(0, round(cx - 1.3 * hw)), max(0, bl)), (min(w, br), min(w, round(cx + 1.3 * hw)))):
            px[:low, c0:c1, 3] = 0
        # last specks of the cap's colour just under the band
        y1 = bb + round(0.1 * hw); xa = max(0, round(cx - 1.3 * hw)); xb = min(w, round(cx + 1.3 * hw))
        reg = px[:y1, xa:xb]
        # a blink frame takes its mask from its open-eye frame, so the two differ only at the eyes
        base = src[:-5] + '.png' if src.endswith('b.png') and os.path.exists(src[:-5] + '.png') else src
        ref_px = np.array(Image.open(base).convert('RGBA'))[:y1, xa:xb]
        d = np.abs(ref_px[:, :, :3].astype(int) - cap).sum(2)
        reg[(d < 70) & (reg[:, :, 3] > 0), 3] = 0
    else:   # a bare head: hair higher than the middle of the fur band is pressed under the hat, so none may show
        half = ((band[1] - band[0]) / 2) * k * (1.0 if v == 'front' else 1.15)   # side views: a little hair reaches past the band ends
        bl = round(cx - half); br = round(cx + half)
        ym = round(top + down * hw - 0.12 * hat.height * k * SQUASH)
        if ym > 0: px[:ym, max(0, bl):min(w, br), 3] = 0
        # above the band's top edge nothing of the head may stick out beside it either (no straight cut line)
        bw = (band[1] - band[0]) * k; yt = round(top + down * hw - 0.26 * hat.height * k * SQUASH)
        wide = 0.68
        if yt > 0: px[:yt, max(0, round(cx - wide * bw)):min(w, round(cx + wide * bw)), 3] = 0
    im = Image.fromarray(px)
    p = round(h * PAD)
    big = Image.new('RGBA', (w, h + p), (0, 0, 0, 0)); big.alpha_composite(im, (0, p))
    x = round(cx - ((band[0] + band[1]) / 2) * k); y = round(p + top + down * hw - band[2] * k * SQUASH)
    hs = bend(hs, (0.07 if v == 'front' else 0.035) * hw)
    # a soft shadow of the hat on the hair and forehead, so it sits on the head instead of floating
    sh = Image.new('L', big.size, 0); sh.paste(hs.getchannel('A'), (x, y + round(0.05 * hw)))
    sh = np.array(sh.filter(ImageFilter.GaussianBlur(0.035 * hw))).astype(float) / 255
    b = np.array(big).astype(float); b[:, :, :3] *= (1 - 0.42 * sh)[:, :, None]; big = Image.fromarray(b.round().astype(np.uint8))
    big.alpha_composite(hs, (x, y)) if x >= 0 and y >= 0 else big.paste(hs, (x, y), hs)
    nw = round(w * h / (h + p)); small = big.resize((nw, h), Image.LANCZOS)
    o = Image.new('RGBA', (w, h), (0, 0, 0, 0)); o.alpha_composite(small, ((w - nw) // 2, 0))
    q = np.array(o); q[q[:, :, 3] < 32] = 0; o = Image.fromarray(q)   # resampling leaves stray colour in see-through pixels
    os.makedirs(os.path.dirname(out), exist_ok=True); o.save(out)
    return y < 0

if __name__ == '__main__':
    if len(sys.argv) < 4: sys.exit(__doc__)
    hat = Image.open(sys.argv[1]).convert('RGBA'); name = sys.argv[2]
    # walk and turn drawings face right, so the tip must flop to the left (behind the head); front frames use the
    # same side so the tip does not jump across when a character turns to the front
    hat = ImageOps.mirror(hat); hats = {'front': (hat, (hat.width - BAND[1], hat.width - BAND[0], BAND[2]))}
    for v in ('34', 'side'):   # turned views, already drawn with the tip to the left
        f = sys.argv[1][:-4] + f'_{v}.png'
        if os.path.exists(f): h2 = Image.open(f).convert('RGBA'); hats[v] = (h2, find_band(h2))
    for who in sys.argv[3:]:
        n = clipped = 0
        ra = np.array(Image.open(f'{A}explain_{who}/0.png'))[:, :, 3] > 128; rt, _, rtall = anchor(ra)
        ref = (head_width(ra, rt), rtall)
        bare = who in NO_CAP or who.endswith('bare'); down = BAND_DOWN.get(who, 0.56 if bare else 0.6)
        rim = np.array(Image.open(f'{A}explain_{who}/0.png').convert('RGBA')); c = rim.shape[1] // 2
        cap = None if bare else cap_colour(rim, rt)
        for d in sorted(glob.glob(f'{A}*_{who}')):
            base = os.path.basename(d); skin = base[: -len(who)] + f'{who}-{name}'
            for f in sorted(glob.glob(d + '/*.png')):
                clipped += dress(f, hats, f'{A}{skin}/{os.path.basename(f)}', ref, down, cap); n += 1
        print(f'{who}-{name}: {n} frames' + (f', {clipped} with the hat cut at the top' if clipped else ''))
    os.chdir(ROOT)
    json.dump(sorted(f[len(A):-4] for f in glob.glob(A + '*/*b.png')), open('video/src/charV3Blink.json', 'w'))
