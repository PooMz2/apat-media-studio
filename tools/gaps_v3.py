"""List pauses inside each recorded line, so odd breaks can be found without listening. usage: gaps_v3.py [min_seconds] [clip...]"""
import json, os, sys, wave, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def gaps(path, floor=0.02, win=0.02):
    w = wave.open(path); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
    if w.getnchannels() > 1: x = x.reshape(-1, w.getnchannels()).mean(axis=1)
    n = int(sr * win); e = np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(axis=1)); q = e < floor
    out, i = [], 0
    while i < len(q):
        if q[i]:
            j = i
            while j < len(q) and q[j]: j += 1
            if i > 0 and j < len(q): out.append((round(i * win, 2), round((j - i) * win, 2)))
            i = j
        else: i += 1
    return out, len(x) / sr
if __name__ == '__main__':
    lim = float(sys.argv[1]) if len(sys.argv) > 1 else 0.45
    for c in (sys.argv[2:] or ['start', 'growth', 'leader', 'upskill', 'kaizen']):
        tl = json.load(open(f'{ROOT}/video/src/v3/timeline_{c}.json'))
        for s in tl['scenes']:
            for i, l in enumerate(s['lines']):
                g, d = gaps(f"{ROOT}/video/public/{l['file']}")
                big = [(a, b) for a, b in g if b >= lim]
                if big: print(f"{c} s{s['n']} #{i} {l['who']} {d:.1f}s gaps(at,len)={big} | {l['text']}")
