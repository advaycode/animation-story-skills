"""Narration with Qwen3-TTS 1.7B CustomVoice (Apache-2.0), one wav per line, local GPU.
Runs in C:\\AI\\audio\\env313.   python kit/tts.py shorts/K01_doom_right

Every line gets the base voice description plus its own delivery note (story.json 'instruct'), so the read rises
and falls like the saved story reels (13 dB swing) instead of Kokoro's flat delivery. Two takes per line; the take
whose pace is closest to the 2.7 words/s story target is kept. Falls back to Kokoro if Qwen fails to load.
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

os.environ.setdefault('HF_HOME', os.path.join(os.environ.get('AUDIO_ROOT', r'C:\AI\audio'), 'hf'))
short = Path(sys.argv[1]).resolve()
story = json.loads((short / 'story.json').read_text(encoding='utf-8'))
out = short / 'work' / 'vo'
out.mkdir(parents=True, exist_ok=True)
V = story['voice']
TARGET_WPS = V.get('wps', 3.3)
if V.get('engine') == 'none':          # wordless (the top 'What if' sims): silent 'lines' sized to on-screen reading time
    for sh in story['shots']:
        n = len(sh.get('line', '').split())
        sec = sh.get('hold', 1.4 + 0.32 * n)
        sf.write(out / f"{sh['id']}.wav", np.zeros(int(sec * 24000), np.float32), 24000)
    print('VOICE DONE none (wordless, %d lines)' % len(story['shots']))
    sys.exit(0)   # matches shorts-hooks-and-story (3.2-3.6); 2.7 read slow on D01-D10


def words(t):
    return len(t.replace('-', ' ').split())


def trim(w, sr, thr=0.012):
    a = np.abs(w)
    idx = np.where(a > thr)[0]
    if len(idx) == 0:
        return w
    s, e = max(0, idx[0] - int(0.03 * sr)), min(len(w), idx[-1] + int(0.08 * sr))
    return w[s:e]


def qwen():
    import torch
    from qwen_tts import Qwen3TTSModel
    m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice', device_map='cuda:0', dtype=torch.bfloat16)
    print('speakers:', m.get_supported_speakers())

    def say(text, instruct, seed):
        torch.manual_seed(seed)
        wavs, sr = m.generate_custom_voice(text=text, language='English', speaker=V['speaker'],
                                           instruct=V['base_instruct'] + ' Delivery for this line: ' + instruct)
        return np.asarray(wavs[0], dtype=np.float32), sr
    return say


def kokoro():
    from kokoro_onnx import Kokoro
    d = Path(os.environ.get('KOKORO_DIR', r'C:\AI\doomsday-gpu-job-v2\voice'))
    k = Kokoro(str(d / 'kokoro-v1.0.onnx'), str(d / 'voices-v1.0.bin'))

    def say(text, instruct, seed):
        w, sr = k.create(text, voice=V['fallback_kokoro'], speed=0.95, lang='en-us')
        return np.asarray(w, dtype=np.float32), sr
    return say


try:
    say, engine = qwen(), 'qwen3'
except Exception as e:
    print('Qwen3-TTS unavailable, using Kokoro:', repr(e)[:300])
    say, engine = kokoro(), 'kokoro'

report = {}
for sh in story['shots']:
    f = out / f"{sh['id']}.wav"
    if f.exists():
        w, sr = sf.read(f)
        report[sh['id']] = dict(sec=len(w) / sr, engine='cached')
        continue
    best = None
    for seed in (11, 23):
        w, sr = say(sh['line'], sh.get('instruct', ''), seed)
        w = trim(w, sr)
        sec = len(w) / sr
        wps = words(sh['line']) / max(sec, 0.1)
        score = abs(wps - TARGET_WPS) if words(sh['line']) > 2 else abs(sec - 0.7)
        if best is None or score < best[0]:
            best = (score, w, sr, sec, wps)
    _, w, sr, sec, wps = best
    peak = np.max(np.abs(w)) or 1
    sf.write(f, (w / peak * 0.89).astype(np.float32), sr)
    report[sh['id']] = dict(sec=round(sec, 2), wps=round(wps, 2), engine=engine)
    print(f"  {sh['id']}  {sec:5.2f}s  {wps:4.2f} w/s  {sh['line']}")
(out / 'report.json').write_text(json.dumps(report, indent=1), encoding='utf-8')
print('VOICE DONE', engine)
