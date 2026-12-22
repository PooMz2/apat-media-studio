"""Check that this machine's ElevenLabs key can reach every character voice in assets/voices.json, so every clip keeps
the same voices. A cloned voice exists only in the account that made it: another account's key cannot use it.
Free: only reads voice information, records nothing. usage: voices_check.py      exit code 1 when a voice is missing"""
import json, os, sys, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tts
v = json.load(open(os.path.join(tts.ROOT, 'assets', 'voices.json'), encoding='utf-8'))['characters']; bad = []
for who, c in v.items():
    vid = c.get('voice_id') or c.get('library_voice_id')
    req = urllib.request.Request(f'https://api.elevenlabs.io/v1/voices/{vid}', headers={'xi-api-key': tts.key()})
    try:
        with urllib.request.urlopen(req, timeout=20) as r: name = json.load(r).get('name', '?'); print(f'ok   {who}: {name}')
    except urllib.error.HTTPError as e:
        bad.append(who); print(f'FAIL {who}: {c.get("voice_name")} not reachable with this key (HTTP {e.code})')
print('voices: all reachable' if not bad else f'voices: {len(bad)} missing - use the company ElevenLabs account key, or ask the owner to share the voice')
sys.exit(1 if bad else 0)
