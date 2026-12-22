"""Build video/src/specs/leader.json from plan.py + the Whisper transcript.
Every caption is aligned to the transcript characters; beats start on their first caption."""
import json, re, sys, difflib, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from leader_plan import BEATS, A

ROOT = Path('/home/administrator/Documents/KAIZEN')
DUR = 241.0  # audio is 237.05 s; 4 s of silent outro tail after the last word (235.96)
LEAD = 0.08  # caption appears this much before the voice

def norm(s):
    s = s.lower().replace('ๆ', '').replace('–', '').replace('-', '')
    s = s.replace('สอง', '2').replace('หนึ่ง', '1').replace('สาม', '3')
    return re.sub(r'[\s\n,.?!&]', '', s)

TP = ROOT / 'inputs/audio/leader.json'
if TP.exists():
    tr = json.load(open(TP)); segs = tr['segments'] if isinstance(tr, dict) else tr
else:  # provisional layout-only timing: narration spread evenly by length
    print('PROVISIONAL TIMING (no transcript yet)')
    allc = ''.join(norm(c) for b in BEATS for c in b['caps'])
    step = (232 - 4) / len(allc)
    segs = [{'words': [{'s': 4 + i * step, 'e': 4 + (i + 1) * step, 'w': ch} for i, ch in enumerate(allc)]}]
supp = json.load(open(Path(__file__).parent / 'leader_supp_97_120.json'))  # re-transcribed slice: Whisper skipped 102-111 s
segs = [x for x in segs if not (97 <= x['start'] < 119)] + supp
segs.sort(key=lambda x: x['start'])
FIX = {'อัพสกิล': 'upskill', 'kaisen': 'kaizen', 'ไฟผลิต': 'ฝ่ายผลิต'}
tchars, ttimes, tends = [], [], []
for seg in segs:
    for w in seg['words']:
        t = norm(w['w'])
        for ch in t:
            tchars.append(ch); ttimes.append(w['s']); tends.append(w['e'])
T = ''.join(tchars)
for a, b in FIX.items():  # fix known Whisper misspellings, keeping the time of the misspelt word
    while (i := T.find(a)) >= 0:
        T = T[:i] + b + T[i + len(a):]
        ttimes[i:i + len(a)] = [ttimes[i]] * len(b)
        tends[i:i + len(a)] = [tends[i + len(a) - 1]] * len(b)

caps = [c for b in BEATS for c in b['caps']]
N = ''.join(norm(c) for c in caps)
starts = []
pos = 0
for c in caps:
    starts.append(pos); pos += len(norm(c))
sm = difflib.SequenceMatcher(None, N, T, autojunk=False)
n2t = {}
for a, b, size in sm.get_matching_blocks():
    for k in range(size):
        n2t[a + k] = b + k

def time_at(i, end=False):
    # first matched narration char at or after i (start) / at or before i (end)
    rng = range(i, len(N)) if not end else range(i, -1, -1)
    for j in rng:
        if j in n2t:
            return (tends if end else ttimes)[n2t[j]], j - i
    return None, None

cap_times, report = [], []
for k, c in enumerate(caps):
    t, skip = time_at(starts[k])
    endi = starts[k] + len(norm(c)) - 1
    te, _ = time_at(endi, end=True)
    matched = sum(1 for j in range(starts[k], endi + 1) if j in n2t)
    cap_times.append(round(max(0, t - LEAD), 2))
    report.append((k, cap_times[-1], round(te, 2), matched / max(1, len(norm(c))), skip, c.replace('\n', ' / ')))

spec_caps = [{'at': cap_times[k], 'text': c} for k, c in enumerate(caps)]

beats = []
ci = 0
last_end = report[-1][2]
for i, b in enumerate(BEATS):
    b = dict(b)
    n = len(b.pop('caps'))
    if b['kind'] == 'title':
        start = 0.0
    elif b['kind'] == 'outro':
        start = round(last_end + 0.35, 2)
    else:
        start = cap_times[ci]
    ci += n
    b['start'] = start
    if 'hero' in b:
        b['hero'] = A + b['hero'] + '.png'
    beats.append(b)
for i, b in enumerate(beats):
    b['end'] = beats[i + 1]['start'] if i + 1 < len(beats) else DUR
order = ['start', 'end', 'kind', 'accent', 'progressAccent', 'bg', 'bgMotion', 'transitionIn', 'eyebrow', 'heading', 'sub', 'hero', 'note', 'chapters', 'layers']
beats = [{k: b[k] for k in order if k in b} for b in beats]

spec = {'id': 'leader', 'project': 'APAT   SMART LEADER', 'level': 'L6–L8', 'audio': 'leader.wav', 'duration': DUR,
        'captions': spec_caps, 'beats': beats}
out = ROOT / 'video/src/specs/leader.json'
out.write_text(json.dumps(spec, ensure_ascii=False, indent=1))

# report
def width(s):
    return sum(1 for ch in s if unicodedata.category(ch) not in ('Mn',))
print('captions', len(caps), 'beats', len(beats))
prev = None
for k, t, te, m, skip, c in report:
    flag = ''
    if m < 0.7: flag += ' LOWMATCH'
    if prev is not None and t - prev < 1.5: flag += ' SHORTPREV'
    for line in c.split(' / '):
        if width(line) > 29: flag += f' LONG({width(line)})'
    print(f'{k:3d} {t:7.2f}-{te:7.2f} m={m:.2f}{flag}  {c}')
    prev = t
for b in beats:
    d = b['end'] - b['start']
    hl = [width(h) for h in b['heading']]
    flag = ''
    if d < 2 or d > 8.5: flag += f' DUR{d:.2f}'
    if any(w > 16 for w in hl): flag += f' HEAD{hl}'
    if b.get('sub') and width(b['sub']) > 34: flag += ' SUBLONG'
    print(f"{b['start']:7.2f} {d:5.2f} {b['kind']:6s} {b['heading']}{flag}")
