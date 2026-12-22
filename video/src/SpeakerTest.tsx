import React from 'react';
import {AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Speaker} from './Speaker';
import {loadFonts} from './fonts';
import {theme} from './theme';
loadFonts();
const LABEL: [number, string][] = [[0.4, 'ยกมืออีกข้าง'], [3.1, 'ชี้'], [5.8, 'คิด'], [8.5, 'ยกนิ้ว']];
const Pair: React.FC<{a: string; b: string}> = ({a, b}) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const label = [...LABEL].reverse().find(([s]) => t >= s)?.[1] ?? '';
  return (
    <AbsoluteFill style={{fontFamily: theme.font.family}}>
      <Img src={staticFile('assets/bg/cnc_line.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover'}} />
      <Speaker who={a} x={300} ground={1430} h={780} t={t} cues={[{from: 0.8, to: 2.7, action: 'explainL'}, {from: 6.2, to: 8.1, action: 'think', silent: true}]} />
      <Speaker who={b} x={780} ground={1430} h={780} t={t} cues={[{from: 3.5, to: 5.4, action: 'point'}, {from: 8.9, to: 10.6, action: 'thumbs'}]} />
      <div style={{position: 'absolute', top: 150, width: '100%', textAlign: 'center', color: '#fff', fontWeight: 700, fontSize: 64, textShadow: '0 4px 18px rgba(0,0,0,0.6)'}}>{label}</div>
    </AbsoluteFill>
  );
};
export const SpeakerTest: React.FC = () => (
  <AbsoluteFill style={{background: '#0d1030'}}>
    <Sequence durationInFrames={690}><Pair a="non" b="ton" /></Sequence>
    <Sequence from={690} durationInFrames={690}><Pair a="may" b="fa" /></Sequence>
    <Sequence from={1380} durationInFrames={690}><Pair a="ton" b="non" /></Sequence>
    <Sequence from={2070} durationInFrames={690}><Pair a="fa" b="may" /></Sequence>
  </AbsoluteFill>
);
