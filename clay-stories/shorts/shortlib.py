"""Shared Blender-side helpers for the comparison shorts (run inside Blender by a short's scene.py).

Imports the episode renderer (scripts/blender/fruit_render.py) as a module and never edits it, so
a short has the same clay people, materials, lights and stop-motion timing as the episodes.
Everything is Y-up under the renderer's root: x to the right, z towards the camera.
"""
import bpy, json, math, os, shutil, sys, time
from mathutils import Euler, Vector

FS = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(FS, "scripts", "blender"))
import fruit_render as F  # noqa: E402

PEOPLE, SETS, LIB = F.PEOPLE, F.SETS, F.LIB
pi, sin, cos = math.pi, math.sin, math.cos
clamp, lerp, ease, ease_back, hash01 = F.clamp, F.lerp, F.ease, F.ease_back, F.hash01
FPS = 30


def args():
    a = sys.argv[sys.argv.index("--") + 1:]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    return a, opt


def start(quality):
    """A clean scene set up the way the episode renderer sets one up. Returns (scene, profile)."""
    prof = F.PROFILES[quality]
    scene = bpy.context.scene
    F.COL = scene.collection
    F.LOOK, F.STEP = "clay", 2
    F.setup(scene, 1080, 1920, prof["scale"], prof["samples"], prof["engine"], None)
    F.clear()
    F._lump_n[0] = 0
    F.ROOT = bpy.data.objects.new("ROOT", None)
    F.COL.objects.link(F.ROOT)
    F.ROOT.rotation_euler = (pi / 2, 0, 0)
    return scene, prof


def outdoors(scene, when="dusk", ground="#8fb86a", street=False, horizon=None):
    """The renderer's own outdoor set (sky, sun, soft lamps, grass, far hills). The far street and
    the clouds are moved out of sight unless street=True, so the backdrop stays plain."""
    F.build_set({"kind": "outdoor", "time": when, "ground": ground, "elements": []}, True)
    scene.view_settings.exposure = 0.3
    if horizon is not None:
        for n in scene.world.node_tree.nodes:
            if n.type == "MAP_RANGE":
                n.inputs["From Max"].default_value = horizon
    if not street:
        for o in bpy.data.objects:
            if o.name.split(".")[0] in ("far", "cloudfar") and o.parent is F.ROOT:
                show([o], False)  # hidden, not moved away: far-off objects stretch the shadow maps


def box(name, size, pos, material, parent=None, bevel=0.02, lump=1.0, rot=(0, 0, 0)):
    o = F._obj(name, F.m_box(*size, bevel=bevel, lump=lump), parent, pos, rot, material=material, smooth=False)
    F.add_bevel(o, bevel)
    return o


def cyl(name, r0, r1, h, pos, material, parent=None, lump=1.0, rot=(0, 0, 0)):
    return F._obj(name, F.m_cyl(r0, r1, h, lump=lump), parent, pos, rot, material=material)


def ball(name, r, pos, material, parent=None, scale=(1, 1, 1), lump=1.0, rot=(0, 0, 0), seg=20):
    return F._obj(name, F.m_ball(r, seg, lump=lump), parent, pos, rot, scale, material)


def cast_model(who):
    cast = json.load(open(os.path.join(FS, "config", "cast.json"), encoding="utf-8"))
    return dict(cast[who]["person"], kind="person")


def show(objs, visible):
    """Show or hide an object and everything under it in the render."""
    for o in objs:
        o.hide_render = not visible
        show(o.children, visible)


class Actor:
    """A clay person from the cast, with the extra control a short needs: put a hand anywhere,
    lean the body, turn the head, carry the prop at any angle. `st` is the renderer's staging dict
    (gesture, emotion, look, holds); change actor.st between photos to change the performance."""

    def __init__(self, who, st, x, z=0.0, face_x=None, seed=11, total=300, speaker=False, prop_scale=None):
        m = cast_model(who)
        self.H = m.get("height", 1.2)
        self.p = PEOPLE.Person(m, dict(st, who=who, at="center"), x, z, face_x, seed, total, speaker)
        self.st = self.p.st
        if prop_scale and self.p.prop:
            self.p.prop.scale = (prop_scale,) * 3
        self.parts = [self.p.root]

    def update(self, frame, mouth=0.0):
        self.p.update(frame, mouth)

    def hand(self, side, tgt):
        """side -1 = the hand on screen left, +1 = on screen right; tgt in the body's own space."""
        p, i = self.p, (0 if side < 0 else 1)
        sh = Vector((side * p.SX, PEOPLE.SH, 0))
        tg = Vector(tgt)
        d = tg - sh
        bend = Vector((side * 0.03, -0.035, -0.02)) * clamp(1.6 - d.length / 0.2)
        end, tan = p.arms[i].pose(sh, tg, bend, 0.5 if p.short else 1.0)
        if p.forearms:
            end, tan = p.forearms[i].pose(sh, tg, bend)
        h = p.hands[i]
        h.location = tg - tan * 0.012
        h.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(tan)

    def prop(self, pos, rot=(0, 0, 0)):
        if self.p.prop:
            self.p.prop.location, self.p.prop.rotation_euler = pos, rot

    def lean(self, rot_x=0.0, rot_z=0.0, lift=0.0):
        """Tip the body from the hips (the arms and head go with it)."""
        piv = Vector((0, PEOPLE.HIP, 0))
        self.p.body.rotation_euler = (rot_x, 0, rot_z)
        self.p.body.location = piv - Euler((rot_x, 0, rot_z), "ZYX").to_matrix() @ piv + Vector((0, lift, 0))

    def head(self, nod=0.0, turn=0.0, tilt=0.0, absolute=False):
        p = self.p
        r = p.head.rotation_euler
        rx, ry, rz = (nod, turn, tilt) if absolute else (r.x + nod, r.y + turn, r.z + tilt)
        neck = Vector((0, PEOPLE.NECK, 0))
        p.head.rotation_euler = (rx, ry, rz)
        p.head.location = neck + Euler((rx, ry, rz), "ZYX").to_matrix() @ (Vector((0, p.cy, 0.012)) - neck)

    def yaw(self, angle):
        self.p.root.rotation_euler = (0, angle, 0)


def lane_camera(scene, width, cam_y=0.9, dist=14.0, fstop=1.4, cx=0.0):
    """A long lens far back, level with the figure: the lanes are flat, like a side-on stage.
    `width` is how many units of the stage the frame is wide. Returns (camera object, frame(px_h, top_y, shake))."""
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit, cd.sensor_width = "HORIZONTAL", 36.0
    cd.lens = 36.0 * dist / width
    cd.clip_end = 500
    cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, dist, fstop
    cam = F._obj("cam", cd, None)
    scene.camera = cam

    def frame(px_w, px_h, top_y, scale=1.0, shake=(0.0, 0.0)):
        """Frame a lane px_w x px_h whose top edge is at stage height top_y."""
        r = scene.render
        r.resolution_x, r.resolution_y, r.resolution_percentage = px_w, px_h, int(scale * 100)
        centre = top_y - width * px_h / px_w / 2
        cd.shift_y = (centre - cam_y) / width
        cd.shift_x = 0.0
        F.look_at(cam, (cx + shake[0], cam_y + shake[1], dist), (cx + shake[0], cam_y + shake[1], 0))

    return cam, frame


def render_passes(scene, out, total, passes, update, stills=None, scale=1.0):
    """Render every photo for each pass (a lane, say). passes = [(name, prepare(pf, t))]; update(pf, t, hold)
    poses the whole scene once per photo. Poses are held for F.STEP frames, as in the episodes."""
    t0, shots = time.time(), 0
    if stills:
        frames = [(int(round(t * FPS)) // F.STEP * F.STEP, f"t_{int(round(t * 100)):05d}.jpg") for t in stills]
    else:
        frames = [(f, f"f_{f:05d}.jpg") for f in range(total)]
    held, held_paths = None, {}
    for f, fname in frames:
        pf = f - f % F.STEP
        if pf == held and not stills:
            for name, _ in passes:
                shutil.copyfile(held_paths[name], os.path.join(out, ("stills_" if stills else "frames_") + name, fname))
            continue
        hold, t = pf // F.STEP, pf / FPS
        F.set_boil(17 + hold // F.BOIL_EVERY)
        update(pf, t, hold)
        for name, prepare in passes:
            d = os.path.join(out, ("stills_" if stills else "frames_") + name)
            os.makedirs(d, exist_ok=True)
            prepare(pf, t)
            scene.render.filepath = os.path.join(d, fname)
            bpy.ops.render.render(write_still=True)
            held_paths[name] = scene.render.filepath
            shots += 1
        held = pf
        if shots % 20 == 0 or stills:
            print(f"photo {shots}: t={t:.2f}s, {(time.time() - t0) / shots:.1f}s each", flush=True)
    print("RENDER_OK", shots, f"{time.time() - t0:.0f}s", flush=True)
