"""Build video/src/specs/upskill.json from tools/upskill_plan.py and the Whisper transcript.

Captions are written as (anchor, text): `anchor` is a few characters of the transcript as Whisper spelled
them (spaces ignored), `text` is what is shown. Each anchor is searched forward from the previous one, and
the caption starts at the time of the anchor's first character. A beat starts on a caption (by index) or at
an absolute time, and ends where the next beat starts.
usage: .venv/bin/python tools/build_upskill.py
"""
import json, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec_ = importlib.util.spec_from_file_location('plan', ROOT / 'tools/upskill_plan.py')
plan = importlib.util.module_from_spec(spec_); spec_.loader.exec_module(plan)

tx = json.load(open(ROOT / 'inputs/audio/upskill.json'))
chars, times = [], []
for seg in tx:
    for w in seg['words']:
        t = w['w'].replace(' ', '')
        for c in t:
            chars.append(c); times.append(w['s'])
flat = ''.join(chars)

caps, pos = [], 0
for anchor, text in plan.CAPTIONS:
    if isinstance(anchor, (int, float)):  # absolute time, e.g. to clear the caption over music
        caps.append({'at': anchor, 'text': text}); continue
    a = anchor.replace(' ', '')
    k = flat.find(a, pos)
    if k < 0:
        raise SystemExit(f'anchor not found after {pos} ({flat[pos:pos+40]}): {anchor!r}')
    caps.append({'at': round(times[k] - plan.LEAD, 2), 'text': text})
    pos = k + len(a)

beats = []
for i, b in enumerate(plan.BEATS):
    b = dict(b)
    s = b.pop('cap', None)
    if s is not None:
        b['start'] = caps[s]['at']
    beats.append(b)
beats[0]['start'] = 0
for i, b in enumerate(beats):
    b['end'] = beats[i + 1]['start'] if i + 1 < len(beats) else plan.DURATION
    b['start'] = round(b['start'], 2); b['end'] = round(b['end'], 2)
    assert b['end'] - b['start'] > 0.5, (i, b['heading'], b['start'], b['end'])

out = {'id': 'upskill', 'project': 'APAT   UP-SKILL', 'level': 'พี่พัฒนาน้อง', 'audio': 'upskill.wav',
       'duration': plan.DURATION, 'captions': caps,
       'beats': [{k: b[k] for k in ['start', 'end'] + [k for k in b if k not in ('start', 'end')]} for b in beats]}
json.dump(out, open(ROOT / 'video/src/specs/upskill.json', 'w'), ensure_ascii=False, indent=1)
print(len(beats), 'beats', len(caps), 'captions')
for b in beats:
    print(f"{b['start']:7.2f} {b['end']-b['start']:5.2f} {b['kind']:6s} {' / '.join(b['heading'])}")
