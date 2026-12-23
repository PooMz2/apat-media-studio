"""Voice track for one v3 clip. For every script line: record it (tts.py, cached), trim edge silence, level it,
and place it on a timeline with the gaps from assets/voices.json. Writes levelled wav files for Remotion and
video/src/v3/timeline_<clip>.json (scene and line times, plus a mouth shape track per line, 12 shapes a second).
usage: audio_v3.py <clip>"""
import json, os, subprocess, sys, wave, shutil
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tts
ROOT = tts.ROOT; SR = 44100; INTRO = 3.2; OUTRO = 4.5; SCENE_LEAD = 1.6; MOUTH_HZ = 12
def decode(mp3):
    tmp = mp3 + '.tmp.wav'   # the bundled ffmpeg has no raw output, so go through a wav file
    subprocess.run([shutil.which('npx') or 'npx', 'remotion', 'ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s16le', tmp],
                   cwd=os.path.join(ROOT, 'video'), stdin=subprocess.DEVNULL, check=True)
    with wave.open(tmp) as w: x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    os.remove(tmp); return x
def rms_env(x, win):
    n = len(x) // win; return np.sqrt((x[:n*win].reshape(n, win) ** 2).mean(axis=1) + 1e-12)
PAUSE_MAX = 0.30      # the speech engine sometimes stops for half a second or more inside a line; cap every such pause
def tighten(x, floor=None):
    """Shorten every silent stretch inside a line to PAUSE_MAX, cutting from its middle with a short cross-fade."""
    w = SR // 100; env = rms_env(x, w); q = env < (floor or max(env.max() * 0.07, 0.002)); keep = int(PAUSE_MAX * SR); f = int(0.012 * SR)
    out, pos, i = [], 0, 0
    while i < len(q):
        if not q[i]: i += 1; continue
        j = i
        while j < len(q) and q[j]: j += 1
        if i > 0 and j < len(q) and (j - i) * w > keep + 2 * f:
            a, b = i * w + keep // 2, j * w - keep // 2          # remove x[a:b]
            head = x[pos:a].copy(); tail = x[b:b + f] * np.linspace(0, 1, f); head[-f:] = head[-f:] * np.linspace(1, 0, f) + tail
            out.append(head); pos = b + f
        i = j
    out.append(x[pos:]); return np.concatenate(out)
def clean(x, mix):
    env = rms_env(x, 441); loud = np.nonzero(env > max(env.max() * 0.06, 0.003))[0]
    a = max(0, loud[0] * 441 - int(mix['edge_silence_s']['lead'] * SR)); b = min(len(x), (loud[-1] + 1) * 441 + int(mix['edge_silence_s']['tail'] * SR))
    x = tighten(x[a:b].copy()); env = rms_env(x, 441); speech = env[env > env.max() * 0.1]
    x *= 10 ** (mix['speech_level_db'] / 20) / np.sqrt((speech ** 2).mean())
    x = tighten(x, 0.02)      # second pass at the level the pause check (gaps_v3.py) measures with
    x = np.tanh(x / 0.9) * 0.9 if np.abs(x).max() > 0.9 else x     # soft limit, only when a peak would clip
    f = int(0.008 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); return x
def mouths(x):
    env = rms_env(x, SR // MOUTH_HZ); hi = np.percentile(env, 90)
    return [0 if e < hi * 0.18 else (1 if e < hi * 0.62 else 2) for e in env]
def run(clip):
    script = json.load(open(f'{ROOT}/scripts_v3/{clip}.json')); mix = tts.cast()['mix']; gap = mix['gap_s']
    flat = [(s, i, l) for s in script['scenes'] for i, l in enumerate(s['lines'])]
    raw = f'{ROOT}/audio_v3/lines/{clip}'; pub = f'{ROOT}/video/public/audio/v3/{clip}'; os.makedirs(raw, exist_ok=True); os.makedirs(pub, exist_ok=True)
    def rec(k):
        s, i, l = flat[k]; out = f"{raw}/{s['n']:02d}_{i}.mp3"
        tts.synth(l['who'], l['text'], out, mood=l.get('mood'), prev=flat[k-1][2]['text'] if k else None, next=flat[k+1][2]['text'] if k + 1 < len(flat) else None); return out
    with ThreadPoolExecutor(3) as ex: files = list(ex.map(rec, range(len(flat))))
    t = INTRO; scenes = []; prev = None
    for k, (s, i, l) in enumerate(flat):
        x = clean(decode(files[k]), mix)
        # "with_prev": true makes a line start together with the line before it (several people saying it at once);
        # every voice of such a group is turned down so the sum is about as loud as one voice
        group = l.get('with_prev') or (k + 1 < len(flat) and flat[k + 1][1] and flat[k + 1][2].get('with_prev'))
        if group: x = x * 0.5
        name = f"{s['n']:02d}_{i}.wav"
        with wave.open(f'{pub}/{name}', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
        if i == 0:
            if prev is not None: t += gap['chapter_change'] if prev[0]['chapter'] != s['chapter'] else gap['scene_change']
            if scenes: scenes[-1]['end'] = round(t, 3)
            scenes.append({'n': s['n'], 'chapter': s['chapter'], 'heading': s['heading'], 'sub': s['sub'], 'start': round(t, 3) if scenes else 0.0, 'lines': []})
            t += SCENE_LEAD if len(scenes) > 1 else 0.35   # time for the scene change and for people to walk in before the first line
        elif l.get('with_prev'): t = scenes[-1]['lines'][-1]['start']
        else: t += gap['to_narrator'] if l['who'] == 'narrator' and prev[2]['who'] != 'narrator' else (gap['same_speaker'] if l['who'] == prev[2]['who'] else gap['speaker_change'])
        d = len(x) / SR; scenes[-1]['lines'].append({'who': l['who'], 'text': l['text'], 'mood': l.get('mood', ''), **({'action': l['action']} if l.get('action') else {}), 'file': f'audio/v3/{clip}/{name}', 'start': round(t, 3), 'end': round(t + d, 3), 'mouth': mouths(x)})
        t = max(t + d, *(x['end'] for x in scenes[-1]['lines'])); prev = (s, i, l)
    scenes[0]['start'] = INTRO - 0.3; scenes[-1]['end'] = round(t + 0.8, 3)
    tl = {'id': clip, 'title': script['title'], 'tagline': script['tagline'], 'intro': INTRO, 'outroStart': scenes[-1]['end'], 'dur': round(scenes[-1]['end'] + OUTRO, 3), 'mouthHz': MOUTH_HZ, 'scenes': scenes}
    os.makedirs(f'{ROOT}/video/src/v3', exist_ok=True); json.dump(tl, open(f'{ROOT}/video/src/v3/timeline_{clip}.json', 'w'), ensure_ascii=False)
    print(clip, len(flat), 'lines', round(tl['dur'], 1), 's')
if __name__ == '__main__': run(sys.argv[1])
