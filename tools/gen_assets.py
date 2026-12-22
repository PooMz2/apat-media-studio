"""Generate art for the videos with Codex image generation, then key and crop it.
usage: gen_assets.py <manifest.json> [--jobs N] [--only id,id]
Manifest: [{"id": "char/worker_point", "kind": "char|prop|icon|bg", "prompt": "...", "refs": ["chars_closeup.jpg"]}]
Output: video/public/assets/<id>.png (bg: .jpg). Existing outputs are skipped, so reruns only fill gaps."""
import json, subprocess, sys, shutil, tempfile, os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'video/public/assets'
RAW = ROOT / 'assets/raw'
REFS = ROOT / 'assets/refs'
PY = Path(sys.executable)  # the project's own venv python, on Linux and Windows

STYLE = {
    'char': ("Use your image generation tool to make ONE image. The attached reference frames come from an existing cartoon video; "
             "match its character design and art style exactly: flat vector illustration with soft gradient shading, clean rounded shapes, no black outlines, "
             "simple friendly faces, big round glasses ONLY on characters whose reference picture wears them (never add glasses to a character who has none), slightly chibi proportions (large head). Draw ONLY the character(s) described, full body from head to shoes unless told otherwise. "
             "Background: perfectly flat solid pure green #00FF00, no shadow, no floor, no props unless described, no text except 'APAT' on helmets/jackets. Portrait orientation.\n\nCHARACTER: "),
    'sheet': ("Use your image generation tool to make ONE wide landscape image: an animation sprite sheet. The attached reference picture shows the character; "
              "keep the character design, face, clothes, colours and art style EXACTLY the same in every frame (flat vector illustration with soft gradient shading, no black outlines, slightly chibi proportions). "
              "Background: perfectly flat solid pure green #00FF00 everywhere, no shadow, no floor line, no grid lines, no frame borders, no numbers, no text at all.\n\nSHEET: "),
    'prop': ("Use your image generation tool to make ONE image. The attached reference frames come from an existing cartoon video; match the style of its objects exactly: "
             "semi-flat illustration with soft gradient shading and gentle highlights, clean rounded shapes, no black outlines, palette of teal, navy, mint, warm orange and cream. "
             "Draw ONLY the single object described, centred, filling most of the frame. Background: perfectly flat solid pure magenta #FF00FF, no shadow, no floor, no extra text. Square orientation.\n\nOBJECT: "),
    'icon': ("Use your image generation tool to make ONE image. The attached reference frames show glossy 3D icons (a golden lightning bolt, a golden trophy) used on title cards of an existing video; "
             "match that look exactly: smooth glossy 3D render, rounded bevels, warm rim light, rich saturated colour, front three-quarter view. "
             "Draw ONLY the single icon described, centred, filling most of the frame. Background: perfectly flat solid pure magenta #FF00FF, no shadow, no glow, no floor, no text unless described. Square orientation.\n\nICON: "),
    'bg': ("Use your image generation tool to make ONE image. The attached reference frames come from an existing cartoon video; match the style of its BACKGROUND painting exactly: "
           "anime-style painted illustration, golden-hour sunset light with long sun rays, palette of warm orange, soft purple and teal, clean detailed architecture. "
           "Paint ONLY the empty location described: no people, no characters, no text overlays, no captions, no UI. Tall portrait 9:16 composition. "
           "Keep the top quarter and bottom third visually calm (ceiling/sky above, floor/cabinet below) because text will be placed there; the interesting part sits in the middle.\n\nLOCATION: "),
}

def run(item):
    kind, aid = item['kind'], item['id']
    ext = 'jpg' if kind == 'bg' else 'png'
    out = OUT / f'{aid}.{ext}'
    if out.exists():
        return f'skip {aid}'
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = RAW / f'{aid}.png'
    raw.parent.mkdir(parents=True, exist_ok=True)
    if not raw.exists():
        work = Path(tempfile.mkdtemp(prefix='gen_', dir=RAW))
        refs = item.get('refs') or []
        cmd = [shutil.which('codex') or 'codex', 'exec', '-m', 'gpt-6.3-astra', '-s', 'workspace-write', '--skip-git-repo-check', '-C', str(work)]
        for r in refs:
            cmd += ['-i', str(Path(r) if os.path.isabs(r) else (ROOT / r if (ROOT / r).exists() else REFS / r))]  # absolute, project-relative, or a file in assets/refs
        cmd += ['--', STYLE[kind] + item['prompt'] + "\n\nSave the generated image as out.png in the current directory. Do nothing else."]
        for attempt in range(3):
            try:
                subprocess.run(cmd, capture_output=True, text=True, timeout=270, stdin=subprocess.DEVNULL)
            except subprocess.TimeoutExpired:
                pass
            if list(work.glob('*.png')):
                break
        got = work / 'out.png'
        if not got.exists():
            pngs = sorted(work.glob('*.png'))
            if not pngs:
                return f'FAIL {aid} (no image)'
            got = pngs[0]
        shutil.move(str(got), raw)
        shutil.rmtree(work, ignore_errors=True)
    if kind == 'bg':
        subprocess.run([str(PY), '-c', f"from PIL import Image; im=Image.open(r'{raw}').convert('RGB'); im.save(r'{out}', quality=92)"], check=True)
        return f'ok {aid}'
    key = item.get('key') or ('green' if kind in ('char','sheet') else 'magenta')
    r = subprocess.run([str(PY), str(ROOT / 'tools/key.py'), str(raw), str(out), key], capture_output=True, text=True)
    return f'ok {aid} {r.stdout.strip().split(" ", 1)[-1]}' if r.returncode == 0 else f'KEYFAIL {aid} {r.stderr[-200:]}'

def main():
    items = json.load(open(sys.argv[1]))
    jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 3
    if '--only' in sys.argv:
        want = set(sys.argv[sys.argv.index('--only') + 1].split(','))
        items = [i for i in items if i['id'] in want]
    with ThreadPoolExecutor(jobs) as ex:
        for res in ex.map(run, items):
            print(res, flush=True)

main()
