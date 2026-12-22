// npm run still -- <id> <seconds> <out.png>
import {spawnSync} from 'node:child_process';
import path from 'node:path';

const [id, sec, out] = process.argv.slice(2);
if (!id || sec === undefined || !out) {
  console.error('usage: npm run still -- <id> <seconds> <out.png>');
  process.exit(1);
}
const res = spawnSync(
  'node',
  [path.join(path.dirname(new URL(import.meta.url).pathname), 'stills.mjs'), id, path.dirname(path.resolve(out)), sec],
  {stdio: ['inherit', 'pipe', 'inherit'], encoding: 'utf8'},
);
if (res.status !== 0) process.exit(res.status ?? 1);
const produced = res.stdout.trim().split('\n').pop();
if (path.resolve(produced) !== path.resolve(out)) {
  const {renameSync} = await import('node:fs');
  renameSync(produced, out);
}
console.log(out);
