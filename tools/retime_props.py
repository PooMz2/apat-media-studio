"""After a script's lines were reworded and re-recorded, move each prop to the same spot of the same line as before.
Needs the old timeline in video/src/v3/_timeline_before/. usage: retime_props.py <clip>"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); V = f'{ROOT}/video/src/v3/'
def run(clip):
    old = {s['n']: s for s in json.load(open(f'{V}_timeline_before/timeline_{clip}.json'))['scenes']}
    new = {s['n']: s for s in json.load(open(f'{V}timeline_{clip}.json'))['scenes']}
    f = f'{V}stage_{clip}.json'; st = json.load(open(f)); moved = 0
    for n, sc in st['scenes'].items():
        o, w = old[int(n)], new[int(n)]
        for p in sc.get('props', []):
            T = o['start'] + p.get('at', 0.5)
            k = max((i for i, l in enumerate(o['lines']) if l['start'] <= T), default=None)
            if k is None: at = w['lines'][0]['start'] - (o['lines'][0]['start'] - T)          # before the first line: keep the lead
            else:
                ol, nl = o['lines'][k], w['lines'][k]
                at = nl['start'] + (T - ol['start']) / (ol['end'] - ol['start']) * (nl['end'] - nl['start']) if T <= ol['end'] else nl['end'] + (T - ol['end'])
            p['at'] = round(max(0.3, at - w['start']), 2); moved += 1
    json.dump(st, open(f, 'w'), ensure_ascii=False, indent=1); print(clip, 'retimed', moved, 'props')
if __name__ == '__main__': run(sys.argv[1])
