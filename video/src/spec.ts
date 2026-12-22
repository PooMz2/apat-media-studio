// Boundary check for src/specs/*.json. Returns readable problems instead of letting a bad spec render garbage.
import type {VideoSpec} from './types';

const kinds = ['scene', 'card', 'title', 'outro'];
const layerTypes = ['img', 'bubble', 'sign', 'check', 'ring', 'callout', 'checklist', 'bars', 'steps', 'chips', 'stat'];

export const checkSpec = (raw: unknown, file: string): {spec: VideoSpec; problems: string[]} => {
  const spec = raw as VideoSpec;
  const problems: string[] = [];
  const need = (ok: unknown, msg: string) => {
    if (!ok) problems.push(`${file}: ${msg}`);
  };
  need(typeof spec?.id === 'string', 'id missing');
  need(typeof spec?.duration === 'number' && spec.duration > 0, 'duration must be > 0');
  need(typeof spec?.audio === 'string', 'audio missing');
  need(Array.isArray(spec?.captions), 'captions must be an array');
  need(Array.isArray(spec?.beats) && spec.beats.length > 0, 'beats must be a non-empty array');
  if (problems.length) return {spec, problems};
  spec.beats.forEach((b, i) => {
    const where = `beat ${i} (${b.start}s)`;
    need(kinds.includes(b.kind), `${where}: unknown kind "${b.kind}"`);
    need(b.end > b.start, `${where}: end must be after start`);
    need(Array.isArray(b.heading), `${where}: heading must be an array of 1-2 lines`);
    if (i === 0) need(b.start === 0, 'first beat must start at 0');
    else need(Math.abs(b.start - spec.beats[i - 1].end) < 1e-6, `${where}: starts at ${b.start} but previous beat ends at ${spec.beats[i - 1].end}`);
    (b.layers ?? []).forEach((l, j) => need(layerTypes.includes(l.type), `${where} layer ${j}: unknown type "${l.type}"`));
  });
  const last = spec.beats[spec.beats.length - 1];
  need(Math.abs(last.end - spec.duration) < 0.05, `last beat ends at ${last.end}, duration is ${spec.duration}`);
  spec.captions.forEach((c, i) => {
    if (i > 0) need(c.at >= spec.captions[i - 1].at, `caption ${i} at ${c.at}s is before the previous one`);
    need((c.text.match(/\n/g) ?? []).length <= 1, `caption ${i} at ${c.at}s has more than 2 lines`);
  });
  return {spec, problems};
};
