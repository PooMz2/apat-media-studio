// A background with two cast members standing in it at the v3 two-person size, for checking a new background's floor
// line, light and calm text areas before it goes into a clip. Rendered by tools/preview_bg.sh.
import React from 'react';
import {AbsoluteFill, Img, staticFile} from 'remotion';
import {Speaker} from './Speaker';

export type BgPreviewProps = {bg: string; who: string[]};
export const BgPreview: React.FC<BgPreviewProps> = ({bg, who}) => (
  <AbsoluteFill>
    <Img src={staticFile(`assets/bg/${bg}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 480, border: '6px dashed rgba(255,255,255,0.7)'}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 1540, bottom: 0, border: '6px dashed rgba(255,255,255,0.7)'}} />
    {who.slice(0, 2).map((w, i) => <Speaker key={w} who={w} x={i ? 790 : 290} ground={1500} h={760} t={0} cues={[]} />)}
  </AbsoluteFill>
);
