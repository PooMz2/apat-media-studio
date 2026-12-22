"""Set Beat.hero3d on card beats whose icon should differ from what the image name implies.
Idempotent; rerun after a spec is rebuilt. Keys are beat start times (seconds, matched to 0.05 s)."""
import json, sys
OVERRIDES = {
    'growth': {140.96: 'cap', 241.0: 'cap', 194.02: 'mentor'},
    'leader': {82.68: 'gear', 166.78: 'mentor', 130.18: 'cap'},
}
for vid, table in OVERRIDES.items():
    p = f'/home/administrator/Documents/KAIZEN/video/src/specs/{vid}.json'
    d = json.load(open(p)); hit = 0
    for b in d['beats']:
        for t, model in table.items():
            if b['kind'] == 'card' and abs(b['start'] - t) < 0.05:
                b['hero3d'] = model; hit += 1
    json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1)
    print(vid, f'{hit}/{len(table)} overrides applied')
