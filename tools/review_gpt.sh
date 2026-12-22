#!/bin/bash
# Second opinion on a clip script from another AI maker (GPT through the Codex CLI, read-only), so a fact the Claude
# reviewer misses in the same way is still caught. It sends the content file and the script text to OpenAI through the
# person's own ChatGPT sign-in; nothing else leaves the machine. Free within the ChatGPT plan.
# usage: tools/review_gpt.sh <content file> <script file> [out.md]     prints the review; exit 1 if codex is missing
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; C="$1"; S="$2"; OUT="${3:-$ROOT/scripts_v3/check/$(basename "${S%.*}")_gpt_review.md}"
CODEX=$(command -v codex) || { echo "codex not installed: GPT review skipped"; exit 1; }
codex login status < /dev/null >/dev/null 2>&1 || { echo "codex not signed in: GPT review skipped"; exit 1; }
mkdir -p "$(dirname "$OUT")"; W=$(mktemp -d); cp "$C" "$W/content.txt"; cp "$S" "$W/script.txt"
"$CODEX" exec -s read-only --skip-git-repo-check -C "$W" -o "$OUT" "You check a Thai training-clip script against its source content for a factory in Thailand.
Read content.txt (the source, the only truth) and script.txt (the script).
script.txt is a deliberate rewrite of the content as a lively dialogue between cartoon characters (a narrator, Non, Ton, May, Fa), split into short lines. That change of form is intended: do not report missing narration, visuals, on-screen text, timings or storyboard layout. Judge only the teaching content: facts, numbers, steps, rules, permissions and safety.
1. List every teaching point, number, step name, rule and safety warning in content.txt. For each, say whether script.txt carries it unchanged (OK), changed (CHANGED: how), or leaves it out (MISSING).
2. List every fact, number, rule, reward or promise in script.txt that content.txt does not support (ADDED).
3. List any sentence a Thai factory worker could misunderstand, with a clearer wording.
Answer in Thai, ordinary digits only. Be specific: quote the line. End with one line: RESULT: PASS (no CHANGED, MISSING or ADDED) or RESULT: FAIL." < /dev/null > "$W/log" 2>&1
rc=$?; rm -rf "$W"
[ $rc = 0 ] && [ -s "$OUT" ] || { echo "GPT review failed (codex exit $rc)"; exit 1; }
cat "$OUT"; echo; echo "saved: $OUT"
