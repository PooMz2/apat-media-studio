// Preview of one three.js model as a v3 prop: the model at two prop sizes over a v3 background, for checking a new
// or changed model before it goes into a clip. Rendered by tools/preview3d.sh.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Hero3D} from './hero3d/Hero3D';
import {popSpring} from './anim';

export type Model3DPreviewProps = {model: string; bg: string};
export const Model3DPreview: React.FC<Model3DPreviewProps> = ({model, bg}) => {
  const f = useCurrentFrame(); const {fps} = useVideoConfig(); const t = f / fps; const s = Math.min(popSpring(t, fps), 1);
  return (
    <AbsoluteFill>
      <Img src={staticFile(`assets/bg/${bg}`)} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
      <div style={{position: 'absolute', left: 60, top: 120, width: 560, height: 560, filter: 'drop-shadow(0 12px 22px rgba(8,8,30,0.45))'}}><Hero3D model={model} t={t} appear={s} size={560} decor={false} /></div>
      <div style={{position: 'absolute', left: 680, top: 300, width: 300, height: 300, filter: 'drop-shadow(0 12px 22px rgba(8,8,30,0.45))'}}><Hero3D model={model} t={t} appear={s} size={300} decor={false} /></div>
    </AbsoluteFill>
  );
};
