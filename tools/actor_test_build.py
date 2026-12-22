import json, os, subprocess, sys, wave, shutil
import numpy as np
sys.path.insert(0, 'tools'); import tts
S = '/tmp/claude-1000/s/179226449277/scratchpad/'
SR, FPS = 48000, 60
LINES = [('non', 'พี่ต้นครับ พักเที่ยงแล้ว พัดลมตรงโต๊ะงานยังหมุนอยู่เลย ไม่มีใครนั่งสักคน'),
         ('ton', 'นนท์สังเกตเก่งนะ นั่นแหละ จุดเริ่มต้นของ Kaizen พลังงาน'),
         ('non', 'เรื่องแค่นี้ก็นับด้วยเหรอครับ ผมนึกว่า Kaizen ต้องเป็นเรื่องใหญ่')]
mix = tts.cast()['mix']
def load(ch, text, i):
    mp3 = os.path.abspath(f'audio_v3/test/l{i}.mp3'); wav = S + f'l{i}.wav'
    tts.synth(ch, text, mp3, prev=LINES[i-1][1] if i else None, next=LINES[i+1][1] if i + 1 < len(LINES) else None)
    subprocess.run([shutil.which('npx') or 'npx', 'remotion', 'ffmpeg', '-v', 'error', '-y', '-i', mp3, '-ar', str(SR), '-ac', '1', wav], cwd='video', stdin=subprocess.DEVNULL, check=True)
    w = wave.open(wav); a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    n = SR // 50; fr = a[:len(a)//n*n].reshape(-1, n); e = np.sqrt((fr**2).mean(1)); act = np.nonzero(e > 0.012)[0]
    a = a[max(0, act[0]*n - int(SR*mix['edge_silence_s']['lead'])): min(len(a), (act[-1]+1)*n + int(SR*mix['edge_silence_s']['tail']))]
    fr = a[:len(a)//n*n].reshape(-1, n); e = np.sqrt((fr**2).mean(1)); rms = np.sqrt((fr[e > 0.02]**2).mean())
    a = a * (10 ** (mix['speech_level_db'] / 20) / rms); return np.clip(a, -0.98, 0.98)
t = 2.6; out = np.zeros(int(SR * 30), np.float32); segs = []
for i, (ch, text) in enumerate(LINES):
    a = load(ch, text, i); s = int(t * SR); out[s:s+len(a)] += a
    blk = SR * 5 // FPS; nb = len(a) // blk; env = np.array([np.sqrt((a[k*blk:(k+1)*blk]**2).mean()) for k in range(nb)])
    op = (env > 0.45 * np.median(env[env > 0.02])).tolist(); run = 0
    for k in range(len(op)):
        run = run + 1 if op[k] else 0
        if run > 3: op[k] = False; run = 0
    segs.append({'who': ch, 'text': text, 'start': round(t, 3), 'end': round(t + len(a) / SR, 3), 'mouth': [int(v) for v in op]})
    t += len(a) / SR + mix['gap_s']['speaker_change']
dur = t + 1.6; out = out[:int(dur * SR)]
os.makedirs('video/public/audio', exist_ok=True)
w = wave.open('video/public/audio/actor_test.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
json.dump({'duration': round(dur, 2), 'lines': segs}, open('video/src/actorTest.json', 'w'), ensure_ascii=False)
print('duration', round(dur, 2), [(s['who'], s['start'], s['end']) for s in segs])
