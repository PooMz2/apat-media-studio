# Writing a VideoSpec

A video is `src/specs/<id>.json` (type `VideoSpec` in `src/types.ts`). Each file becomes a composition with the same id.
Canvas 1080x1920, 60 fps. All positions are px. All times are seconds.

```
npm run still -- growth 12.5 out/g.png   # one frame
npm run render -- growth                 # out/growth.mp4 (h264 + aac)
npm run studio                           # live preview
```

Files: audio in `public/audio/<spec.audio>`. Images in `public/assets/`: `bg` names resolve to `public/assets/bg/<bg>`; `src`, `hero` and `icon` resolve to `public/assets/<path>`. A missing image renders a dashed box with its file name, so you can lay out before the art exists. A broken spec fails only its own render, with the list of problems.

## Screen zones (scene beats)

| Zone | y range | What lives there |
|---|---|---|
| Heading | 150 to 480 | 1 line: centre y 258, sub at 366. 2 lines: 212 and 320, sub at 437 |
| Stage | 500 to 1280 | Characters, props, bubbles, rings, checklist |
| Callout | 1290 to 1440 | The `callout` layer only (centre y 1364) |
| Caption band | 1300 down | Dark gradient from 1300, solid from 1560. Caption centred at y 1600 (cards 1580) |
| Progress + footer | 1715, 1773 | Drawn by the engine |

Keep layer centres inside x 60 to 1020 and the visible part of every layer inside y 500 to 1280. Character bodies may run down to y 1550: the caption band hides their legs, as in the reference. Without a callout the stage may use y down to 1300.

## Characters (img layers, as placed in the reference)

`w` is the rendered width of the PNG. Crop the PNG tight to the figure.

| Shot | w | x | y (centre) |
|---|---|---|---|
| One character, full body, beside a prop | 340 to 380 | 280 (left) or 800 (right) | 1040 to 1080 |
| Two characters facing each other | 400 each | 290 and 800 (`flip` one so they face) | 1110 |
| Close-up, head and torso | 620 to 700 | 330 or 750 | 1050 |
| Title or outro, small full body | 240 to 260 | 290 and 800 | 1190 to 1250 |

Speech bubbles sit just above the speaker's head: y 560 to 640, `tail` pointing to the speaker.

## Beats

```json
{"start": 30.53, "end": 37.53, "kind": "scene", "accent": "energy", "bg": "bench.jpg", "bgMotion": "zoomIn",
 "heading": ["เริ่มจากสิ่งรอบตัว"], "sub": "จุดไหนใช้พลังงานเกินจำเป็น?", "layers": []}
```

- `scene`: background with drift (`zoomIn` default, 6% over the beat), top and bottom gradients, heading, stage layers.
- `card`: purple-to-warm card. `eyebrow` (caps), `heading` (white line + accent line), then either `hero` (icon, about 440 wide, centre 540,868) or stage layers (bars, steps), and `note` at y 1364. Hero cards animate in: heading rises 360 px and the hero grows from 30% over 1.4 s.
- `title`: `heading` 2 lines (white, accent) over `bg`, `spec.level` as the big tag, `sub` as the tagline, `chapters` as the three coloured labels. No caption or footer.
- `outro`: like title without chapters.

`heading` with 2 lines: the first is white and the second takes the accent. With 1 line it takes the accent.

Accent: `lime` (yellow-green heading), `energy` (lime heading, mint eyebrow/note/progress), `process` (orange), `upskill` (sky blue). The progress line keeps the last non-lime accent; set `progressAccent` to force it.

Transitions (`transitionIn`): `fade` (default; a 0.36 s dip through warm light centred on `start`), `wipe` (dark-teal panel with gold edge, 0.32 s, use it once per chapter change), `cut`.

## Layers

Common: `at` (s after beat start, default 0), `until`, `enter` (`pop` default for img, bubble, sign, check, stat, checklist; `fade` otherwise), `idle`, `z`.

```json
{"type": "img", "src": "chars/l1_think.png", "x": 280, "y": 1040, "w": 340, "idle": "bob"}
{"type": "img", "src": "props/fan_blades.png", "x": 760, "y": 900, "w": 220, "idle": "spin"}
{"type": "bubble", "text": "ลองมองดู", "x": 750, "y": 612, "tail": "left", "tone": "accent", "at": 1.0}
{"type": "sign", "lines": ["เมื่อไม่ใช้งาน", "ปิดตามมาตรฐาน"], "x": 272, "y": 920, "rotate": -4}
{"type": "check", "x": 800, "y": 1032, "size": 130, "at": 1.2}
{"type": "ring", "x": 650, "y": 600, "r": 150}
{"type": "callout", "title": "ปิดเฉพาะอุปกรณ์ที่ได้รับอนุญาต", "text": "ไม่กระทบการผลิต คุณภาพ และระบบความปลอดภัย"}
{"type": "checklist", "title": "ENERGY KAIZEN", "x": 660, "y": 928, "w": 696,
 "items": [{"label": "พัดลมช่วงพัก", "icon": "icons/fan.png", "showAt": 0.95, "checkAt": 3}]}
{"type": "bars", "x": 540, "y": 880, "w": 680, "h": 597,
 "bars": [{"label": "ก่อน", "value": "100%", "ratio": 1, "tone": "warm"}, {"label": "หลัง", "value": "60%", "ratio": 0.6, "tone": "accent"}]}
{"type": "steps", "x": 540, "y": 845, "w": 708, "h": 591, "count": 5}
{"type": "chips", "x": 540, "y": 640, "direction": "row", "items": [{"label": "ค้นหา"}, {"label": "เสนอ", "showAt": 1}]}
{"type": "stat", "text": "30%", "x": 540, "y": 900}
```

- img: centre at x,y. `glow` adds an accent halo. `spin` rotates the whole image: use it on a separate blades or gear PNG.
- bubble: off-white pill (`light`) or accent-filled pill (`accent`), dark text, pops in. `\n` breaks lines.
- sign: paper card with tape. Line 1 dark, other lines larger teal.
- check: mint badge with a dark ring; the check mark draws in.
- ring: thin highlight ring that draws in and turns slowly, with a sparkle.
- callout: dark box at y 1364, 944 wide, accent title, white text. Fixed position.
- checklist: navy board; everything scales with `w`. Height is set by the item count (3 items: 0.92 x w). Rows pop in at `showAt`, the circle ticks at `checkAt` (both s after beat start; negative = already done).
- bars: grid plus cylinders that grow (1.2 s, 0.45 s apart). The box is value labels + plot + category labels. `warm` is salmon, `accent` is mint.
- steps: `count` rising bars in the accent colour, each topped by a check badge, in sequence.
- chips: pills in a row or column; a chip with `showAt` lights up then.
- stat: big accent number with glow.

To continue a layer across a beat boundary (same board, same character), repeat it in the next beat with the same coordinates and `"enter": "none"`.

## Comfortable text lengths

Text never leaves the frame: headings, subs and notes shrink to stay on one line; captions, bubbles and checklist labels shrink, then wrap. Keep under these to stay at full size:

| Text | Full size | Max characters per line |
|---|---|---|
| Heading line (scene) | 102 px | 16 |
| Card heading line 2 | 133 px | 13 |
| Sub | 53 px | 34 |
| Caption line | 53 px | 29 (2 lines max per caption) |
| Bubble line | 48 px | 20 |
| Callout title / text | 50 / 41 px | 31 / 37 |
| Card note | 62 px | 26 |
| Checklist label | 0.059 x w | 16 at w 696 |

Counts are spacing characters (vowel and tone marks above or below a letter do not count), measured on the reference's own lines, e.g. "ไม่จำกัดจำนวนเรื่อง" (15) fills 836 px as a heading.

## Timing

- Beats are contiguous and cover 0 to `duration`. Put each beat boundary on the caption change it belongs to: in the reference every heading change lands on a caption change.
- Typical lengths: scene 2 to 7 s, card 2.5 to 6 s, title 6 s, outro 6 s.
- `captions[].at` is absolute. A caption stays until the next one (it fades in over 0.08 s). One caption per narration phrase, 2 to 5 s each. Captions are hidden during title and outro.
- Layers usually enter 0.3 to 1.5 s into their beat, after the heading has faded in (0.08 to 0.43 s).
- A wipe's panel covers the frame 0.06 s before `start`, so put `start` on the narration break.
- Check a spec with `npm run still` at a few seconds, or `npm run studio`.
