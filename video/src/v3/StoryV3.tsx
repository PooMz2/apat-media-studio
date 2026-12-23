import React from 'react';
import {AbsoluteFill, Audio, Img, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Speaker, type Action, type Cue} from '../Speaker';
import {FitLine} from '../text';
import {loadFonts} from '../fonts';
import {theme} from '../theme';
import {clamp01, easeInOut, easeOut, popSpring, ramp} from '../anim';
import {Hero3D} from '../hero3d/Hero3D';
import characters from './characters.json';
loadFonts();

// A v3 clip is a timeline (who says what, when: written by tools/audio_v3.py) plus a stage (what each scene shows).
export type Line = {who: string; text: string; mood?: string; action?: Action; file: string; start: number; end: number; mouth: number[]};
export type Scene = {n: number; chapter: string; heading: string; sub: string; start: number; end: number; lines: Line[]};
export type Timeline = {id: string; title: string; tagline: string; intro: number; outroStart: number; dur: number; mouthHz: number; scenes: Scene[]};
// A prop is a picture (src, under public/assets) or a three.js model (model3d, a name from hero3d/models.tsx).
export type Prop = {src?: string; model3d?: string; x: number; y: number; w: number; at?: number; label?: string};
// points: short phrases that light up one by one through the scene (steps, questions, a checklist)
export type StageScene = {bg?: string; card?: boolean; cast?: string[]; props?: Prop[]; points?: string[]};
// music and sfx are optional per clip: a clip that names neither plays the approved theme and effects unchanged
export type Stage = {skins?: Record<string, string>; music?: string; sfx?: Record<string, string>; scenes: Record<string, StageScene>};

// The cast comes from characters.json, so a new character needs no change to this locked renderer.
type CharDef = {name: string; color: string; order: number; drawn?: boolean};
const CAST = Object.fromEntries(Object.entries(characters).filter(([k]) => !k.startsWith('_'))) as Record<string, CharDef>;
const PEOPLE: Record<string, {name: string; color: string}> = Object.fromEntries(
  Object.entries(CAST).map(([k, c]) => [k, {name: c.name, color: (theme.colors as Record<string, string>)[c.color] ?? c.color}]),
);
const GROUND = 1500;
const SLOTS: Record<number, {xs: number[]; h: number}> = {1: {xs: [540], h: 800}, 2: {xs: [290, 790], h: 760}, 3: {xs: [200, 540, 880], h: 640}, 4: {xs: [150, 410, 670, 930], h: 560}};
const MUSIC = {alone: 0.22, under: 0.07, fade: 0.5}; // the user found the first mix (0.5 / 0.17) too loud
const PRAISE = /เก่ง|ดีมาก|เยี่ยม|ดีแล้ว|ถูกต้อง|ใช่เลย|สุดยอด|ยอดเยี่ยม/;
const THINK = /คิดว่า|สงสัย|ไม่แน่ใจ|ยังไงดี|ทำไม/;
const ASK = /ไหม|เหรอ|หรือเปล่า|ยังไง|อย่างไร|อะไร|ทำไม|ได้หรือ|ล่ะครับ|ล่ะคะ/;
const IDEA = /เข้าใจแล้ว|นึกออก|ไอเดีย|อ๋อ|จริงด้วย|ได้เลย/;
const POINT = /ตรงนี้|ตรงนั้น|นั่น|ดูนี่|ลองดู|ลองมอง/;

const ORDER = Object.entries(CAST).filter(([, c]) => c.drawn !== false).sort((a, b) => a[1].order - b[1].order).map(([k]) => k); // left to right, so nobody swaps sides between scenes
const castOf = (scene: Scene, st?: StageScene) => st?.cast ?? (st?.card ? [] : ORDER.filter((w) => scene.lines.some((l) => l.who === w)));
const actionFor = (line: Line, left: boolean): Action => {
  if (line.action) return line.action; // a pose named in the script wins over the automatic choice
  if (PRAISE.test(line.text) || line.mood === 'proud') return 'thumbs';
  if (line.mood === 'thoughtful') return 'think';
  if (THINK.test(line.text)) return 'think';
  if (left && POINT.test(line.text)) return 'point';
  return left ? 'explainL' : 'explain'; // the open hand always reaches toward the middle of the picture
};
const cuesFor = (scene: Scene, who: string, left: boolean): Cue[] => {
  const cues: Cue[] = [];
  for (const l of scene.lines.filter((x) => x.who === who)) {
    const action = actionFor(l, left);
    const last = cues[cues.length - 1];
    if (last && last.action === action && l.start - last.to < 0.9) last.to = l.end; // keep the arm up across a short pause
    else cues.push({from: l.start, to: l.end, action});
  }
  // the person a question is put to thinks about it, silently, before answering
  scene.lines.forEach((l, i) => {
    const next = scene.lines[i + 1];
    if (next && next.who === who && l.who !== who && l.who !== 'narrator' && ASK.test(l.text) && l.end - l.start > 2) cues.push({from: l.end - 1.3, to: next.start - 0.45, action: 'think', silent: true});
  });
  return cues.sort((a, b) => a.from - b.from);
};

const STEP_FPS = 7;
const TURN = 0.13;
// Walks in from the nearer edge, stops at x and faces the viewer by `arrive`.
// From the right the drawings are mirrored, so the turn skips the frames that show the cap logo.
const WalkIn: React.FC<{skin: string; x: number; h: number; t: number; arrive: number; phase: number; fromRight?: boolean}> = ({skin, x, h, t, arrive, phase, fromRight}) => {
  const H = h / 0.823;
  const stop = arrive - (fromRight ? 1 : 4) * TURN;
  const speed = (0.33 * H * STEP_FPS) / 4;
  const walking = t < stop;
  const px = walking ? x + (fromRight ? 1 : -1) * (stop - t) * speed : x;
  const file = walking ? `walk_${skin}/${(Math.floor(Math.max(0, t) * STEP_FPS) + phase) % 8}` : `turn_${skin}/${fromRight ? 0 : Math.min(3, Math.floor((t - stop) / TURN))}`;
  const w = walking ? (H * 460) / 560 : (h * 560) / 756;
  const hh = walking ? H : h;
  return (
    <>
      <div style={{position: 'absolute', left: px - h * 0.2, top: GROUND - h * 0.03, width: h * 0.4, height: h * 0.06, borderRadius: '50%', background: 'radial-gradient(closest-side, rgba(10,14,40,0.45), rgba(10,14,40,0))'}} />
      <Img src={staticFile(`assets/char_v3/${file}.png`)} style={{position: 'absolute', left: px - w / 2, top: GROUND - hh, width: w, height: hh, transform: fromRight ? 'scaleX(-1)' : undefined}} />
    </>
  );
};

// Camera: a close shot on whoever is speaking, the wide shot for the narrator and whenever a prop appears.
type Shot = {s: number; fx: number; fy: number};
const WIDE: Shot = {s: 1, fx: 540, fy: 980};
const CLOSE: Record<number, number> = {1: 1.35, 2: 1.45, 3: 1.6, 4: 1.75};
const shotsFor = (scene: Scene, st: StageScene | undefined, cast: string[], slot: {xs: number[]; h: number}): {at: number; shot: Shot}[] => {
  const keys: {at: number; shot: Shot}[] = [{at: scene.start, shot: WIDE}];
  for (const l of scene.lines) {
    const k = cast.indexOf(l.who);
    keys.push({at: l.start - 0.3, shot: k < 0 ? WIDE : {s: CLOSE[Math.min(4, cast.length)], fx: slot.xs[k], fy: GROUND - slot.h * 0.62}});
  }
  for (const p of st?.props ?? []) keys.push({at: scene.start + (p.at ?? 0.5) - 0.35, shot: WIDE});
  return keys.sort((a, b) => a.at - b.at);
};
const cameraAt = (keys: {at: number; shot: Shot}[], t: number, sceneStart: number): string => {
  let k = 0;
  while (k + 1 < keys.length && keys[k + 1].at <= t) k++;
  const a = keys[Math.max(0, k - 1)].shot;
  const b = keys[k].shot;
  const p = k === 0 ? 1 : ramp(t, keys[k].at, 0.45, easeInOut);
  const s0 = a.s + (b.s - a.s) * p;
  const s = s0 * (1 + 0.012 * Math.min(6, t - keys[k].at)); // slow push while a shot holds
  const fx = a.fx + (b.fx - a.fx) * p;
  const fy = a.fy + (b.fy - a.fy) * p;
  const tx = Math.min(0, Math.max(1080 * (1 - s), 540 - s * fx));
  const ty = Math.min(0, Math.max(1920 * (1 - s), 980 - s * fy));
  void sceneStart;
  return `translate(${tx}px, ${ty}px) scale(${s})`;
};

// A small mark that pops up over a speaker's head: a question, an idea, or a strong point.
const Bubble: React.FC<{line: Line; x: number; h: number; t: number; fps: number}> = ({line, x, h, t, fps}) => {
  // the script's mood for the line decides first; the wording decides when the mood says nothing
  const kind = IDEA.test(line.text) ? 'idea' : line.mood === 'curious' || line.mood === 'worried' ? 'ask' : line.mood === 'surprised' || line.mood === 'excited' ? 'yes' : ASK.test(line.text) ? 'ask' : PRAISE.test(line.text) ? 'yes' : null;
  const local = t - line.start;
  if (!kind || local < 0 || local > 1.9) return null;
  const size = h * 0.2;
  const s = popSpring(local, fps) * (1 - ramp(local, 1.6, 0.3));
  const style: React.CSSProperties = {position: 'absolute', left: x > 540 ? x - h * 0.13 - size : x + h * 0.13, top: GROUND - h - size * 0.55, width: size, height: size, transform: `scale(${s}) rotate(${Math.sin(local * 9) * 5}deg)`, transformOrigin: x > 540 ? '80% 100%' : '20% 100%'};
  if (kind === 'yes') return <div style={{...style, borderRadius: '50%', background: theme.colors.orange, color: theme.colors.ink, fontFamily: theme.font.family, fontWeight: 800, fontSize: size * 0.7, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 8px 18px rgba(8,8,30,0.4)'}}>!</div>;
  return <Img src={staticFile(`assets/kaizen/${kind === 'idea' ? 'icon_bulb' : 'icon_question'}.png`)} style={{...style, objectFit: 'contain', filter: 'drop-shadow(0 8px 14px rgba(8,8,30,0.45))'}} />;
};

const Backdrop: React.FC<{st?: StageScene; local: number; dur: number}> = ({st, local, dur}) => {
  const c = theme.card.bg;
  if (st?.card || !st?.bg) return <AbsoluteFill style={{background: [c.warm, c.warm2, c.cool, c.base].join(', ')}} />;
  const scale = theme.scene.bgOverscan + 0.05 * clamp01(local / Math.max(dur, 1));
  const g = theme.scene.topGradient;
  return (
    <AbsoluteFill>
      <Img src={staticFile(`assets/bg/${st.bg}.jpg`)} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${scale})`}} />
      <AbsoluteFill style={{background: `linear-gradient(180deg, ${g.from} 0px, ${g.mid} ${g.midAt}px, ${g.to} ${g.end}px)`}} />
    </AbsoluteFill>
  );
};

const Header: React.FC<{scene: Scene; local: number; card: boolean}> = ({scene, local, card}) => {
  const a = ramp(local, 0.08, 0.4);
  const same = scene.heading === scene.chapter;
  return (
    <div style={{position: 'absolute', top: card ? 330 : 150, left: theme.safeX, right: theme.safeX, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14, opacity: a, transform: `translateY(${(1 - a) * 24}px)`, fontFamily: theme.font.family}}>
      {same ? null : <div style={{padding: '6px 28px', borderRadius: 40, background: 'rgba(11,11,37,0.72)', border: `2px solid ${theme.colors.mint}`, color: theme.colors.mint, fontWeight: 600, fontSize: 34}}>{scene.chapter}</div>}
      <FitLine text={scene.heading} size={card ? 124 : 100} minSize={56} weight={700} color={theme.colors.lime} canWrap={false} style={{textShadow: theme.scene.heading.shadow}} />
      <FitLine text={scene.sub} size={card ? 58 : 50} minSize={32} weight={600} color={theme.colors.text} canWrap={false} style={{textShadow: theme.scene.heading.shadow}} />
    </div>
  );
};

const PropView: React.FC<{p: Prop; local: number; fps: number; hide?: number}> = ({p, local, fps, hide = 0}) => {
  const t = local - (p.at ?? 0.5);
  if (t < 0) return null;
  const s = popSpring(t, fps);
  const bob = Math.sin(t * 1.8 + p.x) * 6;
  return (
    <div style={{position: 'absolute', left: p.x - p.w / 2, top: p.y - p.w / 2 + bob, width: p.w, opacity: 1 - hide, transform: `scale(${p.model3d ? 1 : s})`, display: 'flex', flexDirection: 'column', alignItems: 'center', fontFamily: theme.font.family}}>
      {p.model3d ? (
        <div style={{width: p.w, height: p.w, filter: 'drop-shadow(0 12px 22px rgba(8,8,30,0.45))'}}><Hero3D model={p.model3d} t={t} appear={Math.min(s, 1)} size={p.w} decor={false} /></div>
      ) : (
        <Img src={staticFile(`assets/${p.src}`)} style={{width: p.w, height: p.w, objectFit: 'contain', filter: 'drop-shadow(0 12px 22px rgba(8,8,30,0.45))'}} />
      )}
      {p.label ? <div style={{marginTop: 8, padding: '4px 20px', borderRadius: 30, background: 'rgba(11,11,37,0.8)', color: theme.colors.text, fontWeight: 600, fontSize: 34, whiteSpace: 'nowrap'}}>{p.label}</div> : null}
    </div>
  );
};

// A point lights up when a line says it (matched on the point's words); a point no line says follows the one before it.
const pointTimes = (points: string[], scene: Scene): number[] => {
  const dur = scene.end - scene.start;
  let last = 0;
  return points.map((p, i) => {
    const keys = [p, ...p.split(/[\s/]+/).filter((w) => w.length >= 3).sort((x, y) => y.length - x.length)];
    for (const key of keys) {
      for (const l of scene.lines) {
        const at = l.text.toLowerCase().indexOf(key.toLowerCase());
        const when = l.start + ((l.end - l.start) * at) / l.text.length - scene.start;
        if (at >= 0 && when >= last - 0.01) return (last = when);
      }
    }
    return (last = Math.max(last + 0.6, i === 0 ? dur * 0.12 : 0));
  });
};
const Points: React.FC<{points: string[]; times: number[]; local: number; card: boolean}> = ({points, times, local, card}) => (
  <div style={{position: 'absolute', left: theme.safeX, right: theme.safeX, top: card ? 660 : 450, display: 'flex', flexDirection: card ? 'column' : 'row', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'center', gap: card ? (points.length > 8 ? 8 : points.length > 6 ? 14 : 24) : 14, fontFamily: theme.font.family}}>
    {points.map((p, i) => {
      const a = ramp(local, times[i], 0.35);
      const size = card ? (points.length > 8 ? 36 : points.length > 6 ? 42 : 50) : 34;
      return <div key={i} style={{opacity: 0.25 + 0.75 * a, transform: `scale(${0.94 + 0.06 * a})`, padding: card ? (points.length > 8 ? '5px 34px' : '10px 40px') : '6px 22px', borderRadius: 50, background: a > 0.5 ? 'rgba(11,11,37,0.86)' : 'rgba(11,11,37,0.5)', border: `2px solid ${a > 0.5 ? theme.colors.lime : 'rgba(255,255,255,0.25)'}`, color: a > 0.5 ? theme.colors.text : 'rgba(255,255,255,0.6)', fontWeight: 600, fontSize: size, whiteSpace: 'nowrap'}}>{p}</div>;
    })}
  </div>
);

const Caption: React.FC<{line?: Line; t: number}> = ({line, t}) => {
  if (!line) return null;
  const a = Math.min(ramp(t, line.start - 0.1, 0.2), 1 - ramp(t, line.end + 0.15, 0.2));
  const p = PEOPLE[line.who];
  return (
    <div style={{position: 'absolute', left: 60, right: 60, top: 1560, opacity: a, fontFamily: theme.font.family, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 14}}>
      <div style={{padding: '4px 30px', borderRadius: 40, background: p.color, color: theme.colors.ink, fontWeight: 700, fontSize: 36}}>{p.name}</div>
      <div style={{color: theme.colors.text, fontWeight: 500, fontSize: 46, lineHeight: '62px', textAlign: 'center', textShadow: '0 3px 10px rgba(0,0,0,0.6)', wordBreak: 'break-word'}}>{line.text}</div>
    </div>
  );
};

const SceneView: React.FC<{scene: Scene; st?: StageScene; skins: Record<string, string>; t: number; fps: number; walkIn?: number; enter?: boolean}> = ({scene, st, skins, t, fps, walkIn, enter}) => {
  const local = t - scene.start;
  const cast = castOf(scene, st);
  const slot = SLOTS[Math.min(4, Math.max(1, cast.length))];
  const card = cast.length === 0;
  const arrive = walkIn ?? (enter ? scene.lines[0].start - 0.2 : undefined);
  const keys = shotsFor(scene, st, cast, slot);
  const cur = keys.filter((k) => k.at <= t).pop() ?? keys[0];
  const close = !card && cur.shot !== WIDE;
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{transform: card || arrive !== undefined && t < arrive ? undefined : cameraAt(keys, t, scene.start), transformOrigin: '0 0'}}>
        <Backdrop st={card ? {...st, card: true} : st} local={local} dur={scene.end - scene.start} />
        {/* props in the top band would be cut by the frame edge in a close shot, so they fade out for it */}
        {(st?.props ?? []).map((p, i) => <PropView key={i} p={p} local={local} fps={fps} hide={close && p.y < 780 ? ramp(t, cur.at, 0.3) : 0} />)}
        {cast.map((who, k) => {
          const x = slot.xs[k];
          const skin = skins[who] ?? who;
          if (arrive !== undefined && t < arrive) return <WalkIn key={who} skin={skin} x={x} h={slot.h} t={t} arrive={arrive - 0.2 * (x < 540 ? cast.length - 1 - k : k)} phase={k * 3} fromRight={walkIn === undefined && x > 540} />;
          const line = scene.lines.find((l) => l.who === who && t >= l.start && t < l.end);
          const m = line?.mouth[Math.floor((t - line.start) * 12)] ?? 0;
          return (
            <React.Fragment key={who}>
              <Speaker who={skin} x={x} ground={GROUND} h={slot.h} t={t} cues={cuesFor(scene, who, x < 540)} mouth={() => m} />
              {scene.lines.filter((l) => l.who === who).map((l) => <Bubble key={l.file} line={l} x={x} h={slot.h} t={t} fps={fps} />)}
            </React.Fragment>
          );
        })}
      </AbsoluteFill>
      {st?.points?.length ? <Points points={st.points} times={pointTimes(st.points, scene)} local={local} card={card} /> : null}
      {walkIn !== undefined && t < walkIn - 0.2 ? null : <div style={{opacity: close ? 1 - ramp(t, cur.at, 0.3) : 1}}><Header scene={scene} local={walkIn !== undefined ? t - walkIn + 0.2 : local} card={card} /></div>}
    </AbsoluteFill>
  );
};

const Logo: React.FC<{w: number}> = ({w}) => (
  <div style={{background: '#fff', borderRadius: w * 0.06, padding: `${w * 0.05}px ${w * 0.08}px`, boxShadow: '0 8px 24px rgba(0,0,0,0.3)'}}>
    <Img src={staticFile('assets/brand/apat_logo.png')} style={{width: w, display: 'block'}} />
  </div>
);

const Intro: React.FC<{tl: Timeline; t: number}> = ({tl, t}) => {
  const out = 1 - ramp(t, tl.intro - 0.55, 0.45);
  if (out <= 0) return null;
  const a = ramp(t, 0.15, 0.5);
  const [head, ...rest] = tl.title.split(/[:：]| (?=บทบาท|พี่พัฒนา|ทำ Kaizen)/);
  return (
    <AbsoluteFill style={{opacity: out, background: 'linear-gradient(180deg, rgba(11,11,37,0.82) 0%, rgba(11,11,37,0.55) 45%, rgba(11,11,37,0.05) 62%)', fontFamily: theme.font.family, alignItems: 'center'}}>
      <div style={{marginTop: 170, opacity: a, transform: `translateY(${(1 - a) * 30}px)`}}><Logo w={420} /></div>
      <div style={{marginTop: 70, opacity: ramp(t, 0.45, 0.5)}}><FitLine text={head.trim()} size={112} minSize={60} weight={800} color={theme.colors.lime} canWrap={false} style={{textShadow: theme.scene.heading.shadow}} /></div>
      {rest.length ? <div style={{marginTop: 18, opacity: ramp(t, 0.8, 0.5)}}><FitLine text={rest.join(' ').trim()} size={62} minSize={38} weight={600} color={theme.colors.text} style={{textShadow: theme.scene.heading.shadow}} /></div> : null}
    </AbsoluteFill>
  );
};

const Outro: React.FC<{tl: Timeline; t: number; fps: number}> = ({tl, t, fps}) => {
  const local = t - tl.outroStart;
  if (local < 0) return null;
  const c = theme.card.bg;
  return (
    <AbsoluteFill style={{opacity: ramp(local, 0, 0.5), background: [c.warm, c.warm2, c.cool, c.base].join(', '), fontFamily: theme.font.family, alignItems: 'center', justifyContent: 'center', gap: 60}}>
      <div style={{transform: `scale(${popSpring(Math.max(0, local - 0.4), fps)})`}}><Logo w={560} /></div>
      <div style={{opacity: ramp(local, 1.0, 0.5)}}><FitLine text={tl.tagline} size={84} minSize={48} weight={700} color={theme.colors.lime} canWrap={false} /></div>
      <div style={{opacity: ramp(local, 1.4, 0.5)}}><FitLine text={tl.title} size={46} minSize={30} weight={500} color={theme.colors.text} /></div>
    </AbsoluteFill>
  );
};

export const StoryV3: React.FC<{tl: Timeline; stage: Stage}> = ({tl, stage}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const skins = stage.skins ?? {};
  const lines = tl.scenes.flatMap((s) => s.lines);
  const idx = Math.max(0, tl.scenes.findIndex((s) => t < s.end));
  const scene = t >= tl.scenes[tl.scenes.length - 1].end ? tl.scenes[tl.scenes.length - 1] : tl.scenes[idx];
  const line = lines.find((l) => t >= l.start - 0.1 && t < l.end + 0.35);
  const fadeIn = scene.n === tl.scenes[0].n ? 1 : ramp(t, scene.start, 0.4, easeInOut);
  const prev = tl.scenes[tl.scenes.indexOf(scene) - 1];
  // music ducks under every spoken line
  const volume = (f: number) => {
    const tt = f / fps;
    let near = 1;
    for (const l of lines) near = Math.min(near, tt < l.start ? (l.start - tt) / MUSIC.fade : tt > l.end ? (tt - l.end) / MUSIC.fade : 0);
    const v = MUSIC.under + (MUSIC.alone - MUSIC.under) * clamp01(near);
    return v * interpolate(tt, [0, 0.6, tl.dur - 1.5, tl.dur], [0, 1, 1, 0], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  };
  const sfx = tl.scenes.flatMap((s, i) => {
    const st = stage.scenes[String(s.n)];
    return [
      ...(i ? [{at: s.start - 0.05, name: 'whoosh'}] : []),
      ...(st?.props ?? []).map((p) => ({at: s.start + (p.at ?? 0.5), name: 'pop'})),
      ...(st?.points ? pointTimes(st.points, s).map((at) => ({at: s.start + at, name: 'tick'})) : []),
    ];
  });
  return (
    <AbsoluteFill style={{background: theme.colors.navy}}>
      {prev && fadeIn < 1 ? <SceneView scene={prev} st={stage.scenes[String(prev.n)]} skins={skins} t={t} fps={fps} /> : null}
      <AbsoluteFill style={{transform: `translateX(${(1 - fadeIn) * 1080}px)`, boxShadow: fadeIn < 1 ? '-30px 0 60px rgba(0,0,0,0.5)' : undefined}}>
        <SceneView scene={scene} st={stage.scenes[String(scene.n)]} skins={skins} t={Math.max(t, scene.n === tl.scenes[0].n ? 0 : scene.start)} fps={fps} walkIn={scene.n === tl.scenes[0].n ? tl.intro - 0.2 : undefined} enter={!!prev && (stage.scenes[String(prev.n)]?.bg !== stage.scenes[String(scene.n)]?.bg || castOf(prev, stage.scenes[String(prev.n)]).length === 0)} />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(11,11,37,0) 1440px, rgba(11,11,37,0.9) 1600px, rgba(11,11,37,0.96) 1920px)'}} />
      <Caption line={line} t={t} />
      <div style={{position: 'absolute', left: 0, bottom: 0, height: 10, width: `${(100 * t) / tl.dur}%`, background: theme.colors.mint}} />
      <Intro tl={tl} t={t} />
      <Outro tl={tl} t={t} fps={fps} />
      <Audio src={staticFile(stage.music ?? 'audio/v3/music.mp3')} loop volume={volume} />
      {sfx.map((x, i) => <Sequence key={i} from={Math.max(0, Math.round(x.at * fps))} durationInFrames={40}><Audio src={staticFile(`audio/v3/sfx_${stage.sfx?.[x.name] ?? x.name}.wav`)} volume={x.name === 'tick' ? 0.25 : 0.4} /></Sequence>)}
      {lines.map((l) => <Sequence key={l.file} from={Math.round(l.start * fps)} durationInFrames={Math.ceil((l.end - l.start) * fps) + 2}><Audio src={staticFile(l.file)} /></Sequence>)}
    </AbsoluteFill>
  );
};
