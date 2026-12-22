// One still per scene of each v3 clip, at a late moment of the scene (while its last line is spoken), then a contact sheet per clip.
// usage: node tools/stills_v3.cjs <out_dir> <clip> [<clip> ...]
const {createRequire} = require('module');
const V = require('path').resolve(__dirname, '..', 'video') + '/';
const r = createRequire(V + 'package.json');
const {bundle} = r('@remotion/bundler'); const {selectComposition, renderStill} = r('@remotion/renderer');
(async () => {
  const [out, ...clips] = process.argv.slice(2);
  const url = await bundle({entryPoint: V + 'src/index.ts'});
  for (const c of clips) {
    const tl = require(V + `src/v3/timeline_${c}.json`);
    const comp = await selectComposition({serveUrl: url, id: `v3-${c}`, chromiumOptions: {gl: 'swangle'}});
    for (const s of tl.scenes) {
      const l = s.lines[s.lines.length - 1];
      await renderStill({serveUrl: url, composition: comp, frame: Math.round((l.start + (l.end - l.start) * 0.6) * 60), output: `${out}/${c}_${String(s.n).padStart(2, '0')}.jpg`, imageFormat: 'jpeg', scale: 0.4, chromiumOptions: {gl: 'swangle'}});
    }
    console.log('done', c);
  }
})().catch((e) => { console.error(e); process.exit(1); });
