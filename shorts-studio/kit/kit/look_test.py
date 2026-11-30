"""Render one mid-shot still of every scene (small, fast) and tile them into one contact sheet.
    python kit/look_test.py [scene ...]     -> work/looktest/sheet.jpg
"""
import json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
import os
BL = os.environ.get('BLENDER') or json.loads((Path(__file__).resolve().parent.parent / 'config.json').read_text())['blender']
sys.path.insert(0, str(ROOT / 'kit'))
NAMES = sys.argv[1:] or ['mask_close', 'doom_turn', 'balcony', 'earths_collide', 'nyc_rift', 'earths_explode', 'heroes_argue', 'hall_map',
                         'battleworld_reveal', 'battleworld', 'card_secretwars', 'mask_red', 'sentinel', 'franklin', 'mask_split']
out = ROOT / 'work' / 'looktest'
out.mkdir(parents=True, exist_ok=True)
N, F = 96, 60
for n in NAMES:
    r = subprocess.run([BL, '-b', '--factory-startup', '-P', str(ROOT / 'kit' / 'render_shot.py'), '--', '--scene', n, '--frames', str(N),
                        '--out', str(out), '--res', '432x768', '--samples', '16', '--still', str(F)], capture_output=True, text=True, errors='replace')
    ok = (out / f'still_{n}_{F:04d}.png').exists() and 'RENDERED' in r.stdout
    print(n, 'ok' if ok else 'FAILED')
    if not ok:
        print('\n'.join([l for l in (r.stdout + r.stderr).splitlines() if 'Error' in l or 'Traceback' in l or 'File "' in l or 'line' in l][-12:]))
ims = [(n, out / f'still_{n}_{F:04d}.png') for n in NAMES if (out / f'still_{n}_{F:04d}.png').exists()]
cols = 5
W, H = 216, 384
sheet = Image.new('RGB', (W * cols, H * ((len(ims) + cols - 1) // cols)), 'black')
for i, (n, p) in enumerate(ims):
    im = Image.open(p).convert('RGB').resize((W, H))
    ImageDraw.Draw(im).text((4, 4), n, fill='yellow')
    sheet.paste(im, ((i % cols) * W, (i // cols) * H))
sheet.save(out / 'sheet.jpg', quality=88)
print('sheet', out / 'sheet.jpg')
