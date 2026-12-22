"""Job log for factory runs: a plan and one row per decision, so an interrupted job can be continued and a person can
see afterwards what was decided for them and on what evidence. Logs live in jobs/<id>/ and are committed.
  start "<request>" [--mode auto|step]        new job, prints its id
  plan <id> "<plan text>"                     write the plan (replaces the old plan)
  log <id> <step> <what> <why> <evidence> <result>   one decision row (result: ok, fixed, failed, skipped)
  wait <id> "<question for the person>"      the job is stopped at a hard stop
  resume <id>                                 back to running after the person answered
  done <id> ["<summary>"]                     finished
  show [id]                                   plan, rows and state of a job (default: the newest unfinished job)
  list [--all]                                unfinished jobs (all jobs with --all)"""
import csv, datetime, glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = os.path.join(ROOT, 'jobs')
COLS = ['time', 'step', 'what', 'why', 'evidence', 'result']
now = lambda: datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
def path(i, f=''): return os.path.join(J, i, f)
def meta(i): return json.load(open(path(i, 'job.json'), encoding='utf-8'))
def save(i, m): json.dump(m, open(path(i, 'job.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def jobs(): return sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(os.path.join(J, '*', 'job.json')))
def newest_open():
    o = [i for i in jobs() if meta(i)['state'] != 'done']; return o[-1] if o else None
def show(i):
    m = meta(i); print(f"job {i}  [{m['state']}]  mode {m['mode']}  started {m['started']}\nrequest: {m['request']}")
    if m.get('waiting'): print(f"waiting for the person: {m['waiting']}")
    if m.get('summary'): print(f"summary: {m['summary']}")
    if os.path.exists(path(i, 'plan.md')): print('--- plan\n' + open(path(i, 'plan.md'), encoding='utf-8').read().strip())
    rows = list(csv.DictReader(open(path(i, 'log.tsv'), encoding='utf-8'), delimiter='\t'))
    print(f'--- {len(rows)} decisions')
    for r in rows: print(f"{r['time']}  {r['step']}  [{r['result']}]  {r['what']}  | why: {r['why']}  | evidence: {r['evidence']}")
if __name__ == '__main__':
    a = sys.argv[1:]; cmd = a[0] if a else 'show'
    if cmd == 'start':
        mode = a[a.index('--mode') + 1] if '--mode' in a else 'auto'
        i = datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); os.makedirs(path(i))
        save(i, {'request': a[1], 'mode': mode, 'state': 'running', 'started': now()})
        with open(path(i, 'log.tsv'), 'w', encoding='utf-8', newline='') as f: csv.writer(f, delimiter='\t').writerow(COLS)
        print(i)
    elif cmd == 'plan': open(path(a[1], 'plan.md'), 'w', encoding='utf-8').write(a[2].strip() + '\n'); print('plan saved')
    elif cmd == 'log':
        if len(a) != 7: sys.exit('log needs: <id> <step> <what> <why> <evidence> <result>')
        with open(path(a[1], 'log.tsv'), 'a', encoding='utf-8', newline='') as f:
            csv.writer(f, delimiter='\t').writerow([now()] + [x.replace('\t', ' ').replace('\n', ' ') for x in a[2:]])
    elif cmd in ('wait', 'resume', 'done'):
        m = meta(a[1]); m['state'] = {'wait': 'waiting', 'resume': 'running', 'done': 'done'}[cmd]
        m.pop('waiting', None)
        if cmd == 'wait': m['waiting'] = a[2]
        if cmd == 'done': m['finished'] = now(); m['summary'] = a[2] if len(a) > 2 else ''
        save(a[1], m); print(a[1], m['state'])
    elif cmd == 'show':
        i = a[1] if len(a) > 1 else newest_open()
        if not i: print('no unfinished job'); sys.exit(0)
        show(i)
    elif cmd == 'list':
        for i in jobs():
            m = meta(i)
            if m['state'] != 'done' or '--all' in a: print(f"{i}  [{m['state']}]  {m['request'][:70]}" + (f"  -> waiting: {m['waiting']}" if m.get('waiting') else ''))
    else: print(__doc__); sys.exit(2)
