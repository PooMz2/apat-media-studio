// Stage layers. Each one is a pure function of (layer, beat-local time, accent).
import React from 'react';
import {AssetImg, assetPath} from './assets';
import {clamp01, combine, enterMotion, exitOpacity, idleMotion, popSpring, ramp, type Motion} from './anim';
import {theme} from './theme';
import {FitLine} from './text';
import type {Accent, Enter, Layer} from './types';

type Ctx = {t: number; fps: number; accent: Accent};
const font = theme.font.family;
const L = theme.layers;
const acc = (a: Accent) => theme.accents[a];

const defaultEnter = (layer: Layer): Enter =>
  ['img', 'bubble', 'sign', 'check', 'stat', 'checklist'].includes(layer.type) ? 'pop' : 'fade';

// Positions a layer's content centred on (x, y) and applies enter, idle and exit motion.
const Shell: React.FC<{
  layer: Layer;
  ctx: Ctx;
  x: number;
  y: number;
  w?: number;
  origin?: string;
  children: React.ReactNode;
}> = ({layer, ctx, x, y, w = 0, origin = 'center', children}) => {
  const local = ctx.t - (layer.at ?? 0);
  const enter = layer.enter ?? defaultEnter(layer);
  let m: Motion = enterMotion(enter, local, ctx.fps, x, w);
  m = combine(m, idleMotion(layer.idle ?? 'none', Math.max(0, local)));
  const opacity = m.opacity * exitOpacity(ctx.t, layer.until);
  if (opacity <= 0.001) return null;
  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        zIndex: layer.z ?? 0,
        opacity,
        transform: `translate(-50%, -50%) translate(${m.dx}px, ${m.dy}px) rotate(${m.rotate}deg) scale(${m.scale})`,
        transformOrigin: origin,
      }}
    >
      {children}
    </div>
  );
};

const CheckMark: React.FC<{size: number; color: string; draw?: number}> = ({size, color, draw = 1}) => (
  <svg width={size} height={size} viewBox="0 0 100 100" style={{display: 'block'}}>
    <path
      d="M27 52 L44 68 L74 35"
      fill="none"
      stroke={color}
      strokeWidth={11}
      strokeLinecap="round"
      strokeLinejoin="round"
      pathLength={1}
      strokeDasharray={1}
      strokeDashoffset={1 - draw}
    />
  </svg>
);

const Badge: React.FC<{size: number; t: number; fps: number}> = ({size, t, fps}) => {
  const c = L.check;
  const s = popSpring(t, fps);
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius: '50%',
        background: c.fill,
        border: `${Math.max(3, size * 0.06)}px solid ${c.ring}`,
        boxSizing: 'border-box',
        transform: `scale(${0.2 + 0.8 * s})`,
        boxShadow: '0 6px 18px rgba(10,20,30,0.35)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <CheckMark size={size * 0.9} color={c.mark} draw={ramp(t, 0.08, 0.3)} />
    </div>
  );
};

const Bubble: React.FC<{layer: Extract<Layer, {type: 'bubble'}>; accent: Accent}> = ({layer, accent}) => {
  const b = L.bubble;
  const fill = layer.tone === 'accent' ? acc(accent).bubble : b.light;
  const tailX = `${(layer.tail === 'left' ? b.tailAt : 1 - b.tailAt) * 100}%`;
  return (
    <div style={{position: 'relative', filter: `drop-shadow(${b.shadow})`}}>
      <div
        style={{
          background: fill,
          borderRadius: b.radius,
          padding: `${b.padY}px ${b.padX}px`,
          maxWidth: b.maxW,
          minWidth: b.minW,
          boxSizing: 'border-box',
          fontFamily: font,
          fontWeight: b.weight,
          fontSize: b.size,
          lineHeight: 1.35,
          color: theme.colors.ink,
          textAlign: 'center',
          whiteSpace: 'pre-line',
          width: 'max-content',
        }}
      >
        {layer.text}
      </div>
      {layer.tail !== 'none' && (
        <div
          style={{
            position: 'absolute',
            left: tailX,
            bottom: -b.tail + 6,
            width: 0,
            height: 0,
            borderLeft: `${b.tail * 0.6}px solid transparent`,
            borderRight: `${b.tail * 0.6}px solid transparent`,
            borderTop: `${b.tail}px solid ${fill}`,
            transform: `translateX(-50%) skewX(${layer.tail === 'left' ? 25 : -25}deg)`,
          }}
        />
      )}
    </div>
  );
};

const Sign: React.FC<{lines: string[]}> = ({lines}) => {
  const s = L.sign;
  return (
    <div style={{position: 'relative', filter: 'drop-shadow(0 8px 16px rgba(10,10,30,0.35))'}}>
      <div
        style={{
          background: s.paper,
          borderRadius: s.radius,
          padding: `${s.padY}px ${s.padX}px`,
          fontFamily: font,
          fontWeight: s.weight,
          textAlign: 'center',
          border: '3px solid rgba(28,35,64,0.85)',
          width: 'max-content',
        }}
      >
        {lines.map((line, i) => (
          <div
            key={i}
            style={{fontSize: i === 0 ? s.size : s.sizeBig, color: i === 0 ? s.ink : s.accentInk, lineHeight: 1.3}}
          >
            {line}
          </div>
        ))}
      </div>
      <div
        style={{
          position: 'absolute',
          left: '50%',
          top: -14,
          width: 90,
          height: 26,
          background: s.tape,
          opacity: 0.92,
          transform: 'translateX(-50%) rotate(-2deg)',
          borderRadius: 3,
        }}
      />
    </div>
  );
};

const Ring: React.FC<{r: number; t: number; accent: Accent}> = ({r, t, accent}) => {
  const g = L.ring;
  const color = acc(accent).heading;
  const draw = ramp(t, 0, g.draw);
  const size = r * 2 + 40;
  const spin = t * 40;
  const end = ((spin + 270 * draw - 90) * Math.PI) / 180;
  return (
    <svg width={size} height={size} style={{display: 'block', overflow: 'visible', filter: `drop-shadow(0 0 10px ${g.glow})`}}>
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(255,255,255,0.45)" strokeWidth={g.width * 0.5} opacity={draw} />
      <circle
        cx={size / 2}
        cy={size / 2}
        r={r}
        fill="none"
        stroke={color}
        strokeWidth={g.width}
        strokeLinecap="round"
        pathLength={360}
        strokeDasharray={`${270 * draw} 360`}
        transform={`rotate(${spin - 90} ${size / 2} ${size / 2})`}
      />
      <g transform={`translate(${size / 2 + r * Math.cos(end)} ${size / 2 + r * Math.sin(end)}) scale(${0.6 + 0.4 * Math.sin(t * 6)})`}>
        <path d="M0 -16 L4 -4 L16 0 L4 4 L0 16 L-4 4 L-16 0 L-4 -4 Z" fill={color} opacity={draw} />
      </g>
    </svg>
  );
};

const Callout: React.FC<{title: string; text?: string; accent: Accent}> = ({title, text, accent}) => {
  const c = L.callout;
  return (
    <div
      style={{
        width: c.w,
        padding: `${c.padY}px 24px`,
        boxSizing: 'border-box',
        borderRadius: c.radius,
        background: c.bg,
        border: `2px solid ${c.border}`,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
      }}
    >
      <FitLine text={title} size={c.titleSize} minSize={28} weight={c.weight} color={acc(accent).heading} maxW={c.w - 48} lineHeight={c.titleSize * 1.32} />
      {text && <FitLine text={text} size={c.textSize} minSize={24} weight={c.weight} color={theme.colors.text} maxW={c.w - 48} lineHeight={c.textSize * 1.5} />}
    </div>
  );
};

const Checklist: React.FC<{layer: Extract<Layer, {type: 'checklist'}>; t: number; fps: number; accent: Accent}> = ({layer, t, fps, accent}) => {
  const c = L.checklist;
  const w = layer.w;
  const n = layer.items.length;
  const firstRowY = c.firstRowY * w;
  const height = firstRowY + (n - 1) * c.rowPitch * w + (c.rowH / 2) * w + c.bottomPad * w;
  const rowW = w - 2 * c.rowInset * w;
  const circle = c.circle * w;
  const icon = c.icon * w;
  return (
    <div
      style={{
        position: 'relative',
        width: w,
        height,
        boxSizing: 'border-box',
        background: c.panel,
        border: `${c.borderW * w}px solid ${c.border}`,
        borderRadius: c.radius * w,
        boxShadow: '0 18px 40px rgba(5,10,30,0.45), inset 0 0 0 3px rgba(255,255,255,0.06)',
      }}
    >
      <div style={{position: 'absolute', left: 0, width: '100%', top: c.titleY * w, transform: 'translateY(-50%)', display: 'flex', justifyContent: 'center'}}>
        <FitLine text={layer.title} size={c.titleSize * w} minSize={c.titleSize * w * 0.6} weight={700} color={acc(accent).eyebrow} maxW={rowW} />
      </div>
      {layer.items.map((item, i) => {
        const local = t - (item.showAt ?? 0);
        if (local < 0) return null;
        const s = popSpring(local, fps);
        const tickT = item.checkAt === undefined ? -1 : t - item.checkAt;
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: c.rowInset * w - c.borderW * w,
              top: firstRowY + i * c.rowPitch * w - (c.rowH / 2) * w - c.borderW * w,
              width: rowW,
              height: c.rowH * w,
              opacity: clamp01(local / 0.15),
              transform: `scale(${0.6 + 0.4 * s})`,
              background: c.rowBg,
              borderRadius: c.rowRadius * w,
              boxShadow: '0 4px 10px rgba(0,0,0,0.25)',
            }}
          >
            {item.icon && (
              <div style={{position: 'absolute', left: icon * 0.1, top: '50%', transform: 'translateY(-50%)'}}>
                <AssetImg path={assetPath(item.icon)} w={icon} />
              </div>
            )}
            <div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
              <FitLine text={item.label} size={c.labelSize * w} minSize={c.labelSize * w * 0.6} weight={700} color={c.labelColor} maxW={rowW - 2.4 * Math.max(icon, circle)} />
            </div>
            <div
              style={{
                position: 'absolute',
                right: circle * 0.6,
                top: '50%',
                width: circle,
                height: circle,
                transform: 'translateY(-50%)',
                borderRadius: '50%',
                border: `${Math.max(3, circle * 0.06)}px solid ${c.circleIdle}`,
                boxSizing: 'border-box',
              }}
            >
              {tickT >= 0 && (
                <div style={{position: 'absolute', inset: -circle * 0.08}}>
                  <Badge size={circle * 1.16} t={tickT} fps={fps} />
                </div>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
};

const Cylinder: React.FC<{w: number; h: number; tone: 'warm' | 'accent'}> = ({w, h, tone}) => {
  const b = L.bars;
  const [top, mid, dark] = tone === 'warm' ? [b.warmTop, b.warmMid, b.warmDark] : [b.goodTop, b.goodMid, b.goodDark];
  const cap = w * b.cap;
  return (
    <div style={{position: 'relative', width: w, height: h + cap / 2}}>
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: cap / 2,
          width: w,
          height: h,
          borderRadius: `0 0 ${w / 2}px ${w / 2}px / 0 0 ${cap / 2}px ${cap / 2}px`,
          background: `linear-gradient(90deg, ${dark} 0%, ${mid} 25%, ${top} 50%, ${mid} 75%, ${dark} 100%)`,
        }}
      />
      <div style={{position: 'absolute', left: 0, top: 0, width: w, height: cap, borderRadius: '50%', background: mid, filter: 'brightness(1.12)'}} />
    </div>
  );
};

// Layout: [value label space][plot: grid + bars][category label space] fills h.
const Bars: React.FC<{layer: Extract<Layer, {type: 'bars'}>; t: number}> = ({layer, t}) => {
  const b = L.bars;
  const n = layer.bars.length;
  const valueSpace = b.valueSize * b.valueGap;
  const labelSpace = b.labelSize * b.labelGap;
  const plotH = layer.h - labelSpace - valueSpace;
  const slot = layer.w / n;
  const barW = layer.w * b.barW;
  const baseY = valueSpace + plotH;
  const text = (size: number, weight: number, color: string): React.CSSProperties => ({
    position: 'absolute',
    width: slot,
    textAlign: 'center',
    fontFamily: font,
    fontWeight: weight,
    fontSize: size,
    lineHeight: 1,
    color,
    whiteSpace: 'nowrap',
  });
  return (
    <div style={{position: 'relative', width: layer.w, height: layer.h}}>
      {Array.from({length: b.gridLines}).map((_, i) => (
        <div key={i} style={{position: 'absolute', left: -b.gridOverhang, right: -b.gridOverhang, top: valueSpace + (plotH * i) / (b.gridLines - 1), height: 2, background: b.grid}} />
      ))}
      {layer.bars.map((bar, i) => {
        const u = ramp(t, i * b.stagger, b.grow);
        const h = Math.max(4, plotH * clamp01(bar.ratio) * u);
        const cx = slot * (i + 0.5);
        return (
          <React.Fragment key={i}>
            <div style={{position: 'absolute', left: cx - barW / 2, top: baseY - h - (barW * b.cap) / 2}}>
              <Cylinder w={barW} h={h} tone={bar.tone} />
            </div>
            <div style={{...text(b.valueSize, 700, bar.tone === 'warm' ? b.warmLabel : b.goodLabel), left: cx - slot / 2, top: baseY - h - b.valueSize * b.valueLift, opacity: ramp(t, i * b.stagger, 0.2)}}>
              {bar.value}
            </div>
            <div style={{...text(b.labelSize, 700, theme.colors.text), left: cx - slot / 2, top: baseY + labelSpace * b.labelDrop}}>{bar.label}</div>
          </React.Fragment>
        );
      })}
    </div>
  );
};

// Rising bars, each topped by a check badge. h includes the badge space above the tallest bar.
const Steps: React.FC<{layer: Extract<Layer, {type: 'steps'}>; t: number; fps: number; accent: Accent}> = ({layer, t, fps, accent}) => {
  const s = L.steps;
  const n = Math.max(1, layer.count);
  const slot = layer.w / n;
  const barW = slot * (1 - s.gap);
  const plot = layer.h - s.check - s.checkGap;
  const top = acc(accent).line ?? s.top;
  return (
    <div style={{position: 'relative', width: layer.w, height: layer.h}}>
      {Array.from({length: n}).map((_, i) => {
        const start = i * s.stagger;
        const full = plot * (n === 1 ? 1 : s.minRatio + ((1 - s.minRatio) * i) / (n - 1));
        const h = Math.max(6, full * ramp(t, start, s.grow));
        const left = slot * i + (slot - barW) / 2;
        return (
          <React.Fragment key={i}>
            <div
              style={{
                position: 'absolute',
                left,
                bottom: 0,
                width: barW,
                height: h,
                borderRadius: '8px 8px 4px 4px',
                background: `linear-gradient(180deg, ${top} 0%, ${s.bottom} 100%)`,
                boxShadow: '0 8px 20px rgba(10,20,50,0.35)',
                opacity: ramp(t, start, 0.12),
              }}
            />
            {t >= start + s.grow * 0.8 && (
              <div style={{position: 'absolute', left: left + barW / 2 - s.check / 2, bottom: full + s.checkGap}}>
                <Badge size={s.check} t={t - start - s.grow * 0.8} fps={fps} />
              </div>
            )}
          </React.Fragment>
        );
      })}
    </div>
  );
};

const Chips: React.FC<{layer: Extract<Layer, {type: 'chips'}>; t: number; fps: number; accent: Accent}> = ({layer, t, fps, accent}) => {
  const c = L.chips;
  const color = acc(accent).heading;
  return (
    <div style={{display: 'flex', flexDirection: layer.direction, gap: c.gap, alignItems: 'center'}}>
      {layer.items.map((item, i) => {
        const lit = item.showAt === undefined || t >= item.showAt;
        const s = item.showAt === undefined ? 1 : popSpring(t - item.showAt, fps);
        return (
          <div
            key={i}
            style={{
              fontFamily: font,
              fontWeight: c.weight,
              fontSize: c.size,
              padding: `${c.padY}px ${c.padX}px`,
              borderRadius: 999,
              border: `${c.border}px solid ${color}`,
              background: lit ? color : c.bg,
              color: lit ? theme.colors.ink : 'rgba(255,255,255,0.7)',
              whiteSpace: 'nowrap',
              transform: `scale(${lit ? 0.85 + 0.15 * s : 1})`,
              boxShadow: lit ? `0 0 22px ${color}66` : 'none',
            }}
          >
            {item.label}
          </div>
        );
      })}
    </div>
  );
};

export const LayerView: React.FC<{layer: Layer; t: number; fps: number; accent: Accent}> = ({layer, t, fps, accent}) => {
  const ctx = {t, fps, accent};
  const local = t - (layer.at ?? 0);
  switch (layer.type) {
    case 'img': {
      const glow = layer.glow ? `drop-shadow(0 0 28px ${acc(accent).heading}88)` : undefined;
      return (
        <Shell layer={layer} ctx={ctx} x={layer.x} y={layer.y} w={layer.w}>
          <div style={{transform: `rotate(${layer.rotate ?? 0}deg) scaleX(${layer.flip ? -1 : 1})`, filter: glow}}>
            <AssetImg path={assetPath(layer.src)} w={layer.w} placeholderRatio={1.6} />
          </div>
        </Shell>
      );
    }
    case 'bubble':
      return (
        <Shell layer={layer} ctx={ctx} x={layer.x} y={layer.y} origin={layer.tail === 'left' ? '20% 100%' : layer.tail === 'right' ? '80% 100%' : 'center'}>
          <Bubble layer={layer} accent={accent} />
        </Shell>
      );
    case 'sign':
      return (
        <Shell layer={layer} ctx={ctx} x={layer.x} y={layer.y}>
          <div style={{transform: `rotate(${layer.rotate ?? -3}deg)`}}>
            <Sign lines={layer.lines} />
          </div>
        </Shell>
      );
    case 'check':
      return (
        <Shell layer={{...layer, enter: layer.enter ?? 'none'}} ctx={ctx} x={layer.x} y={layer.y}>
          {local >= 0 && <Badge size={layer.size ?? L.check.size} t={local} fps={fps} />}
        </Shell>
      );
    case 'ring':
      return (
        <Shell layer={layer} ctx={ctx} x={layer.x} y={layer.y}>
          <Ring r={layer.r} t={Math.max(0, local)} accent={accent} />
        </Shell>
      );
    case 'callout':
      return (
        <Shell layer={layer} ctx={ctx} x={theme.canvas.width / 2} y={L.callout.y}>
          <Callout title={layer.title} text={layer.text} accent={accent} />
        </Shell>
      );
    case 'checklist':
      return (
        <Shell layer={layer} ctx={ctx} x={layer.x} y={layer.y}>
          <Checklist layer={layer} t={t} fps={fps} accent={accent} />
        </Shell>
      );
    case 'bars':
      return (
        <Shell layer={layer} ctx={ctx} x={layer.x} y={layer.y}>
          <Bars layer={layer} t={Math.max(0, local)} />
        </Shell>
      );
    case 'steps':
      return (
        <Shell layer={layer} ctx={ctx} x={layer.x} y={layer.y}>
          <Steps layer={layer} t={Math.max(0, local)} fps={fps} accent={accent} />
        </Shell>
      );
    case 'chips':
      return (
        <Shell layer={layer} ctx={ctx} x={layer.x} y={layer.y}>
          <Chips layer={layer} t={t} fps={fps} accent={accent} />
        </Shell>
      );
    case 'stat': {
      const color = acc(accent).heading;
      const size = layer.size ?? L.stat.size;
      return (
        <Shell layer={layer} ctx={ctx} x={layer.x} y={layer.y}>
          <div
            style={{
              fontFamily: font,
              fontWeight: L.stat.weight,
              fontSize: size,
              lineHeight: 1,
              color,
              whiteSpace: 'nowrap',
              textShadow: `0 0 40px ${color}66, 0 8px 20px rgba(10,10,30,0.4)`,
              transform: `scale(${0.98 + 0.02 * Math.sin(local * 3)})`,
            }}
          >
            {layer.text}
          </div>
        </Shell>
      );
    }
  }
};

export const Layers: React.FC<{layers?: Layer[]; t: number; fps: number; accent: Accent}> = ({layers = [], t, fps, accent}) => (
  <>
    {layers.map((layer, i) => (
      <LayerView key={i} layer={layer} t={t} fps={fps} accent={accent} />
    ))}
  </>
);
