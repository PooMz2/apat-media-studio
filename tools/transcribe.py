import sys, json, wave
import numpy as np
def load(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768.0; return a
from faster_whisper import WhisperModel
m = WhisperModel("large-v3", device="cpu", compute_type="int8", cpu_threads=16)
for n in sys.argv[1:]:
    segs, info = m.transcribe(load(f"inputs/audio/{n}.wav"), language="th", word_timestamps=True, vad_filter=False, beam_size=5)
    out = [{"start": s.start, "end": s.end, "text": s.text, "words": [{"s": w.start, "e": w.end, "w": w.word} for w in (s.words or [])]} for s in segs]
    json.dump(out, open(f"inputs/audio/{n}.json", "w"), ensure_ascii=False, indent=1)
    print(n, len(out), "segments", flush=True)
