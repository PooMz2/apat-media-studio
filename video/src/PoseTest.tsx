import React from 'react';
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Speaker} from './Speaker';
import {loadFonts} from './fonts';
import {theme} from './theme';
loadFonts();
const LABEL: [number, string][] = [[0.4, 'ตกใจ'], [3.1, 'ดีใจ ชูมือ'], [5.8, 'เท้าเอว'], [8.5, 'โบกมือ'], [11.2, 'อ๋อ ไม่รู้มาก่อน']];
const Pair: React.FC<{a: string; b: string}> = ({a, b}) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const label = [...LABEL].reverse().find(([s]) => t >= s)?.[1] ?? '';
  return (
    <AbsoluteFill style={{fontFamily: theme.font.family}}>
      <Img src={staticFile('assets/bg/cnc_line.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover'}} />
      <Speaker who={a} x={300} ground={1430} h={780} t={t} cues={[{from: 0.8, to: 2.7, action: 'surprise'}, {from: 6.2, to: 8.1, action: 'hips'}, {from: 11.6, to: 13.5, action: 'realize'}]} />
      <Speaker who={b} x={780} ground={1430} h={780} t={t} cues={[{from: 3.5, to: 5.4, action: 'cheer'}, {from: 8.9, to: 10.6, action: 'wave'}]} />
      <div style={{position: 'absolute', top: 150, width: '100%', textAlign: 'center', color: '#fff', fontWeight: 700, fontSize: 64, textShadow: '0 4px 18px rgba(0,0,0,0.6)'}}>{label}</div>
    </AbsoluteFill>
  );
};
export const PoseTest: React.FC = () => (
  <AbsoluteFill style={{background: '#0d1030'}}>
    <Sequence durationInFrames={870}><Pair a="non" b="ton" /></Sequence>
    <Sequence from={870} durationInFrames={870}><Pair a="may" b="fa" /></Sequence>
    <Sequence from={1740} durationInFrames={870}><Pair a="ton" b="non" /></Sequence>
    <Sequence from={2610} durationInFrames={870}><Pair a="fa" b="may" /></Sequence>
  </AbsoluteFill>
);
