#!/usr/bin/env bash
# Rebuild the team manual PDF from docs/manual/manual.html.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
out="$root/docs/manual/คู่มือทำคลิปอบรม-APAT-v3.pdf"
mkdir -p "$root/.tmp/chromeprof"
chrome=$(command -v google-chrome || command -v chrome || ls "/c/Program Files/Google/Chrome/Application/chrome.exe" "/c/Program Files (x86)/Google/Chrome/Application/chrome.exe" 2>/dev/null | head -1)
[ -n "$chrome" ] || { echo "Google Chrome not found" >&2; exit 1; }
url="file://$root/docs/manual/manual.html"; case "$(uname -s)" in MINGW*|MSYS*) url="file:///$(cygpath -m "$root")/docs/manual/manual.html"; out_arg="$(cygpath -w "$out")";; esac
timeout 180 "$chrome" --headless=new --no-sandbox --disable-gpu \
  --user-data-dir="$root/.tmp/chromeprof" --no-pdf-header-footer \
  --print-to-pdf="${out_arg:-$out}" "$url" < /dev/null 2> /dev/null
"$root/tools/py" -c "import re,sys; sys.exit(1 if re.search('[\\u0e50-\\u0e59]', open(sys.argv[1]).read()) else 0)" "$root/docs/manual/manual.html" || { echo "Thai numerals found in manual.html" >&2; exit 1; }
pages=$("$root/tools/py" -c "import re,sys;print(len(re.findall(rb'/Type\s*/Page[^s]',open(sys.argv[1],'rb').read())))" "$out")
echo "$out ($pages pages)"
