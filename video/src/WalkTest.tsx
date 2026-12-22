import React from 'react';
import {AbsoluteFill, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
// Hand-drawn walk cycles (8 drawings each). Ground speed is derived from the stride so feet do not slide.
const STEP_FPS = 7; // drawings per second
const STRIDE = 0.33; // one step, as a share of the canvas height
const speed = (h: number) => (STRIDE * h * STEP_FPS) / 4;
const Walker: React.FC<{who: string; x: number; ground: number; h: number; t: number; phase?: number}> = ({who, x, ground, h, t, phase = 0}) => {
  const i = (Math.floor(t * STEP_FPS) + phase) % 8;
  const w = (h * 460) / 560;
  return (
    <>
      <div style={{position: 'absolute', left: x - w * 0.4, top: ground - h * 0.03, width: w * 0.8, height: h * 0.06, borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(10,14,40,0.45), rgba(10,14,40,0))'}} />
      <Img src={staticFile(`assets/char_v3/walk_${who}/${i}.png`)} style={{position: 'absolute', left: x - w / 2, top: ground - h, width: w, height: h}} />
    </>
  );
};
const Solo: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const H = 1000;
  const END = 2.4;
  const ground = 1420;
  const pan = interpolate(t, [0, END], [0, -400], {extrapolateRight: 'clamp'});
  const x = 560 - Math.max(0, END - t) * (speed(H) - 400 / END);
  const turn = Math.min(3, Math.max(0, Math.floor((t - END) / 0.13)));
  const th = (H * 0.823 * 756) / 756;
  const tw = (th * 560) / 756;
  const breathe = t > END + 0.5 ? 1 + 0.006 * Math.sin((t - END) * 2.4) : 1;
  return (
    <AbsoluteFill>
      <Img src={staticFile('assets/bg/cnc_line.jpg')} style={{position: 'absolute', left: pan, top: -373, width: 1500, height: 2667}} />
      {t < END ? <Walker who="non" x={x} ground={ground} h={H} t={t} /> : (
        <>
          <div style={{position: 'absolute', left: 560 - 180, top: ground - 28, width: 360, height: 56, borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(10,14,40,0.45), rgba(10,14,40,0))'}} />
          <Img src={staticFile(`assets/char_v3/turn_non/${turn}.png`)} style={{position: 'absolute', left: 560 - tw / 2, top: ground - th, width: tw, height: th, transform: `scaleY(${breathe})`, transformOrigin: '50% 100%'}} />
        </>
      )}
    </AbsoluteFill>
  );
};
const Group: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const H = 600;
  const cast = ['non', 'fa', 'may', 'ton'];
  return (
    <AbsoluteFill>
      <Img src={staticFile('assets/bg/cnc_line.jpg')} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920}} />
      {cast.map((who, k) => <Walker key={who} who={who} x={-160 - k * 300 + t * speed(H)} ground={1380 + (k % 2) * 40} h={H} t={t} phase={k * 3} />).reverse()}
    </AbsoluteFill>
  );
};
export const WalkTest: React.FC = () => (
  <AbsoluteFill style={{background: '#0d1030'}}>
    <Sequence durationInFrames={330}><Solo /></Sequence>
    <Sequence from={330} durationInFrames={390}><Group /></Sequence>
  </AbsoluteFill>
);
