"""First-pass staging for a v3 clip: picks each scene's background from the script's `visual` note.
Writes video/src/v3/stage_<clip>.json only if it does not exist (hand edits are kept). usage: stage_v3.py <clip>"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BG = [('exterior', 'exterior_logo'), ('qc room', 'qc_room'), ('meeting', 'meeting_room'), ('training', 'training_room'), ('office', 'office'), ('workbench', 'workbench'), ('desk', 'office'), ('cnc', 'cnc_line'), ('factory', 'cnc_line')]
SKINS = {'growth': {'non': 'non-L3'}, 'leader': {'non': 'non-L6', 'ton': 'ton-L7'}}
def run(clip):
    out = f'{ROOT}/video/src/v3/stage_{clip}.json'
    if os.path.exists(out): return print('kept', out)
    sc = json.load(open(f'{ROOT}/scripts_v3/{clip}.json'))['scenes']; st = {}
    for s in sc:
        v = s['visual'].lower(); first = min(((v.find(k), b) for k, b in BG if k in v), default=(0, 'cnc_line'))[1]
        people = {l['who'] for l in s['lines']} - {'narrator'}
        st[str(s['n'])] = {'card': True} if not people else {'bg': first}
    json.dump({'skins': SKINS.get(clip, {}), 'scenes': st}, open(out, 'w'), ensure_ascii=False, indent=1); print('wrote', out)
if __name__ == '__main__': run(sys.argv[1])
