"""List Thai voices in the ElevenLabs shared voice library for a new character, with a preview link to listen to.
Free: only reads the library, records nothing. A person must listen and choose (Claude cannot hear).
usage: find_voice.py [--gender male|female] [--age young|middle_aged|old] [--search "<words>"] [--n 15]"""
import argparse, json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tts
P = argparse.ArgumentParser(); P.add_argument('--gender'); P.add_argument('--age'); P.add_argument('--search'); P.add_argument('--n', type=int, default=15); a = P.parse_args()
q = {'language': 'th', 'page_size': a.n, **{k: v for k, v in (('gender', a.gender), ('age', a.age), ('search', a.search)) if v}}
used = {c.get('voice_id') or c.get('library_voice_id') for c in json.load(open(os.path.join(tts.ROOT, 'assets', 'voices.json'), encoding='utf-8'))['characters'].values()}
req = urllib.request.Request('https://api.elevenlabs.io/v1/shared-voices?' + urllib.parse.urlencode(q), headers={'xi-api-key': tts.key()})
for v in json.load(urllib.request.urlopen(req, timeout=30)).get('voices', []):
    tag = '  (already used by the cast)' if v['voice_id'] in used else ''
    print(f"{v['name']}{tag}\n  id {v['voice_id']} | {v.get('gender')} {v.get('age')} {v.get('accent') or ''} | {(v.get('description') or '')[:110]}\n  listen: {v.get('preview_url')}")
