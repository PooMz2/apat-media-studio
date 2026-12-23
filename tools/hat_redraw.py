"""Draw a cast member WEARING a hat, as a new skin <who><hat> (e.g. nonsanta), by having the artist redraw every
sheet with the hat on, instead of laying a hat picture over the frames (tools/hat_skin.py), which looked pasted on.
Same method as the bare-head redraw (tools/bare_head.py): one base drawing, then every sheet redrawn frame by frame
from the bare-head (or capless) sheet. The approved frames are not touched. Pictures from Codex (tools/gen_assets.py).
  plan <who> <hat> "<hat in English>" <hat picture>   who: non, ton, fa (from their bare-head skins) or may
        writes assets/manifest_v3_char_<who><hat>_base.json and _sheets.json (10 poses + walk + turn) and the looks file
  then: tools/py tools/gen_assets.py <base manifest>; look at it; tools/py tools/new_character.py pick <who><hat> a
        tools/py tools/gen_assets.py <sheets manifest>; tools/py tools/hat_redraw.py fit <who> <hat>
        tools/py tools/new_character.py blinkrefs <who><hat>; tools/py tools/gen_assets.py <blink manifest>
        tools/py tools/new_character.py build <who><hat>
  fit <who> <hat>    scales each new sheet so the character, hat included, is as tall as in the frames it replaces
                     (the body comes out a little smaller, feet on the same ground), keeping the drawn sheet in raw/"""
import json, os, shutil, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = f'{ROOT}/video/public/assets/char_v3/'
RAW = f'{ROOT}/assets/raw/char_v3/hat_unscaled'
POSES = ['explain', 'explainL', 'point', 'think', 'thumbs', 'surprise', 'cheer', 'hips', 'wave', 'realize']
SRC = {'non': 'nonbare', 'ton': 'tonbare', 'fa': 'fabare', 'may': 'may'}
BASE = {'non': 'nonbare_cap', 'ton': 'tonbare_cap', 'fa': 'fabare_cap', 'may': 'may_base'}
GLASSES = {'non': False, 'ton': True, 'fa': True, 'may': False}
FEMALE = {'fa', 'may'}

def put(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print('wrote', os.path.relpath(p, ROOT))

def plan(who, hat, desc, pic):
    n = who + hat; he = 'she' if who in FEMALE else 'he'; src = SRC[who]
    g = 'Keep the glasses exactly as they are.' if GLASSES[who] else 'No glasses, exactly as in the reference.'
    wear = (f'{desc} It is worn snugly and pulled down on the head: the band hugs the round head just above the eyebrows and over the tops of the ears, '
            f'the hair at the sides and back shows below the band, the soft top flops backward and to the viewer\'s LEFT, behind the head. '
            f'The hat has the same soft cartoon shading and light as the character.')
    put(f'{ROOT}/assets/manifest_v3_char_{n}_base.json', [{'id': f'char_v3/{n}_cap_a', 'kind': 'char', 'refs': [A + BASE[who] + '.png', pic],
        'prompt': f'The FIRST reference picture is a character; the SECOND shows a hat. Draw the SAME person as the first picture, not a new one: identical face, eyes, eyebrows, '
                  f'mouth, skin, hair colour, body, uniform, pose, framing and art style. The ONLY change: {he} wears the hat from the second picture. {wear} '
                  f'{g} Head faces the viewer straight on. FULL body from the top of the hat to the shoes, with space above the hat. No text.'}])
    sheets = []
    for p in POSES + ['walk', 'turn']:
        s = A + f'{src}_{p}_sheet.png'
        if who != 'may' and os.path.exists(f'{ROOT}/assets/raw/char_v3/bare_unscaled/{src}_{p}_sheet.png'): s = f'{ROOT}/assets/raw/char_v3/bare_unscaled/{src}_{p}_sheet.png'
        if not os.path.exists(s): print('skip (no sheet):', p); continue
        side = (' In side views the hat is seen from the side: the band goes around the head at a slight angle, the floppy top falls backward behind the head '
                '(toward the back of the head, never over the face or forward).')
        sheets.append({'id': f'char_v3/{n}_{p}_sheet', 'kind': 'sheet', 'refs': [A + f'{n}_cap.png', s],
            'prompt': f'The SECOND reference picture is a finished animation sprite sheet of this character with no hat. The FIRST reference picture shows the SAME character wearing a hat. '
                      f'Redraw the SECOND picture frame by frame, identical in every way (same number of frames, layout, order, poses, arms, hands, fingers, legs, mouths, eyebrows, '
                      f'head direction, frame size, spacing, colours and art style), with ONE change: the character wears the hat exactly as in the FIRST picture. {wear}{side} '
                      f'The hat moves with the head in every frame. {g} Hands and arms stay in front of or beside the hat exactly as in the second picture. '
                      f'FULL body from the top of the hat to the shoes in every frame, nothing cut off, feet on the same invisible baseline, generous green space between and above frames. '
                      f'Keep the small blank white chest patch. No text.'})
    put(f'{ROOT}/assets/manifest_v3_char_{n}_sheets.json', sheets)
    os.makedirs(f'{ROOT}/assets/raw/char_v3', exist_ok=True)
    put(f'{ROOT}/assets/raw/char_v3/{n}_looks.json', {'like': who, 'glasses': GLASSES[who], 'cap': False, 'female': who in FEMALE, 'desc': f'{who} wearing a {hat} hat', 'hat': True})

def frames(path):
    """Height of each drawn figure in a keyed sheet (alpha > 128), from the largest blobs."""
    from scipy import ndimage as ndi
    a = np.array(Image.open(path).convert('RGBA'))[:, :, 3] > 128
    lab, k = ndi.label(ndi.binary_dilation(a, iterations=6))
    return [s[0].stop - s[0].start for i, s in enumerate(ndi.find_objects(lab), 1) if (lab[s] == i).sum() > 12000]

def fit(who, hat):
    n = who + hat; os.makedirs(RAW, exist_ok=True)
    for p in POSES + ['walk', 'turn']:
        new = A + f'{n}_{p}_sheet.png'; old = A + f'{SRC[who]}_{p}_sheet.png'
        if not os.path.exists(new): print('missing', p); continue
        keep = f'{RAW}/{n}_{p}_sheet.png'
        if not os.path.exists(keep): shutil.copy(new, keep)
        # the bare sheet's figures (already scaled to the approved size) set the height the hatted figure may take,
        # plus a little: the frames have some room above the head
        k = np.median(frames(old)) * 1.04 / np.median(frames(keep))
        im = Image.open(keep); im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS).save(new)
        print(f'{n} {p}: scaled {k:.3f}')

if __name__ == '__main__':
    v = sys.argv
    if len(v) == 6 and v[1] == 'plan' and v[2] in SRC: plan(v[2], v[3], v[4], v[5])
    elif len(v) == 4 and v[1] == 'fit' and v[2] in SRC: fit(v[2], v[3])
    else: sys.exit(__doc__)
