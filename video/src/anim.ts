// Entrance, exit and idle motion for stage layers. t is beat-local seconds.
import {Easing, spring} from 'remotion';
import {theme} from './theme';
import type {Enter, Idle} from './types';

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const easeOut = Easing.bezier(0.22, 1, 0.36, 1);
export const easeInOut = Easing.bezier(0.65, 0, 0.35, 1);

export const ramp = (t: number, start: number, dur: number, ease = easeOut) =>
  dur <= 0 ? (t >= start ? 1 : 0) : ease(clamp01((t - start) / dur));

export const popSpring = (t: number, fps: number) =>
  spring({frame: Math.max(0, t * fps), fps, config: theme.enter.pop});

export type Motion = {dx: number; dy: number; scale: number; rotate: number; opacity: number};

const still: Motion = {dx: 0, dy: 0, scale: 1, rotate: 0, opacity: 1};

// Motion of a layer `local` seconds after its entrance. x/w are only used by the walk-ins.
export const enterMotion = (enter: Enter, local: number, fps: number, x: number, w: number): Motion => {
  const e = theme.enter;
  if (local < 0) return {...still, opacity: 0};
  switch (enter) {
    case 'none':
      return still;
    case 'fade':
      return {...still, opacity: ramp(local, 0, e.fadeDur)};
    case 'pop': {
      const s = popSpring(local, fps);
      return {...still, scale: e.popFrom + (1 - e.popFrom) * s, opacity: ramp(local, 0, 0.12)};
    }
    case 'slideLeft':
    case 'slideRight':
    case 'slideUp': {
      const u = ramp(local, 0, e.slideDur);
      const d = (1 - u) * e.slideDist;
      return {
        ...still,
        dx: enter === 'slideLeft' ? d : enter === 'slideRight' ? -d : 0,
        dy: enter === 'slideUp' ? d * 0.6 : 0,
        opacity: ramp(local, 0, e.slideDur * 0.5),
      };
    }
    case 'walkInLeft':
    case 'walkInRight': {
      const u = clamp01(local / e.walkDur);
      const from = enter === 'walkInLeft' ? -w / 2 - 20 - x : theme.canvas.width + w / 2 + 20 - x;
      const walking = u < 1;
      const phase = local * e.walkStepHz * Math.PI * 2;
      return {
        ...still,
        dx: from * (1 - Easing.out(Easing.quad)(u)),
        dy: walking ? -Math.abs(Math.sin(phase / 2)) * e.walkBob * (1 - u * 0.6) : 0,
        rotate: walking ? Math.sin(phase / 2) * e.walkTilt * (1 - u) : 0,
      };
    }
  }
};

export const exitOpacity = (t: number, until: number | undefined) =>
  until === undefined ? 1 : 1 - ramp(t, until, theme.enter.exitDur, (v) => v);

export const idleMotion = (idle: Idle, t: number): Partial<Motion> => {
  const i = theme.idle;
  const wave = (period: number) => Math.sin((t / period) * Math.PI * 2);
  switch (idle) {
    case 'none':
      return {};
    case 'bob':
      return {dy: wave(i.bob.period) * i.bob.amp};
    case 'float':
      return {dy: wave(i.float.period) * i.float.amp, rotate: wave(i.float.period * 1.3) * i.float.tilt};
    case 'spin':
      return {rotate: t * i.spin.degPerSec};
    case 'pulse':
      return {scale: 1 + wave(i.pulse.period) * i.pulse.amp};
    case 'sway':
      return {rotate: wave(i.sway.period) * i.sway.deg};
  }
};

export const combine = (a: Motion, b: Partial<Motion>): Motion => ({
  dx: a.dx + (b.dx ?? 0),
  dy: a.dy + (b.dy ?? 0),
  scale: a.scale * (b.scale ?? 1),
  rotate: a.rotate + (b.rotate ?? 0),
  opacity: a.opacity * (b.opacity ?? 1),
});
