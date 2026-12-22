"""Write the picture order for a new v3 background (an empty location in the approved painted style) and, after it is
drawn, check its size. Drawn by Codex through tools/gen_assets.py, never OpenRouter.
  plan <name> "<location, in English>"     writes assets/manifest_v3_bg_<name>.json (2 options: <name>_a, <name>_b)
  pick <name> <a|b>                         the chosen option becomes video/public/assets/bg/<name>.jpg (used as "bg": "<name>")
Then look at it with the cast standing in it: bash tools/preview_bg.sh <name>"""
import json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); BG = f'{ROOT}/video/public/assets/bg/'
REFS = ['bg_cnc.jpg', 'bg_training.jpg', 'bg_bench_fan.jpg']   # approved v3 backgrounds, in assets/refs
a = sys.argv[1:]
if len(a) < 3 or a[0] not in ('plan', 'pick'): sys.exit(__doc__)
name = a[1]
if not (name.replace('_', '').isalnum() and name.isascii() and name.islower()): sys.exit('name: lowercase ASCII with _, e.g. warehouse')
if a[0] == 'plan':
    if os.path.exists(BG + name + '.jpg'): sys.exit(f'bg/{name}.jpg exists already: existing backgrounds are brand-locked, pick a new name')
    items = [{'id': f'bg/{name}_{v}', 'kind': 'bg', 'refs': REFS,
              'prompt': a[2] + ('. A clearly different composition from the first option.' if v == 'b' else '') +
              ' The floor line sits about 75% down the picture so standing cartoon characters fit in front of it. It is a real Thai precision-parts factory: tidy, safe, modern.'} for v in 'ab']
    p = f'{ROOT}/assets/manifest_v3_bg_{name}.json'; json.dump(items, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('wrote', os.path.relpath(p, ROOT), '- next: tools/py tools/gen_assets.py', os.path.relpath(p, ROOT))
else:
    src = BG + f'{name}_{a[2]}.jpg'
    if not os.path.exists(src): sys.exit(f'missing {src}')
    shutil.copy(src, BG + name + '.jpg'); print(f'bg/{name}.jpg ready: use "bg": "{name}" in a stage file')
