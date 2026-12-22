"""Brand lock: the owner's fixed choices that every team machine must keep, so every clip gives staff the same picture
of APAT - character voices, cap colours by level, character art, backgrounds, logo, fonts, music and its level,
the renderer's motion and camera, the clip style and the writing briefs.

  check   (default) list every locked file that changed or disappeared, and every locked setting that differs
  update  OWNER ONLY: accept the current files as the new locked state (writes assets/brand_lock.json)

New files and entries (a new pose, background, character, clip or pronunciation) are allowed: only what is
already locked must stay as it is. check_v3.py runs `check`, so a changed lock blocks delivery.
usage: brand_lock.py [check|update]      exit code 1 when check fails"""
import glob, hashlib, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); LOCK = os.path.join(ROOT, 'assets', 'brand_lock.json')
FILES = [  # glob patterns, relative to the project folder
    'tools/cap_colour.py',                      # cap colour per employee level (notice 028/2566)
    'tools/tts.py',                             # voice model and settings
    'video/src/hero3d/Hero3D.tsx', 'video/src/hero3d/parts.tsx',  # 3D look: lights, materials, framing (new models may be added to models.tsx)
    'video/src/v3/StoryV3.tsx', 'video/src/Speaker.tsx', 'video/src/theme.ts', 'video/src/fonts.ts',  # layout, camera, motion, music level
    'docs/STYLE.md', 'scripts_v3/BRIEF.md', 'scripts_v3/LIVELY_BRIEF.md', 'scripts_v3/EAR_BRIEF.md', 'scripts_v3/STAGE_BRIEF.md',
    'audio_v3/music/theme_b.mp3', 'video/public/audio/v3/music.mp3',
    'assets/brand/*', 'video/public/assets/brand/*', 'video/public/fonts/*',
    'video/public/assets/char_v3/**/*.png', 'video/public/assets/bg/*.jpg',
]
OWNER_CAST = ['narrator', 'non', 'ton', 'may', 'fa']   # the owner's characters; new ones may be added beside them
KEYS = {  # json file -> key paths whose values are locked; other keys (a new character, clip or word) may be added freely
    'assets/voices.json': [['model'], ['language'], ['seed']] + [['characters', w] for w in OWNER_CAST],   # voice of each character
    'video/src/v3/characters.json': [[w] for w in OWNER_CAST],   # name, tag colour, place, glasses, cap, personality
    'assets/cast_v3.json': [['levels']] + [['default', w] for w in OWNER_CAST if w != 'narrator'] + [['clips', 'start'], ['clips', 'growth'], ['clips', 'leader'], ['clips', 'upskill'], ['clips', 'kaizen']],
    'assets/pronounce.json': [['APAT'], ['Kaizen'], ['KAIZEN'], ['Smart Growth'], ['SMART GROWTH']],
}
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()
def current():
    files = {}
    for pat in FILES:
        for p in sorted(glob.glob(os.path.join(ROOT, pat), recursive=True)):
            if os.path.isfile(p): files[os.path.relpath(p, ROOT).replace(os.sep, '/')] = sha(p)
    keys = {}
    for f, paths in KEYS.items():
        d = json.load(open(os.path.join(ROOT, f), encoding='utf-8'))
        for path in paths:
            v = d
            for k in path: v = v.get(k) if isinstance(v, dict) else None
            keys[f + ':' + '/'.join(path)] = v
    return {'files': files, 'keys': keys}
def check():
    if not os.path.exists(LOCK): return ['no assets/brand_lock.json: the owner must run `brand_lock.py update` once']
    lock, now = json.load(open(LOCK, encoding='utf-8')), current(); bad = []
    for f, h in lock['files'].items():
        if f not in now['files']: bad.append(f'locked file missing: {f}')
        elif now['files'][f] != h: bad.append(f'locked file changed: {f}')
    for k, v in lock['keys'].items():
        if now['keys'].get(k) != v: bad.append(f'locked setting changed: {k} (locked {json.dumps(v, ensure_ascii=False)}, now {json.dumps(now["keys"].get(k), ensure_ascii=False)})')
    return bad
if __name__ == '__main__':
    cmd = (sys.argv[1:] or ['check'])[0]
    if cmd == 'update':
        cur = current(); json.dump({'_note': 'Brand lock: written only by the owner with tools/brand_lock.py update. Do not edit by hand.', **cur}, open(LOCK, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
        print(f"brand lock updated: {len(cur['files'])} files, {len(cur['keys'])} settings")
    elif cmd == 'check':
        bad = check(); print('\n'.join(bad) or 'brand lock: all locked choices unchanged'); sys.exit(1 if bad else 0)
    else: print(__doc__); sys.exit(2)
