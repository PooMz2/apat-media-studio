// Every layout and motion number of the APAT V2 look lives here. All px are on the 1080x1920 canvas, all times in seconds.
import type {Accent} from './types';

// Sampled from the reference decoded as limited-range video (how players show it).
const lime = '#ECFE54';
const mint = '#69FDC0';
const orange = '#FDBC4F';
const sky = '#8DEAFD';

export const theme = {
  canvas: {width: 1080, height: 1920, fps: 60},
  font: {family: 'Kanit'},

  colors: {
    lime,
    mint,
    orange,
    sky,
    text: '#FEF8F3', // caption / heading white
    navy: '#0B0B25', // bottom band
    ink: '#1C2340', // dark text on light boxes
  },

  // What each beat accent paints. line = progress line; null keeps the previous beat's line colour.
  accents: {
    lime: {heading: lime, eyebrow: lime, note: lime, bubble: lime, line: null},
    energy: {heading: lime, eyebrow: mint, note: mint, bubble: lime, line: mint},
    process: {heading: orange, eyebrow: orange, note: orange, bubble: orange, line: orange},
    upskill: {heading: sky, eyebrow: sky, note: sky, bubble: sky, line: sky},
  } satisfies Record<Accent, {heading: string; eyebrow: string; note: string; bubble: string; line: string | null}>,
  defaultLine: mint,

  // Safe text box: nothing textual goes outside x in [safeX, 1080 - safeX].
  safeX: 70,

  scene: {
    topGradient: {from: 'rgba(18,18,50,0.85)', mid: 'rgba(24,24,64,0.32)', midAt: 300, to: 'rgba(30,30,70,0)', end: 540},
    bgZoom: 0.06, // scale gained over a beat for zoomIn / lost for zoomOut
    bgPan: 50, // px travelled over a beat for panLeft / panRight
    bgOverscan: 1.08, // background is drawn this much larger so pans never show an edge
    // Centre y of each heading line and of the sub line, for one-line and two-line headings.
    heading: {one: {lines: [258], sub: 366}, two: {lines: [212, 320], sub: 437}, size: 102, weight: 700, minSize: 60, shadow: '0 4px 14px rgba(10,10,30,0.45)'},
    sub: {size: 53, weight: 700, minSize: 34},
    enterDelay: 0.08,
    enterDur: 0.35,
    enterRise: 0,
  },

  card: {
    bg: {
      base: 'linear-gradient(180deg, #0D0825 0%, #181034 10%, #241C4A 22%, #33296A 38%, #393070 50%, #36326E 60%, #2A2558 70%, #15123A 80%, #0B0B27 88%, #0A0A26 100%)',
      warm: 'radial-gradient(ellipse 95% 40% at 96% 42%, rgba(178,104,100,0.95) 0%, rgba(160,94,100,0.6) 45%, rgba(150,90,100,0) 82%)',
      warm2: 'radial-gradient(ellipse 55% 22% at 55% 18%, rgba(150,110,128,0.55) 0%, rgba(140,100,120,0) 70%)',
      cool: 'radial-gradient(ellipse 55% 40% at 0% 50%, rgba(66,62,128,0.6) 0%, rgba(66,62,128,0) 75%)',
    },
    eyebrow: {y: 150, size: 39, weight: 700, letterSpacing: 1},
    heading: {line1Y: 296, line1Size: 87, line2Y: 440, line2Size: 133, single: {y: 420, size: 133}, weight: 700, minSize: 60},
    hero: {x: 540, y: 868, w: 440},
    orbit: {cx: 540, cy: 880, ringR: 410, ticks: 60, rx: 515, ry: 165, tilt: -12, color: 'rgba(240,210,170,0.38)', tick: 'rgba(240,200,120,0.55)'},
    note: {y: 1364, size: 62, weight: 700},
    sparkles: 26,
    // Hero cards: heading starts `rise` px lower and the hero starts small and `heroDrop` px lower; both settle over dur.
    enter: {rise: 350, delay: 0.35, dur: 1.0, heroFrom: 0.3, heroDrop: 220},
  },

  title: {
    line1: {y: 244, size: 168},
    line2: {y: 400, size: 196},
    weight: 800,
    rotate: -2,
    level: {y: 1438, size: 108, weight: 800},
    tagline: {y: 1566, size: 46, weight: 700},
    chapters: {y: 1692, size: 39, weight: 700, x0: 100, x1: 944, delay: 0.9, stagger: 0.15},
  },
  outro: {
    line1: {y: 234, size: 130},
    line2: {y: 386, size: 130},
    weight: 800,
    rotate: -2.5,
    level: {y: 1460, size: 100, weight: 800},
    tagline: {y: 1604, size: 50, weight: 700},
  },

  // Dark band behind the caption. Scene and card draw it themselves; title/outro use the lighter one.
  bottomGradient: {
    scene: {start: 1300, solid: 1560, color: '#0B0B25'},
    card: {start: 1400, solid: 1600, color: '#0B0B25'},
    title: {start: 1250, solid: 1900, color: '#080822', mid: 'rgba(14,12,44,0.6)'},
  },

  caption: {y: 1600, cardY: 1580, maxW: 910, size: 53, lineHeight: 82, weight: 700, minSize: 36, fade: 0.08},
  progress: {y: 1715, x0: 120, x1: 960, h: 5, track: 'rgba(255,255,255,0.16)'},
  footer: {y: 1773, padX: 224, size: 30, weight: 600, color: '#D7CCE0', letterSpacing: 0.5},

  transition: {
    fade: 0.36, // dip-through-warm-light cross-fade
    fadeWash: 'rgba(250,206,160,1)',
    fadeWashPeak: 0.75,
    fadeWashMask: 'linear-gradient(180deg, #000 0px, #000 1320px, transparent 1560px)', // the wash never covers the caption band
    wipe: 0.32,
    wipeLead: 0.06, // the panel is centred this long before the beat start
    wipePanel: 'linear-gradient(90deg, #12425A 0%, #1B5A73 40%, #154B62 70%, #0F3A50 100%)',
    wipeSkew: 0.085, // horizontal lean of the panel edges, as a fraction of the height
    wipeGold: '#E8B54A',
    wipeGoldW: 12,
    wipeLine: 'rgba(170,230,240,0.8)',
    chrome: 0.3, // caption/footer fade when entering or leaving a title/outro
  },

  enter: {
    fadeDur: 0.4,
    pop: {damping: 11, stiffness: 170, mass: 0.7},
    popFrom: 0.3,
    slideDist: 220,
    slideDur: 0.6,
    walkDur: 1.8,
    walkStepHz: 2.6,
    walkBob: 12,
    walkTilt: 2.5,
    exitDur: 0.25,
  },

  idle: {
    bob: {amp: 6, period: 2.6},
    float: {amp: 12, period: 3.4, tilt: 1.5},
    spin: {degPerSec: 300},
    pulse: {amp: 0.035, period: 1.6},
    sway: {deg: 3, period: 3},
  },

  layers: {
    placeholder: {bg: 'rgba(225,225,235,0.22)', border: '3px dashed rgba(255,255,255,0.55)', radius: 32, text: 'rgba(255,255,255,0.85)', size: 26},
    bubble: {size: 48, weight: 700, padX: 80, padY: 26, minW: 184, radius: 48, light: '#F4F0E8', maxW: 760, tail: 44, tailAt: 0.3, shadow: '0 8px 22px rgba(10,10,30,0.35)'},
    sign: {size: 30, sizeBig: 38, weight: 700, paper: '#F6EED9', tape: '#E9B04B', ink: '#1C2340', accentInk: '#156A5E', padX: 28, padY: 20, radius: 14},
    check: {size: 96, fill: mint, ring: '#1C2340', mark: '#1C2340'},
    ring: {width: 5, draw: 0.7, glow: 'rgba(230,240,120,0.6)'},
    callout: {y: 1364, w: 944, padY: 10, radius: 24, bg: 'rgba(16,18,46,0.86)', border: 'rgba(255,255,255,0.08)', titleSize: 50, textSize: 41, weight: 700},
    // Checklist sizes are fractions of the board width w, so one board scales as a whole.
    checklist: {
      panel: '#172E50', border: '#D3DFE5', radius: 0.034, borderW: 0.016, titleY: 0.136, titleSize: 0.083, firstRowY: 0.317, rowPitch: 0.206,
      rowH: 0.158, rowInset: 0.09, rowBg: '#F8F1E2', rowRadius: 0.018, labelSize: 0.059, labelColor: '#1C2340', icon: 0.11,
      circle: 0.094, circleIdle: '#C3C7CF', bottomPad: 0.135,
    },
    // Bars: value label above each bar, category label below, faint grid over the plot.
    bars: {
      warmTop: '#FFE6D2', warmMid: '#FB9A7C', warmDark: '#D0675B', warmLabel: '#FE9375',
      goodTop: '#EAFFF4', goodMid: '#6CF5BE', goodDark: '#2DBA8A', goodLabel: mint,
      valueSize: 76, labelSize: 54, valueGap: 1.25, valueLift: 1.45, labelGap: 1.7, labelDrop: 0.48, barW: 0.306, cap: 0.12, grow: 1.2, stagger: 0.45,
      grid: 'rgba(255,255,255,0.12)', gridLines: 5, gridOverhang: 0,
    },
    steps: {top: '#86D3F5', bottom: '#2F6EC2', grow: 0.45, stagger: 0.32, gap: 0.125, minRatio: 0.21, check: 90, checkGap: 25},
    chips: {size: 32, weight: 600, padX: 30, padY: 12, gap: 18, bg: 'rgba(24,26,52,0.82)', border: 2},
    stat: {size: 180, weight: 800},
  },
};

export type Theme = typeof theme;
