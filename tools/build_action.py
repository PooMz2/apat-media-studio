"""Turn a drawn 5-frame action sheet into ready-to-play frames for one character.
Steps: cut and align frames, stamp the real logo into the blank labels, recolour the cap for the level,
make talking mouths on the held pose (frame 3) from frames 0, 2 and 4, and, when a closed-eye drawing
<who>_<action>_blink.png exists, make blink copies. Output: char_v3/<action>_<who>/ and char_v3/talk_<action>_<who>/.
A tag (such as -L3) writes a second copy with another cap colour: <action>_<who><tag>.
usage: build_action.py <who> <action> [level] [tag] [also]   also: extra cap colours from the same frames, e.g. -L7=7"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slice_sheet, stamp_logo, cap_colour, mouth_variants, blink
A = 'video/public/assets/char_v3/'; CW, CH = 900, 704
# head-match limit for the blink step, where the pose's head sits a little off the closed-eye drawing (results viewed and accepted)
# poses whose closed-eye drawing does not fit the pose's head; they play without a blink until the drawing is redone
NO_BLINK = set()
CAST = {k: v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'video', 'src', 'v3', 'characters.json'), encoding='utf-8')).items() if not k.startswith('_') and v.get('drawn', True)}
NO_GLASSES = {k for k, v in CAST.items() if not v.get('glasses')}   # Non and May: decided 2026-12-22
# frames whose mouths become the talking mouths; frame 0 is a relaxed smile, wrong on a surprised face
MOUTH_SRC = {'surprise': ['1', '2', '4'], 'realize': ['1', '2', '4'], 'think': ['4', '3', '4']}   # think: frames 0-2 are smiles drawn before the hand reaches the chin; mix only the thinking mouths
NEW_POSES = ('surprise', 'cheer', 'hips', 'wave', 'realize')   # each has its own closed-eye drawing; results viewed at this limit and accepted
BLINK_LIMIT = {**{(w, a): 25 for w in CAST for a in NEW_POSES}, ('ton', 'explain'): 21, ('ton', 'explainL'): 21, ('ton', 'point'): 21, ('ton', 'thumbs'): 25, ('ton', 'think'): 25, ('non', 'explainL'): 25, ('non', 'point'): 25, ('non', 'thumbs'): 25, ('may', 'point'): 25}   # non: no-glasses redraw 2026-12-22, viewed and accepted
def run(who, action, level=None, tag='', also=''):
    d, t = f'{A}{action}_{who}{tag}', f'{A}talk_{action}_{who}{tag}'
    slice_sheet.run(f'{A}{who}_{action}_sheet.png', d, CW, CH)
    frames = sorted(glob.glob(d + '/[0-9].png'))
    for f in frames: stamp_logo.run(f, f)
    mouth_variants.run(d, 3, t, MOUTH_SRC.get(action, ['0', '2', '4']))
    # closed-eye drawing: this pose's own if it exists, otherwise the one drawn for the explain pose (same head, front view)
    b = next((x for x in (f'{A}{who}_{action}_blink.png', f'{A}{who}_explain_blink.png') if os.path.exists(x)), None)
    for old in glob.glob(t + '/*b.png') + glob.glob(d + '/*b.png'): os.remove(old)   # never leave blink frames from an earlier build
    ok = bool(b) and blink.run(b, t + '/1.png', [t + '/0.png', t + '/1.png', t + '/2.png', d + '/0.png'], float(os.environ.get('BLINK_LIMIT', BLINK_LIMIT.get((who, action), 17))), bare=who in NO_GLASSES)
    for extra in filter(None, also.split(',')):   # same frames in another cap colour, e.g. also='-L7=7'
        etag, elevel = extra.split('=')
        for src in (d, t):
            dst = src + etag; os.makedirs(dst, exist_ok=True)
            for old in glob.glob(dst + '/*.png'): os.remove(old)
            for f in glob.glob(src + '/*.png'): cap_colour.run(f, dst + '/' + os.path.basename(f), elevel)
    if level:   # recolour last: the blink match compares the head against a drawing that still has the yellow cap
        for f in glob.glob(d + '/*.png') + glob.glob(t + '/*.png'): cap_colour.run(f, f, level)
    json.dump(sorted(f[len(A):-4] for f in glob.glob(A + '*/*b.png')), open('video/src/charV3Blink.json', 'w'))   # the player blinks only where this list says a frame exists
    print('built', who, action, len(frames), 'frames', 'with blink' if ok else 'NO BLINK')
    if b and os.path.exists(f'{A}{who}_{action}_blink.png') and not ok and (who, action) not in NO_BLINK: sys.exit(f'{who} {action}: a closed-eye drawing exists but no blink frames were made')
if __name__ == '__main__': run(*sys.argv[1:6])
