# DO NOT RUN: the user allows OpenRouter for audio only (2026-12-18). Kept for reference.
"""Image-to-video via OpenRouter /api/v1/videos. usage: video_gen.py <first_frame> <out.mp4> "<prompt>" [model] [seconds]"""
import base64, json, os, sys, time, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = "https://openrouter.ai/api/v1/videos"
def key():
    for line in open(os.path.join(ROOT, ".env")):
        if line.startswith("OPENROUTER_API_KEY="): return line.split("=", 1)[1].strip().strip('"')
def call(url, body=None):
    raise SystemExit("blocked: OpenRouter is for audio only in this project")
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None,
        headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    try: return urllib.request.urlopen(req, timeout=300)
    except urllib.error.HTTPError as e: raise SystemExit(f"failed {e.code}: {e.read().decode()[:700]}")
def uri(p):
    return f"data:image/{'png' if p.endswith('.png') else 'jpeg'};base64," + base64.b64encode(open(p, "rb").read()).decode()
def make(first, out, prompt, model="google/veo-3.1-lite", seconds=4, last=None, resolution="720p"):
    frames = [{"type": "image_url", "image_url": {"url": uri(first)}, "frame_type": "first_frame"}]
    if last: frames.append({"type": "image_url", "image_url": {"url": uri(last)}, "frame_type": "last_frame"})
    job = json.load(call(API, {"model": model, "prompt": prompt, "duration": int(seconds), "resolution": resolution,
        "aspect_ratio": "9:16", "generate_audio": False, "frame_images": frames}))
    print("job", {k: v for k, v in job.items() if k != "unsigned_urls"}, flush=True)
    poll = job.get("polling_url") or f"{API}/{job['id']}"
    t0 = time.time()
    while job.get("status") not in ("completed", "failed", "cancelled", "expired"):
        if time.time() - t0 > 1500: raise SystemExit("timed out")
        time.sleep(10); job = json.load(call(poll))
    if job["status"] != "completed": raise SystemExit("job " + json.dumps(job)[:600])
    urls = job.get("unsigned_urls") or []
    src = urls[0] if urls else f"{API}/{job['id']}/content?index=0"
    data = call(src).read() if "openrouter.ai" in src else urllib.request.urlopen(src, timeout=300).read()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); open(out, "wb").write(data)
    print(out, len(data), "usage", job.get("usage"), f"{time.time()-t0:.0f}s")
raise SystemExit("blocked: OpenRouter is for audio only in this project; this tool makes video and must not run")
if __name__ == "__main__":
    a = sys.argv
    make(a[1], a[2], a[3], *(a[4:5] or ["google/veo-3.1-lite"]), seconds=int(a[5]) if len(a) > 5 else 4)
