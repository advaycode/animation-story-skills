"""SIM look: the calm cinematic 3D of the viral "What if..." simulations (simulator_universe, man_ia_c, whatifimpact,
simplysimulated). Faceless matte mannequin people in clean, muted worlds; the drama comes from the premise, the
readout HUD and the camera, not from detail. One shot = one small JSON spec, like stage.py.

    {"set": "city", "time": "noon", "cam": "push", "frame": "street",
     "cast": [{"who": "you", "at": [0, 0], "do": ["walk:0,8"], "outfit": "navy"},
              {"crowd": 30, "do": ["walk"]}],
     "giant": {"at": [0, 40], "height": 60, "do": ["dance"], "outfit": "gold"},
     "fx": ["rain"], "wire": false}

set:   city  street  park  ocean  ship_deck  room  hallway  space  orbit  desert_road  void  classroom  stadium
time:  noon  morning  dusk  night  storm  overcast  blackout
frame: ecu  close  medium  full  street  wide  aerial  top  pov  epic
cam:   static push pull orbit crane tilt_up drift fly low_push handheld spin_down
do:    idle walk[:x,y] run[:x,y] panic look_up fall faint float sit lie point wave dance shiver sink cover_ears kneel
fx:    rain storm_rain snow dust embers bubbles blackout freeze shake@t flash@t lightning wave_wall fog heat_haze sparks
       lights_out@t debris collapse@t float_all@t
wire:  true -> the whole set turns into glowing blue wireframe (the "electrons disappear" look)
"""
import math
import random

import bpy
from mathutils import Vector

import blocky as b
from blocky import rad, mat, box, ball, cyl, plane, key, light, camera, cam_move


def glow(name, color, strength=12.0):
    return b.glow(name, color, strength)[0]

# sky top, horizon, sun (rot), sun colour, sun power, fog density, fog colour, sky strength
TIMES = {
    'noon':     ('#7fa6d6', '#e6ecef', (38, 0, -32), '#fff4e4', 4.2, 0.0022, '#dfe6ea', 1.0),
    'morning':  ('#8fb2d8', '#f4e6d2', (62, 0, -60), '#ffe8c8', 3.6, 0.0035, '#efe4d6', 1.0),
    'overcast': ('#9aa4ae', '#c8ccd0', (45, 0, -30), '#e8ecf0', 1.4, 0.006, '#c4c9ce', 1.2),
    'dusk':     ('#33406e', '#e8a27a', (78, 0, -45), '#ffb07a', 3.0, 0.004, '#d9b8a8', 1.1),
    'night':    ('#05070f', '#18203a', (60, 0, -30), '#8ea6ff', 0.5, 0.004, '#2a3248', 1.0),
    'storm':    ('#1b2328', '#3b4a50', (55, 0, -30), '#a8b8c0', 0.8, 0.012, '#3a4a50', 1.0),
    'blackout': ('#03050c', '#0c1428', (55, 0, -30), '#6a7ab8', 0.7, 0.0, '#000000', 0.6),
}
SKIN = '#d9d4cc'          # one matte "sim person" tone: neutral, faceless, reads as everyone
OUTFITS = {
    'grey': ('#c8c6c2', '#8e8c88'), 'navy': ('#2f3b52', '#23252b'), 'white': ('#eceae6', '#b8b6b2'),
    'red': ('#a8352c', '#2a2a2e'), 'olive': ('#5c6448', '#3a3a34'), 'tan': ('#b89a72', '#4a4038'),
    'black': ('#26282c', '#1c1d20'), 'teal': ('#2f6a6a', '#2a2c30'), 'gold': ('#c9a23a', '#c9a23a'),
    'pink': ('#d88ca0', '#5a4a58'), 'scrubs': ('#5a8aa0', '#5a8aa0'), 'orange': ('#d8702a', '#d8702a'),
}


def _t(N, x):
    return max(1, min(N, int(round(1 + (N - 1) * float(x)))))


# ------------------------------------------------------------------ people
class Sim:
    """A smooth faceless mannequin: hips root, chest, head, two-part arms and legs. All joints are empties, so
    every action is a few rotation keys. Height ~1.8 units at scale 1."""

    def __init__(self, name, loc=(0, 0, 0), rot_z=0, outfit='grey', scale=1.0, hair=None, seed=0):
        shirt, pants = OUTFITS.get(outfit, OUTFITS['grey'])
        sk, sh, pa = mat('sim_skin', SKIN, 0.6), mat('sim_' + shirt, shirt, 0.75), mat('sim_' + pants, pants, 0.8)
        self.root = b.empty(name, loc)
        self.root.rotation_euler = rad(0, 0, rot_z)
        self.root.scale = (scale,) * 3
        self.hips = b.empty(name + '_hips', (0, 0, 0.95), self.root)
        self.chest = b.empty(name + '_chest', (0, 0, 0.12), self.hips)
        cyl(name + '_pelvis', 0.17, 0.22, (0, 0, 0.0), pa, parent=self.hips)
        torso = cyl(name + '_torso', 0.19, 0.5, (0, 0, 0.28), sh, parent=self.chest)
        torso.scale = (1.0, 0.72, 1.0)
        ball(name + '_shoulders', 0.2, (0, 0, 0.5), sh, smooth=True, parent=self.chest).scale = (1.18, 0.7, 0.42)
        self.neck = b.empty(name + '_neck', (0, 0, 0.6), self.chest)
        cyl(name + '_neckc', 0.055, 0.1, (0, 0, 0.04), sk, parent=self.neck)
        hd = ball(name + '_head', 0.125, (0, 0, 0.2), sk, smooth=True, parent=self.neck)
        hd.scale = (0.9, 0.98, 1.12)
        if hair:
            hc = mat('sim_hair_' + hair, hair, 0.7)
            hh = ball(name + '_hair', 0.13, (0, 0.012, 0.235), hc, smooth=True, parent=self.neck)
            hh.scale = (0.93, 1.0, 0.95)
        self.arm, self.fore, self.leg, self.shin = {}, {}, {}, {}
        for side, sx in (('l', 1), ('r', -1)):
            sho = b.empty(f'{name}_sho_{side}', (0.24 * sx, 0, 0.5), self.chest)
            cyl(f'{name}_upper_{side}', 0.058, 0.32, (0, 0, -0.16), sh, parent=sho)
            elb = b.empty(f'{name}_elb_{side}', (0, 0, -0.32), sho)
            cyl(f'{name}_fore_{side}', 0.048, 0.3, (0, 0, -0.15), sk, parent=elb)
            ball(f'{name}_hand_{side}', 0.055, (0, 0, -0.32), sk, smooth=True, parent=elb)
            sho.rotation_euler = rad(0, 6 * sx, 0)
            hip = b.empty(f'{name}_hip_{side}', (0.1 * sx, 0, -0.06), self.hips)
            cyl(f'{name}_thigh_{side}', 0.078, 0.44, (0, 0, -0.22), pa, parent=hip)
            kn = b.empty(f'{name}_knee_{side}', (0, 0, -0.44), hip)
            cyl(f'{name}_shin_{side}', 0.062, 0.42, (0, 0, -0.21), pa, parent=kn)
            box(f'{name}_shoe_{side}', (0.11, 0.22, 0.07), (0, -0.04, -0.44), mat('sim_shoe', '#2a2b2e', 0.6), 0.03, parent=kn)
            self.arm[side], self.fore[side], self.leg[side], self.shin[side] = sho, elb, hip, kn
        self.seed = seed
        self.base = Vector(loc)

    # pose helpers (degrees)
    def k(self, o, f, x=0, y=0, z=0):
        o.rotation_euler = rad(x, y, z)
        o.keyframe_insert('rotation_euler', frame=f)

    def arms(self, f, l=(0, 6, 0), r=(0, -6, 0), el=(0, 0, 0), er=(0, 0, 0)):
        self.k(self.arm['l'], f, *l)
        self.k(self.arm['r'], f, *r)
        self.k(self.fore['l'], f, *el)
        self.k(self.fore['r'], f, *er)

    def legs(self, f, l=0, r=0, kl=0, kr=0):
        self.k(self.leg['l'], f, l)
        self.k(self.leg['r'], f, r)
        self.k(self.shin['l'], f, kl)
        self.k(self.shin['r'], f, kr)

    def at(self, f, loc):
        self.root.location = Vector(loc)
        self.root.keyframe_insert('location', frame=f)

    def idle(self, f0, f1):
        rnd = random.Random(self.seed)
        ph = rnd.random() * 6
        for f in range(f0, f1 + 1, 12):
            s = math.sin(f * 0.07 + ph)
            self.k(self.chest, f, 1.5 * s, 0, 2 * math.sin(f * 0.031 + ph))
            self.k(self.neck, f, 2 * math.sin(f * 0.05 + ph), 0, 6 * math.sin(f * 0.021 + ph))
            self.arms(f, (2 * s, 6, 0), (-2 * s, -6, 0), (-6, 0, 0), (-6, 0, 0))

    def walk(self, f0, f1, p0, p1, step=7, run=False):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        if d.length > 0.01:
            self.root.rotation_euler = rad(0, 0, math.degrees(math.atan2(d.x, -d.y)))
            self.root.keyframe_insert('rotation_euler', frame=f0)
        self.at(f0, p0)
        self.at(f1, p1)
        for fc in (self.root.animation_data.action.fcurves if hasattr(self.root.animation_data.action, 'fcurves') else []):
            for kp in fc.keyframe_points:
                kp.interpolation = 'LINEAR'
        sw, ks = (55, 70) if run else (28, 34)
        i = 0
        for f in range(f0, f1 + 1, step):
            s = 1 if i % 2 == 0 else -1
            self.legs(f, sw * s, -sw * s, 8 if s < 0 else ks, ks if s < 0 else 8)
            self.arms(f, (-sw * 0.8 * s, 6, 0), (sw * 0.8 * s, -6, 0), (-25 if run else -10, 0, 0), (-25 if run else -10, 0, 0))
            self.k(self.chest, f, 10 if run else 3, 0, 4 * s)
            i += 1

    def panic(self, f0, f1):
        for i, f in enumerate(range(f0, f1 + 1, 5)):
            s = 1 if i % 2 else -1
            self.arms(f, (-150 + 15 * s, 20, 0), (-150 - 15 * s, -20, 0), (-30, 0, 0), (-30, 0, 0))
            self.k(self.neck, f, -15, 0, 20 * s)

    def cover_ears(self, f):
        self.arms(f, (-40, 70, 0), (-40, -70, 0), (-130, 0, 0), (-130, 0, 0))
        self.k(self.neck, f, 15, 0, 0)

    def look_up(self, f):
        self.k(self.neck, f, -38, 0, 0)
        self.k(self.chest, f, -8, 0, 0)

    def point(self, f, side='r'):
        if side == 'r':
            self.arms(f, (0, 6, 0), (-90, -10, 0), (0, 0, 0), (0, 0, 0))
        else:
            self.arms(f, (-90, 10, 0), (0, -6, 0), (0, 0, 0), (0, 0, 0))

    def wave(self, f0, f1):
        for i, f in enumerate(range(f0, f1 + 1, 6)):
            self.arms(f, (0, 6, 0), (-160, -25 if i % 2 else 5, 0), (0, 0, 0), (-30, 0, 0))

    def dance(self, f0, f1):
        for i, f in enumerate(range(f0, f1 + 1, 6)):
            s = 1 if i % 2 else -1
            self.arms(f, (-150 if s > 0 else -40, 30, 0), (-40 if s > 0 else -150, -30, 0), (-20, 0, 0), (-20, 0, 0))
            self.k(self.hips, f, 0, 8 * s, 10 * s)
            self.k(self.neck, f, 8, 10 * s, 0)
            self.legs(f, 10 * s, -10 * s, 15, 15)

    def shiver(self, f0, f1):
        self.arms(f0, (-30, 50, 0), (-30, -50, 0), (-140, 0, 0), (-140, 0, 0))
        for f in range(f0, f1 + 1, 2):
            self.k(self.chest, f, 6, random.uniform(-3, 3), random.uniform(-3, 3))

    def fall(self, f0, f1, flat=True):
        self.k(self.root, f0, 0, 0, math.degrees(self.root.rotation_euler.z))
        rz = math.degrees(self.root.rotation_euler.z)
        self.k(self.root, f1, -88 if flat else -45, 0, rz)
        self.at(f0, self.root.location.copy())
        loc = self.root.location.copy()
        loc.z = 0.18 * self.root.scale.x
        self.at(f1, loc)
        self.arms(f1, (-120, 40, 0), (-120, -40, 0), (0, 0, 0), (0, 0, 0))

    def faint(self, f0, f1):
        self.legs(f0, 0, 0, 0, 0)
        mid = (f0 + f1) // 2
        self.legs(mid, -40, -40, 80, 80)
        self.k(self.hips, mid, 0, 0, 0)
        self.fall(mid, f1)

    def sit(self, f):
        self.legs(f, -90, -90, 90, 90)
        h = self.root.location.copy()
        h.z = -0.42 * self.root.scale.x + self.base.z
        self.at(f, h)

    def lie(self, f):
        rz = math.degrees(self.root.rotation_euler.z)
        self.k(self.root, f, -90, 0, rz)
        loc = self.root.location.copy()
        loc.z = 0.2 * self.root.scale.x
        self.at(f, loc)

    def kneel(self, f):
        self.legs(f, -10, -90, 100, 90)
        h = self.root.location.copy()
        h.z = self.base.z - 0.35 * self.root.scale.x
        self.at(f, h)

    def float(self, f0, f1, height=2.5):
        self.at(f0, self.root.location.copy())
        loc = self.root.location.copy()
        loc.z += height
        self.at(f1, loc)
        self.arms(f1, (-60, 70, 0), (-60, -70, 0), (-20, 0, 0), (-20, 0, 0))
        self.legs(f1, 15, -10, 30, 20)

    def sink(self, f0, f1, depth=3.0):
        self.at(f0, self.root.location.copy())
        loc = self.root.location.copy()
        loc.z -= depth
        self.at(f1, loc)
        self.panic(f0, f1)


def act(p, spec, N):
    acts = spec.get('do', ['idle'])
    did_motion = False
    for a in acts:
        name, _, rest = a.partition('@')
        t = float(rest) if rest else 0.0
        f = _t(N, t)
        verb, _, arg = name.partition(':')
        if verb in ('walk', 'run'):
            x, y = (float(v) for v in arg.split(',')) if arg else (p.base.x, p.base.y + (7 if verb == 'run' else 3.5))
            p.walk(f, N, p.base, (x, y, p.base.z), step=5 if verb == 'run' else 7, run=verb == 'run')
            did_motion = True
        elif verb == 'idle':
            p.idle(f, N)
        elif verb == 'panic':
            p.panic(f, N)
        elif verb == 'look_up':
            p.look_up(f)
        elif verb == 'fall':
            p.fall(f, min(N, f + 10))
        elif verb == 'faint':
            p.faint(f, min(N, f + 16))
        elif verb == 'float':
            p.float(f, N, float(arg or 2.5))
        elif verb == 'sink':
            p.sink(f, N, float(arg or 3))
        elif verb == 'sit':
            p.sit(f)
        elif verb == 'lie':
            p.lie(f)
        elif verb == 'kneel':
            p.kneel(f)
        elif verb == 'point':
            p.point(f, arg or 'r')
        elif verb == 'wave':
            p.wave(f, N)
        elif verb == 'dance':
            p.dance(f, N)
        elif verb == 'shiver':
            p.shiver(f, N)
        elif verb == 'cover_ears':
            p.cover_ears(f)
    if not did_motion and 'idle' not in acts:
        p.idle(1, N)


# ------------------------------------------------------------------ world
def world(time):
    top, hor, srot, scol, spow, fog, fogc, ss = TIMES.get(time, TIMES['noon'])
    b.sky(top, hor, strength=ss, volume=fog, vol_color=fogc)
    b.sun(srot, scol, spow, soft=2.0)


def windows_mat(name, wall, glass, lit=0.0, rows=14):
    """Facade with a grid of windows (procedural, no textures): brick node as a window grid."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.offset = 0.0
    br.squash_frequency = 1
    br.inputs['Scale'].default_value = rows
    br.inputs['Mortar Size'].default_value = 0.06
    br.inputs['Brick Width'].default_value = 0.5
    br.inputs['Row Height'].default_value = 0.5
    br.inputs['Color1'].default_value = b.hexc(glass)
    br.inputs['Color2'].default_value = b.hexc(glass)
    br.inputs['Mortar'].default_value = b.hexc(wall)
    nt.links.new(tc.outputs['Object'], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], p.inputs['Base Color'])
    inv = nt.nodes.new('ShaderNodeMath')
    inv.operation = 'SUBTRACT'
    inv.inputs[0].default_value = 1.0
    nt.links.new(br.outputs['Fac'], inv.inputs[1])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value = 0.85
    mr.inputs['To Max'].default_value = 0.12
    nt.links.new(inv.outputs[0], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], p.inputs['Roughness'])
    if lit:
        p.inputs['Emission Color'].default_value = b.hexc('#ffd9a0')
        em = nt.nodes.new('ShaderNodeMath')
        em.operation = 'MULTIPLY'
        em.inputs[1].default_value = lit
        nt.links.new(inv.outputs[0], em.inputs[0])
        nt.links.new(em.outputs[0], p.inputs['Emission Strength'])
    return m


def tree(at, s=1.0, col='#5f7a4a'):
    cyl('trunk', 0.18 * s, 2.2 * s, (at[0], at[1], 1.1 * s), mat('bark', '#5a4a3c', 0.9))
    c = ball('crown', 1.5 * s, (at[0], at[1], 3.2 * s), mat('leaf_' + col, col, 0.85), sub=2)
    c.scale = (1, 1, 1.15)


def car(at, rot=0, col='#8a8f96'):
    body = mat('car_' + col, col, 0.25, coat=0.6)
    o = box('car', (1.9, 4.3, 0.8), (at[0], at[1], 0.6), body, 0.25, rot=(0, 0, rot))
    box('cab', (1.6, 2.2, 0.6), (0, 0.2, 0.6), mat('car_glass', '#1d2228', 0.08), 0.2, parent=o)
    for x in (-0.85, 0.85):
        for y in (-1.3, 1.3):
            c = cyl('wheel', 0.36, 0.25, (x, y, -0.3), mat('tyre', '#18191b', 0.8), rot=(0, 90, 0), parent=o)
    return o


def lamp(at):
    cyl('pole', 0.06, 6, (at[0], at[1], 3), mat('pole', '#3a3d42', 0.4, 0.6))
    ball('bulb', 0.22, (at[0], at[1], 6.1), glow('lampglow', '#ffe0a8', 6))


def set_city(time, dense=True):
    lit = 2.5 if time in ('night', 'dusk', 'storm') else 0.0
    plane('ground', 600, 600, (0, 0, -0.01), mat('asphalt', '#55585c', 0.8))
    box('road', (12, 600, 0.02), (0, 0, 0), mat('road', '#3c3f43', 0.75), 0)
    for x in (-0.15, 0.15):
        box('lane', (0.15, 600, 0.03), (x, 0, 0.01), mat('lane', '#d8c070', 0.5), 0)
    for sx in (-1, 1):
        box('walk', (5, 600, 0.25), (sx * 8.5, 0, 0.12), mat('sidewalk', '#a8aaac', 0.8), 0.02)
    rnd = random.Random(7)
    walls = ['#b9b4ac', '#8c9298', '#a09486', '#6f767e', '#c8c2b6', '#7d8a8e']
    for sx in (-1, 1):
        y = -60
        while y < 220:
            w = rnd.uniform(9, 16)
            h = rnd.uniform(14, 60 if dense else 24) * (1.8 if rnd.random() < 0.18 else 1)
            wall = rnd.choice(walls)
            m = windows_mat(f'fac_{wall}_{int(lit)}', wall, '#2a3440' if not lit else '#1c2230', lit=lit * rnd.uniform(0.3, 1.0),
                            rows=rnd.choice([10, 14, 18]))
            box('bldg', (w, rnd.uniform(12, 18), h), (sx * (11 + w / 2 + rnd.uniform(0, 2)), y + w / 2, h / 2), m, 0.05)
            y += w + rnd.uniform(0.5, 3)
    for i in range(-5, 30):
        for sx in (-1, 1):
            if i % 2 == 0:
                tree((sx * 7.2, i * 8), 0.9)
            else:
                lamp((sx * 6.6, i * 8))
    for i in range(10):
        car((rnd.choice([-3, 3]), rnd.uniform(-20, 120)), 0 if rnd.random() < 0.5 else 180, rnd.choice(['#8a8f96', '#2f3b52', '#a8352c', '#d8d6d0', '#1c1d20']))


def set_street(time):
    set_city(time, dense=False)


def set_park(time):
    plane('grass', 600, 600, (0, 0, 0), mat('grass', '#6f8a4c', 0.9))
    box('path', (4, 300, 0.03), (0, 0, 0.01), mat('path', '#c8bda4', 0.85), 0)
    rnd = random.Random(3)
    for i in range(45):
        x, y = rnd.uniform(-60, 60), rnd.uniform(-10, 160)
        if abs(x) > 4:
            tree((x, y), rnd.uniform(0.9, 1.6), rnd.choice(['#5f7a4a', '#6d8650', '#557044']))
    for i in range(6):
        box('bench', (2.2, 0.6, 0.5), (3.6 if i % 2 else -3.6, 6 + i * 9, 0.45), mat('bench', '#6a5038', 0.7), 0.05)
    plane('blanket', 2.2, 1.6, (-5, 4, 0.02), mat('blanket', '#c84a4a', 0.9))
    rnd2 = random.Random(9)
    for i in range(16):                                        # skyline far behind the trees
        h = rnd2.uniform(40, 140)
        box('sky_t', (rnd2.uniform(10, 22), 14, h), (rnd2.uniform(-120, 120), 240 + rnd2.uniform(0, 60), h / 2),
            windows_mat('far_fac', '#8a9096', '#3a4450', rows=18), 0.0)


def set_ocean(time):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = 'ocean'
    oc = o.modifiers.new('ocean', 'OCEAN')
    oc.size = 2.0
    oc.spatial_size = 120
    oc.resolution = 14
    oc.wave_scale = 1.6 if time != 'storm' else 3.2
    oc.choppiness = 1.4
    oc.wind_velocity = 18 if time != 'storm' else 34
    oc.time = 1.0
    oc.keyframe_insert('time', frame=1)
    oc.time = 1.0 + bpy.context.scene.frame_end / 24 * 0.9
    oc.keyframe_insert('time', frame=bpy.context.scene.frame_end)
    o.data.materials.append(mat('sea', '#1f3a44' if time != 'storm' else '#16262c', 0.08))
    for p in o.data.polygons:
        p.use_smooth = True


def set_ship_deck(time):
    set_ocean(time)
    hull = mat('hull', '#e8e6e2', 0.4)
    box('deck', (24, 60, 1.0), (0, 20, 8), mat('teak', '#8a6a4a', 0.6), 0.1)
    box('hull', (25, 62, 9), (0, 20, 3.4), hull, 0.4)
    for i in range(12):
        cyl('rail', 0.05, 1.1, (12, i * 4.8 - 6, 9.05), mat('rail', '#d8d8d8', 0.3, 0.7))
    box('rail_top', (0.12, 60, 0.12), (12, 20, 9.6), mat('rail', '#d8d8d8', 0.3, 0.7), 0.02)
    box('superstructure', (16, 30, 10), (-2, 26, 13.5), b.mat('upper', '#f2f0ec', 0.5), 0.3)
    for y in range(12, 40, 3):
        ball('port', 0.6, (6.05, y, 14), glow('portlight', '#ffd9a0', 4 if time in ('night', 'storm', 'dusk') else 0.5))


def set_room(time):
    wall = mat('room_wall', '#5a5f68' if time in ('night', 'blackout') else '#c9c4bb', 0.85)
    plane('floor', 12, 12, (0, 0, 0), mat('room_floor', '#6a5444', 0.7))
    box('wall_b', (12, 0.2, 6), (0, 4, 3), wall, 0)
    box('wall_l', (0.2, 12, 6), (-5, 0, 3), wall, 0)
    box('wall_r', (0.2, 12, 6), (5, 0, 3), wall, 0)
    box('ceiling', (12, 12, 0.2), (0, 0, 6), wall, 0)
    box('door', (1.6, 0.12, 3.4), (2.2, 3.9, 1.7), mat('door', '#4a3a2e', 0.6), 0.03)
    ball('knob', 0.07, (1.65, 3.8, 1.6), mat('knob', '#c8a860', 0.3, 0.9))
    box('bed', (3, 4.2, 0.7), (-3, 1.2, 0.35), mat('bed', '#d8d4cc', 0.9), 0.15)
    box('window', (2.4, 0.1, 2), (-1.2, 3.92, 3.4), glow('win', '#9ab0d8' if time != 'blackout' else '#1a2030', 1.2), 0.02)
    if time in ('night', 'blackout'):
        light('door_gap', (2.2, 3.6, 0.05), '#ffcf8a', 40, 'AREA', 1.4, rot=(90, 0, 0))
        light('moon', (-1.2, 2.5, 3.4), '#8ea6ff', 120, 'AREA', 2.0, rot=(-90, 0, 0))
    else:
        light('ceil', (0, 0, 5.6), '#fff0dc', 400, 'AREA', 3)


def set_hallway(time):
    wall = mat('hall_wall', '#b8b2a6', 0.85)
    plane('floor', 6, 80, (0, 30, 0), mat('hall_floor', '#5a5248', 0.5))
    box('wall_l', (0.2, 80, 4), (-3, 30, 2), wall, 0)
    box('wall_r', (0.2, 80, 4), (3, 30, 2), wall, 0)
    box('ceil', (6, 80, 0.2), (0, 30, 4), wall, 0)
    for i in range(8):
        box('hdoor', (0.1, 1.4, 2.8), (-2.9 if i % 2 else 2.9, i * 9, 1.4), mat('door', '#4a3a2e', 0.6), 0.02)
        light('hl', (0, i * 9, 3.8), '#fff0d8', 120 if time != 'blackout' else 0, 'AREA', 1.2, rot=(180, 0, 0))


def set_classroom(time):
    set_room('noon')
    box('board', (6, 0.1, 2.4), (0, 3.88, 3.2), mat('chalk', '#2e4a3a', 0.9), 0.02)
    for r in range(3):
        for c in range(3):
            box('desk', (1.2, 0.8, 0.08), (-2.6 + c * 2.6, -2 + r * 1.9 - 1, 1.0), mat('desk', '#b8935e', 0.6), 0.02)


def set_stadium(time):
    plane('pitch', 300, 300, (0, 0, 0), mat('pitch', '#4f8a3e', 0.9))
    rnd = random.Random(2)
    for ring in range(6):
        r = 70 + ring * 4
        for i in range(90):
            a = i / 90 * math.tau
            box('stand', (4, 4, 1.2), (math.cos(a) * r, math.sin(a) * r * 0.7, 1 + ring * 2.2),
                mat('seat_' + str(i % 4), rnd.choice(['#6a7280', '#a8352c', '#d8d6d0', '#2f3b52']), 0.8), 0.1, rot=(0, 0, math.degrees(a)))


def set_space(time):
    b.sky('#000002', '#020308', stars=1.0, strength=1.0)
    e = ball('earth', 60, (0, 140, -30), None, sub=5, smooth=True)
    m = bpy.data.materials.new('earth')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 3.0
    nz.inputs['Detail'].default_value = 8
    cr = nt.nodes.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[1].position = 0.52, 0.56
    cr.color_ramp.elements[0].color = b.hexc('#163a6a')
    cr.color_ramp.elements[1].color = b.hexc('#5a7a4a')
    nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.6
    e.data.materials.append(m)
    atm = ball('atmo', 61.5, (0, 140, -30), glow('atmo', '#6aa8ff', 0.6), sub=5, smooth=True)
    atm.active_material.blend_method = 'BLEND' if hasattr(atm.active_material, 'blend_method') else None
    b.sun((20, 0, 60), '#fff6ea', 5.0)


def set_orbit(time):
    set_space(time)


def set_desert_road(time):
    plane('sand', 900, 900, (0, 0, 0), mat('sand', '#c8a878', 0.95))
    box('road', (10, 900, 0.03), (0, 0, 0.01), mat('road', '#3c3f43', 0.75), 0)
    for i in range(-30, 30):
        box('dash', (0.2, 3, 0.04), (0, i * 15, 0.02), mat('lane', '#e8e0c8', 0.5), 0)
    rnd = random.Random(5)
    for i in range(18):
        h = rnd.uniform(20, 70)
        m = ball('mesa', h, (rnd.choice([-1, 1]) * rnd.uniform(120, 300), rnd.uniform(100, 700), -h * 0.55), mat('mesa', '#a86a48', 0.95), sub=2)
        m.scale = (2.2, 1.4, 1.0)


def set_void(time):
    plane('floor', 600, 600, (0, 0, 0), mat('void_floor', '#e6e4e0' if time != 'night' else '#141518', 0.5))
    b.sky('#f2f0ec' if time != 'night' else '#08090b', '#f2f0ec' if time != 'night' else '#08090b', strength=1.0)


def set_underwater(time):
    """The deep: blue-black water (dense fog), marine snow, a seabed of grey silt and rocks, and the submersible's lamp."""
    deep = time in ('night', 'blackout')
    b.sky('#000308' if deep else '#03263a', '#00060c' if deep else '#0a4a66', strength=0.4 if deep else 1.0,
          volume=0.03 if deep else 0.02, vol_color='#0a3a5a' if not deep else '#06141e')
    plane('seabed', 400, 400, (0, 0, 0), mat('silt', '#4a4a48', 0.95))
    rnd = random.Random(14)
    for i in range(40):
        r = rnd.uniform(0.5, 3)
        o = ball('rock', r, (rnd.uniform(-40, 40), rnd.uniform(0, 80), 0), mat('rock', '#3a3a3c', 0.9), sub=1)
        o.scale = (1, 1, 0.6)
    b.snow(area=(40, 40), z=20, count=1500, frames=bpy.context.scene.frame_end, color='#d8e8f0', size=0.04, fall=(0.02, 0, -0.15))
    light('sub_lamp', (0, -2, 6), '#dff4ff', 8000 if deep else 2500, 'SPOT', 1, spot=55, target=Vector((0, 10, 0)))


def submersible(at=(0, 0, 4)):
    hull = mat('subhull', '#e8e6de', 0.35, 0.4)
    ball('sub', 2.2, at, hull, sub=4, smooth=True)
    ball('subwin', 0.7, (at[0], at[1] - 2.0, at[2]), glow('subwinglow', '#ffd890', 3.0), sub=3, smooth=True)
    box('subfloat', (3.2, 7, 2.2), (at[0], at[1], at[2] + 2.6), mat('subtop', '#d8a020', 0.5), 0.6)


SETS = dict(underwater=set_underwater, city=set_city, street=set_street, park=set_park, ocean=set_ocean, ship_deck=set_ship_deck, room=set_room, hallway=set_hallway,
            classroom=set_classroom, stadium=set_stadium, space=set_space, orbit=set_orbit, desert_road=set_desert_road, void=set_void)

# where people stand by default, and a sensible camera target, per set
ANCHOR = dict(city=(0, 8, 0.25), street=(0, 8, 0.25), park=(0, 6, 0), ocean=(0, 0, 0), ship_deck=(9, 2, 8.5), room=(0, 0, 0),
              hallway=(0, 6, 0), classroom=(0, 0, 0), stadium=(0, 0, 0), space=(0, 0, 0), orbit=(0, 0, 0), desert_road=(0, 0, 0), void=(0, 0, 0), underwater=(0, 0, 1))


# ------------------------------------------------------------------ fx
def rain(N, heavy=False):
    b.snow(area=(60, 60), z=30, count=4000 if heavy else 2200, frames=N, color='#c8d4e0', size=0.03, fall=(0.2, 0, -3.5))


def bubbles(N):
    b.snow(area=(10, 10), z=-6, count=300, frames=N, color='#d8f0ff', size=0.06, fall=(0, 0, 0.6))


def dust(N):
    b.snow(area=(40, 40), z=12, count=900, frames=N, color='#f4e8d0', size=0.025, fall=(0.08, 0.02, -0.05))


def embers(N):
    b.snow(area=(40, 40), z=0, count=600, frames=N, color='#ff8a3a', size=0.05, fall=(0.05, 0, 0.5))


def wave_wall(N):
    w = box('wave_wall', (400, 30, 120), (0, 260, 60), mat('wall_sea', '#1f3a44', 0.05), 4)
    key(w, 'location', 1, Vector((0, 260, 60)))
    key(w, 'location', N, Vector((0, 60, 50)))


def lightning(N):
    L = light('bolt', (20, 60, 80), '#dfe8ff', 0, 'SUN', 0.2, rot=(30, 0, 20))
    rnd = random.Random(1)
    for k in range(3):
        f = rnd.randint(4, max(5, N - 4))
        L.data.energy = 0
        L.data.keyframe_insert('energy', frame=f - 1)
        L.data.energy = 18
        L.data.keyframe_insert('energy', frame=f)
        L.data.energy = 0
        L.data.keyframe_insert('energy', frame=f + 2)


def lights_out(N, f):
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            o.data.keyframe_insert('energy', frame=f - 1)
            o.data.energy = o.data.energy * 0.03
            o.data.keyframe_insert('energy', frame=f)
    w = bpy.context.scene.world
    try:
        bg = w.node_tree.nodes['Background']
        bg.inputs['Strength'].keyframe_insert('default_value', frame=f - 1)
        bg.inputs['Strength'].default_value *= 0.05
        bg.inputs['Strength'].keyframe_insert('default_value', frame=f)
    except Exception:
        pass


def collapse(N, f, near=(0, 30)):
    """The nearest buildings drop and tilt from frame f (a cheap, readable 'it all falls' beat)."""
    rnd = random.Random(4)
    for o in bpy.data.objects:
        if o.name.startswith('bldg') and abs(o.location.y - near[1]) < 60:
            key(o, 'location', f, o.location.copy())
            key(o, 'rotation_euler', f, o.rotation_euler.copy())
            end = o.location.copy()
            end.z -= o.dimensions.z * rnd.uniform(0.4, 0.8)
            key(o, 'location', N, end)
            key(o, 'rotation_euler', N, Vector((math.radians(rnd.uniform(-12, 12)), math.radians(rnd.uniform(-12, 12)), o.rotation_euler.z)))


def debris(N):
    rnd = random.Random(8)
    m = mat('debris', '#8a8680', 0.9)
    for i in range(80):
        o = box('deb', (rnd.uniform(0.2, 1.2),) * 3, (rnd.uniform(-20, 20), rnd.uniform(0, 60), rnd.uniform(8, 40)), m, 0.05)
        key(o, 'location', 1, o.location.copy())
        e = o.location.copy()
        e.z = 0.3
        key(o, 'location', N, e)


def float_all(N, f):
    for o in list(bpy.data.objects):
        if o.parent is None and o.type in ('MESH', 'EMPTY') and o.name.split('.')[0] in ('car', 'bench', 'p', 'crowd', 'you', 'deb'):
            key(o, 'location', f, o.location.copy())
            e = o.location.copy()
            e.z += random.uniform(3, 9)
            key(o, 'location', N, e)


def wireframe_world():
    """Everything becomes a glowing blue wireframe on black (the 'electrons vanish' / 'simulation glitch' look)."""
    wm = glow('wire', '#9cc8ff', 3.5)
    for o in bpy.data.objects:
        if o.type == 'MESH':
            md = o.modifiers.new('wire', 'WIREFRAME')
            md.thickness = 0.04
            o.data.materials.clear()
            o.data.materials.append(wm)
    b.sky('#000000', '#02040a', strength=0.1)


# ------------------------------------------------------------------ cameras
FRAMES = {  # distance back, height, lens
    'ecu': (1.2, 1.6, 85), 'close': (2.4, 1.65, 60), 'medium': (4.5, 1.6, 45), 'full': (7, 1.7, 38), 'street': (14, 2.2, 30),
    'wide': (28, 6, 28), 'aerial': (40, 32, 30), 'top': (0.01, 60, 35), 'pov': (0.05, 1.7, 24), 'epic': (70, 20, 24),
}


def shoot(spec, N, focus):
    kind = spec.get('frame', 'street')
    back, hgt, lens = FRAMES.get(kind, FRAMES['street'])
    sc = spec.get('cam_scale', 1.0)
    back, hgt = back * sc, hgt * sc
    ang = math.radians(spec.get('angle', 0))
    fx, fy, fz = focus
    tgt = Vector((fx, fy, fz + (hgt * 0.6 if kind not in ('top', 'aerial') else 0)))
    if kind == 'pov':
        tgt = Vector((fx, fy + 10, fz + 1.4 + spec.get('look', 0)))
    pos = Vector((fx + math.sin(ang) * back, fy - math.cos(ang) * back, fz + hgt))
    cam, ct = camera(pos, tgt, lens=lens, fstop=spec.get('fstop', 2.8 if kind in ('ecu', 'close', 'medium') else 0))
    c = spec.get('cam', 'push')
    d = (tgt - pos).normalized()
    if c == 'push':
        cam_move(cam, ct, 1, N, pos, pos + d * back * 0.22)
    elif c == 'pull':
        cam_move(cam, ct, 1, N, pos + d * back * 0.2, pos - d * back * 0.25)
    elif c == 'low_push':
        p0 = Vector((pos.x, pos.y, fz + 0.4))
        cam_move(cam, ct, 1, N, p0, p0 + d * back * 0.3)
    elif c == 'crane':
        cam_move(cam, ct, 1, N, pos, pos + Vector((0, 0, back * 0.8 + 6)), tgt, tgt + Vector((0, 0, 2)))
    elif c == 'tilt_up':
        cam_move(cam, ct, 1, N, pos, pos, tgt, tgt + Vector((0, 0, max(12, hgt * 3) * sc)))
    elif c == 'spin_down':
        p0 = Vector((fx, fy - 2, fz + 50 * sc))
        cam_move(cam, ct, 1, N, p0, Vector((fx + 3, fy - 4, fz + 8 * sc)), Vector((fx, fy, fz)), Vector((fx, fy, fz + 1)))
    elif c == 'orbit':
        for i in range(5):
            a = ang + math.radians(-20 + i * 10)
            p = Vector((fx + math.sin(a) * back, fy - math.cos(a) * back, fz + hgt))
            key(cam, 'location', _t(N, i / 4), p)
    elif c == 'drift':
        cam_move(cam, ct, 1, N, pos, pos + Vector((back * 0.15, 0, 0)))
    elif c == 'fly':
        cam_move(cam, ct, 1, N, pos, pos + Vector((0, back * 2.5, 0)), tgt, tgt + Vector((0, back * 2.5, 0)))
    elif c == 'handheld':
        b.handheld(cam, 0.05)
    if spec.get('shake'):
        for t in str(spec['shake']).split(','):
            b.shake(cam, _t(N, float(t)), 0.35, 14)
    return cam


# ------------------------------------------------------------------ build
def build(spec, N):
    time = spec.get('time', 'noon')
    st = spec.get('set', 'city')
    if st not in ('space', 'orbit', 'void', 'underwater'):
        world(time)
    SETS[st](time)
    ax, ay, az = ANCHOR.get(st, (0, 0, 0))
    focus = Vector((ax, ay, az))
    rnd = random.Random(spec.get('seed', 11))
    people = []
    for i, c in enumerate(spec.get('cast', [])):
        if c.get('crowd'):
            n = int(c['crowd'])
            area = c.get('area', [16, 40])
            for j in range(n):
                x = ax + rnd.uniform(-area[0] / 2, area[0] / 2)
                y = ay + rnd.uniform(-4, area[1])
                p = Sim('crowd', (x, y, az), rnd.uniform(0, 360), rnd.choice(list(OUTFITS)[:10]), rnd.uniform(0.92, 1.06),
                        hair=rnd.choice([None, '#2a2018', '#4a3420', '#c8a860', '#1a1a1a']), seed=j)
                p.base = Vector((x, y, az))
                sub = dict(do=['walk:%0.1f,%0.1f' % (x - ax + rnd.uniform(-3, 3) + ax, y + rnd.uniform(4, 14)) if v == 'walk' else v
                               for v in c.get('do', ['idle'])])
                act(p, sub, N)
            continue
        x, y = c.get('at', [0, 0])
        p = Sim(c.get('who', 'p'), (ax + x, ay + y, az + c.get('z', 0)), c.get('turn', 0), c.get('outfit', 'navy'), c.get('scale', 1.0),
                hair=c.get('hair', '#2a2018'), seed=i)
        act(p, c, N)
        people.append(p)
    g = spec.get('giant')
    if g:
        x, y = g.get('at', [0, 40])
        hgt = g.get('height', 40) / 1.8
        gp = Sim('giant', (ax + x, ay + y, az), g.get('turn', 0), g.get('outfit', 'gold'), hgt, hair=g.get('hair', '#e0c060'), seed=99)
        if g.get('shrink'):                                    # scale animates from height to height*shrink
            gp.root.keyframe_insert('scale', frame=1)
            gp.root.scale = (hgt * g['shrink'],) * 3
            gp.root.keyframe_insert('scale', frame=N)
        act(gp, g, N)
        gh = g.get('height', 40)
        focus = Vector((ax + x, ay + y, az + gh * 0.45))
        spec.setdefault('cam_scale', max(1.0, gh / 9.0))
    if people and spec.get('frame') not in ('wide', 'epic', 'aerial', 'top'):
        focus = people[0].root.location.copy()
    if 'focus' in spec:
        fx, fy, fz = spec['focus']
        focus = Vector((ax + fx, ay + fy, az + fz))
    for f in spec.get('fx', []):
        name, _, arg = f.partition('@')
        if name == 'rain':
            rain(N)
        elif name == 'storm_rain':
            rain(N, True)
        elif name == 'snow':
            b.snow(frames=N)
        elif name == 'dust':
            dust(N)
        elif name == 'embers':
            embers(N)
        elif name == 'bubbles':
            bubbles(N)
        elif name == 'lightning':
            lightning(N)
        elif name == 'wave_wall':
            wave_wall(N)
        elif name == 'lights_out':
            lights_out(N, _t(N, float(arg or 0.3)))
        elif name == 'collapse':
            collapse(N, _t(N, float(arg or 0.2)))
        elif name == 'debris':
            debris(N)
        elif name == 'sub':
            submersible(tuple(float(x) for x in arg.split(',')) if arg else (0, 4, 4))
        elif name == 'float_all':
            float_all(N, _t(N, float(arg or 0.1)))
    if spec.get('wire'):
        wireframe_world()
    shoot(spec, N, focus)
