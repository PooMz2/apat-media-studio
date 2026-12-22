import fs from 'node:fs';
const src = fs.readFileSync('/home/administrator/Documents/KAIZEN/video/src/hero3d/fromPath.ts','utf8');
const exact = Object.fromEntries([...src.matchAll(/'([^']+)': '([^']+)', \/\//g)].map(m=>[m[1],m[2]]));
const kw = [...src.matchAll(/\[\/(.+?)\/, '([^']+)'\]/g)].map(m=>[new RegExp(m[1]),m[2]]);
for (const f of fs.readdirSync('/home/administrator/Documents/KAIZEN/video/src/specs')) {
  const d = JSON.parse(fs.readFileSync('/home/administrator/Documents/KAIZEN/video/src/specs/'+f,'utf8'));
  for (const b of d.beats) if (b.kind==='card') {
    const h=b.hero; if(!h){console.log(f, b.start, '(no hero)', JSON.stringify(b.heading)); continue;}
    const id=h.replace(/\.(png|jpg)$/i,''); const name=id.split('/').pop().toLowerCase().replace(/^(hero|icon)_/,'');
    const m = exact[id] ?? (kw.find(([re])=>re.test(name))||[])[1];
    console.log(f, b.start, h, '->', m ?? '2D', JSON.stringify(b.heading));
  }
}
