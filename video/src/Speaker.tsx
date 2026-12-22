import React from 'react';
import {Img, random, staticFile} from 'remotion';
import blinkFiles from './charV3Blink.json';
// A standing character made of hand-drawn frames (assets/char_v3/<action>_<who>/0..4 and talk_<action>_<who>/0..2).
// For each cue it raises into the action over 4 drawings, holds the pose still while only the mouth changes,
// then lowers again. It blinks now and then wherever a closed-eye frame exists.
export type Action = 'explain' | 'explainL' | 'point' | 'think' | 'thumbs' | 'surprise' | 'cheer' | 'hips' | 'wave' | 'realize';
export type Cue = {from: number; to: number; action: Action; silent?: boolean};
const HAS_BLINK = new Set(blinkFiles as string[]);
const MOUTH = [1, 2, 1, 0, 1, 1, 2, 1, 0, 0, 1, 2, 1, 1, 0, 1, 2, 2, 1, 0, 0, 0, 1, 1, 2, 1, 0, 1, 1, 0];
const STEP = 0.1; // seconds per arm drawing
const isBlinking = (t: number, seed: string) => {
  const k = Math.floor(t / 3.2);
  const at = k * 3.2 + 0.4 + random(`${seed}-${k}`) * 2.4;
  return t >= at && t < at + 0.13;
};
export const Speaker: React.FC<{who: string; x: number; ground: number; h: number; t: number; cues: Cue[]; mouth?: (t: number) => number; lift?: number}> = ({who, x, ground, h, t, cues, mouth, lift = 0}) => {
  const w = (h * 900) / 704;
  const idle = cues.find((c) => t < c.to + 4 * STEP)?.action ?? cues[cues.length - 1]?.action ?? 'explain';
  let file = `${idle}_${who}/0`;
  for (const c of cues) {
    if (t < c.from - 4 * STEP || t >= c.to + 4 * STEP) continue;
    if (t < c.from) file = `${c.action}_${who}/${Math.max(0, 4 - Math.ceil((c.from - t) / STEP))}`;
    else if (t >= c.to) file = `${c.action}_${who}/${Math.max(0, 2 - Math.floor((t - c.to) / STEP))}`;
    else if (c.silent) file = `${c.action}_${who}/3`;
    else file = `talk_${c.action}_${who}/${mouth ? mouth(t) : MOUTH[Math.floor((t - c.from) * 9) % MOUTH.length]}`;
  }
  if (isBlinking(t, who) && HAS_BLINK.has(`${file}b`)) file += 'b';
  const breathe = 1 + 0.005 * Math.sin(t * 2.4 + x);
  return (
    <>
      <div style={{position: 'absolute', left: x - h * 0.2, top: ground - h * 0.03, width: h * 0.4, height: h * 0.06, borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(10,14,40,0.45), rgba(10,14,40,0))'}} />
      <Img src={staticFile(`assets/char_v3/${file}.png`)} style={{position: 'absolute', left: x - w / 2, top: ground - h, width: w, height: h, transform: `translateY(${-lift}px) scaleY(${breathe})`, transformOrigin: '50% 100%'}} />
    </>
  );
};
