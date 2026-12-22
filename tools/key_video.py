"""Green-screen clip -> transparent PNG sequence (full frame, nothing cropped). usage: key_video.py <clip.mp4> <out_dir>"""
import glob, os, subprocess, sys, tempfile, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
def run(clip, out):
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=os.path.dirname(os.path.abspath(out))) as tmp:
        subprocess.run([shutil.which('npx') or 'npx', 'remotion', 'ffmpeg', '-v', 'error', '-y', '-i', os.path.abspath(clip), tmp + '/f_%03d.png'],
                       cwd=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'video'), stdin=subprocess.DEVNULL, check=True)
        fs = sorted(glob.glob(tmp + '/f_*.png')); box = None
        for i, f in enumerate(fs):
            a = np.array(Image.open(f).convert('RGB')).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
            k = g - np.maximum(r, b); alpha = np.clip(1 - (k - 25) / 45, 0, 1)
            alpha = ndi.gaussian_filter(np.where(ndi.binary_erosion(alpha > 0.5), alpha, np.minimum(alpha, 0.6)), 0.6)
            g2 = np.where(g > np.maximum(r, b) + 8, np.maximum(r, b) + 8, g)
            Image.fromarray(np.dstack([r, g2, b, alpha * 255]).astype(np.uint8), 'RGBA').save(f'{out}/{i:03d}.png')
            ys, xs = np.nonzero(alpha > 0.5)
            bb = (xs.min(), ys.min(), xs.max(), ys.max()); box = bb if box is None else (min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3]))
        h, w = alpha.shape
        print(out, len(fs), 'frames', (w, h), 'subject box', tuple(int(v) for v in box), 'touches edge' if box[0] <= 1 or box[2] >= w - 2 or box[1] <= 1 or box[3] >= h - 2 else 'inside frame')
if __name__ == '__main__': run(sys.argv[1], sys.argv[2])
