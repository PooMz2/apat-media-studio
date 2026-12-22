"""Where every v3 clip stands, for the factory's status and /apat-media-catchup. Reads only; renders nothing.
For each clip: is the render up to date with its sources (render_v3.sh --dry), is output/V3 the same file as the
render, is output/V3-LINE newer than output/V3, and (with --share) is the office share copy the same size.
Then unfinished jobs (tools/joblog.py) and uncommitted source changes.
usage: status_v3.py [--share]"""
import json, os, subprocess, sys, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
CLIPS = {k: v for k, v in json.load(open(f'{ROOT}/assets/clips_v3.json', encoding='utf-8')).items() if not k.startswith('_')}
SHARE = 'smb://192.168.0.6/activity/APAT_สื่อ'
day = lambda p: datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime('%Y-%m-%d %H:%M') if os.path.exists(p) else '-'
dry = subprocess.run(['bash', f'{ROOT}/tools/render_v3.sh', '--dry'], capture_output=True, text=True).stdout
need = {l.split(':')[0] for l in dry.splitlines() if 'needs render' in l}
def share_size(sub, name):
    r = subprocess.run(['gio', 'info', '-a', 'standard::size', f'{SHARE}/{sub}/{name}'], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return next((int(l.split()[-1]) for l in r.stdout.splitlines() if 'standard::size' in l), None)
print('clip      render            output/V3         LINE      share     note')
for c, name in CLIPS.items():
    f = f'APAT-{name}-Story-v3.mp4'; v3, line, out = f'{ROOT}/output/V3/{f}', f'{ROOT}/output/V3-LINE/APAT-{name}-v3-LINE.mp4', f'{ROOT}/video/out/v3-{c}.mp4'
    notes = []
    if c in need: notes.append('sources changed: render again')
    if os.path.exists(out) and os.path.exists(v3) and os.path.getsize(out) != os.path.getsize(v3): notes.append('new render not delivered')
    ln = 'none' if not os.path.exists(line) else 'ok' if not os.path.exists(v3) or os.path.getmtime(line) >= os.path.getmtime(v3) - 120 else 'old'
    sh = '-'
    if '--share' in sys.argv and os.path.exists(v3):
        s = share_size('V3', f); sh = 'ok' if s == os.path.getsize(v3) else ('none' if s is None else 'differs')
    print(f"{c:9} {day(out):17} {day(v3):17} {ln:9} {sh:9} {'; '.join(notes) or 'ok'}")
import joblog
open_jobs = [i for i in joblog.jobs() if joblog.meta(i)['state'] != 'done'] if os.path.isdir(joblog.J) else []
print(f'\nunfinished jobs: {len(open_jobs)}')
for i in open_jobs:
    m = joblog.meta(i); print(f"  {i} [{m['state']}] {m['request'][:60]}" + (f" -> waiting: {m['waiting']}" if m.get('waiting') else ''))
g = subprocess.run(['git', '-C', ROOT, 'status', '--short'], capture_output=True, text=True).stdout.splitlines()
print(f'uncommitted changes: {len(g)}' + (''.join(f'\n  {l}' for l in g[:10])))
