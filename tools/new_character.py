"""Make a new v3 character in the approved style, the way Non and May were redrawn without glasses (2026-12-22):
one base drawing, then every sheet of an existing character redrawn frame by frame with the new person, so arm timing,
poses, walk and turn match the cast exactly. Pictures come from Codex through tools/gen_assets.py (never OpenRouter).

  plan <who> --like <non|ton|fa|may> --desc "<look, in English>" [--glasses] [--no-cap] [--female]
        writes assets/manifest_v3_char_<who>_base.json (2 base options) and _sheets.json (10 poses + walk + turn)
  pick <who> <a|b>             the chosen base option becomes char_v3/<who>_cap.png (the reference for every sheet)
  blinkrefs <who>              after the sheets: cut each sheet and write _blink.json (closed-eye drawings)
  build <who> [--level N]      cut, logo, cap colour, talking mouths, blinks for every pose; walk and turn
  register <who> --name <Thai> --color <theme name or #hex> --level N --voice-id <id> --voice-name "<name>" --role "<Thai>"
                               [--order N] [--glasses] [--no-cap]   adds the character to characters.json, voices.json, cast_v3.json
  status <who>                 which pictures exist and which are still missing
usage example: tools/py tools/new_character.py plan kla --like non --desc "young Thai man, short spiky black hair, slim" """
import argparse, glob, json, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = f'{ROOT}/video/public/assets/char_v3/'
CHARS = f'{ROOT}/video/src/v3/characters.json'
POSES = ['explain', 'explainL', 'point', 'think', 'thumbs', 'surprise', 'cheer', 'hips', 'wave', 'realize']
j = lambda p: json.load(open(p, encoding='utf-8'))
def put(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('wrote', os.path.relpath(p, ROOT))
def looks(glasses, cap, female):
    he = 'she' if female else 'he'; his = 'her' if female else 'his'
    g = (f'{he.capitalize()} wears big round dark glasses.' if glasses else
         f'{he.capitalize()} does NOT wear glasses: big round friendly cartoon eyes, dark navy irises with white highlights, no frames, no lenses.')
    c = ('a cap with a blank white label on the front, brim pointing straight at the viewer' if cap else f'no cap and no hat, {his} hair fully visible')
    return g, c, he, his
def sheet_of(like, pose):
    for n in ([f'{like}_walk2_sheet', f'{like}_walk_sheet'] if pose == 'walk' else [f'{like}_{pose}_sheet']):
        if os.path.exists(A + n + '.png'): return A + n + '.png'
    return None

def plan(a):
    g, c, he, his = looks(a.glasses, not a.no_cap, a.female); base_ref = A + f'{a.like}_cap.png'
    if not os.path.exists(base_ref): sys.exit(f'no base picture {base_ref}')
    base = [{'id': f'char_v3/{a.who}_cap_{v}', 'kind': 'char', 'refs': [base_ref],
             'prompt': f'Draw a NEW person for the same cartoon cast, standing in EXACTLY the same pose, framing, size, proportions and art style as the reference picture, '
                       f'wearing the same company uniform with the small blank white patch on the shirt chest. The new person: {a.desc}. {g} {he.capitalize()} wears {c}. '
                       f'The face must clearly be a DIFFERENT person from the reference (different face shape, hair and features), friendly and natural. '
                       f'The head faces the viewer STRAIGHT ON in a symmetric front view, both ears equally visible. FULL body from head to shoes. No text anywhere.'
                       + (' Make this a second, clearly different option of the same description.' if v == 'b' else '')} for v in 'ab']
    sheets = []
    for p in POSES + ['walk', 'turn']:
        s = sheet_of(a.like, p)
        if not s: print('skip (no sheet to copy):', p); continue
        sheets.append({'id': f'char_v3/{a.who}_{p}_sheet', 'kind': 'sheet', 'refs': [A + f'{a.who}_cap.png', s],
                       'prompt': f'The FIRST reference picture shows the NEW character: this is exactly how the person must look in every frame (face, hair, body, glasses or not, cap or not, colours). '
                                 f'The SECOND reference picture is a finished animation sprite sheet of a DIFFERENT character. Redraw the SECOND picture frame by frame with the NEW character instead: '
                                 f'the same number of frames in the same layout and order, the same poses, the same arm, hand, leg and finger positions, the same mouth shapes and eyebrows, '
                                 f'the same frame size, spacing and art style. Only the person changes. {g} {he.capitalize()} wears {c}. '
                                 f'Keep each frame\'s head direction and body direction EXACTLY as in the SECOND picture (side views stay side views, front views stay front views). '
                                 f'FULL body from head to shoes in every frame, same height in every frame, feet on the same invisible baseline, generous green space between frames so nothing touches. '
                                 f'Keep the small blank white chest patch{" and the blank white cap label" if not a.no_cap else ""} where visible. No text.'})
    put(f'{ROOT}/assets/manifest_v3_char_{a.who}_base.json', base); put(f'{ROOT}/assets/manifest_v3_char_{a.who}_sheets.json', sheets)
    put(f'{ROOT}/assets/raw/char_v3/{a.who}_looks.json', {'like': a.like, 'glasses': a.glasses, 'cap': not a.no_cap, 'female': a.female, 'desc': a.desc})

def pick(a):
    src = A + f'{a.who}_cap_{a.option}.png'
    if not os.path.exists(src): sys.exit(f'missing {src}: run gen_assets.py on the base manifest first')
    shutil.copy(src, A + f'{a.who}_cap.png'); print('base is now', os.path.relpath(A + f'{a.who}_cap.png', ROOT))

def blinkrefs(a):
    import slice_sheet
    lk = j(f'{ROOT}/assets/raw/char_v3/{a.who}_looks.json'); g, c, he, his = looks(lk['glasses'], lk['cap'], lk['female']); items = []
    for p in POSES:   # a pose gets its own closed-eye drawing where the model character has one; others borrow explain's
        if not os.path.exists(A + f'{lk["like"]}_{p}_blink.png') or not os.path.exists(A + f'{a.who}_{p}_sheet.png'): continue
        d = f'{ROOT}/assets/raw/char_v3/_blinkref/{a.who}_{p}'; slice_sheet.run(A + f'{a.who}_{p}_sheet.png', d, 900, 704)
        items.append({'id': f'char_v3/{a.who}_{p}_blink', 'kind': 'char', 'refs': [f'{d}/3.png'],
                      'prompt': 'This is a small retouch, not a new drawing. Copy the reference picture pixel for pixel: same head direction, same pose, same arms and hands, same clothes, '
                                f'same colours, same proportions, same size, same mouth, same eyebrows in the same place. {"Keep the glasses exactly as they are." if lk["glasses"] else "No glasses, exactly as in the reference: do not add glasses."} '
                                'The ONLY change: both EYES ARE CLOSED in a natural blink. Each closed eye is one simple, gently curved dark line (no eyeball, no iris, no white showing), '
                                'sitting exactly where the eye was. Keep the labels as plain white rectangles. FULL body from head to shoes. No other change.'})
    put(f'{ROOT}/assets/manifest_v3_char_{a.who}_blink.json', items)

def build(a):
    import build_action, slice_sheet, stamp_logo, cap_colour
    lk = j(f'{ROOT}/assets/raw/char_v3/{a.who}_looks.json')
    if not lk['glasses']: build_action.NO_GLASSES.add(a.who)
    if lk.get('hat'): os.environ['MOUTH_FACE'] = '1'   # the figure's top is a hat: find the mouth from the face (tools/mouth_variants.py)
    for p in build_action.NEW_POSES: build_action.BLINK_LIMIT.setdefault((a.who, p), 25)
    level = str(a.level) if lk['cap'] and a.level and int(a.level) != 1 else None
    cwd = os.getcwd(); os.chdir(ROOT)
    try:
        for p in POSES:
            if os.path.exists(A + f'{a.who}_{p}_sheet.png'): build_action.run(a.who, p, level)
            else: print('MISSING sheet', p)
        if os.path.exists(A + f'{a.who}_walk_sheet.png'):
            d = A + f'walk_{a.who}'; slice_sheet.run(A + f'{a.who}_walk_sheet.png', d, 460, 560)
            for f in glob.glob(d + '/*.png'):
                if level: cap_colour.run(f, f, level, top=0.45)
        if os.path.exists(A + f'{a.who}_turn_sheet.png'):
            d = A + f'turn_{a.who}'; slice_sheet.run(A + f'{a.who}_turn_sheet.png', d, 560, 756)
            for f in glob.glob(d + '/*.png'):
                stamp_logo.run(f, f)
                if level: cap_colour.run(f, f, level)
    finally: os.chdir(cwd)
    status(a)

def register(a):
    ch = j(CHARS)
    if a.who in ch: sys.exit(f'{a.who} is already in characters.json (existing characters are brand-locked)')
    lk = j(f'{ROOT}/assets/raw/char_v3/{a.who}_looks.json') if os.path.exists(f'{ROOT}/assets/raw/char_v3/{a.who}_looks.json') else {}
    order = a.order if a.order is not None else max(v.get('order', 0) for k, v in ch.items() if not k.startswith('_')) + 10
    ch[a.who] = {'name': a.name, 'color': a.color, 'order': order, 'glasses': bool(a.glasses or lk.get('glasses')), 'cap': not (a.no_cap or lk.get('cap') is False), 'role': a.role}
    put(CHARS, ch)
    v = j(f'{ROOT}/assets/voices.json'); v['characters'][a.who] = {'thai_name': a.name, 'role': a.role, 'voice_name': a.voice_name, 'voice_id': a.voice_id, 'library_voice_id': a.voice_id, 'source': 'shared library', 'seed': v.get('seed', 7)}
    put(f'{ROOT}/assets/voices.json', v)
    c = j(f'{ROOT}/assets/cast_v3.json'); c['default'][a.who] = int(a.level); put(f'{ROOT}/assets/cast_v3.json', c)

def status(a):
    need = [f'{p}_{a.who}' for p in POSES] + [f'talk_{p}_{a.who}' for p in POSES] + [f'walk_{a.who}', f'turn_{a.who}']
    miss = [n for n in need if not glob.glob(A + n + '/*.png')]
    print(f'{a.who}: {len(need) - len(miss)}/{len(need)} frame folders built' + (f'; missing: {", ".join(miss)}' if miss else ''))
    print('registered' if a.who in j(CHARS) else 'not registered yet (register step)')

if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); S = P.add_subparsers(dest='cmd', required=True)
    p = S.add_parser('plan'); p.add_argument('who'); p.add_argument('--like', required=True); p.add_argument('--desc', required=True)
    p.add_argument('--glasses', action='store_true'); p.add_argument('--no-cap', action='store_true'); p.add_argument('--female', action='store_true')
    p = S.add_parser('pick'); p.add_argument('who'); p.add_argument('option', choices=['a', 'b'])
    p = S.add_parser('blinkrefs'); p.add_argument('who')
    p = S.add_parser('build'); p.add_argument('who'); p.add_argument('--level', default=None)
    p = S.add_parser('register'); p.add_argument('who')
    for o in ('--name', '--color', '--level', '--voice-id', '--voice-name', '--role'): p.add_argument(o, required=True)
    p.add_argument('--order', type=int); p.add_argument('--glasses', action='store_true'); p.add_argument('--no-cap', action='store_true')
    p = S.add_parser('status'); p.add_argument('who')
    a = P.parse_args()
    if not a.who.isascii() or not a.who.isalnum() or not a.who.islower(): sys.exit('who must be a short lowercase ASCII id, e.g. kla')
    globals()[a.cmd](a)
