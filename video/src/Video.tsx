// One VideoSpec -> one video: beats in time order, transitions between them, then the caption chrome on top of everything.
import React, {useMemo} from 'react';
import {AbsoluteFill, Audio, getStaticFiles, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {clamp01, easeInOut, ramp} from './anim';
import {beatViews, bottomBand} from './beats';
import {loadFonts} from './fonts';
import {FitLine, fitSize} from './text';
import {theme} from './theme';
import {buildWindows, captionAt, chromeOpacity, currentWindow, halfOverlap, transitionCenter, wipeGeometry, type BeatWindow} from './timeline';
import type {VideoSpec} from './types';

loadFonts();

const W = theme.canvas.width;
const T = theme.transition;

// Opacity of a beat and how much warm wash sits over it, at absolute time `now`.
const beatLook = (win: BeatWindow, next: BeatWindow | undefined, now: number) => {
  let opacity = 1;
  let wash = 0;
  const d = halfOverlap('fade');
  if (win.transition === 'fade') {
    const u = clamp01((now - (win.beat.start - d)) / (2 * d));
    opacity = Math.min(opacity, ramp(u, 0.35, 0.65, easeInOut));
    wash = Math.max(wash, T.fadeWashPeak * clamp01(1 - Math.abs(u * 2 - 1)));
  }
  if (next?.transition === 'fade') {
    const u = clamp01((now - (next.beat.start - d)) / (2 * d));
    wash = Math.max(wash, T.fadeWashPeak * clamp01(u * 2));
  }
  return {opacity, wash};
};

const wipeProgress = (start: number, now: number) => (now - (transitionCenter(start, 'wipe') - T.wipe / 2)) / T.wipe;

const Wipe: React.FC<{start: number; now: number}> = ({start, now}) => {
  const u = wipeProgress(start, now);
  if (u <= 0 || u >= 1) return null;
  const {lean, panelW, left} = wipeGeometry(u);
  const g = T.wipeGoldW;
  return (
    <AbsoluteFill style={{overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute',
          top: 0,
          left,
          width: panelW + lean,
          height: '100%',
          clipPath: `polygon(${lean}px 0, ${panelW + lean}px 0, ${panelW}px 100%, 0 100%)`,
          background: `${bottomBand(theme.bottomGradient.scene)}, ${T.wipePanel}`,
        }}
      />
      {/* gold trailing edge */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: left - g,
          width: lean + 2 * g,
          height: '100%',
          clipPath: `polygon(${lean}px 0, ${lean + g}px 0, ${g}px 100%, 0 100%)`,
          background: T.wipeGold,
        }}
      />
      {/* thin light leading edge */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: left + panelW - 3,
          width: lean + 6,
          height: '100%',
          clipPath: `polygon(${lean + 3}px 0, ${lean + 6}px 0, 3px 100%, 0 100%)`,
          background: T.wipeLine,
        }}
      />
    </AbsoluteFill>
  );
};

// While a wipe runs, the incoming beat only shows behind the panel's trailing edge.
const wipeClip = (win: BeatWindow, now: number) => {
  if (win.transition !== 'wipe') return undefined;
  const u = wipeProgress(win.beat.start, now);
  if (u >= 1) return undefined;
  const {lean, left} = wipeGeometry(Math.max(0, u));
  return `polygon(0 0, ${left + lean}px 0, ${left}px 100%, 0 100%)`;
};

const Chrome: React.FC<{spec: VideoSpec; wins: BeatWindow[]; now: number}> = ({spec, wins, now}) => {
  const c = theme.caption;
  const p = theme.progress;
  const f = theme.footer;
  const vis = chromeOpacity(wins, now);
  const cur = captionAt(spec.captions, now);
  const lines = cur ? cur.cap.text.split('\n') : [];
  const fit = fitSize(lines, c.size, c.minSize, c.weight, c.maxW);
  const capOpacity = cur ? ramp(now, cur.cap.at, c.fade, (v) => v) : 0;
  const line = currentWindow(wins, now).line;
  const progress = clamp01(now / spec.duration);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{opacity: vis}}>
        {cur && (
          <div
            style={{
              position: 'absolute',
              top: currentWindow(wins, now).beat.kind === 'card' ? c.cardY : c.y,
              left: theme.safeX,
              width: W - 2 * theme.safeX,
              transform: 'translateY(-50%)',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              opacity: capOpacity,
            }}
          >
            {lines.map((l, i) => (
              <FitLine key={i} text={l} size={fit.size} minSize={c.minSize} weight={c.weight} color={theme.colors.text} maxW={c.maxW} lineHeight={(c.lineHeight * fit.size) / c.size} />
            ))}
          </div>
        )}
        <div style={{position: 'absolute', top: p.y, left: p.x0, width: p.x1 - p.x0, height: p.h, borderRadius: p.h, background: p.track}} />
        <div style={{position: 'absolute', top: p.y, left: p.x0, width: (p.x1 - p.x0) * progress, height: p.h, borderRadius: p.h, background: line}} />
        <div
          style={{
            position: 'absolute',
            top: f.y,
            left: f.padX,
            right: f.padX,
            transform: 'translateY(-50%)',
            display: 'flex',
            justifyContent: 'space-between',
            fontFamily: theme.font.family,
            fontWeight: f.weight,
            fontSize: f.size,
            color: f.color,
            letterSpacing: f.letterSpacing,
            whiteSpace: 'pre',
          }}
        >
          <span>{spec.project}</span>
          <span>{spec.level}</span>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Video: React.FC<{spec: VideoSpec}> = ({spec}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const now = frame / fps;
  const wins = useMemo(() => buildWindows(spec), [spec]);
  const audioPath = `audio/${spec.audio}`;
  const hasAudio = useMemo(() => getStaticFiles().some((f) => f.name === audioPath), [audioPath]);
  const live = wins.filter((w) => now >= w.from && now < w.to);
  return (
    <AbsoluteFill style={{background: theme.colors.navy}}>
      {hasAudio && <Audio src={staticFile(audioPath)} />}
      {live.map((win) => {
        const View = beatViews[win.beat.kind];
        const next = wins[win.index + 1];
        const look = beatLook(win, next, now);
        return (
          <AbsoluteFill key={win.index} style={{opacity: look.opacity, clipPath: wipeClip(win, now)}}>
            <View beat={win.beat} spec={spec} t={now - win.beat.start} fps={fps} />
            {look.wash > 0 && (
              <AbsoluteFill style={{background: T.fadeWash, opacity: look.wash, maskImage: T.fadeWashMask, WebkitMaskImage: T.fadeWashMask}} />
            )}
          </AbsoluteFill>
        );
      })}
      {wins
        .filter((w) => w.transition === 'wipe')
        .map((w) => (
          <Wipe key={w.index} start={w.beat.start} now={now} />
        ))}
      <Chrome spec={spec} wins={wins} now={now} />
    </AbsoluteFill>
  );
};
