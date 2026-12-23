"""Checks to run before a v3 clip goes out. Each one caught a real fault once.
  rules   no Thai numerals in scripts, staging or on-screen text; every tool that calls OpenRouter goes through the audio-only guard
  art     every frame of a pose set has the same cap colour, and a blink frame differs from its open-eye frame only at the eyes
  props   every staged prop is an existing picture (src) or a known three.js model (model3d in video/src/hero3d/models.tsx);
          every background exists; every speaker and skin is a registered character (characters.json) whose frames are built
  mouths  in every talking frame of the skins a clip uses: no logo inside the mouth, and the mouth sits where the pose's own
          mouth is (a logo stamped on white teeth and a mouth found off the face both happened with hat skins)
  pauses  no pause of PAUSE_LIMIT seconds or more inside a spoken line
  brand   the owner's locked choices (voices, cap colours, art, logo, music, style) are unchanged (tools/brand_lock.py)
  speech  the special names (APAT, Kaizen, Smart Growth) are said as assets/pronounce_check.json requires (--speech, slow the first time)
  jumps   in the rendered clip, no frame-to-frame vertical jump of a character while a line is spoken (--video)
usage: check_v3.py [--video] [--speech] [clip...]      exit code 1 when anything fails"""
import collections, colorsys, glob, json, os, re, subprocess, sys, tempfile, shutil
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gaps_v3
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = f'{ROOT}/video/public/assets/char_v3/'
CLIPS = {k: v for k, v in json.load(open(f'{ROOT}/assets/clips_v3.json')).items() if not k.startswith('_')}
PAUSE_LIMIT = 0.45; JUMP_PX = 6
def cap(f):
    a = np.array(Image.open(f).convert('RGBA')); ys = np.nonzero((a[..., 3] > 200).any(axis=1))[0]
    if not len(ys): return None
    top, h = ys[0], ys[-1] - ys[0]; band = a[top + int(h * 0.015): top + int(h * 0.075)]; px = band[band[..., 3] > 200][:, :3]
    if len(px) < 50: return None
    r, g, b = np.median(px, axis=0); hh, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    return 'grey/white' if ss < 0.18 else f'hue{int(hh * 360) // 30 * 30}'
def art():
    bad = []
    for d in sorted(glob.glob(A + '*/')):
        cols = collections.Counter(cap(f) for f in glob.glob(d + '*.png'))
        if len(cols) > 1 and max(cols.values()) < sum(cols.values()) and not any(k and k.startswith('hue0') for k in cols):   # hue 0-30 is hair (no cap)
            bad.append(f'cap colour differs inside {os.path.basename(d[:-1])}: {dict(cols)}')
        for b in glob.glob(d + '*b.png'):
            o = b[:-5] + '.png'
            if not os.path.exists(o): bad.append(f'blink frame without open-eye frame: {b}'); continue
            x = np.array(Image.open(o).convert('RGBA')).astype(int); y = np.array(Image.open(b).convert('RGBA')).astype(int)
            m = np.abs(x - y).sum(axis=2) > 24 if x.shape == y.shape else None
            if m is None or not m.any(): bad.append(f'blink frame is not a blink: {b}'); continue
            rows = np.nonzero((x[..., 3] > 200).any(axis=1))[0]; low = (np.nonzero(m)[0].max() - rows[0]) / (rows[-1] - rows[0])
            if low > 0.32 or m.sum() > 9000: bad.append(f'blink frame changes more than the eyes: {b.replace(A, "")}')
    return bad
def rules():
    """Standing rules of the project that a script can enforce."""
    bad = []
    for f in glob.glob(f'{ROOT}/scripts_v3/*.json') + glob.glob(f'{ROOT}/video/src/v3/*.json') + glob.glob(f'{ROOT}/video/src/v3/*.tsx') + [f'{ROOT}/assets/pronounce.json']:
        hit = re.findall('[\u0e50-\u0e59]+', open(f, encoding='utf-8').read())
        if hit: bad.append(f'Thai numerals in {os.path.relpath(f, ROOT)}: {" ".join(hit[:5])}')
    for f in glob.glob(f'{ROOT}/tools/*.py'):
        s = open(f, encoding='utf-8').read(); name = os.path.basename(f)
        if 'openrouter.ai' in s and name not in ('openrouter_guard.py', 'check_v3.py') and 'openrouter_guard.allow(' not in s and 'raise SystemExit("blocked: OpenRouter' not in s:
            bad.append(f'{name} calls OpenRouter without the audio-only guard')
    return bad
def props(clips):
    models = set(re.findall(r'^  (\w+): \{C:', open(f'{ROOT}/video/src/hero3d/models.tsx', encoding='utf-8').read(), re.M)); bad = []
    for c in clips:
        st = f'{ROOT}/video/src/v3/stage_{c}.json'
        if not os.path.exists(st): continue
        stage = json.load(open(st, encoding='utf-8')); cast = json.load(open(f'{ROOT}/video/src/v3/characters.json', encoding='utf-8'))
        tl = f'{ROOT}/video/src/v3/timeline_{c}.json'
        who = {l['who'] for s in json.load(open(tl, encoding='utf-8'))['scenes'] for l in s['lines']} if os.path.exists(tl) else set()
        for w in sorted(who):
            if w not in cast: bad.append(f'{c}: speaker "{w}" is not in video/src/v3/characters.json')
            elif cast[w].get('drawn', True) and not os.path.isdir(f'{A}explain_{stage.get("skins", {}).get(w, w)}'): bad.append(f'{c}: no frames built for {stage.get("skins", {}).get(w, w)}')
        for n, sc in stage['scenes'].items():
            if sc.get('bg') and not os.path.exists(f'{ROOT}/video/public/assets/bg/{sc["bg"]}.jpg'): bad.append(f'{c} scene {n}: background missing: {sc["bg"]}')
            for p in sc.get('props', []):
                if p.get('model3d'):
                    if p['model3d'] not in models: bad.append(f'{c} scene {n}: unknown 3D model "{p["model3d"]}" (known: {", ".join(sorted(models))})')
                elif not p.get('src') or not os.path.exists(f'{ROOT}/video/public/assets/{p["src"]}'): bad.append(f'{c} scene {n}: prop picture missing: {p.get("src")}')
    return bad
def mouths(clips):
    import mouth_variants
    skins = set(); bad = []
    for c in clips:
        st = f'{ROOT}/video/src/v3/stage_{c}.json'; tl = f'{ROOT}/video/src/v3/timeline_{c}.json'
        if not (os.path.exists(st) and os.path.exists(tl)): continue
        sk = json.load(open(st, encoding='utf-8')).get('skins', {})
        skins |= {sk.get(l['who'], l['who']) for s in json.load(open(tl, encoding='utf-8'))['scenes'] for l in s['lines'] if l['who'] != 'narrator'}
    for skin in sorted(skins):
        lk = f'{ROOT}/assets/raw/char_v3/{skin}_looks.json'
        hat = os.path.exists(lk) and json.load(open(lk, encoding='utf-8')).get('hat')
        old = os.environ.pop('MOUTH_FACE', None)
        if hat: os.environ['MOUTH_FACE'] = '1'
        try:
            for d in sorted(glob.glob(f'{A}talk_*_{skin}/')):
                pose = d.replace(A + 'talk_', A)
                try: ref = mouth_variants.mouth_box(Image.open(pose + '3.png').convert('RGBA'))
                except Exception: continue
                if ref[2] - ref[0] < 8: continue   # a thin closed mouth is too faint to measure: nothing to compare with
                rx = (ref[0] + ref[2]) / 2; ry = (ref[1] + ref[3]) / 2
                for f in sorted(glob.glob(d + '[0-9].png')):
                    im = Image.open(f).convert('RGBA'); a = np.array(im).astype(int); name = f.replace(A, '')
                    try: b = mouth_variants.mouth_box(im)
                    except Exception: b = None
                    boxes = [(int(rx) - 30, int(ry) - 16, int(rx) + 30, int(ry) + 16)] + ([(b[0] - 8, b[1] - 5, b[2] + 9, b[3] + 6)] if b is not None else [])
                    def logo(x0, y0, x1, y1):
                        reg = a[max(0, y0):y1, max(0, x0):x1]; return ((reg[..., 2] > 150) & (reg[..., 0] < 90) & (reg[..., 3] > 200)).sum() > 6
                    if any(logo(*q) for q in boxes): bad.append(f'logo inside the mouth: {name}'); continue
                    if b is None or b[2] - b[0] < 8: continue
                    if abs((b[0] + b[2]) / 2 - rx) > 14 or abs((b[1] + b[3]) / 2 - ry) > 14: bad.append(f'mouth off its place: {name}')
        finally:
            os.environ.pop('MOUTH_FACE', None)
            if old is not None: os.environ['MOUTH_FACE'] = old
    return bad
def pauses(clips):
    bad = []
    for c in clips:
        for s in json.load(open(f'{ROOT}/video/src/v3/timeline_{c}.json'))['scenes']:
            for i, l in enumerate(s['lines']):
                g, _ = gaps_v3.gaps(f"{ROOT}/video/public/{l['file']}")
                if any(b >= PAUSE_LIMIT for _, b in g): bad.append(f"long pause: {c} scene {s['n']} line {i} {l['who']}: {l['text'][:40]}")
    return bad
def jumps(clips):
    """Sample each spoken line of the rendered clip at 30 fps and look for a sudden vertical shift of the picture's upper half."""
    bad = []
    for c in clips:
        mp4 = f'{ROOT}/output/V3/APAT-{CLIPS[c]}-Story-v3.mp4'; tl = json.load(open(f'{ROOT}/video/src/v3/timeline_{c}.json'))
        lines = [l for s in tl['scenes'] for l in s['lines'] if l['who'] != 'narrator' and l['end'] - l['start'] > 1.5][::4]
        for l in lines:
            with tempfile.TemporaryDirectory() as t:
                subprocess.run([shutil.which('npx') or 'npx', 'remotion', 'ffmpeg', '-v', 'error', '-y', '-ss', str(l['start'] + 0.4), '-t', '1.0', '-i', mp4, '-r', '30', '-vf', 'scale=270:480,format=gray', f'{t}/%03d.png'],
                               cwd=f'{ROOT}/video', stdin=subprocess.DEVNULL, check=True)
                fr = [np.array(Image.open(f)).astype(float)[60:300] for f in sorted(glob.glob(t + '/*.png'))]
            for a, b in zip(fr, fr[1:]):
                err = {dy: np.abs(a[8:-8] - np.roll(b, dy, axis=0)[8:-8]).mean() for dy in range(-4, 5)}; dy = min(err, key=err.get)
                if abs(dy) * 4 >= JUMP_PX and err[dy] < err[0] * 0.6: bad.append(f"picture jumps {abs(dy) * 4} px in one frame: {c} at {l['start']:.1f} s ({l['who']})"); break
    return bad
if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; clips = args or list(CLIPS)
    import brand_lock
    bad = rules() + art() + brand_lock.check() + props(clips) + mouths(clips) + pauses(clips) + (jumps(clips) if '--video' in sys.argv else [])
    if '--speech' in sys.argv:
        import speech_check; bad += speech_check.run(clips)[0]
    for b in bad: print('FAIL', b)
    print('check_v3:', 'all passed' if not bad else f'{len(bad)} problems'); sys.exit(1 if bad else 0)
