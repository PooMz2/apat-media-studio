"""Music via OpenRouter (google/lyria-4). usage: music.py <out_basename> "<prompt>" """
import base64, json, os, sys, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def key():
    for line in open(os.path.join(ROOT, ".env")):
        if line.startswith("OPENROUTER_API_KEY="): return line.split("=", 1)[1].strip().strip('"')
def shape(o, d=0):
    if isinstance(o, dict): return {k: shape(v, d+1) for k, v in o.items()}
    if isinstance(o, list): return [shape(v, d+1) for v in o[:3]]
    if isinstance(o, str) and len(o) > 120: return f"<str {len(o)}: {o[:40]}...>"
    return o
def make(out, prompt, model="google/lyria-4"):
    body = {"model": model, "modalities": ["text", "audio"], "stream": True, "messages": [{"role": "user", "content": prompt}]}
    import openrouter_guard; openrouter_guard.allow("https://openrouter.ai/api/v1/chat/completions", body)
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    chunks, text, a, usage, seen = [], [], {}, None, set()
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            for line in r:
                line = line.decode().strip()
                if not line.startswith("data:") or line.endswith("[DONE]"): continue
                ev = json.loads(line[5:])
                usage = ev.get("usage") or usage
                if ev.get("error"): raise SystemExit("music failed: " + json.dumps(ev["error"])[:400])
                for c in ev.get("choices", []):
                    d = c.get("delta", {}); seen.update(d.keys())
                    if d.get("content"): text.append(d["content"])
                    au = d.get("audio") or {}
                    for k, v in au.items():
                        if k != "data": a[k] = v
                    if au.get("data"): chunks.append(au["data"])
    except urllib.error.HTTPError as e: raise SystemExit(f"music failed {e.code}: {e.read().decode()[:600]}")
    msg = {"content": "".join(text)}; r = {"usage": usage}
    data = "".join(chunks)
    if not data: raise SystemExit(f"no audio; delta keys {seen}; text {msg['content'][:300]}")
    raw = base64.b64decode(data)
    ext = a.get("format") or ("mp3" if raw[:3] == b"ID3" or raw[:2] == b"\xff\xfb" else "wav" if raw[:4] == b"RIFF" else "bin")
    p = f"{out}.{ext}"; open(p, "wb").write(raw)
    print(p, len(raw), "usage", r.get("usage"), "text:", (msg.get("content") or "")[:200])
if __name__ == "__main__": make(sys.argv[1], sys.argv[2])
