"""ElevenLabs speech for the APAT cast. Model is fixed to eleven_v4; voices are fixed in assets/voices.json.
usage: tts.py <character> "<text>" <out.mp3>   |   as a module: synth(character, text, out)"""
import hashlib, json, os, shutil, sys, urllib.request, urllib.error
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = "eleven_v4"
def key():
    for line in open(os.path.join(ROOT, ".env")):
        if line.startswith("ELEVENLABS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    raise SystemExit("no ELEVENLABS_API_KEY in .env")
def cast():
    return json.load(open(os.path.join(ROOT, "assets", "voices.json")))
def spoken(text):
    """The text as sent to the engine: on-screen spelling replaced by its spoken form."""
    try: m = json.load(open(os.path.join(ROOT, "assets", "pronounce.json")))
    except FileNotFoundError: m = {}
    for k, v in m.items(): text = text.replace(k, v)
    return text
MOODS = ('excited', 'curious', 'surprised', 'laughs', 'cheerful', 'warm', 'serious', 'proud', 'worried', 'thoughtful')
def synth(character, text, out, voice_id=None, seed=None, prev=None, next=None, mood=None):
    """prev/next: neighbouring lines, given to the engine so the intonation continues across lines."""
    text = spoken(text)
    if mood in MOODS: text = f'[{mood}] ' + text   # an audio tag: the engine acts it, it is not read aloud
    c = cast()
    v = c["characters"].get(character, {})
    voice_id = voice_id or v["voice_id"]
    cache = os.path.join(ROOT, "audio_v3", "cache", f"{character}_{hashlib.sha1((voice_id + MODEL + text).encode()).hexdigest()[:16]}.mp3")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    if os.path.exists(cache):
        shutil.copyfile(cache, out); return out
    body = {"text": text, "model_id": MODEL, "language_code": c.get("language", "th"),
            "seed": seed if seed is not None else v.get("seed", c.get("seed", 7))}
    if v.get("settings"): body["voice_settings"] = v["settings"]
    if prev: body["previous_text"] = spoken(prev)
    if next: body["next_text"] = spoken(next)
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"xi-api-key": key(), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        raise SystemExit(f"TTS failed {e.code}: {e.read().decode()[:400]}")
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    open(cache, "wb").write(data)
    shutil.copyfile(cache, out)
    return out
if __name__ == "__main__":
    ch, text, out = sys.argv[1:4]
    synth(ch, text, out, voice_id=sys.argv[4] if len(sys.argv) > 4 else None)
    print(out, os.path.getsize(out))
