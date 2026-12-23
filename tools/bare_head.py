"""Bare-head version of a capped cast member, so any hat can be put on later (tools/hat_skin.py): the same person,
same frames, without the cap and with the hair fully drawn. Written as a new skin <who>bare (e.g. nonbare); the
approved capped frames are not touched. Same method as the no-glasses redraw (2026-12-22): one base drawing, then
every sheet of the character redrawn frame by frame from its own sheet. Pictures from Codex (tools/gen_assets.py).
  plan <who>      writes assets/manifest_v3_char_<who>bare_base.json and _sheets.json (10 poses + walk + turn)
  then:           tools/py tools/gen_assets.py <base manifest>; look at it; tools/py tools/new_character.py pick <who>bare a
                  tools/py tools/gen_assets.py <sheets manifest>; tools/py tools/bare_head.py blinks <who>
                  tools/py tools/new_character.py build <who>bare
  blinks <who>    reuse the capped closed-eye drawings (only the eyes are taken from them)"""
import glob, json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = f'{ROOT}/video/public/assets/char_v3/'
POSES = ['explain', 'explainL', 'point', 'think', 'thumbs', 'surprise', 'cheer', 'hips', 'wave', 'realize']
HAIR = {'non': 'his short black hair with a little volume on top, neatly combed',
        'ton': 'his short neat black hair, combed, a mature team lead',
        'fa': 'her shoulder-length dark navy bob hair with a soft side part'}
GLASSES = {'non': False, 'ton': True, 'fa': True}
FEMALE = {'fa'}

def put(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('wrote', os.path.relpath(p, ROOT))

def plan(who):
    b = who + 'bare'; he = 'she' if who in FEMALE else 'he'
    g = 'Keep the glasses exactly as they are.' if GLASSES[who] else 'No glasses, exactly as in the reference.'
    put(f'{ROOT}/assets/manifest_v3_char_{b}_base.json', [{'id': f'char_v3/{b}_cap_a', 'kind': 'char', 'refs': [A + f'{who}_cap.png'],
        'prompt': f'This is the SAME person as the reference picture, not a new one: identical face, eyes, eyebrows, mouth, skin, body, uniform, pose, framing, size and art style. '
                  f'The ONLY change: {he} takes the cap off. Draw the top of the head with {HAIR[who]}, the hair fully visible, the head a natural round shape '
                  f'(the hair at the sides stays as it is in the reference). {g} No cap, no hat, nothing on the head. Head faces the viewer straight on. FULL body from head to shoes. No text.'}])
    sheets = []
    for p in POSES + ['walk', 'turn']:
        s = next((A + n + '.png' for n in ([f'{who}_walk2_sheet', f'{who}_walk_sheet'] if p == 'walk' else [f'{who}_{p}_sheet']) if os.path.exists(A + n + '.png')), None)
        if not s: print('skip (no sheet):', p); continue
        sheets.append({'id': f'char_v3/{b}_{p}_sheet', 'kind': 'sheet', 'refs': [A + f'{b}_cap.png', s],
            'prompt': f'The SECOND reference picture is a finished animation sprite sheet of this character wearing a cap. The FIRST reference picture shows the SAME character without the cap. '
                      f'Redraw the SECOND picture frame by frame, identical in every way (same number of frames, layout, order, poses, arms, hands, fingers, legs, mouths, eyebrows, '
                      f'head direction, frame size, spacing, colours and art style), with ONE change: no cap, the head and hair drawn exactly as in the FIRST picture ({HAIR[who]}). '
                      f'{g} Side views stay side views and front views stay front views; in side views draw the hair from the side. '
                      f'FULL body from head to shoes in every frame, same height, feet on the same invisible baseline, generous green space between frames. Keep the small blank white chest patch. No text.'})
    put(f'{ROOT}/assets/manifest_v3_char_{b}_sheets.json', sheets)
    os.makedirs(f'{ROOT}/assets/raw/char_v3', exist_ok=True)
    put(f'{ROOT}/assets/raw/char_v3/{b}_looks.json', {'like': who, 'glasses': GLASSES[who], 'cap': False, 'female': who in FEMALE, 'desc': f'{who} without a cap'})

def blinks(who):
    for f in glob.glob(A + f'{who}_*blink.png'):
        dst = A + who + 'bare' + os.path.basename(f)[len(who):]; shutil.copy(f, dst); print('copied', os.path.basename(dst))

if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('plan', 'blinks') or sys.argv[2] not in HAIR: sys.exit(__doc__)
    globals()[sys.argv[1]](sys.argv[2])
