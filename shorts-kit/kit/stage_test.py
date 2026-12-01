"""Render one still per stage spec and tile them: python kit/stage_test.py <specs.json> [frame]
specs.json = {"name": {stage spec}, ...}  ->  work/stagetest/sheet.jpg"""
import json, os, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw
ROOT = Path(__file__).resolve().parent.parent
BL = os.environ.get('BLENDER') or json.loads((Path(__file__).resolve().parent.parent / 'config.json').read_text())['blender']
specs = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
F = int(sys.argv[2]) if len(sys.argv) > 2 else 50
out = ROOT / 'work' / 'stagetest'
out.mkdir(parents=True, exist_ok=True)
ims = []
for n, sp in specs.items():
    f = out / f'{n}.json'
    f.write_text(json.dumps(sp), encoding='utf-8')
    r = subprocess.run([BL, '-b', '--factory-startup', '-P', str(ROOT / 'kit' / 'render_shot.py'), '--', '--scene', 'stage', '--spec', str(f),
                        '--frames', '96', '--out', str(out / n), '--res', os.environ.get('RES','432x768'), '--samples', os.environ.get('SAMP','16'), '--still', str(F)],
                       capture_output=True, text=True, errors='replace')
    p = out / n / f'still_stage_{F:04d}.png'
    if p.exists():
        ims.append((n, p))
        print(n, 'ok')
    else:
        print(n, 'FAILED')
        print('\n'.join([l for l in (r.stdout + r.stderr).splitlines() if 'Error' in l or 'File "' in l or 'line' in l.lower()][-10:]))
cols, W, H = 6, 216, 384
sheet = Image.new('RGB', (W * cols, H * max(1, (len(ims) + cols - 1) // cols)), 'black')
for i, (n, p) in enumerate(ims):
    im = Image.open(p).convert('RGB').resize((W, H))
    ImageDraw.Draw(im).text((4, 4), n, fill='yellow')
    sheet.paste(im, ((i % cols) * W, (i // cols) * H))
sheet.save(out / 'sheet.jpg', quality=88)
print('sheet', out / 'sheet.jpg')
