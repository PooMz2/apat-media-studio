"""Validate scripts_v3/*.json and render one readable review file. usage: script_review.py [ids...]"""
import json, sys, os
N={k:v['name'] for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','video','src','v3','characters.json'),encoding='utf-8')).items() if not k.startswith('_')}
ids=sys.argv[1:] or [k for k in json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets','clips_v3.json'))) if not k.startswith('_')]
out=[]
for i in ids:
    p=f'scripts_v3/{i}.json'
    if not os.path.exists(p): print(i,'MISSING'); continue
    d=json.load(open(p)); tot=0; bad=[]; who={}
    out.append(f"# {d['title']}\n")
    ch=None
    for s in d['scenes']:
        if s['chapter']!=ch: ch=s['chapter']; out.append(f"\n## บท: {ch}\n")
        out.append(f"\n**ฉาก {s['n']} · {s['heading']}** ({s['sub']})\n")
        if len(s['heading'])>18 or len(s['sub'])>30: bad.append(('len',s['n']))
        for l in s['lines']:
            tot+=len(l['text']); who[l['who']]=who.get(l['who'],0)+len(l['text'])
            if l['who'] not in N or len(l['text'])>90: bad.append((s['n'],l['who'],len(l['text'])))
            out.append(f"- {N.get(l['who'],l['who'])}: {l['text']}")
    out.append(f"\nข้อความปิดท้าย: {d.get('tagline')}\n\n---\n")
    print(i,'scenes',len(d['scenes']),'chars',tot,'~%d:%02d'%divmod(int(tot/10*1.18),60),who,'BAD' if bad else 'ok',bad)
open('scripts_v3/REVIEW.md','w').write('\n'.join(out))
