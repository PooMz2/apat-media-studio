"""Chroma-key a generated image to a transparent PNG and crop it to its content.
usage: key.py in.png out.png [green|magenta] [--nocrop]"""
import sys
import numpy as np
from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
mode = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 'green'
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
if mode == 'green':
    key = g - np.maximum(r, b)
else:
    key = np.minimum(r, b) - g
alpha = 1.0 - np.clip((key - 45.0) / 90.0, 0.0, 1.0)
edge = alpha < 0.999
if mode == 'green':
    g = np.where(edge, np.minimum(g, np.maximum(r, b)), g)
else:
    lim = g
    r = np.where(edge, np.minimum(r, np.maximum(lim, b * 0 + lim)), r)
    b = np.where(edge, np.minimum(b, lim), b)
out = np.dstack([r, g, b, alpha * 255.0]).clip(0, 255).astype(np.uint8)
im = Image.fromarray(out, 'RGBA')
al = im.getchannel('A').filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
im.putalpha(al)
if '--nocrop' not in sys.argv:
    box = al.point(lambda v: 255 if v > 16 else 0).getbbox()
    if box:
        pad = 8
        box = (max(0, box[0] - pad), max(0, box[1] - pad), min(im.width, box[2] + pad), min(im.height, box[3] + pad))
        im = im.crop(box)
im.save(dst)
cov = float((np.asarray(im.getchannel('A')) > 16).mean())
print(f"{dst} {im.width}x{im.height} opaque={cov:.2f}")
