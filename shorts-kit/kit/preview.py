"""Look-test gate: render ONE frame of every shot of a Short at low quality and tile them into a contact sheet.

    python kit/preview.py D05_xmen_return            -> shorts/D05_xmen_return/preview.jpg  (~2-3 min, local)

Run this before every batch and look at the sheet. K01 was look-tested shot by shot; D01-D10 were not, and their
empty backgrounds, cropped heads and overlapping characters went straight into the finished videos.
Also prints the script lint (kit/lint_story.py).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT / 'kit'))
import lint_story  # noqa: E402

short = sys.argv[1]
sd = next(KIT.glob(f'shorts/{short}*'))
story = json.loads((sd / 'story.json').read_text(encoding='utf-8-sig'))
cfg = json.loads((KIT / 'config.json').read_text(encoding='utf-8-sig'))
lint_story.report(story)

out = Path(tempfile.mkdtemp(prefix='preview_'))
tiles = []
for i, s in enumerate(story['shots'], 1):
    d = out / f's{i:02d}'
    d.mkdir()
    if 'stage' in s:
        spec = d / 'spec.json'
        spec.write_text(json.dumps(s['stage']), encoding='utf-8')
        args = ['--scene', 'stage', '--spec', str(spec)]
    elif 'scene' in s:
        args = ['--scene', s['scene']]
    else:
        continue
    subprocess.run([cfg['blender'], '-b', '--factory-startup', '-P', str(KIT / 'kit' / 'render_shot.py'), '--', *args,
                    '--frames', '60', '--start', '60', '--out', str(d), '--samples', '12', '--res', '540x960'],
                   cwd=KIT, capture_output=True)
    f = d / '0060.png'
    if f.exists():
        tiles.append((i, f))
    print(f'  shot {i:2d}/{len(story["shots"])} {"ok" if f.exists() else "FAILED"}')

from PIL import Image, ImageDraw  # noqa: E402
cols = 7
rows = (len(tiles) + cols - 1) // cols
W, H = 270, 480
sheet = Image.new('RGB', (cols * W, rows * H), 'black')
for k, (i, f) in enumerate(tiles):
    im = Image.open(f).convert('RGB').resize((W, H))
    ImageDraw.Draw(im).text((8, 8), f's{i:02d}', fill='white')
    sheet.paste(im, ((k % cols) * W, (k // cols) * H))
dst = sd / 'preview.jpg'
sheet.save(dst, quality=88)
print('contact sheet:', dst)
