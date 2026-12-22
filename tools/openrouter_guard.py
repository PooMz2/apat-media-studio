"""The user allows OpenRouter for audio only: never images, video or animation, not even for a test (2026-12-18).
Every tool that calls OpenRouter must pass its request through allow() first."""
AUDIO_MODELS = ('google/lyria',)          # prefixes of models that return audio only
def allow(url, body):
    model = (body or {}).get('model', ''); mods = set((body or {}).get('modalities') or [])
    ok = url.rstrip('/').endswith('/chat/completions') and model.startswith(AUDIO_MODELS) and mods <= {'text', 'audio'} and 'audio' in mods
    if not ok: raise SystemExit(f'blocked: OpenRouter is for audio only in this project (asked for {url.split("/api/")[-1]} with model "{model}")')
