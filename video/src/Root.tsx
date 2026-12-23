// Registers one composition per src/specs/<id>.json. A missing spec simply has no composition; a broken one fails only itself.
import React from 'react';
import {Composition} from 'remotion';
import {VeoTest} from './VeoTest';
import {WalkTest} from './WalkTest';
import {PoseTest} from './PoseTest';
import {SpeakerTest} from './SpeakerTest';
import {ExplainTest} from './ExplainTest';
import {ActorTest, actorTestDuration} from './ActorTest';
import {checkSpec} from './spec';
import {theme} from './theme';
import type {VideoSpec} from './types';
import {Video} from './Video';
import {Model3DPreview} from './Model3DPreview';
import {BgPreview} from './BgPreview';

declare const require: {
  context: (dir: string, deep: boolean, re: RegExp) => {keys: () => string[]; (key: string): unknown};
};

const ctx = require.context('./specs', false, /\.json$/);
const entries = ctx
  .keys()
  .filter((k) => k.startsWith('./'))
  .map((key) => ({file: key.slice(2), ...checkSpec(ctx(key), key.slice(2))}));

import {StoryV3, type Stage, type Timeline} from './v3/StoryV3';
import tl_start from './v3/timeline_start.json';
import st_start from './v3/stage_start.json';
import tl_growth from './v3/timeline_growth.json';
import st_growth from './v3/stage_growth.json';
import tl_leader from './v3/timeline_leader.json';
import st_leader from './v3/stage_leader.json';
import tl_upskill from './v3/timeline_upskill.json';
import st_upskill from './v3/stage_upskill.json';
import tl_kaizen from './v3/timeline_kaizen.json';
import st_kaizen from './v3/stage_kaizen.json';
import tl_newyear from './v3/timeline_newyear.json';
import st_newyear from './v3/stage_newyear.json';
const V3: [string, Timeline, Stage][] = [['start', tl_start as Timeline, st_start as Stage], ['growth', tl_growth as Timeline, st_growth as Stage], ['leader', tl_leader as Timeline, st_leader as Stage], ['upskill', tl_upskill as Timeline, st_upskill as Stage], ['kaizen', tl_kaizen as Timeline, st_kaizen as Stage], ['newyear', tl_newyear as Timeline, st_newyear as Stage]];
const Broken: React.FC<{problems: string[]}> = ({problems}) => {
  throw new Error(`Invalid spec:\n${problems.join('\n')}`);
};

const Main: React.FC<{spec: VideoSpec}> = ({spec}) => <Video spec={spec} />;

export const Root: React.FC = () => (
  <>
    {V3.map(([id, tl, stage]) => <Composition key={id} id={`v3-${id}`} component={StoryV3} width={1080} height={1920} fps={theme.canvas.fps} durationInFrames={Math.round(tl.dur * theme.canvas.fps)} defaultProps={{tl, stage}} />)}
    <Composition id="ActorTest" component={ActorTest} width={1080} height={1920} fps={theme.canvas.fps} durationInFrames={Math.round(actorTestDuration * theme.canvas.fps)} />
    <Composition id="ExplainTest" component={ExplainTest} width={1080} height={1920} fps={theme.canvas.fps} durationInFrames={480} />
    <Composition id="PoseTest" component={PoseTest} width={1080} height={1920} fps={theme.canvas.fps} durationInFrames={3480} />
    <Composition id="SpeakerTest" component={SpeakerTest} width={1080} height={1920} fps={theme.canvas.fps} durationInFrames={2760} />
    <Composition id="WalkTest" component={WalkTest} width={1080} height={1920} fps={theme.canvas.fps} durationInFrames={720} />
    <Composition id="bg-preview" component={BgPreview} width={1080} height={1920} fps={theme.canvas.fps} durationInFrames={1} defaultProps={{bg: 'office', who: ['non', 'ton']}} />
    <Composition id="model3d-preview" component={Model3DPreview} width={1080} height={800} fps={theme.canvas.fps} durationInFrames={180} defaultProps={{model: 'bulb', bg: 'office.jpg'}} />
    <Composition id="VeoTest" component={VeoTest} width={1080} height={1920} fps={theme.canvas.fps} durationInFrames={720} />
    {entries.map(({file, spec, problems}) => {
      const id = file.replace(/\.json$/, '');
      const fps = theme.canvas.fps;
      const frames = Math.max(1, Math.round((problems.length ? 1 : spec.duration) * fps));
      return problems.length ? (
        <Composition key={id} id={id} component={Broken} width={1080} height={1920} fps={fps} durationInFrames={frames} defaultProps={{problems}} />
      ) : (
        <Composition key={id} id={id} component={Main} width={1080} height={1920} fps={fps} durationInFrames={frames} defaultProps={{spec}} />
      );
    })}
  </>
);
