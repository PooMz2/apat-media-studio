"""Build video/src/specs/kaizen.json from plan.py and the Whisper transcript.
usage: build.py [--provisional]   (provisional = 6 s per shot, only for layout checks)"""
import json, re, sys, difflib, copy
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import plan
ROOT = '/home/administrator/Documents/KAIZEN/'
DUR = 408.4
# Whisper put a phantom word at 340.48; the audio is silent (music only) until speech at 342.6.
OVERRIDE = [('15.2', 0, 342.6)]

def norm_chars(s):
    return [ch for ch in s.lower() if re.match(r'[\u0e01-\u0e2e\u0e30-\u0e4ca-z0-9]', ch)]

chunks = []  # (shot_idx, chunk_idx, text)
for si, (sid, caps, beats) in enumerate(plan.SHOTS):
    for ci, t in enumerate(caps):
        chunks.append((si, ci, t))

def provisional_times():
    out = {}
    for si, (sid, caps, beats) in enumerate(plan.SHOTS):
        for ci in range(len(caps)):
            out[(si, ci)] = round(2.0 + 6 * si + ci * 6 / len(caps), 2)
    return out

def transcript_times():
    tr = json.load(open(ROOT + 'inputs/audio/kaizen.json'))
    T, Tt = [], []
    for seg in tr:
        for w in seg['words']:
            cs = norm_chars(w['w'])
            for k, ch in enumerate(cs):
                T.append(ch); Tt.append(w['s'] + (w['e'] - w['s']) * k / max(1, len(cs)))
    S, owner = [], []
    for n, (si, ci, t) in enumerate(chunks):
        cs = norm_chars(t); S += cs; owner += [n] * len(cs)
    sm = difflib.SequenceMatcher(None, S, T, autojunk=False)
    m = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            m[a + k] = b + k
    out, report = {}, []
    pos = 0
    for n, (si, ci, t) in enumerate(chunks):
        L = len(norm_chars(t))
        idx = [i for i in range(pos, pos + L) if i in m]
        cover = len(idx) / max(1, L)
        if idx:
            first = idx[0]
            # back off by the unmatched lead characters (about 0.08 s each)
            out[(si, ci)] = round(max(0, Tt[m[first]] - 0.08 * (first - pos)), 2)
            tseg = ''.join(T[m[idx[0]]:m[idx[-1]] + 1])
        else:
            out[(si, ci)] = None; tseg = ''
        report.append((plan.SHOTS[si][0], ci, out[(si, ci)], round(cover, 2), t.replace('\n', ' '), tseg))
        pos += L
    # a shot's first chunk starts a spoken line: snap it to the Whisper segment start when close
    starts = [seg['start'] for seg in tr]
    for (si, ci, t) in chunks:
        if ci == 0 and out[(si, ci)] is not None:
            near = min(starts, key=lambda s: abs(s - out[(si, ci)]))
            if abs(near - out[(si, ci)]) <= 0.8:
                out[(si, ci)] = round(near, 2)
    for sid, ci, v in OVERRIDE:
        si = next(k for k, s in enumerate(plan.SHOTS) if s[0] == sid); out[(si, ci)] = v
    # fill gaps by interpolation
    keys = [(si, ci) for si, ci, _ in chunks]
    for k, key in enumerate(keys):
        if out[key] is None:
            prev = next(out[keys[j]] for j in range(k - 1, -1, -1) if out[keys[j]] is not None)
            out[key] = round(prev + 2.5, 2)
    return out, report

def fix_img(l):
    if l.get('type') == 'img' and '_h' in l:
        h = l.pop('_h'); l['w'] = round(h / plan.ratio(l['src']))
    return l

def build(times):
    caps = []
    for si, ci, t in chunks:
        at = times[(si, ci)]
        # a lead phrase shorter than 1.3 s would flash by: show it with the next phrase as one two-line caption
        if caps and ci > 0 and at - caps[-1]['at'] < 1.3 and '\n' not in caps[-1]['text'] and '\n' not in t:
            caps[-1]['text'] += '\n' + t
        else:
            caps.append({'at': at, 'text': t})
    beats = []
    for si, (sid, sc, bl) in enumerate(plan.SHOTS):
        for b in bl:
            b = copy.deepcopy(b); c = b.pop('c')
            b['start'] = times[(si, c)]
            def rel(v):  # '@k' = when caption chunk k of this shot starts, relative to the beat
                return round(times[(si, int(v[1:]))] - b['start'] + 0.1, 2) if isinstance(v, str) and v.startswith('@') else v
            for l in b.get('layers', []):
                if 'at' in l: l['at'] = rel(l['at'])
                for itm in l.get('items', []):
                    if 'showAt' in itm: itm['showAt'] = rel(itm['showAt'])
            b['layers'] = [fix_img(l) for l in b.get('layers', [])]
            beats.append(b)
    t0 = beats[0]['start']
    title = copy.deepcopy(plan.TITLE); title['layers'] = [fix_img(l) for l in title['layers']]
    title['start'] = 0
    beats.insert(0, title)
    for i, b in enumerate(beats):
        b['end'] = beats[i + 1]['start'] if i + 1 < len(beats) else DUR
    order = ['start', 'end', 'kind', 'accent', 'progressAccent', 'bg', 'bgMotion', 'transitionIn', 'eyebrow', 'heading', 'sub', 'hero', 'note', 'chapters', 'layers']
    beats = [{k: b[k] for k in order if k in b} for b in beats]
    spec = {'id': 'kaizen', 'project': 'APAT   SMART KAIZEN', 'level': 'KAIZEN', 'audio': 'kaizen.wav', 'duration': DUR,
            'captions': caps, 'beats': beats}
    return spec

def dump(spec, path):
    lines = ['{']
    for k in ['id', 'project', 'level', 'audio', 'duration']:
        lines.append(f'  {json.dumps(k)}: {json.dumps(spec[k], ensure_ascii=False)},')
    lines.append('  "captions": [')
    lines.append(',\n'.join('    ' + json.dumps(c, ensure_ascii=False) for c in spec['captions']))
    lines.append('  ],\n  "beats": [')
    lines.append(',\n'.join('    ' + json.dumps(b, ensure_ascii=False) for b in spec['beats']))
    lines.append('  ]\n}')
    open(path, 'w').write('\n'.join(lines) + '\n')

if __name__ == '__main__':
    if '--provisional' in sys.argv:
        times = provisional_times()
    else:
        times, report = transcript_times()
        with open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'align.txt'), 'w') as f:
            for r in report:
                f.write(f'{r[0]:>5}.{r[1]} {r[2]:>7} cov={r[3]:.2f} | {r[4]} | {r[5]}\n')
    spec = build(times)
    dump(spec, ROOT + 'video/src/specs/kaizen.json')
    print(len(spec['beats']), 'beats', len(spec['captions']), 'captions')
