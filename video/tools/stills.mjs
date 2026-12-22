// Render stills of a composition at given seconds, reusing one bundle and one browser.
// Usage: node tools/stills.mjs <compId> <outDir> <sec> [sec...]   -> <outDir>/<compId>_<sec>.png
import {bundle} from '@remotion/bundler';
import {openBrowser, renderStill, selectComposition} from '@remotion/renderer';
import {mkdirSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const [id, outDir, ...secs] = process.argv.slice(2);
if (!id || !outDir || secs.length === 0) {
  console.error('usage: node tools/stills.mjs <compId> <outDir> <sec> [sec...]');
  process.exit(1);
}
mkdirSync(outDir, {recursive: true});
const serveUrl = await bundle({entryPoint: path.join(root, 'src/index.ts'), publicDir: path.join(root, 'public')});
const browser = await openBrowser('chrome', {chromiumOptions: {gl: 'swangle'}});
const composition = await selectComposition({serveUrl, id, puppeteerInstance: browser});
for (const s of secs) {
  const frame = Math.min(composition.durationInFrames - 1, Math.round(Number(s) * composition.fps));
  const output = path.join(outDir, `${id}_${s}.png`);
  await renderStill({serveUrl, composition, frame, output, puppeteerInstance: browser, imageFormat: 'png', chromiumOptions: {gl: 'swangle'}});
  console.log(output);
}
await browser.close({silent: true});
