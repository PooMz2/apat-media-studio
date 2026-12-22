// Pure timing model: which beats are on screen at a time, their transition windows, caption and chrome state.
import {theme} from './theme';
import type {Beat, Caption, VideoSpec} from './types';

export type BeatWindow = {
  beat: Beat;
  index: number;
  from: number; // absolute seconds the beat starts rendering (before beat.start when it fades in)
  to: number; // absolute seconds it stops rendering (after beat.end while the next beat fades in)
  transition: 'cut' | 'fade' | 'wipe';
  line: string; // progress line colour while this beat is current
};

const transitionOf = (b: Beat, i: number) => (i === 0 ? 'cut' : (b.transitionIn ?? 'fade'));

// Half-length of the overlap around a beat boundary.
export const halfOverlap = (t: 'cut' | 'fade' | 'wipe') =>
  t === 'fade' ? theme.transition.fade / 2 : t === 'wipe' ? theme.transition.wipe / 2 : 0;

// Middle of the transition into a beat: the wipe panel runs slightly ahead of the beat start, like the reference.
export const transitionCenter = (start: number, t: 'cut' | 'fade' | 'wipe') => (t === 'wipe' ? start - theme.transition.wipeLead : start);

// Wipe panel geometry at progress u (0..1): a parallelogram that sweeps left to right and covers the frame at u = 0.5.
export const wipeGeometry = (u: number) => {
  const W = theme.canvas.width;
  const lean = theme.canvas.height * theme.transition.wipeSkew;
  const panelW = W + lean;
  const left = -panelW - lean + u * (W + panelW + 2 * lean);
  // Trailing (gold) edge runs from (left + lean, top) to (left, bottom); everything left of it shows the incoming beat.
  return {lean, panelW, left};
};

export const buildWindows = (spec: VideoSpec): BeatWindow[] => {
  let line = theme.defaultLine;
  return spec.beats.map((beat, index) => {
    const transition = transitionOf(beat, index);
    const next = spec.beats[index + 1];
    const nextT = next ? transitionOf(next, index + 1) : 'cut';
    const pick = beat.progressAccent ?? beat.accent;
    line = theme.accents[pick].line ?? line;
    return {
      beat,
      index,
      transition,
      from: transitionCenter(beat.start, transition) - halfOverlap(transition),
      to: next ? transitionCenter(next.start, nextT) + halfOverlap(nextT) : beat.end,
      line,
    };
  });
};

export const currentWindow = (wins: BeatWindow[], t: number) =>
  wins.find((w) => t >= w.beat.start && t < w.beat.end) ?? wins[wins.length - 1];

export const captionAt = (captions: Caption[], t: number): {cap: Caption; index: number} | null => {
  let found: {cap: Caption; index: number} | null = null;
  captions.forEach((cap, index) => {
    if (cap.at <= t) found = {cap, index};
  });
  return found;
};

const hasChrome = (b: Beat) => b.kind === 'scene' || b.kind === 'card';

// 0..1 visibility of caption, progress line and footer: hidden on title and outro, ramped across boundaries.
export const chromeOpacity = (wins: BeatWindow[], t: number) => {
  const d = theme.transition.chrome;
  const cur = currentWindow(wins, t);
  const base = hasChrome(cur.beat) ? 1 : 0;
  const prev = wins[cur.index - 1];
  if (prev && hasChrome(prev.beat) !== hasChrome(cur.beat)) {
    const u = (t - cur.beat.start) / d + 0.5;
    if (u < 1) return Math.max(0, Math.min(1, hasChrome(cur.beat) ? u : 1 - u));
  }
  const next = wins[cur.index + 1];
  if (next && hasChrome(next.beat) !== hasChrome(cur.beat)) {
    const u = (t - next.beat.start) / d + 0.5;
    if (u > 0) return Math.max(0, Math.min(1, hasChrome(next.beat) ? u : 1 - u));
  }
  return base;
};
