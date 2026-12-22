import React from 'react';
import {AbsoluteFill, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFonts} from './fonts';
import {theme} from './theme';
loadFonts();
const Exterior: React.FC = () => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, 180], [1.0, 1.12]);
  return <AbsoluteFill style={{transform: `scale(${s})`, transformOrigin: '50% 42%'}}><Img src={staticFile('assets/bg/exterior_logo.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover'}} /></AbsoluteFill>;
};
const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: f - 6, fps, config: {damping: 14}});
  const line = interpolate(f, [30, 60], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <AbsoluteFill style={{background: 'radial-gradient(circle at 50% 42%, #ffffff 0%, #eaf6fd 55%, #cfe9f8 100%)', alignItems: 'center', justifyContent: 'center', fontFamily: theme.font.family}}>
      <Img src={staticFile('assets/brand/apat_logo.svg')} style={{width: 860, transform: `scale(${0.8 + 0.2 * p})`, opacity: p}} />
      <div style={{marginTop: 70, fontSize: 52, fontWeight: 600, color: '#231F20', opacity: line}}>เติบโตไปด้วยกัน ทีละก้าว</div>
    </AbsoluteFill>
  );
};
export const VeoTest: React.FC = () => (
  <AbsoluteFill style={{background: '#0d1030'}}>
    <Sequence durationInFrames={180}><Exterior /></Sequence>
    <Sequence from={180} durationInFrames={360}><OffthreadVideo src={staticFile('video/test_walkin.mp4')} style={{width: '100%', height: '100%', objectFit: 'cover'}} muted /></Sequence>
    <Sequence from={540} durationInFrames={180}><EndCard /></Sequence>
  </AbsoluteFill>
);
