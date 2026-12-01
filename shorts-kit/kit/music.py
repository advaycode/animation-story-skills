"""One continuous music bed per Short with ACE-Step 1.5 (MIT), local GPU. Runs in C:\\AI\\audio\\env313.
    python kit/music.py shorts/K01_doom_right <seconds>
Writes work/music/bed.wav. Lifts and drop-outs are done later in the mix (kit/mix.py), on the story's turns.
"""
import json
import os
import shutil
import sys
from pathlib import Path

short = Path(sys.argv[1]).resolve()
secs = float(sys.argv[2])
story = json.loads((short / 'story.json').read_text(encoding='utf-8'))
M = story['music']
out = short / 'work' / 'music'
out.mkdir(parents=True, exist_ok=True)
if (out / 'bed.wav').exists():
    print('MUSIC cached')
    sys.exit(0)

ACE = Path(os.environ.get('AUDIO_ROOT', r'C:\AI\audio')) / 'ACE-Step-1.5'
os.chdir(ACE)
sys.path.insert(0, str(ACE))
from acestep.handler import AceStepHandler  # noqa: E402
from acestep.llm_inference import LLMHandler  # noqa: E402
from acestep.inference import GenerationParams, GenerationConfig, generate_music  # noqa: E402

dit = AceStepHandler()
dit.initialize_service(project_root=str(ACE), config_path='acestep-v15-turbo', device='cuda')
llm = LLMHandler()
try:
    llm.initialize(checkpoint_dir=str(ACE / 'checkpoints'), lm_model_path='acestep-5Hz-lm-1.7B', backend='pt', device='cuda')
except Exception as e:
    print('LM planner not loaded (music still works from the caption):', repr(e)[:200])
    llm = None

params = GenerationParams(caption=M['caption'], instrumental=True, bpm=M['bpm'], keyscale=M.get('key', ''),
                          timesignature='4', duration=secs, inference_steps=8, seed=1234)
cfg = GenerationConfig(batch_size=2, audio_format='wav')
res = generate_music(dit, llm, params, cfg, save_dir=str(out))
if not res.success:
    raise SystemExit('music failed: %s' % res.error)
paths = [a['path'] for a in res.audios]
for i, p in enumerate(paths):
    shutil.copy(p, out / f'take{i}.wav')
shutil.copy(paths[0], out / 'bed.wav')
print('MUSIC DONE', paths)

