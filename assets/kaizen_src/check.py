"""Render one still per beat (at 75% of the beat) and build contact sheets. usage: check.py [beat_index ...]"""
import json, subprocess, sys
from PIL import Image, ImageDraw
ROOT='/home/administrator/Documents/KAIZEN/'
OUT='/home/administrator/Documents/KAIZEN/video/out/kaizen'
spec=json.load(open(ROOT+'video/src/specs/kaizen.json'))
idx=[int(a) for a in sys.argv[1:]] or list(range(len(spec['beats'])))
secs=[]
for i in idx:
    b=spec['beats'][i]; secs.append(f"{b['start']+0.75*(b['end']-b['start']):.2f}")
r=subprocess.run(['node','tools/stills.mjs','kaizen',OUT]+secs,cwd=ROOT+'video',capture_output=True,text=True)
if r.returncode: print(r.stderr[-3000:]); sys.exit(1)
W,H=360,640;cols=6
for p in range(0,len(idx),12):
    sub=list(zip(idx,secs))[p:p+12];rows=(len(sub)+cols-1)//cols
    sh=Image.new('RGB',(W*cols,(H+24)*rows),(30,30,30));d=ImageDraw.Draw(sh)
    for k,(i,s) in enumerate(sub):
        im=Image.open(f'{OUT}/kaizen_{s}.png').convert('RGB').resize((W,H))
        x=(k%cols)*W;y=(k//cols)*(H+24);sh.paste(im,(x,y));d.text((x+4,y+H+4),f'#{i} t={s}',fill='yellow')
    fn=f'/tmp/claude-1000/s/179226449277/scratchpad/kz/sheet_{p//12:02d}.jpg';sh.save(fn,quality=82);print(fn)
