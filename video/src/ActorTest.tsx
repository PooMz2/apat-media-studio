import React from 'react';
import {AbsoluteFill, Audio, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Actor} from './Actor';
import {loadFonts} from './fonts';
import {theme} from './theme';
import data from './actorTest.json';

loadFonts();
const aspect = {worker_walk: 711 / 1427, worker_ask: 686 / 1400, worker_idea: 550 / 1411, worker_thumbs: 606 / 1413, lead_walk: 971 / 1438, lead_explain: 781 / 1453, lead_thumbs: 640 / 1463};
export const actorTestDuration = data.duration;

export const ActorTest: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const [l1, l2, l3] = data.lines;
  const push = interpolate(t, [0, data.duration], [1, 1.07]);
  const line = data.lines.find((l) => t >= l.start - 0.1 && t < l.end + 0.25);
  const name = line ? (line.who === 'non' ? 'นนท์' : 'พี่ต้น') : '';
  return (
    <AbsoluteFill style={{background: '#0d1030', fontFamily: theme.font.family}}>
      <AbsoluteFill style={{transform: `scale(${push})`, transformOrigin: '50% 62%'}}>
        <Img src={staticFile('assets/bg/cnc_line.jpg')} style={{position: 'absolute', width: '100%', height: '100%', objectFit: 'cover'}} />
        <Actor
          seed={3} x={770} y={1390} h={800} aspect={aspect}
          enter={{from: 1380, start: 0.5, end: 2.3}}
          talk={[l2]}
          poses={[{t: 0, pose: 'lead_explain'}, {t: l3.end + 0.2, pose: 'lead_thumbs', keepOpen: true}]}
        />
        <Actor
          seed={1} x={320} y={1420} h={820} aspect={aspect}
          enter={{from: -300, start: 0.1, end: 2.0}}
          talk={[l1, l3]}
          poses={[
            {t: 0, pose: 'worker_walk'},
            {t: 2.1, pose: 'worker_ask'},
            {t: l2.start + 2.4, pose: 'worker_idea', keepOpen: true},
            {t: l3.start, pose: 'worker_ask'},
            {t: l3.end + 0.5, pose: 'worker_thumbs', keepOpen: true},
          ]}
        />
      </AbsoluteFill>
      <AbsoluteFill style={{background: 'linear-gradient(180deg, rgba(13,16,48,0.82) 0%, rgba(13,16,48,0) 22%, rgba(13,16,48,0) 70%, rgba(13,16,48,0.96) 84%)'}} />
      <div style={{position: 'absolute', top: 110, width: '100%', textAlign: 'center', color: '#ffc93c', fontWeight: 800, fontSize: 92, textShadow: '0 6px 24px rgba(0,0,0,0.5)'}}>ทดสอบการขยับ</div>
      <div style={{position: 'absolute', top: 232, width: '100%', textAlign: 'center', color: '#fff', fontWeight: 600, fontSize: 44}}>เดิน เปลี่ยนท่า กะพริบตา ปากขยับตามเสียง</div>
      {line ? (
        <div style={{position: 'absolute', top: 1560, left: 70, right: 70, textAlign: 'center', color: '#fff', fontWeight: 600, fontSize: 46, lineHeight: 1.35}}>
          <span style={{color: line.who === 'non' ? '#ffc93c' : '#9fd8ff'}}>{name}: </span>
          {line.text}
        </div>
      ) : null}
      <Audio src={staticFile('audio/actor_test.wav')} />
    </AbsoluteFill>
  );
};
