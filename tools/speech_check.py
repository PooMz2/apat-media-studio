"""Check how the special names are actually said in the recorded lines.
Each line that contains a name from assets/pronounce_check.json is transcribed with Latin letters switched off,
so the model has to write the sounds in Thai script, and the result is matched against that name's rules.
Transcripts are cached by audio content in audio_v3/transcripts.json. usage: speech_check.py [clip...]"""
import hashlib, json, os, re, sys, wave
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); CACHE = f'{ROOT}/audio_v3/transcripts.json'
_model = None
def transcribe(path):
    global _model
    if _model is None:
        from faster_whisper import WhisperModel
        m = WhisperModel('large-v3', device='cpu', compute_type='int8'); tok = m.hf_tokenizer
        latin = [i for i in range(tok.get_vocab_size()) if re.search('[A-Za-z]', tok.id_to_token(i) or '') and not (tok.id_to_token(i) or '').startswith('<|')]
        _model = (m, [-1] + latin)
    w = wave.open(path); x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768; n = int(len(x) * 16000 / w.getframerate())
    x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)      # the model wants 16 kHz
    seg, _ = _model[0].transcribe(x, language='th', beam_size=5, suppress_tokens=_model[1])
    return ''.join(s.text for s in seg)
def run(clips):
    rules = {k: v for k, v in json.load(open(f'{ROOT}/assets/pronounce_check.json')).items() if not k.startswith('_')}
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}; bad = []; n = 0
    for c in clips:
        for s in json.load(open(f'{ROOT}/video/src/v3/timeline_{c}.json'))['scenes']:
            for i, l in enumerate(s['lines']):
                names = [k for k in rules if k in l['text']]
                if not names: continue
                f = f"{ROOT}/video/public/{l['file']}"; h = hashlib.sha1(open(f, 'rb').read()).hexdigest()
                if h not in cache: cache[h] = transcribe(f); json.dump(cache, open(CACHE, 'w'), ensure_ascii=False)
                t = cache[h]; n += 1
                for k in names:
                    r = rules[k]
                    if r.get('never') and re.search(r['never'], t): bad.append(f"{k} said wrongly: {c} scene {s['n']} line {i} {l['who']}: heard \"{t.strip()[:60]}\"")
                    elif not re.search(r['must'], t): bad.append(f"{k} not heard as expected: {c} scene {s['n']} line {i} {l['who']}: heard \"{t.strip()[:60]}\"")
    return bad, n
if __name__ == '__main__':
    bad, n = run(sys.argv[1:] or ['start', 'growth', 'leader', 'upskill', 'kaizen'])
    for b in bad: print('FAIL', b)
    print(f'speech_check: {n} lines with special names,', 'all passed' if not bad else f'{len(bad)} problems'); sys.exit(1 if bad else 0)
