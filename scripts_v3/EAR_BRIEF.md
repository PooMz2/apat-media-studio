# Brief: polish one script so it is smooth to listen to

Goal: the operator is remaking Thai training clips for APAT staff with text-to-speech voices. He asked that the voice-over be adjusted so it flows smoothly to the ear ("ฟังลื่นหู"). The script you are given is already fact-checked. Your job is an ear edit only: make every spoken line sound like a person talking, without changing what is taught.

Edit the file named in your task in place (`scenes[].lines[].text`, and you may split or merge lines within a scene). Read it aloud in your head, line by line, in order.

Fix these:
- Telegraphic lines: bare noun lists, missing connectives, headline-style fragments. Give them a verb and a link word ("ทั้ง ... และ ...", "แล้วก็", "จากนั้น").
- Abrupt turns: a reply that does not answer the question before it, or a narrator line that starts cold after dialogue. Add a short bridge.
- Tongue-twisters and overloaded lines: more than three English terms in one line, or two ideas in one breath. Split the line.
- Repetition that grates: the same opening word or the same sentence ending in three lines in a row (for example every line ending in ค่ะ or นะ). Vary it. Keep politeness natural: non and ton are men (ครับ), may, fa and narrator are women (ค่ะ), and nobody needs a particle on every line.
- Step or chapter announcements read as bare labels (for example a line that is only a step name). Fold them into a sentence.

Do not change:
- Any fact, number, unit, step name, level name, acronym, rule or caution, or the fact that a figure is marked as hypothetical (สมมติ / ตัวอย่าง).
- Established terms in Latin letters (Kaizen, APAT, Up-Skill, Upskill, KPI, QC, NG, Set-up, Gemba, WI, OJT, DOWNTIME, the seven step names in capitals, product names).
- `n`, `chapter`, `heading`, `sub`, `visual`, `id`, `title`, `tagline`, the order of scenes, and who the speakers are (do not give a line to a different character unless a split needs it).
- Lines that already sound natural. Leave them alone; do not rewrite for the sake of it.

Limits: every `text` at most 90 characters; no emoji, brackets or stage directions; the file's total `text` length may grow by at most the amount stated in your task. Keep valid UTF-8 JSON with the same structure, written with indent 1 and ensure_ascii false.

When done, run `python3 tools/script_review.py <id>` from /home/administrator/Documents/KAIZEN and make sure it prints `ok`. Do not write any other file and do not call any paid API.

Report (short, English): how many lines you changed out of how many, the new total length, three before/after examples, and anything you wanted to change but could not within the rules.
