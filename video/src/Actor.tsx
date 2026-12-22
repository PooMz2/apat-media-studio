// A character that moves: walks in, changes pose with a settle, breathes, blinks, and moves its mouth while it speaks.
// Each pose is three images in public/assets/actor: <pose>.png, <pose>_blink.png, <pose>_shut.png (tools/face_variants.py).
import React from 'react';
import {Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

export type PoseCue = {t: number; pose: string; keepOpen?: boolean};
export type TalkCue = {start: number; end: number; mouth: number[]};
export type ActorProps = {
  poses: PoseCue[];
  talk?: TalkCue[];
  x: number; // centre of the feet
  y: number; // ground line
  h: number; // drawn height in px
  aspect: Record<string, number>; // pose -> width / height
  enter?: {from: number; start: number; end: number};
  seed?: number;
};

const MOUTH_BLOCK = 5; // frames per mouth sample, matches tools/actor_test_build.py
const rand = (n: number) => {
  const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return v - Math.floor(v);
};

export const Actor: React.FC<ActorProps> = ({poses, talk = [], x, y, h, aspect, enter, seed = 1}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;

  let idx = 0;
  poses.forEach((p, i) => {
    if (t >= p.t) idx = i;
  });
  const cur = poses[idx];
  const prev = idx > 0 ? poses[idx - 1] : null;
  const since = Math.round((t - cur.t) * fps);

  // Blink: one every 2.6-4.6 s, 7 frames long, never in the first half second of a pose.
  let blinking = false;
  for (let k = 0, at = 1.1 + rand(seed) * 1.5; at < t + 1; k++, at += 2.6 + rand(seed + k * 7.3) * 2.0) {
    const f = Math.round((t - at) * fps);
    if (f >= 0 && f < 7) blinking = true;
  }

  const line = talk.find((c) => t >= c.start && t < c.end);
  const mouthOpen = line ? line.mouth[Math.floor(((t - line.start) * fps) / MOUTH_BLOCK)] === 1 : false;
  const variant = blinking ? '_blink' : line ? (mouthOpen ? '' : '_shut') : cur.keepOpen ? '' : '_shut';

  // Walk in: body bobs twice a second and leans with each step.
  let dx = 0;
  let bob = 0;
  let lean = 0;
  if (enter) {
    const p = interpolate(t, [enter.start, enter.end], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
    const eased = p < 1 ? p : 1;
    dx = (enter.from - x) * (1 - eased);
    if (p > 0 && p < 1) {
      const step = (t - enter.start) * 2.2;
      bob = -Math.abs(Math.sin(step * Math.PI)) * 16;
      lean = Math.sin(step * Math.PI * 2) * 1.6;
    }
  }

  // Pose change: anticipation squash, overshoot, settle.
  const settle = prev ? spring({frame: since, fps, config: {damping: 9, stiffness: 150, mass: 0.7}}) : 1;
  const squashY = prev ? interpolate(settle, [0, 1], [0.94, 1]) : 1;
  const squashX = prev ? interpolate(settle, [0, 1], [1.035, 1]) : 1;
  const fade = prev ? interpolate(since, [0, 4], [0, 1], {extrapolateRight: 'clamp'}) : 1;

  // Always alive: breathing and a slow sway; a small head-led nod on each open-mouth beat.
  const breathe = 1 + Math.sin(t * Math.PI * 2 * 0.28 + seed) * 0.006;
  const sway = Math.sin(t * Math.PI * 2 * 0.17 + seed * 2) * 0.35;
  const talkBob = line ? (mouthOpen ? -5 : 0) : 0;
  const talkLean = line ? Math.sin((t - line.start) * Math.PI * 2 * 0.9) * 0.7 : 0;

  const draw = (pose: string, v: string, opacity: number) => {
    const w = h * (aspect[pose] ?? 0.45);
    return (
      <Img
        key={pose + v}
        src={staticFile(`assets/actor/${pose}${v}.png`)}
        style={{position: 'absolute', left: -w / 2, top: -h, width: w, height: h, opacity}}
      />
    );
  };

  return (
    <div style={{position: 'absolute', left: x + dx, top: y, width: 0, height: 0}}>
      <div
        style={{
          position: 'absolute', left: -h * 0.2, top: -h * 0.03, width: h * 0.4, height: h * 0.06, borderRadius: '50%',
          background: 'radial-gradient(closest-side, rgba(10,14,40,0.45), rgba(10,14,40,0))',
          transform: `scaleX(${1 + bob / 90})`,
        }}
      />
      <div
        style={{
          position: 'absolute', left: 0, top: 0,
          transformOrigin: '0px 0px',
          transform: `translateY(${bob + talkBob}px) rotate(${lean + sway + talkLean}deg) scale(${squashX}, ${squashY * breathe})`,
        }}
      >
        {prev && fade < 1 ? draw(prev.pose, prev.keepOpen ? '' : '_shut', 1 - fade) : null}
        {draw(cur.pose, variant, fade)}
      </div>
    </div>
  );
};
