"""Festive sound effects made in code (no service, same file every run), as extra choices beside the approved
sfx_whoosh / sfx_pop / sfx_tick. Each is levelled to the matching approved effect.
  jingle  sleigh-bell shake, for a scene change (beside whoosh)
  chime   bright bell ding, for a prop appearing (beside pop)
  twinkle soft music-box note, for a point appearing (beside tick)
usage: tools/py tools/sfx_synth.py   -> video/public/audio/v3/sfx_<name>.wav"""
import os, wave, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = f'{ROOT}/video/public/audio/v3'; SR = 44100
rng = np.random.default_rng(12)
def bell(f, dur, partials=((1, 1), (2.76, 0.5), (5.4, 0.25), (8.93, 0.12)), decay=6.0):
    t = np.arange(int(dur * SR)) / SR
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * decay * (1 + 0.6 * k)) for k, a in partials)
def jingle():
    x = np.zeros(int(0.9 * SR))
    for i in range(46):   # many small bells struck in a shaking rhythm that dies away
        at = (0.025 + 0.6 * (i / 46) ** 1.3 + 0.012 * rng.standard_normal()); s = max(0, int(at * SR))
        b = bell(rng.uniform(2600, 5200), 0.25, ((1, 1), (1.5, 0.4), (2.7, 0.3)), decay=22) * (1 - i / 52)
        n = min(len(b), len(x) - s); x[s:s + n] += b[:n] * rng.uniform(0.5, 1)
    hiss = rng.standard_normal(len(x)) * np.exp(-np.arange(len(x)) / SR * 5) * 0.05
    return x + np.convolve(hiss, [1, -1], 'same')
def chime():
    return bell(1568, 1.2, decay=3.2) + 0.6 * np.pad(bell(2093, 1.2, decay=3.6), (int(0.06 * SR), 0))[:int(1.2 * SR)]
def twinkle():
    return bell(2637, 0.5, ((1, 1), (4.0, 0.2)), decay=9)
def rms(x): return np.sqrt((x ** 2).mean()) if len(x) else 1
def read(p):
    with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32767; return a.reshape(-1, w.getnchannels()).mean(1)
def loud(x):   # level of the loud part only, so a long tail does not count
    env = np.sqrt(np.convolve(x ** 2, np.ones(441) / 441, 'same')); return rms(x[env > env.max() * 0.1])
for name, fn, like in (('jingle', jingle, 'whoosh'), ('chime', chime, 'pop'), ('twinkle', twinkle, 'tick')):
    x = fn(); f = int(0.004 * SR); x[:f] *= np.linspace(0, 1, f); x[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))
    x *= loud(read(f'{OUT}/sfx_{like}.wav')) / loud(x); x = np.clip(x, -0.98, 0.98)
    with wave.open(f'{OUT}/sfx_{name}.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes())
    print(f'sfx_{name}.wav {len(x) / SR:.2f} s (level of sfx_{like})')
