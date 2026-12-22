# Brief: rewrite one APAT training-clip script (v3)

Goal: the operator is remaking five vertical training clips for factory and office staff at APAT (Asia Precision). Each clip gets a completely rewritten Thai voice-over, spoken by a fixed cast with text-to-speech. You write the script for ONE clip. A person will review it before any audio is recorded.

## Sources (read both in full)
- The storyboard `.txt` named in your task. It is the source of truth for the content: every teaching point, step name, level name, term and number.
- The transcript `.json` named in your task: what the old clip actually said (speech-to-text, so it contains errors and may skip passages). Use it only to see the old pacing and wording. Do not copy its sentences.

## What "rewritten" means
- New wording and a fresh arrangement. Reorder, merge or split scenes if it teaches better. Open with a hook the viewer recognises from their own work, not with a definition.
- Keep every teaching point of the storyboard. Drop nothing a learner is expected to remember (step names, level names, acronyms, rules, cautions).
- Invent no facts. Any figure that is an illustration must be marked as an example in the spoken line or on screen (`ตัวอย่าง` / `ข้อมูลสมมติ`), exactly as the storyboard treats it. Do not add new numbers, policies, rewards or promises.
- Teach through the characters: a question, a mistake, a short exchange, then the narrator states the point. Avoid long narrator monologues; no more than 3 narrator lines in a row.

## Cast (fixed voices; keep each person consistent across all five clips)
- `narrator` ผู้บรรยาย: woman, warm and clear, states the takeaways. Ends sentences with ค่ะ/นะคะ sparingly.
- `non` นนท์: junior operator, orange helmet. Curious, eager, asks the questions a new employee would. Says ครับ. Calls the lead "พี่ต้น".
- `ton` พี่ต้น: team lead, white helmet. Calm mentor, explains with shop-floor examples, never scolds. Says ครับ/นะ.
- `may` เมย์: office / planning staff. Practical, brings the office point of view. Says ค่ะ. Refers to herself as "เมย์".
- `fa` พี่ฟ้า: senior QC inspector. Precise, cares about data and root cause. Says ค่ะ.
Use only the people the clip needs. The narrator is in every clip.

## Writing for text-to-speech
- Natural spoken Thai, short sentences. One line = one speaker = one breath, at most 90 Thai characters.
- Keep established terms in their usual form (Kaizen, APAT, Up-Skill, KPI, QC, NG, Set-up, Gemba). Write numbers as digits with their unit.
- No emoji, no stage directions, no brackets inside `text`. Punctuate with spaces and commas the way Thai is read aloud.

## Length (count only the characters inside `text`)
The limit for your clip is in your task. Stay inside it: it sets the clip's running time (about 10 characters per second).

## On-screen text per scene
- `heading`: at most 18 characters. `sub`: at most 30 characters. They summarise the scene; they are not a copy of the speech.
- `chapter`: a short chapter name; use 3 to 5 chapters per clip.
- `visual`: one or two English sentences for the animator: where it is (factory exterior, CNC line, workbench, training room, office, meeting room, QC room, or a full-screen card) and who is doing what, plus any key prop, checklist, chart or 3-step graphic to show.

## Output
Write exactly one file, the path given in your task, as valid UTF-8 JSON:

```
{
 "id": "<clip id>",
 "title": "<Thai title>",
 "tagline": "<closing line shown on the last frame, at most 30 characters>",
 "scenes": [
  {"n": 1, "chapter": "...", "heading": "...", "sub": "...", "visual": "...",
   "lines": [{"who": "narrator|non|ton|may|fa", "text": "..."}]}
 ]
}
```

Aim for 2 to 5 lines per scene. Then validate your own file: it parses as JSON, every `who` is one of the five ids, no `text` is over 90 characters, heading/sub limits hold, and the total `text` length is inside your limit. Fix what fails.

Do not write any other file. Do not call any text-to-speech or other paid API. Do not ask questions; decide and note the decision.

## Report back (short)
Total characters and scene count; any storyboard point you could not fit; any place where the storyboard and the old transcript disagree on a fact; any term whose pronunciation a speech engine may get wrong.
