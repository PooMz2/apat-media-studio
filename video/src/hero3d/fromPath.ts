import {HERO3D_MODELS} from './Hero3D';

// Card heroes are named as image paths in the specs (e.g. "growth/hero_bulb.png"). Every card icon is rendered
// as a 3D model instead; this table picks the model from the file name. First match wins; no match keeps the 2D image.
const EXACT: Record<string, string> = {
  'leader/hero_rocket': 'stairs', // the image was a staircase with a flag
};
const KEYWORDS: [RegExp, string][] = [
  [/chart_?down|down/, 'chartDown'],
  [/chart|graph|growth/, 'chartUp'],
  [/bolt|energy/, 'bolt'],
  [/trophy|cup/, 'trophy'],
  [/gear|process/, 'gear'],
  [/bulb|idea/, 'bulb'],
  [/leaf|eco/, 'leaf'],
  [/sprout|plant/, 'sprout'],
  [/robot/, 'robot'],
  [/(^|_)ai($|_)|chip/, 'chip'],
  [/cap|graduat/, 'cap'],
  [/book/, 'book'],
  [/target|goal/, 'target'],
  [/shield|safe/, 'shield'],
  [/medal|award/, 'medal'],
  [/magnif|search/, 'magnifier'],
  [/question/, 'question'],
  [/rocket/, 'rocket'],
  [/hourglass|time/, 'hourglass'],
  [/globe|network|world/, 'globe'],
  [/stair|step/, 'stairs'],
  [/team|group|people/, 'team'],
  [/mentor|hand/, 'mentor'],
  [/four|tile|mission/, 'tiles'],
  [/star/, 'star'],
  [/clock|watch/, 'clock'],
  [/coin|cost|money/, 'coins'],
  [/clipboard|check|form/, 'clipboard'],
  [/heart/, 'heart'],
];

export const heroModelFromPath = (hero?: string): string | undefined => {
  if (!hero) return undefined;
  const id = hero.replace(/\.(png|jpg)$/i, '');
  if (EXACT[id]) return EXACT[id];
  const name = (id.split('/').pop() ?? '').toLowerCase().replace(/^(hero|icon)_/, '');
  const hit = KEYWORDS.find(([re]) => re.test(name));
  return hit && HERO3D_MODELS.includes(hit[1]) ? hit[1] : undefined;
};
