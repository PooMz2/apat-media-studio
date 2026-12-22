import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
// Walk in, stop and turn, raise the arm to explain, talk, lower the arm. All hand-drawn frames.
const STEP_FPS = 7;
const H = 1000;
const END = 2.4;
const TURN = 0.13;
const ground = 1420;
const speedPx = (0.33 * H * STEP_FPS) / 4;
export const ExplainTest: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const pan = interpolate(t, [0, END], [0, -400], {extrapolateRight: 'clamp'});
  const tStand = END + 4 * TURN + 0.5; // start raising the arm
  const tDown = tStand + 3.2; // start lowering it
  const th = H * 0.823;
  let src: string; let w: number; let h: number; let x = 560;
  if (t < END) {
    x = 560 - (END - t) * (speedPx - 400 / END);
    src = `walk_non/${Math.floor(t * STEP_FPS) % 8}.png`; w = (H * 460) / 560; h = H;
  } else if (t < tStand) {
    src = `turn_non/${Math.min(3, Math.floor((t - END) / TURN))}.png`; w = (th * 560) / 756; h = th;
  } else {
    const up = Math.floor((t - tStand) / 0.1);
    const down = Math.floor((t - tDown) / 0.1);
    let i: number;
    if (t >= tDown) i = Math.max(0, 3 - down);
    else if (up < 4) i = up;
    else i = -1;
    // talking: the pose is held still, only the mouth changes (0 closed, 1 open, 2 wide), with short pauses between phrases
    const MOUTH = [1, 2, 1, 0, 1, 1, 2, 1, 0, 0, 1, 2, 1, 1, 0, 1, 2, 2, 1, 0, 0, 0, 1, 1, 2, 1, 0, 1, 1, 0];
    src = i < 0 ? `talk_explain_non/${MOUTH[Math.floor((t - tStand) * 9) % MOUTH.length]}.png` : `explain_non/${i}.png`; w = (th * 760) / 704; h = th;
  }
  const breathe = t > END ? 1 + 0.005 * Math.sin((t - END) * 2.4) : 1;
  return (
    <AbsoluteFill style={{background: '#0d1030'}}>
      <Img src={staticFile('assets/bg/cnc_line.jpg')} style={{position: 'absolute', left: pan, top: -373, width: 1500, height: 2667}} />
      <div style={{position: 'absolute', left: x - 180, top: ground - 28, width: 360, height: 56, borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(10,14,40,0.45), rgba(10,14,40,0))'}} />
      <Img src={staticFile(`assets/char_v3/${src}`)} style={{position: 'absolute', left: x - w / 2, top: ground - h, width: w, height: h, transform: `scaleY(${breathe})`, transformOrigin: '50% 100%'}} />
    </AbsoluteFill>
  );
};
