# Brief: stage one APAT v3 training clip

Goal: the operator is remaking five vertical (1080x1920) Thai training clips. Script, voices and the renderer are done. You make ONE clip look good by filling in its staging file, so each scene shows the right place, the right props and the key points. The audience is factory and office staff.

## What exists (read these first)
- Renderer: `video/src/v3/StoryV3.tsx` (read it in full; the types `Stage`, `StageScene`, `Prop` at the top are your schema). Do not edit it or any other code.
- Script with a `visual` note per scene: `scripts_v3/<clip>.json`. Timeline (scene start/end in seconds): `video/src/v3/timeline_<clip>.json`.
- Your file: `video/src/v3/stage_<clip>.json`. It has a first pass (`bg` or `card` per scene, plus `skins`, which you must keep unchanged). You edit ONLY this file.
- Backgrounds: `video/public/assets/bg/*.jpg`, used by name without `.jpg`. Prefer the clean rooms: `cnc_line`, `workbench`, `training_room`, `office`, `meeting_room`, `qc_room`, `exterior_logo`. The `ref_*` files are frames from an old clip; use one only if you looked at it and it has NO people in it.
- Prop art (transparent PNG): `video/public/assets/{growth,kaizen,leader,upskill}/*.png`, written as `src: "kaizen/fan.png"`. Any clip may use any folder. Never use a file whose name starts with `worker_`, `lead_`, `may_`, `fa_`, `mentor_` or `team` (old character art in the wrong uniform).

## Screen layout
- Header (chapter, heading, sub) fills y 150 to 420 in a scene with people, y 330 to 620 in a card scene.
- People stand on y 1500. Heads start near y 740 (1 or 2 people), 860 (3 people), 940 (4 people). Two people stand at x 290 and 790; one at 540; three at 200, 540, 880.
- Captions fill y 1540 to 1920. Keep everything out of there.
- So in a scene with people, props go in the band y 460 to 720 (prop `y` is its centre; `w` at most 230), or between two people around x 540, y 900 to 1300 (`w` at most 240). Never cover a face.
- A card scene (narrator only, no people) has free space y 660 to 1480: one large prop (`w` 380 to 520) or a row of 2 to 3 (`w` 240 to 300), and/or `points`.
- `points`: 2 to 10 short Thai phrases (each at most 22 characters in a card, 12 in a scene with people) that light up in order. Use them for named steps, question lists, checklists the script teaches. In a scene with people they sit at y 450, so do not put props in the top band there as well.
- `at` on a prop is seconds after the scene starts; time it to the line that mentions the thing (use the timeline). `label` is an optional short Thai caption under a prop.
- `cast`: only set it to put people into a narrator-only scene, or to remove them. Ids: `non`, `may`, `fa`, `ton`.

## Rules
- Text you add (labels, points) must come from the script's own words and facts. Invent nothing. Use ordinary digits (0-9), never Thai numerals.
- Look at every image before you use it (open the file). A prop must clearly be the thing the line talks about.
- 0 to 3 props per scene. An empty scene is better than a wrong prop. Vary backgrounds so neighbouring scenes are not all the same room, but keep a place the script says the scene is in.
- Do not call any paid or outside service. Do not generate images. Do not touch other files.

## Check your work
From `video/`, render stills and look at them (one per scene, at a moment after its props and points have appeared):
```
export TMPDIR=<repo>/.tmp_stage_<clip>; mkdir -p $TMPDIR
npx remotion still src/index.ts v3-<clip> <scratch>/<clip>_<n>.jpg --frame=<second*60> --image-format=jpeg --scale=0.4 --gl=swangle --log=error < /dev/null
rm -rf $TMPDIR
```
Fix anything that overlaps a face, the header or the captions, or that reads wrong. The JSON must stay valid.

## Report back (short)
Per scene: background, props, points. Then anything the script's `visual` asks for that no existing art could show.
