import {Hero3D, heroModelFromPath} from './hero3d';
// The four beat looks. Each renders one full frame for beat-local time t (seconds since beat.start, may be negative while fading in).
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {clamp01, easeInOut, popSpring, ramp} from './anim';
import {AssetImg, assetPath, CoverImg} from './assets';
import {Layers} from './layers';
import {FitLine} from './text';
import {theme} from './theme';
import type {Beat, VideoSpec} from './types';

type BeatProps = {beat: Beat; spec: VideoSpec; t: number; fps: number};
const W = theme.canvas.width;
const textW = W - 2 * theme.safeX;
const acc = (b: Beat) => theme.accents[b.accent];

const Background: React.FC<{beat: Beat; t: number}> = ({beat, t}) => {
  const s = theme.scene;
  const dur = Math.max(0.1, beat.end - beat.start);
  const u = easeInOut(clamp01(t / dur));
  const motion = beat.bgMotion ?? 'zoomIn';
  const pan = motion === 'panLeft' || motion === 'panRight';
  const scale = (pan ? s.bgOverscan : 1) * (motion === 'zoomIn' ? 1 + s.bgZoom * u : motion === 'zoomOut' ? 1 + s.bgZoom * (1 - u) : 1);
  const dx = motion === 'panLeft' ? (0.5 - u) * s.bgPan : motion === 'panRight' ? (u - 0.5) * s.bgPan : 0;
  return (
    <AbsoluteFill style={{transform: `translateX(${dx}px) scale(${scale})`}}>
      <CoverImg path={assetPath(beat.bg ?? 'missing-bg.jpg', 'bg')} />
    </AbsoluteFill>
  );
};

const TopGradient: React.FC = () => {
  const g = theme.scene.topGradient;
  return (
    <AbsoluteFill
      style={{
        height: g.end,
        background: `linear-gradient(180deg, ${g.from} 0px, ${g.mid} ${g.midAt}px, ${g.to} ${g.end}px)`,
      }}
    />
  );
};

type Band = {start: number; solid: number; color: string; mid?: string};
// CSS background for the dark band behind the caption.
export const bottomBand = (g: Band) =>
  g.mid
    ? `linear-gradient(180deg, rgba(0,0,0,0) ${g.start}px, ${g.mid} ${(g.start + g.solid) / 2}px, ${g.color} ${g.solid}px)`
    : `linear-gradient(180deg, rgba(0,0,0,0) ${g.start}px, ${g.color} ${g.solid}px, ${g.color} 100%)`;
const BottomBand: React.FC<{g: Band}> = ({g}) => <AbsoluteFill style={{background: bottomBand(g)}} />;

// Fades the heading block in shortly after the beat starts (it trails the scene transition).
const headingOpacity = (t: number) => ramp(t, theme.scene.enterDelay, theme.scene.enterDur);

const SceneHeading: React.FC<{beat: Beat; t: number}> = ({beat, t}) => {
  const h = theme.scene.heading;
  const s = theme.scene.sub;
  const lines = beat.heading.slice(0, 2);
  const layout = lines.length === 2 ? h.two : h.one;
  const color = (i: number) => (lines.length === 2 && i === 0 ? theme.colors.text : acc(beat).heading);
  const o = headingOpacity(t);
  const row = (key: string, y: number, node: React.ReactNode) => (
    <div key={key} style={{position: 'absolute', top: y, left: 0, width: W, display: 'flex', justifyContent: 'center', transform: 'translateY(-50%)'}}>
      {node}
    </div>
  );
  return (
    <div style={{position: 'absolute', inset: 0, opacity: o, transform: `translateY(${(1 - o) * theme.scene.enterRise}px)`, textShadow: h.shadow}}>
      {lines.map((line, i) =>
        row(`h${i}`, layout.lines[i], <FitLine canWrap={false} text={line} size={h.size} minSize={h.minSize} weight={h.weight} color={color(i)} />),
      )}
      {beat.sub && row('sub', layout.sub, <FitLine canWrap={false} text={beat.sub} size={s.size} minSize={s.minSize} weight={s.weight} color={theme.colors.text} />)}
    </div>
  );
};

export const SceneBeat: React.FC<BeatProps> = ({beat, t, fps}) => (
  <AbsoluteFill>
    <Background beat={beat} t={t} />
    <TopGradient />
    <BottomBand g={theme.bottomGradient.scene} />
    <Layers layers={beat.layers} t={t} fps={fps} accent={beat.accent} />
    <SceneHeading beat={beat} t={t} />
  </AbsoluteFill>
);

// Deterministic pseudo-random in [0,1) from an integer seed.
const rand = (seed: number) => {
  const x = Math.sin(seed * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

const Sparkles: React.FC<{t: number; seed: number}> = ({t, seed}) => (
  <>
    {Array.from({length: theme.card.sparkles}).map((_, i) => {
      const r = (k: number) => rand(seed * 100 + i * 7 + k);
      const big = r(1) > 0.72;
      const size = big ? 14 + r(2) * 26 : 3 + r(2) * 5;
      const x = r(3) * W;
      const y = 80 + r(4) * 1400 - t * (6 + r(5) * 10);
      const tw = 0.45 + 0.55 * Math.abs(Math.sin(t * (0.8 + r(6)) + r(7) * 6));
      return (
        <div
          key={i}
          style={{
            position: 'absolute',
            left: x,
            top: y,
            width: size,
            height: size,
            borderRadius: '50%',
            opacity: tw * (big ? 0.55 : 0.8),
            background: big
              ? 'radial-gradient(circle, rgba(255,214,150,0.95) 0%, rgba(255,200,140,0.35) 40%, rgba(255,200,140,0) 70%)'
              : 'rgba(255,240,220,0.9)',
            filter: big ? 'blur(1px)' : undefined,
          }}
        />
      );
    })}
  </>
);

const Orbits: React.FC<{t: number; grow: number}> = ({t, grow}) => {
  const o = theme.card.orbit;
  const k = 0.7 + 0.3 * grow;
  const spin = t * 6;
  const a = t * 0.8;
  return (
    <svg width={W} height={1920} style={{position: 'absolute', left: 0, top: 0, opacity: grow}}>
      <g transform={`rotate(${spin} ${o.cx} ${o.cy})`}>
        <circle cx={o.cx} cy={o.cy} r={o.ringR * k} fill="none" stroke={o.color} strokeWidth={1.5} opacity={0.6} />
        {Array.from({length: o.ticks}).map((_, i) => {
          const ang = (i / o.ticks) * Math.PI * 2;
          const len = i % 5 === 0 ? 22 : 10;
          const r = o.ringR * k;
          return (
            <line
              key={i}
              x1={o.cx + Math.cos(ang) * r}
              y1={o.cy + Math.sin(ang) * r}
              x2={o.cx + Math.cos(ang) * (r - len)}
              y2={o.cy + Math.sin(ang) * (r - len)}
              stroke={i % 5 === 0 ? o.tick : o.color}
              strokeWidth={i % 5 === 0 ? 3 : 1.5}
            />
          );
        })}
      </g>
      <g transform={`rotate(${o.tilt} ${o.cx} ${o.cy})`}>
        <ellipse cx={o.cx} cy={o.cy} rx={o.rx * k} ry={o.ry * k} fill="none" stroke={o.color} strokeWidth={2.5} />
        <g transform={`translate(${o.cx + o.rx * k * Math.cos(a)} ${o.cy + o.ry * k * Math.sin(a)})`}>
          <path d="M0 -14 L3.5 -3.5 L14 0 L3.5 3.5 L0 14 L-3.5 3.5 L-14 0 L-3.5 -3.5 Z" fill="rgba(255,236,200,0.95)" />
        </g>
      </g>
    </svg>
  );
};

export const CardBeat: React.FC<BeatProps> = ({beat, t, fps}) => {
  const c = theme.card;
  const a = acc(beat);
  const settle = ramp(t, c.enter.delay, c.enter.dur, easeInOut);
  const model3d = beat.hero3d ?? heroModelFromPath(beat.hero);
  const hasHero = Boolean(beat.hero || model3d);
  const rise = hasHero ? (1 - settle) * c.enter.rise : 0;
  const heroS = c.enter.heroFrom + (1 - c.enter.heroFrom) * settle;
  const heroDy = (1 - settle) * c.enter.heroDrop;
  const lines = beat.heading.slice(0, 2);
  const two = lines.length === 2;
  const float = Math.sin(t * 1.6) * 8;
  return (
    <AbsoluteFill style={{background: c.bg.base}}>
      <AbsoluteFill style={{background: c.bg.cool}} />
      <AbsoluteFill style={{background: c.bg.warm2}} />
      <AbsoluteFill style={{background: c.bg.warm}} />
      <BottomBand g={theme.bottomGradient.card} />
      <Sparkles t={t} seed={Math.round(beat.start * 10)} />
      {beat.hero && !model3d && <Orbits t={t} grow={ramp(t, 0.1, c.enter.dur)} />}
      {beat.eyebrow && (
        <div style={{position: 'absolute', top: c.eyebrow.y, left: 0, width: W, transform: 'translateY(-50%)', display: 'flex', justifyContent: 'center'}}>
          <FitLine canWrap={false} text={beat.eyebrow} size={c.eyebrow.size} minSize={22} weight={c.eyebrow.weight} color={a.eyebrow} style={{letterSpacing: c.eyebrow.letterSpacing}} />
        </div>
      )}
      <div style={{position: 'absolute', inset: 0, transform: `translateY(${rise}px)`}}>
        {lines.map((line, i) => {
          const spec = two ? (i === 0 ? {y: c.heading.line1Y, size: c.heading.line1Size} : {y: c.heading.line2Y, size: c.heading.line2Size}) : c.heading.single;
          return (
            <div key={i} style={{position: 'absolute', top: spec.y, left: 0, width: W, transform: 'translateY(-50%)', display: 'flex', justifyContent: 'center'}}>
              <FitLine canWrap={false} text={line} size={spec.size} minSize={c.heading.minSize} weight={c.heading.weight} color={two && i === 0 ? theme.colors.text : a.heading} maxW={textW} />
            </div>
          );
        })}
      </div>
      {model3d && (
        <>
          <div style={{position: 'absolute', left: c.hero.x - 330, top: c.hero.y - 330, width: 660, height: 660, borderRadius: '50%', background: 'radial-gradient(circle, rgba(255,200,90,0.42) 0%, rgba(255,170,70,0.14) 45%, rgba(255,170,70,0) 70%)', opacity: settle}} />
          <div style={{position: 'absolute', left: c.hero.x - 540, top: c.hero.y - 540, width: 1080, height: 1080}}>
            <Hero3D model={model3d} t={t} appear={settle} size={1080} accent={a.eyebrow} />
          </div>
        </>
      )}
      {beat.hero && !model3d && (
        <div
          style={{
            position: 'absolute',
            left: c.hero.x,
            top: c.hero.y + heroDy + float,
            transform: `translate(-50%, -50%) scale(${heroS})`,
            filter: 'drop-shadow(0 24px 40px rgba(10,5,30,0.5))',
          }}
        >
          <AssetImg path={assetPath(beat.hero)} w={c.hero.w} />
        </div>
      )}
      <Layers layers={beat.layers} t={t} fps={fps} accent={beat.accent} />
      {beat.note && (
        <div style={{position: 'absolute', top: c.note.y, left: 0, width: W, transform: 'translateY(-50%)', display: 'flex', justifyContent: 'center'}}>
          <FitLine canWrap={false} text={beat.note} size={c.note.size} minSize={32} weight={c.note.weight} color={a.note} />
        </div>
      )}
    </AbsoluteFill>
  );
};

const BigTitle: React.FC<{
  beat: Beat;
  spec: VideoSpec;
  t: number;
  fps: number;
  look: typeof theme.title | typeof theme.outro;
}> = ({beat, spec, t, fps, look}) => {
  const lines = beat.heading.slice(0, 2);
  const s = popSpring(t, fps);
  const line = (i: number, cfg: {y: number; size: number}, color: string) => (
    <div
      key={i}
      style={{
        position: 'absolute',
        top: cfg.y,
        left: 0,
        width: W,
        display: 'flex',
        justifyContent: 'center',
        transform: `translateY(-50%) rotate(${look.rotate}deg) scale(${0.85 + 0.15 * popSpring(t - i * 0.12, fps)})`,
        opacity: ramp(t, i * 0.12, 0.3),
      }}
    >
      <FitLine
        text={lines[i]}
        size={cfg.size}
        minSize={60}
        weight={look.weight}
        color={color}
        style={{textShadow: '0 6px 24px rgba(20,15,50,0.45)'}}
      />
    </div>
  );
  const chapters = 'chapters' in look ? look.chapters : null;
  return (
    <AbsoluteFill>
      <Background beat={beat} t={t} />
      <BottomBand g={theme.bottomGradient.title} />
      <Layers layers={beat.layers} t={t} fps={fps} accent={beat.accent} />
      {lines.length === 2 ? [line(0, look.line1, theme.colors.text), line(1, look.line2, acc(beat).heading)] : line(0, look.line2, acc(beat).heading)}
      <div style={{position: 'absolute', top: look.level.y, left: 0, width: W, transform: `translateY(-50%) scale(${0.9 + 0.1 * s})`, display: 'flex', justifyContent: 'center', opacity: ramp(t, 0.2, 0.4)}}>
        <FitLine canWrap={false} text={spec.level} size={look.level.size} minSize={50} weight={look.level.weight} color={acc(beat).heading} style={{textShadow: '0 6px 20px rgba(20,15,50,0.5)'}} />
      </div>
      {beat.sub && (
        <div style={{position: 'absolute', top: look.tagline.y, left: 0, width: W, transform: 'translateY(-50%)', display: 'flex', justifyContent: 'center', opacity: ramp(t, 0.35, 0.4)}}>
          <FitLine canWrap={false} text={beat.sub} size={look.tagline.size} minSize={30} weight={look.tagline.weight} color={theme.colors.text} />
        </div>
      )}
      {chapters && beat.chapters && (
        <div style={{position: 'absolute', top: chapters.y, left: chapters.x0, width: chapters.x1 - chapters.x0, transform: 'translateY(-50%)', display: 'flex', justifyContent: 'space-between'}}>
          {beat.chapters.map((ch, i) => (
            <div
              key={i}
              style={{
                fontFamily: theme.font.family,
                fontWeight: chapters.weight,
                fontSize: chapters.size,
                color: theme.accents[ch.accent].line ?? theme.colors.lime,
                opacity: ramp(t, chapters.delay + i * chapters.stagger, 0.3),
                whiteSpace: 'nowrap',
              }}
            >
              {ch.label}
            </div>
          ))}
        </div>
      )}
    </AbsoluteFill>
  );
};

export const TitleBeat: React.FC<BeatProps> = (p) => <BigTitle {...p} look={theme.title} />;
export const OutroBeat: React.FC<BeatProps> = (p) => <BigTitle {...p} look={theme.outro} />;

export const beatViews = {scene: SceneBeat, card: CardBeat, title: TitleBeat, outro: OutroBeat} satisfies Record<Beat['kind'], React.FC<BeatProps>>;
