"""Audition narrator voices locally: every Qwen3-TTS speaker x a few delivery styles, same two lines, so the voice can
be matched to a series' vibe by ear. Runs in the audio env (C:\\AI\\audio\\env313):

    python kit/voice_samples.py            -> out/voice_samples/<style>__<speaker>.wav  + index.txt

Put the winner in story.json: "voice": {"speaker": "<name>", "base_instruct": "<style text>", "wps": 3.0}
"""
import os
from pathlib import Path

import numpy as np
import soundfile as sf

os.environ.setdefault('HF_HOME', os.path.join(os.environ.get('AUDIO_ROOT', r'C:\AI\audio'), 'hf'))
import torch  # noqa: E402
from qwen_tts import Qwen3TTSModel  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / 'out' / 'voice_samples'
OUT.mkdir(parents=True, exist_ok=True)
TEXT = ("One man is holding every universe together. Alone. Forever. "
        "But the throne at the end of time... is starting to crack.")
STYLES = {
    'soothing': "A soothing, warm, intimate storyteller, like a late-night podcast. Soft and smooth, close to the mic, "
                "gentle but quick pace, a little awe in the voice.",
    'epic': "A deep, rich movie-trailer narrator. Confident, slow-burning tension, weight on key words, quick pace, "
            "dramatic pauses before reveals.",
    'mystery': "A hushed, curious mystery narrator telling a secret. Low and breathy, slightly tense, quick pace, "
               "rising intrigue toward the end.",
}
m = Qwen3TTSModel.from_pretrained('Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice', device_map='cuda:0', dtype=torch.bfloat16)
speakers = m.get_supported_speakers()
print('speakers:', speakers)
idx = []
for style, ins in STYLES.items():
    for sp in speakers:
        f = OUT / f'{style}__{sp}.wav'
        if f.exists():
            continue
        torch.manual_seed(11)
        wavs, sr = m.generate_custom_voice(text=TEXT, language='English', speaker=sp, instruct=ins)
        w = np.asarray(wavs[0], dtype=np.float32)
        sf.write(f, w / (np.max(np.abs(w)) or 1) * 0.89, sr)
        line = f'{f.name}  {len(w) / sr:.1f}s'
        idx.append(line)
        print(' ', line)
(OUT / 'index.txt').write_text('\n'.join(f'{k}: {v}' for k, v in STYLES.items()) + '\n\n' + '\n'.join(idx), encoding='utf-8')
print('SAMPLES DONE ->', OUT)
os.startfile(OUT)
