// Text that never leaves the safe box: shrinks to fit one line, and below minSize wraps at minSize instead.
import React from 'react';
import {theme} from './theme';

let ctx: CanvasRenderingContext2D | null = null;
export const measure = (text: string, size: number, weight: number) => {
  if (typeof document === 'undefined') return text.length * size * 0.5;
  ctx ??= document.createElement('canvas').getContext('2d');
  if (!ctx) return text.length * size * 0.5;
  ctx.font = `${weight} ${size}px ${theme.font.family}`;
  return ctx.measureText(text).width;
};

// Largest size <= size at which every line fits maxW. Below minSize: wrap at minSize, or (canWrap=false) keep shrinking.
export const fitSize = (lines: string[], size: number, minSize: number, weight: number, maxW: number, canWrap = true) => {
  const widest = Math.max(1, ...lines.map((l) => measure(l, size, weight)));
  const fitted = Math.min(size, (size * maxW) / widest);
  if (fitted >= minSize || !canWrap) return {size: fitted, wrap: false};
  return {size: minSize, wrap: true};
};

export const FitLine: React.FC<{
  text: string;
  size: number;
  minSize: number;
  weight: number;
  color: string;
  maxW?: number;
  lineHeight?: number;
  canWrap?: boolean; // false for text in fixed slots (headings): it shrinks to stay on one line instead
  style?: React.CSSProperties;
}> = ({text, size, minSize, weight, color, maxW = theme.canvas.width - 2 * theme.safeX, lineHeight, canWrap = true, style}) => {
  const fit = fitSize([text], size, minSize, weight, maxW, canWrap);
  return (
    <div
      style={{
        fontFamily: theme.font.family,
        fontWeight: weight,
        fontSize: fit.size,
        lineHeight: `${lineHeight ? (lineHeight * fit.size) / size : fit.size * 1.1}px`,
        color,
        maxWidth: maxW,
        whiteSpace: fit.wrap ? 'normal' : 'nowrap',
        textAlign: 'center',
        ...style,
      }}
    >
      {text}
    </div>
  );
};
