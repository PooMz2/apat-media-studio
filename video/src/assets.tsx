// Images from public/. A file that is not there yet renders a soft placeholder box with its name, never a crash.
import React from 'react';
import {getStaticFiles, Img, staticFile} from 'remotion';
import {theme} from './theme';

let known: Set<string> | null = null;
const exists = (path: string) => {
  known ??= new Set(getStaticFiles().map((f) => f.name));
  return known.has(path);
};

// "x.png" -> assets/x.png; with sub="bg": "x.jpg" -> assets/bg/x.jpg ("bg/x.jpg" also works).
export const assetPath = (src: string, sub?: string) => {
  const clean = src.replace(/^\/+/, '').replace(/^assets\//, '');
  return sub && !clean.startsWith(`${sub}/`) ? `assets/${sub}/${clean}` : `assets/${clean}`;
};

export const Placeholder: React.FC<{name: string; style?: React.CSSProperties}> = ({name, style}) => {
  const p = theme.layers.placeholder;
  return (
    <div
      style={{
        background: p.bg,
        border: p.border,
        borderRadius: p.radius,
        color: p.text,
        fontFamily: theme.font.family,
        fontWeight: 600,
        fontSize: p.size,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        textAlign: 'center',
        padding: 16,
        boxSizing: 'border-box',
        overflowWrap: 'anywhere',
        ...style,
      }}
    >
      {name}
    </div>
  );
};

// width-driven image; aspect is kept. Missing file: a w x w*ratio box (ratio guesses a portrait character/prop).
export const AssetImg: React.FC<{path: string; w: number; placeholderRatio?: number; style?: React.CSSProperties}> = ({
  path,
  w,
  placeholderRatio = 1,
  style,
}) =>
  exists(path) ? (
    <Img src={staticFile(path)} style={{width: w, height: 'auto', display: 'block', ...style}} />
  ) : (
    <Placeholder name={path.split('/').pop() ?? path} style={{width: w, height: w * placeholderRatio, ...style}} />
  );

// Full-bleed cover image (backgrounds).
export const CoverImg: React.FC<{path: string; style?: React.CSSProperties}> = ({path, style}) =>
  exists(path) ? (
    <Img src={staticFile(path)} style={{width: '100%', height: '100%', objectFit: 'cover', display: 'block', ...style}} />
  ) : (
    <div style={{width: '100%', height: '100%', background: 'linear-gradient(180deg,#4A4470,#8E7C8C 55%,#2E3550)', ...style}}>
      <Placeholder name={path.split('/').pop() ?? path} style={{position: 'absolute', left: 240, top: 860, width: 600, height: 200}} />
    </div>
  );
