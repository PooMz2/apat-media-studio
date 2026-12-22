// Data shape for one APAT V2-style video. A video is a list of beats laid on the narration audio.
// All positions are px on the 1080x1920 canvas. All times are seconds on the video's audio timeline.

export type Accent = 'lime' | 'energy' | 'process' | 'upskill';
// lime = default yellow-green heading (#DCEB4B-ish). energy = mint green. process = orange. upskill = sky blue.

export type Enter = 'none' | 'fade' | 'pop' | 'slideLeft' | 'slideRight' | 'slideUp' | 'walkInLeft' | 'walkInRight';
export type Idle = 'none' | 'bob' | 'float' | 'spin' | 'pulse' | 'sway';

type LayerBase = {
  at?: number; // seconds after the beat starts when the layer enters (default 0)
  until?: number; // seconds after the beat starts when the layer leaves (default: beat end)
  enter?: Enter; // default 'pop' for props/bubbles, 'fade' otherwise
  idle?: Idle;
  z?: number;
};

export type Layer =
  // An image from public/assets (transparent PNG). x,y = centre of the image, w = rendered width.
  | (LayerBase & {type: 'img'; src: string; x: number; y: number; w: number; flip?: boolean; rotate?: number; glow?: boolean})
  // Speech bubble. tail points down-left or down-right toward the speaker. tone: light = off-white, accent = filled with the beat accent.
  | (LayerBase & {type: 'bubble'; text: string; x: number; y: number; tail: 'left' | 'right' | 'none'; tone?: 'light' | 'accent'})
  // Small paper sign / label card sitting in the scene (e.g. "ช่วงพัก อย่าลืมปิดพัดลม").
  | (LayerBase & {type: 'sign'; lines: string[]; x: number; y: number; rotate?: number})
  // Green circular check badge.
  | (LayerBase & {type: 'check'; x: number; y: number; size?: number})
  // Thin glowing ring that highlights a spot in the background.
  | (LayerBase & {type: 'ring'; x: number; y: number; r: number})
  // Dark rounded info box with an accent title line and a white body line, sits just above the caption.
  | (LayerBase & {type: 'callout'; title: string; text?: string})
  // Checklist board (dark navy panel, title in accent caps, rows with icon + label + check circle).
  | (LayerBase & {type: 'checklist'; title: string; x: number; y: number; w: number; items: {label: string; icon?: string; showAt?: number; checkAt?: number}[]})
  // Before/after style bar chart with value labels above and labels below. Bars grow in.
  | (LayerBase & {type: 'bars'; x: number; y: number; w: number; h: number; bars: {label: string; value: string; ratio: number; tone: 'warm' | 'accent'}[]})
  // Rising step bars with check badges (growth chart).
  | (LayerBase & {type: 'steps'; x: number; y: number; w: number; h: number; count: number})
  // Row or column of pill chips (e.g. step names). Each chip can light up at a time.
  | (LayerBase & {type: 'chips'; x: number; y: number; direction: 'row' | 'column'; items: {label: string; showAt?: number}[]})
  // Large number / stat text in the stage (e.g. "30%").
  | (LayerBase & {type: 'stat'; text: string; x: number; y: number; size?: number});

export type Caption = {at: number; text: string}; // text may contain one '\n'. A caption shows until the next one starts.

export type Beat = {
  start: number; // absolute seconds
  end: number;
  // scene = illustrated background + heading + stage layers (the default look).
  // card  = dark purple/orange gradient card with orbit rings and one hero icon, eyebrow label on top.
  // title = opening shot: big two-line project title over the factory exterior, level tag + tagline.
  // outro = closing shot: "APAT" + project name over the factory exterior with both characters.
  kind: 'scene' | 'card' | 'title' | 'outro';
  accent: Accent;
  bg?: string; // background image in public/assets/bg, required for scene/title/outro
  bgMotion?: 'zoomIn' | 'zoomOut' | 'panLeft' | 'panRight' | 'still';
  eyebrow?: string; // small caps label above the heading on cards, e.g. "ENERGY KAIZEN"
  heading: string[]; // 1 or 2 lines. With 2 lines the first is white and the second takes the accent colour. With 1 line it takes the accent colour.
  sub?: string; // small white line under the heading
  note?: string; // card only: accent line under the hero icon
  hero?: string; // card only: icon image in public/assets
  hero3d?: string; // card only: name of a 3D model in src/hero3d (see HERO3D_MODELS). Wins over `hero`.
  transitionIn?: 'cut' | 'fade' | 'wipe'; // wipe = diagonal teal panel with gold edge (used between chapters)
  layers?: Layer[];
  // Added for the engine (optional):
  chapters?: {label: string; accent: Accent}[]; // title only: the small coloured chapter labels under the tagline
  progressAccent?: Accent; // colour of the progress line from this beat on. Default: the beat accent, except 'lime' keeps the previous colour (mint at the start)
};

export type VideoSpec = {
  id: string; // growth | leader | upskill | kaizen | start
  project: string; // footer left, e.g. "APAT   SMART GROWTH"
  level: string; // footer right, e.g. "L3–L5"
  audio: string; // file in public/audio
  duration: number; // seconds
  captions: Caption[]; // absolute times, whole video
  beats: Beat[]; // contiguous, cover 0..duration
};
