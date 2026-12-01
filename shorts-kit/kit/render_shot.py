"""Inside Blender: build one scene and render it to PNG frames.

    blender -b --factory-startup -P kit/render_shot.py -- --scene balcony --frames 96 --out work/K01/frames/s03
        [--res 1080x1920] [--samples 32] [--still 40]   (--still N renders only frame N, for look tests / Wan start frames)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
import blocky as b  # noqa: E402
import scenes  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--scene', required=True)
ap.add_argument('--frames', type=int, required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--res', default='1080x1920')
ap.add_argument('--samples', type=int, default=32)
ap.add_argument('--still', type=int, default=0)
ap.add_argument('--spec', default='')
ap.add_argument('--start', type=int, default=1, help='resume: first frame to render')
a = ap.parse_args(argv)

w, h = (int(x) for x in a.res.split('x'))
b.reset(a.frames, (w, h), a.samples)
if a.scene == 'stage':
    import json
    import stage
    stage.build(json.loads(Path(a.spec).read_text(encoding='utf-8-sig')), a.frames)
elif a.scene == 'sim':                       # "What if" simulation look (kit/sim.py)
    import json
    import sim
    sim.build(json.loads(Path(a.spec).read_text(encoding='utf-8-sig')), a.frames)
else:
    scenes.SCENES[a.scene](a.frames)
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
s = bpy.context.scene
if a.still:
    s.frame_set(a.still)
    s.render.filepath = str(out / f'still_{a.scene}_{a.still:04d}.png')
    bpy.ops.render.render(write_still=True)
else:
    s.frame_start = a.start
    b.output(out)
    bpy.ops.render.render(animation=True)
print('RENDERED', a.scene, out)
