# Brief: make one APAT v3 script livelier

Goal: the operator watched the five finished training clips and said the talk between the characters is flat: "ช่วยทำให้คุยกันให้สนุกกว่านี้ หรือคุยให้ตื่นเต้นขึ้น". You rewrite the wording of ONE clip's dialogue so the characters sound like real colleagues who enjoy talking, and you give each line a mood for the voice engine. The audience is Thai factory and office staff.

## Files
- Your script: `scripts_v3/<clip>.json`. Edit only this file. The original writing brief (cast, tone, text-to-speech rules) is `scripts_v3/BRIEF.md`; read it first, its rules still hold.

## What must NOT change (other finished work is keyed to it)
- The scenes, their order, and every scene's `n`, `chapter`, `heading`, `sub`, `visual`.
- In every scene: the number of lines, and who speaks each line (`who`), in the same order.
- Every teaching point, step name, level name, term, number and caution a line carries stays in that same line. Invent no facts, numbers, rewards or promises. Keep `Kaizen`, `APAT`, `Up-Skill`, `KPI`, `QC`, `NG`, `Set-up`, `Gemba` and all English terms spelled as they are. Ordinary digits only.
- `id`, `title`, `tagline`.

## What to change
- The wording of the characters' lines (`non`, `ton`, `may`, `fa`). Make them react to each other: surprise, teasing between friends, a quick laugh, a doubtful "เดี๋ยวนะ", an excited "โห จริงเหรอครับ", an "อ๋อ เข้าใจแล้ว", a proud "เห็นไหมล่ะ". Vary sentence length; let questions be real questions. Natural spoken Thai, the way people on a shop floor talk, polite but not stiff. Keep each character's personality from BRIEF.md.
- Do not overdo it: no more than one interjection in a line, no slang a manager would object to, no jokes at anyone's expense, never mocking safety or quality.
- The narrator stays warm and clear. You may tighten a narrator line or give it a little more energy, but keep its content.
- Add `"mood"` to every line: one of `excited`, `curious`, `surprised`, `laughs`, `cheerful`, `warm`, `serious`, `proud`, `worried`, `thoughtful`. It tells the voice how to say the line; it is never shown or spoken. Pick what the line really is; vary moods through a scene; use `laughs` rarely (at most 2 per clip) and `serious` for safety and quality cautions. Narrator: mostly `warm` or `cheerful`.

## Limits
- Each `text` at most 90 Thai characters, no brackets, emoji or stage directions inside `text`.
- The clip's total `text` length may grow by at most 6% over the current file.
- Then validate your own file with a small script and fix what fails: valid JSON; same scene count; per scene the same `n`, `chapter`, `heading`, `sub`, `visual`, line count and `who` sequence as `scripts_v3/_before_lively/<clip>.json`; every line has an allowed `mood`; no `text` over 90 characters; total length within the limit; every English term and every number that was in a line of the old file is still in the same line of the new file.

Do not call any text-to-speech or other outside service. Do not touch other files. Do not ask questions; decide.

## Report back (short)
Total characters before and after, the validation result, and 5 before/after line pairs that show the change best.
