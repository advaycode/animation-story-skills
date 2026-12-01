"""Stage director: builds a whole shot from a small JSON spec, so new episodes need no new code.

    {"set": "tva_office", "mood": "day",
     "cast": [{"who": "loki", "at": [0, 0], "face": "stern", "face_b": "worried", "turn": 0,
               "do": ["talk", "point@0.5", "face@0.6"]},
              {"who": "mobius", "at": [2.5, 0.5], "face": "smile", "do": ["arms_cross"]}],
     "cam": "push", "frame": "medium", "angle": 0, "fx": ["portal@3,12,6", "snow"]}

frame: ecu | close | medium | full | wide | epic.   cam: static push pull orbit crane tilt_up drift punch low_push whip handheld
actions (time = fraction of shot, after @): idle talk point wave arms_up arms_cross look_up look_down turn_cam shocked
      fight punch fly float walk:<x>,<y> run:<x>,<y> kneel sit_throne glow_hands nod shake_head facepalm dance shrug cheer face
fx: portal@x,y,z  snow  embers  rift  earths  earths_collide  explosion@t  timeline_tree  magic_circle@x,y  lightning
    beam@x0,y0,z0,x1,y1,z1  smoke  crib  throne  machine  holo_table  clocks  doom_shadow  flash@t  confetti  baby
"""
import math
import random

import bpy
from mathutils import Vector

import blocky as b
import cast as C
import scenes as S
from blocky import rad, mat, glow, box, ball, cyl, plane, key, keyval, light, camera, cam_move

# fog: D01-D10 used 0.010-0.020 in night/dark/red, which swallowed every set into a flat colour room.
# Keep fog <= 0.007 so the set reads behind the cast.
MOODS = {
    #        sky top, horizon, sun rot, sun colour, sun power, fog density, fog colour, sky strength
    'day':     ('#4f7fc8', '#f2dcc0', (52, 0, -30), '#ffe6c8', 3.2, 0.003, '#e8dccb', 1.1),
    'dusk':    ('#2a3f78', '#f0a878', (72, 0, -40), '#ffb27a', 3.5, 0.004, '#f0d0b8', 1.2),
    'night':   ('#060816', '#2a3456', (60, 0, -30), '#8fa8ff', 0.9, 0.005, '#9aa6c8', 1.2),
    'dark':    ('#020304', '#07090c', (60, 0, -30), '#9fb0c8', 0.5, 0.007, '#9fb0a8', 1.0),
    'cosmic':  ('#000002', '#050818', (55, 0, -35), '#fff1dc', 4.0, 0.0, '#ffffff', 1.0),
    'memory':  ('#7a5a3a', '#f0c890', (55, 0, -30), '#ffd8a0', 2.8, 0.006, '#f0d8b0', 1.1),
    'tva':     ('#5a3a1a', '#e8a050', (50, 0, -30), '#ffc890', 2.0, 0.006, '#f0c080', 1.0),
    'void':    ('#3a2a1a', '#c8783a', (40, 0, -20), '#ffb070', 3.0, 0.008, '#e0a070', 1.1),
    'red':     ('#1a0406', '#5a1010', (60, 0, -30), '#ff5a40', 1.6, 0.005, '#d07060', 1.0),
    'studio':  ('#14161c', '#2a2e3a', (55, 0, -25), '#ffffff', 2.0, 0.0, '#ffffff', 1.0),
}


def _t(N, x):
    return max(1, min(N, int(round(1 + (N - 1) * float(x)))))


# ------------------------------------------------------------------ sets
def set_studio(m):
    plane('floor', 300, 300, (0, 0, 0), mat('studio_floor', '#20232c', 0.35))
    box('cyc', (300, 2, 120), (0, 30, 60), mat('studio_back', '#2a2f3c', 0.8), 0)
    light('spot_key', (-6, -10, 14), '#ffffff', 2500, 'AREA', 6, target=Vector((0, 0, 3)))
    light('spot_rim', (6, 8, 10), '#7ab8ff', 1800, 'AREA', 4, target=Vector((0, 0, 3)))


def set_latveria(m):
    plane('ground', 300, 300, (0, 0, 0), mat('cobble', '#5a5650', 0.7))
    stone = mat('lat_stone', '#8a8478', 0.7)
    roof = mat('lat_roof', '#6a2a1a', 0.6)
    random.seed(31)
    for i in range(18):
        x = random.choice((-1, 1)) * random.uniform(7, 30)
        y = random.uniform(6, 80)
        w, d, h = random.uniform(4, 7), random.uniform(4, 7), random.uniform(4, 9)
        box(f'house{i}', (w, d, h), (x, y, h / 2), stone, 0.1)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=w * 0.75, depth=3, location=(x, y, h + 1.5), rotation=(0, 0, math.radians(45)))
        bpy.context.active_object.data.materials.append(roof)
    for x in (-10, 10):
        cyl(f'ctower{x}', 4, 40, (x, 160, 30), mat('castle_stone', '#7a7f88', 0.6), verts=12)
    box('ckeep', (24, 14, 34), (0, 165, 27), mat('castle_stone', '#7a7f88', 0.6), 0.2)
    for i in range(6):
        cyl(f'lamp{i}', 0.15, 4, ((-1) ** i * 5, 8 + i * 9, 2), mat('iron', '#2a2a2a', 0.4, 0.8))
        fl, _ = glow(f'lampg{i}', '#ffb060', 18)
        ball(f'lampg{i}', 0.3, ((-1) ** i * 5, 8 + i * 9, 4.2), fl, 1)


def set_lab(m):
    plane('floor', 120, 120, (0, 0, 0), mat('lab_floor', '#c8ccd2', 0.25))
    box('lab_back', (60, 1, 30), (0, 16, 15), mat('lab_wall', '#8a929c', 0.6), 0)
    for i in range(5):
        box(f'bench{i}', (5, 2, 2.2), (-14 + i * 7, 10, 1.1), mat('bench', '#4a5058', 0.4, 0.5), 0.08)
        sc, _ = glow(f'screen{i}', ['#5ab0ff', '#7dff8a', '#ffb000'][i % 3], 3)
        box(f'screen{i}', (2.4, 0.2, 1.6), (-14 + i * 7, 10.5, 3.2), sc, 0.02)
    light('lab_top', (0, 2, 18), '#e8f0ff', 4000, 'AREA', 20, rot=(0, 0, 0))


def set_tibet(m):
    plane('snowfield', 400, 400, (0, 0, 0), mat('snow', '#eef3fa', 0.6))
    snowm = mat('snowpeak', '#eef3fa', 0.6)
    random.seed(13)
    for i in range(16):
        x, y, h = random.uniform(-200, 200), random.uniform(80, 300), random.uniform(30, 90)
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=h * 0.7, depth=h, location=(x, y, h / 2 - 5))
        bpy.context.active_object.data.materials.append(snowm)
    red = mat('monastery', '#8a2a1a', 0.6)
    gold = mat('mgold', '#d6a432', 0.3, 1.0)
    for i, x in enumerate((-12, 0, 12)):
        box(f'mon{i}', (9, 8, 8 + i % 2 * 4), (x, 40, 4 + i % 2 * 2), red, 0.1)
        box(f'monroof{i}', (11, 10, 1), (x, 40, 8.5 + i % 2 * 4), gold, 0.1)
    b.snow((120, 120), 40, 1500, 400, size=0.08, fall=(0, 0, -0.8))


def set_tva(m):
    plane('floor', 200, 200, (0, 0, 0), mat('tva_floor', '#6a4a2a', 0.5))
    wall = mat('tva_wall', '#c8a26a', 0.7)
    box('tva_back', (80, 1, 30), (0, 22, 15), wall, 0)
    for sx in (-1, 1):
        box(f'tva_side{sx}', (1, 60, 30), (sx * 24, 0, 15), wall, 0)
    for i in range(6):
        x = -15 + i * 6
        box(f'desk{i}', (3.6, 2.2, 1.6), (x, 12, 0.8), mat('desk', '#7a5a3a', 0.5), 0.06)
        sc, _ = glow(f'tvascreen{i}', '#ffa040', 2.5)
        box(f'tvas{i}', (1.6, 1.2, 1.2), (x, 12.3, 2.2), sc, 0.1)
    clk, _ = glow('clockface', '#fff0d0', 2.0)
    for i, x in enumerate((-14, 0, 14)):
        cyl(f'clock{i}', 2.4, 0.3, (x, 21.3, 18), clk, rad(90, 0, 0), 40)
        box(f'hand{i}', (0.2, 0.1, 2.0), (x, 20.9, 18.8), mat('ink', '#1a1a1a', 0.5), 0, rot=rad(0, i * 50, 0))
    light('tva_top', (0, 0, 20), '#ffc890', 6000, 'AREA', 30)


def set_end_of_time(m):
    plane('floor', 200, 200, (0, 0, 0), mat('eot_floor', '#14121e', 0.3, 0.5))
    timeline_tree(Vector((0, 22, 0)))
    throne(Vector((0, 4, 0)))


def set_void(m):
    plane('sand', 400, 400, (0, 0, 0), mat('sand', '#b88a5a', 0.85))
    random.seed(17)
    rub = mat('void_rub', '#6a5a4a', 0.8)
    for i in range(60):
        s = random.uniform(0.8, 5)
        box(f'vr{i}', (s, s * 1.3, s * 0.7), (random.uniform(-80, 80), random.uniform(10, 140), s * 0.3), rub, 0.1,
            rot=rad(random.uniform(-20, 20), random.uniform(-20, 20), random.uniform(0, 90)))
    # a giant fallen helmet in the distance (a nod to the Void's junkyard of dead heroes)
    box('giant_head', (20, 20, 18), (-30, 110, 8), mat('ant_red', '#a3191d', 0.5, 0.3), 1.5, rot=rad(0, 20, 30))


def set_mansion(m):
    plane('lawn', 300, 300, (0, 0, 0), mat('lawn_day', '#3a6a2e', 0.8))
    brick = mat('mansion_brick', '#9a6a4a', 0.7)
    box('mansion', (60, 16, 22), (0, 40, 11), brick, 0.2)
    for sx in (-1, 1):
        box(f'wing{sx}', (16, 30, 18), (sx * 36, 32, 9), brick, 0.2)
    win, _ = glow('mwin', '#ffd89a', 1.4)
    for i in range(10):
        box(f'mw{i}', (2.2, 0.3, 3.2), (-25 + i * 5.5, 31.8, 7 + (i % 2) * 7), win, 0)
    bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=44, depth=10, location=(0, 40, 27), rotation=(0, 0, math.radians(45)))
    bpy.context.active_object.data.materials.append(mat('mroof', '#3a3a44', 0.6))
    box('x_sign', (6, 0.3, 6), (0, 31.6, 18), mat('xsign', '#e8c22a', 0.3, 0.8), 0.1, rot=rad(0, 45, 0))


def set_retro_city(m):
    plane('ground', 400, 400, (0, 0, 0), mat('retro_ground', '#d8d0c0', 0.5))
    cols = ['#e8a24a', '#4aa8c8', '#e8e0d0', '#c84a3a', '#7ac8a8']
    random.seed(44)
    for i in range(30):
        x = random.choice((-1, 1)) * random.uniform(14, 70)
        y = random.uniform(10, 200)
        r = random.uniform(3, 7)
        h = random.uniform(15, 60)
        cyl(f'rt{i}', r, h, (x, y, h / 2), mat(f'retro{i % 5}', cols[i % 5], 0.35, 0.2), verts=24)
        ball(f'rtop{i}', r * 1.2, (x, y, h), mat('retro_dome', '#e8e8ee', 0.2, 0.6), 3, True)
    box('baxter', (14, 14, 120), (0, 120, 60), mat('baxter', '#e8eef6', 0.15, 0.6), 0.3)
    m4, _ = glow('ff4sign', '#4a8aff', 6)
    box('baxter4', (6, 0.4, 6), (0, 112.8, 104), m4, 0.1)


def set_nursery(m):
    plane('floor', 60, 60, (0, 0, 0), mat('carpet', '#5a6a8a', 0.9))
    box('nback', (30, 1, 14), (0, 10, 7), mat('nwall', '#a8b8d8', 0.8), 0)
    for sx in (-1, 1):
        box(f'nside{sx}', (1, 30, 14), (sx * 12, 0, 7), mat('nwall', '#a8b8d8', 0.8), 0)
    win, _ = glow('nwin', '#9ac8ff', 1.5)
    box('nwindow', (6, 0.3, 5), (5, 9.4, 7), win, 0)
    crib(Vector((0, 4, 0)))
    for i in range(8):
        st, _ = glow(f'nstar{i}', '#ffe89a', 3)
        box(f'nstar{i}', (0.3, 0.1, 0.3), (-8 + i * 2.2, 9.3, 11 + (i % 3) * 0.8), st, 0, rot=rad(0, 45, 0))


def set_battlefield(m):
    plane('ground', 400, 400, (0, 0, 0), mat('ashground', '#4a4440', 0.85))
    rub = mat('bf_rub', '#6a6058', 0.8)
    random.seed(55)
    for i in range(50):
        s = random.uniform(0.8, 4)
        box(f'bf{i}', (s, s, s * 0.6), (random.uniform(-50, 50), random.uniform(6, 90), s * 0.3), rub, 0.1,
            rot=rad(random.uniform(-25, 25), random.uniform(-25, 25), random.uniform(0, 90)))
    # a vertical 9:16 frame only sees a narrow slice straight behind the cast: put the big shapes there
    for i in range(10):
        h = random.uniform(10, 40)
        box(f'ruin{i}', (6, 6, h), ((-1) ** i * random.uniform(4, 22), random.uniform(16, 70), h / 2), mat('ruin', '#5a5450', 0.8), 0.2,
            rot=rad(0, random.uniform(-8, 8), random.uniform(0, 40)))
    fire, _ = glow('bf_fire', '#ff7a2a', 25)
    for i in range(5):
        ball(f'bf_fire{i}', random.uniform(0.8, 1.6), ((-1) ** i * random.uniform(3, 14), random.uniform(18, 50), 0.6), fire, 1)
    embers()


def set_wakanda(m):
    plane('ground', 400, 400, (0, 0, 0), mat('wk_ground', '#5a7a3a', 0.8))
    gold = mat('wk_gold', '#c8a24a', 0.3, 0.8)
    random.seed(66)
    for i in range(20):
        x = random.choice((-1, 1)) * random.uniform(16, 80)
        y = random.uniform(30, 220)
        h = random.uniform(30, 90)
        cyl(f'wt{i}', random.uniform(3, 6), h, (x, y, h / 2), mat(f'wk{i % 3}', ['#3a2a2a', '#5a3a2a', '#2a2a3a'][i % 3], 0.4, 0.3), verts=6)
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=5, depth=8, location=(x, y, h + 4))
        bpy.context.active_object.data.materials.append(gold)
    m2, _ = glow('vib_glow', '#9a5aff', 3)
    for i in range(10):
        box(f'vib{i}', (0.4, 0.4, 2.4), ((-1) ** i * (4 + i), 10 + i * 4, 1.2), m2, 0.05)


SETS = dict(studio=set_studio, castle_hall=lambda m: S.castle_hall(26), latveria=set_latveria, lab=set_lab, tibet=set_tibet,
            tva_office=set_tva, end_of_time=set_end_of_time, void=set_void, mansion=set_mansion, retro_city=set_retro_city,
            nursery=set_nursery, battlefield=set_battlefield, wakanda=set_wakanda,
            space=lambda m: None, nyc_street=None, plaza=None, battleworld=None)


def set_nyc(m):
    plane('street', 30, 400, (0, 60, 0), mat('asphalt', '#2a2b30', 0.35))
    winm = bpy.data.materials.new('windows2')
    winm.use_nodes = True
    nt = winm.node_tree
    p = nt.nodes['Principled BSDF']
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = b.hexc('#ffcf7a')
    br.inputs['Color2'].default_value = b.hexc('#2a2d3a')
    br.inputs['Mortar'].default_value = b.hexc('#4a4f62')
    br.inputs['Scale'].default_value = 0.32
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sx_ = nt.nodes.new('ShaderNodeSeparateXYZ')
    cx_ = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(tc.outputs['Object'], sx_.inputs[0])
    nt.links.new(sx_.outputs['Y'], cx_.inputs['X'])
    nt.links.new(sx_.outputs['Z'], cx_.inputs['Y'])
    nt.links.new(cx_.outputs[0], br.inputs['Vector'])
    nt.links.new(br.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(br.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 0.6 if m in ('day', 'dusk') else 1.4
    random.seed(11)
    for sx in (-1, 1):
        y = -10
        while y < 250:
            w, h = random.uniform(10, 18), random.uniform(25, 90)
            box(f'bld{sx}{int(y)}', (14, w, h), (sx * 23, y + w / 2, h / 2), winm, 0.05)
            y += w + random.uniform(1, 4)


def set_plaza(m):
    plane('plaza', 200, 200, (0, 0, 0), mat('plaza', '#6a645a', 0.6))
    random.seed(2)
    for i in range(30):
        x, y = random.uniform(-40, 40), random.uniform(10, 60)
        s = random.uniform(0.6, 3)
        box(f'rub{i}', (s, s, s * 0.6), (x, y, s * 0.3), mat('rubble', '#8f877b', 0.7), 0.1, rot=rad(0, 0, random.uniform(0, 90)))


def set_space(m):
    pass


def set_battleworld(m):
    S._battleworld(30)


SETS.update(nyc_street=set_nyc, plaza=set_plaza, space=set_space, battleworld=set_battleworld)

import sys as _sys  # noqa: E402
import town as _town  # noqa: E402  IN THIS TOWN sets, moods, townsfolk, props
_town.install(_sys.modules[__name__])


# ------------------------------------------------------------------ props / fx
def throne(at):
    g = mat('throne_gold', '#c8a24a', 0.3, 1.0)
    box('throne_seat', (3, 3, 1.6), (at.x, at.y + 0.5, 0.8), g, 0.1)
    box('throne_back', (3.2, 0.8, 7), (at.x, at.y + 2.0, 3.5), g, 0.1)
    for sx in (-1, 1):
        box(f'throne_arm{sx}', (0.6, 3, 2.4), (at.x + sx * 1.6, at.y + 0.5, 1.2), g, 0.08)


def timeline_tree(at, n=14):
    m, em = glow('timeline', '#59ff7a', 8)
    random.seed(8)
    for i in range(n):
        a = math.radians(-70 + 140 * i / (n - 1))
        L = random.uniform(30, 60)
        x1, z1 = at.x + math.sin(a) * L, at.z + 6 + math.cos(a) * L
        ln = math.hypot(x1 - at.x, z1 - (at.z + 6))
        ang = math.degrees(math.atan2(z1 - (at.z + 6), x1 - at.x))
        box(f'branch{i}', (ln, 0.35, 0.35), ((at.x + x1) / 2, at.y + random.uniform(-3, 3), (at.z + 6 + z1) / 2), m, 0, rot=rad(0, -ang, 0))
    box('trunk', (0.6, 0.6, 12), (at.x, at.y, at.z + 3), m, 0)
    light('tree_l', (at.x, at.y - 4, at.z + 20), '#59ff7a', 30000, size=10)


def crib(at):
    w = mat('crib_wood', '#e8e0d0', 0.6)
    box('crib_base', (4, 2.6, 0.4), (at.x, at.y, 1.6), w, 0.05)
    for i in range(9):
        box(f'crib_bar{i}', (0.12, 0.12, 2.0), (at.x - 2 + i * 0.5, at.y - 1.3, 2.4), w, 0)
        box(f'crib_barb{i}', (0.12, 0.12, 2.0), (at.x - 2 + i * 0.5, at.y + 1.3, 2.4), w, 0)
    for sx in (-1, 1):
        box(f'crib_leg{sx}', (0.3, 2.6, 3.4), (at.x + sx * 2, at.y, 1.7), w, 0.03)


def machine(at):
    met = mat('mach', '#4a5058', 0.3, 0.9)
    cyl('mach_core', 2.2, 5, (at.x, at.y, 2.5), met, verts=24)
    m, em = glow('mach_glow', '#7dff8a', 10)
    b.torus('mach_ring', 2.8, 0.25, (at.x, at.y, 4.2), m)
    for i in range(4):
        box(f'mach_cable{i}', (0.3, 6, 0.3), (at.x + (i - 1.5) * 1.2, at.y - 3, 0.2), met, 0)
    return em


def holo_table(at):
    cyl('htable', 3.0, 2.4, (at.x, at.y, 1.2), mat('table_stone', '#3a3d44', 0.4, 0.2), verts=40)
    m, _ = glow('holo', '#6dffb0', 4)
    ball('holo_globe', 0.6, (at.x, at.y, 3.4), mat('holo_m', '#6dffb0', 0.2, emit='#3aff8a', strength=1.2, alpha=0.35), 3, True)
    light('holo_l', (at.x, at.y, 4), '#6dffb0', 500, size=1)


def portal(at, color='#56c8ff', r=4.5):
    pm, _ = glow('portal_' + color, color, 16)
    t = b.torus('portal', r, 0.35, at, pm, rad(90, 0, 0))
    cyl('pdisc', r * 0.98, 0.1, at, mat('pdisc_' + color, '#0b2a4a', 0.1, emit=color, strength=3, alpha=0.85), rad(90, 0, 0), 48)
    light('portal_l', at + Vector((0, -2, 0)), color, 8000, size=3)
    return t


def embers(n=400):
    em = plane('ember_emitter', 80, 80, (0, 30, 0.5))
    em.hide_render = True
    m, _ = glow('ember', '#ff8a3a', 20)
    e = box('ember', (0.06, 0.06, 0.06), (0, 0, -500), m, 0)
    ps = em.modifiers.new('embers', 'PARTICLE_SYSTEM').particle_system
    st = ps.settings
    st.count, st.frame_start, st.frame_end, st.lifetime = n, -100, 300, 200
    st.normal_factor, st.effector_weights.gravity = 0.6, 0.0
    st.brownian_factor = 0.4
    st.render_type, st.instance_object = 'OBJECT', e


def earths(N, collide=False):
    S._earths(N, 9.5, 5.6 if collide else 8.6)


def explosion(N, f0, at=Vector((0, 4, 3)), scale=1.0):
    core, cem = glow('blast', '#ffe0a0', 0)
    c = ball('blast', 1.0, at, core, 3, smooth=True)
    key(c, 'scale', 1, Vector((0.01,) * 3))
    key(c, 'scale', f0, Vector((0.01,) * 3))
    key(c, 'scale', f0 + 5, Vector((6 * scale,) * 3))
    key(c, 'scale', f0 + 14, Vector((0.01,) * 3))
    keyval(cem.inputs['Strength'], f0, 60)
    keyval(cem.inputs['Strength'], f0 + 14, 0)
    lt = light('blast_l', at + Vector((0, -3, 0)), '#ffb060', 0, size=2)
    lt.data.keyframe_insert('energy', frame=f0 - 1)
    lt.data.energy = 60000 * scale
    lt.data.keyframe_insert('energy', frame=f0 + 2)
    lt.data.energy = 0
    lt.data.keyframe_insert('energy', frame=f0 + 16)
    S._shards('xshard', f0, N, 40, speed=0.3, seed=f0)


def magic_circle(at, color='#ffb040'):
    m, _ = glow('magic_' + color, color, 12)
    b.torus('magic_ring', 2.2, 0.08, at, m, rad(0, 0, 0))
    b.torus('magic_ring2', 1.6, 0.05, at, m, rad(0, 0, 0))
    light('magic_l', at + Vector((0, 0, 1)), color, 3000, size=1)


def beam(p0, p1, color='#59ff7a'):
    m, _ = glow('beam_' + color, color, 25)
    d = p1 - p0
    o = cyl('beam', 0.18, d.length, (p0 + p1) / 2, m, (0, 0, 0), 12)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    light('beam_l', (p0 + p1) / 2, color, 4000, size=1)


def baby_franklin(at):
    p = C.make('franklin', at, 0, 'smile')
    p.root.scale = (0.4, 0.4, 0.4)
    return p


# ------------------------------------------------------------------ actions
def act(p, a, N, i=0):
    name, _, arg = a.partition('@')
    col = None
    if '#' in arg:
        arg, col = arg.split('#', 1)
        col = '#' + col
    t = 0.3
    target = None
    if ':' in name:
        name, coords = name.split(':', 1)
        target = [float(v) for v in coords.split(',')]
    if arg:
        try:
            t = float(arg)
        except ValueError:
            pass
    f = _t(N, t)
    A = p.arms
    if name == 'idle':
        p.idle(1, N, 1.0, i)
    elif name == 'talk':
        for k, ff in enumerate(range(1 + i * 3, N, 14)):
            up = k % 2 == 0
            p.pose(ff, arm_r=(-45 if up else -15, 0, -10 if up else 0), arm_l=(-10, 0, 5), head=(4 if up else -3, 0, 4 if up else -4))
        p.idle(1, N, 0.8, i)
    elif name == 'point':
        p.pose(max(1, f - 5), arm_r=(-10, 0, 0))
        p.pose(f, arm_r=(-95, 0, -10))
        p.pose(min(N, f + 30), arm_r=(-92, 0, -10))
    elif name == 'wave':
        for k, ff in enumerate(range(f, min(N, f + 40), 6)):
            p.pose(ff, arm_r=(-160, 0, -25 if k % 2 else 15))
    elif name in ('arms_up', 'cheer'):
        p.pose(max(1, f - 4), arm_l=(0, 0, 0), arm_r=(0, 0, 0))
        p.pose(f, arm_l=(-165, 0, 15), arm_r=(-165, 0, -15), head=(-10, 0, 0))
        if name == 'cheer':
            for k, ff in enumerate(range(f, N, 8)):
                p.at(ff, p.root.location + Vector((0, 0, 0.5 if k % 2 == 0 else 0)))
    elif name == 'arms_cross':
        p.pose(1, arm_l=(-80, 0, -60), arm_r=(-80, 0, 60))
        p.idle(1, N, 0.6, i)
    elif name == 'look_up':
        p.pose(f, head=(-30, 0, 0))
    elif name == 'look_down':
        p.pose(f, head=(25, 0, 0))
    elif name == 'turn_cam':
        p.pose(max(1, f - 6), root_z=math.degrees(p.root.rotation_euler[2]))
        p.pose(f, root_z=0)
    elif name == 'shocked':
        p.pose(max(1, f - 2), arm_l=(0, 0, 0), arm_r=(0, 0, 0), chest=(0, 0, 0))
        p.pose(f, arm_l=(-60, 0, -30), arm_r=(-60, 0, 30), chest=(-10, 0, 0), head=(-8, 0, 0))
        p.face_to(max(1, f - 1), 0)
        p.face_to(f, 1)
    elif name in ('fight', 'punch'):
        for k, ff in enumerate(range(f, N, 9)):
            right = k % 2 == 0
            p.pose(ff, arm_r=(-95 if right else -20, 0, 0), arm_l=(-20 if right else -95, 0, 0), chest=(6, 0, 12 if right else -12))
    elif name in ('fly', 'float'):
        z0 = p.root.location.z
        p.at(1, p.root.location)
        p.at(N, p.root.location + Vector((0, 0, 1.2 if name == 'float' else 6)))
        p.pose(1, arm_l=(-20, 0, -40), arm_r=(-20, 0, 40), leg_l=(10, 0, 0), leg_r=(-5, 0, 0))
    elif name in ('walk', 'run') and target:
        end = Vector((target[0], target[1], p.root.location.z))
        p.walk(1, N, tuple(p.root.location), tuple(end), step=6 if name == 'run' else 10)
    elif name == 'kneel':
        p.pose(f, leg_l=(-90, 0, 0), leg_r=(0, 0, 0), chest=(10, 0, 0))
        p.at(f, p.root.location + Vector((0, 0, -1.0)))
    elif name == 'sit_throne':
        p.hips.location.z -= 0.6
        p.pose(1, leg_l=(-85, 0, 0), leg_r=(-85, 0, 0), arm_l=(-40, 0, -15), arm_r=(-40, 0, 15))
    elif name == 'glow_hands':
        col = col or '#59ff7a'
        for k, arm in enumerate(A):
            lt = light(f'{p.name}_hand{k}', (0, -0.4, -1.6), col, 0, size=0.3)
            lt.parent = arm
            lt.location = (0, -0.4, -1.6)
            lt.data.keyframe_insert('energy', frame=max(1, f - 4))
            lt.data.energy = 800
            lt.data.keyframe_insert('energy', frame=f)
            gm, _ = glow(f'{p.name}_orb{k}', col, 20)
            o = ball(f'{p.name}_orb{k}', 0.35, (0, -0.2, -1.6), gm, 2, True, arm)
            key(o, 'scale', max(1, f - 4), Vector((0, 0, 0)))
            key(o, 'scale', f, Vector((1, 1, 1)))
        p.pose(f, arm_l=(-60, 0, -20), arm_r=(-60, 0, 20))
    elif name == 'nod':
        for k, ff in enumerate(range(f, min(N, f + 24), 6)):
            p.pose(ff, head=(12 if k % 2 == 0 else -2, 0, 0))
    elif name == 'shake_head':
        for k, ff in enumerate(range(f, min(N, f + 30), 5)):
            p.pose(ff, head=(0, 0, 18 if k % 2 == 0 else -18))
    elif name == 'facepalm':
        p.pose(f, arm_r=(-150, 0, 35), head=(15, 0, 0))
    elif name == 'shrug':
        p.pose(f, arm_l=(-30, 0, -50), arm_r=(-30, 0, 50), head=(0, 12, 0))
    elif name == 'dance':
        for k, ff in enumerate(range(1 + i * 2, N, 6)):
            s = 1 if k % 2 == 0 else -1
            p.pose(ff, arm_l=(-120 * (k % 3 == 0), 0, -40 * s), arm_r=(-120 * (k % 3 == 1), 0, 40 * s), chest=(0, 10 * s, 0), leg_l=(-20 * s, 0, 0), leg_r=(20 * s, 0, 0))
    elif name == 'face':
        p.face_to(max(1, f - 1), 0)
        p.face_to(f, 1)


# ------------------------------------------------------------------ camera framing
FRAMES = dict(ecu=0.45, close=0.75, medium=1.5, full=2.3, wide=4.5, epic=2.2)
ZFR = dict(ecu=0.9, close=0.86, medium=0.68, full=0.5, wide=0.45, epic=0.6)


def frame_cam(people, kind='medium', angle=0, lens=35, cam='push', N=96, focus=None, height=None):
    if people:
        xs = [p.root.location.x for p in people]
        ys = [p.root.location.y for p in people]
        zs = [p.root.location.z for p in people]
        h = max(5.2 * p.root.scale[0] for p in people)
        cx, cy, cz = sum(xs) / len(xs), sum(ys) / len(ys), min(zs)
        spread = (max(xs) - min(xs)) if len(xs) > 1 else 0
    else:
        cx, cy, cz, h, spread = 0, 10, 0, 5.2, 0
    # every character must fit across the 9:16 frame (width = height * 9/16), whatever the shot size: a 'close' on two
    # people used to crop both (D05 Cyclops). Plus 10 % headroom so the camera push never cuts the top of the head.
    fit_w = (spread + 3.2) * 16 / 9 if len(people) > 1 else 0
    cover = max(FRAMES.get(kind, 1.5) * h, fit_w) * 1.1
    vfov = 2 * math.atan(18 / lens)
    dist = cover / 2 / math.tan(vfov / 2)
    tz = cz + h * ZFR.get(kind, 0.6)
    a = math.radians(angle)
    cz_ = tz + (height if height is not None else (h * 0.05 if kind != 'epic' else h * 0.8))
    base = Vector((cx - math.sin(a) * dist, cy - math.cos(a) * dist, cz_))
    tgt = Vector((cx, cy, tz))
    # f/2.8 on medium shots blurred the set into a flat colour wash: keep the world readable behind the cast
    camo, tg = camera(tuple(base), tuple(tgt), lens=lens, fstop={'ecu': 2.8, 'close': 4.0, 'medium': 5.6}.get(kind, 8.0),
                      focus=focus or (people[0].head if people else None))
    camo.data.sensor_fit = 'VERTICAL'          # the framing math assumes the 36 mm sensor spans the frame height
    camo.data.sensor_height = 36
    d = tgt - base
    side = Vector((math.cos(a), -math.sin(a), 0))
    if cam == 'push':
        cam_move(camo, tg, 1, N, base - d * 0.06, base + d * 0.06)
    elif cam == 'pull':
        cam_move(camo, tg, 1, N, base + d * 0.12, base - d * 0.15)
    elif cam == 'orbit':
        r = d.length
        for k, f in enumerate((1, N)):
            aa = a + math.radians(-14 if k == 0 else 14)
            key(camo, 'location', f, Vector((cx - math.sin(aa) * r, cy - math.cos(aa) * r, cz_)))
    elif cam == 'crane':
        cam_move(camo, tg, 1, N, base + Vector((0, 0, -h * 0.4)), base + Vector((0, 0, h * 0.9)) - d * 0.1)
    elif cam == 'tilt_up':
        cam_move(camo, tg, 1, N, base, base - d * 0.05, tgt, tgt + Vector((0, 0, h * 2.5)))
    elif cam == 'drift':
        cam_move(camo, tg, 1, N, base - side * h * 0.3, base + side * h * 0.3)
    elif cam == 'punch':
        cam_move(camo, tg, 1, 6, base - d * 0.35, base + d * 0.05, interp='LINEAR')
        key(camo, 'location', N, base + d * 0.1)
        b.shake(camo, 6, 0.04 * h, 6)
    elif cam == 'low_push':
        lo = base + Vector((0, 0, -h * 0.55))
        cam_move(camo, tg, 1, N, lo - d * 0.05, lo + d * 0.15)
    elif cam == 'whip':
        cam_move(camo, tg, 1, 5, base, base, tgt + side * h * 3, tgt, interp='LINEAR')
    if cam != 'static':
        b.handheld(camo, 0.004 * h)
    return camo


# ------------------------------------------------------------------ spacing guard
# A blocky character is ~2.4 units wide with arms down and ~4 with arms out, so two characters closer than this
# intersect as soon as one gestures or turns. The D01-D10 overlaps came from cast placed 3 units apart.
GAP = 5.0


def spread_out(x, y, sc, placed):
    for _ in range(40):
        hit = None
        for qx, qy, qs in placed:
            need = GAP * (sc + qs) / 2
            if qs > 3 or sc > 3:     # giants (Galactus) stand far back; leave them where the writer put them
                continue
            if math.hypot(x - qx, y - qy) < need:
                hit = (qx, qy, need)
                break
        if not hit:
            return x, y
        qx, qy, need = hit
        dx = x - qx if abs(x - qx) > 1e-3 else (1.0 if len(placed) % 2 else -1.0)
        x = qx + math.copysign(need, dx)   # slide sideways until clear; keeps the writer's depth (y)
    return x, y


def keep_clear(a, x, y, sc, others):
    """Stop a walk/run short of anyone standing on its path."""
    name, sep, rest = a.partition('@')
    if not name.startswith(('walk:', 'run:')):
        return a
    verb, coords = name.split(':', 1)
    tx, ty = [float(v) for v in coords.split(',')]
    for qx, qy, qs in others:
        need = GAP * (sc + qs) / 2
        d = math.hypot(tx - qx, ty - qy)
        if d < need:
            ux, uy = ((x - qx) / max(1e-3, math.hypot(x - qx, y - qy)), (y - qy) / max(1e-3, math.hypot(x - qx, y - qy)))
            tx, ty = qx + ux * need, qy + uy * need
    return f'{verb}:{tx:.2f},{ty:.2f}' + (sep + rest if sep else '')


# ------------------------------------------------------------------ build
def build(spec, N):
    mood = spec.get('mood', 'day')
    top, hor, srot, scol, spow, fog, fogc, sstr = MOODS[mood]
    stars = 1.4 if mood in ('cosmic',) or spec.get('set') in ('space', 'battleworld', 'end_of_time') else (0.3 if mood == 'night' else 0)
    b.sky(top, hor, stars=stars, strength=sstr, volume=fog, vol_color=fogc, vol_box=(200, 200, 60), vol_center=(0, 30, 25))
    if spow:
        b.sun(srot, scol, spow, 2)
    st = spec.get('set', 'studio')
    fn = SETS.get(st)
    if fn:
        fn(mood)
    people = []
    placed = []                      # (x, y, scale) of characters already standing, for the spacing guard
    for i, c in enumerate(spec.get('cast', [])):
        at = c.get('at', [0, 0])
        sc = c.get('scale', 1.0)
        x, y = spread_out(at[0], at[1], sc, placed)
        if (x, y) != (at[0], at[1]):
            print(f"stage: moved {c['who']} from {at[:2]} to [{x:.1f}, {y:.1f}] so it does not overlap")
        placed.append((x, y, sc))
        c = dict(c, do=[keep_clear(a, x, y, sc, placed[:-1]) for a in c.get('do', ['idle'])])
        loc = (x, y, at[2] if len(at) > 2 else 0)
        p = C.make(c['who'], loc, c.get('turn', 0), c.get('face', 'neutral'), c.get('face_b'), name=f"{c['who']}{i}")
        if c['who'] == 'galactus':
            C.galactus_extras(p)
        if 'scale' in c:
            p.root.scale = (c['scale'],) * 3
        acts = c.get('do', ['idle'])
        if spec.get('motion', True) and i == spec.get('focus', 0) and all(x == 'idle' for x in acts):
            acts = ['talk']          # nobody stands frozen in the lead role: D01-D10 had whole shots of idle swaying
        if not any(x.startswith(('idle', 'talk', 'arms_cross', 'dance')) for x in acts):
            acts = ['idle'] + acts
        for a in acts:
            act(p, a, N, i)
        if c['who'] == 'doom' and c.get('eyes') is not None:
            keyval(p.eyes.inputs['Strength'], 1, c['eyes'])
        people.append(p)
    for fx in spec.get('fx', []):
        name, _, arg = fx.partition('@')
        v = [float(x) for x in arg.split(',')] if arg and all(ch in '0123456789.,-' for ch in arg) else []
        if name == 'portal':
            portal(Vector(v[:3] if len(v) >= 3 else (6, 10, 5)))
        elif name == 'snow':
            b.snow((80, 80), 35, 1500, N, size=0.08, fall=(0, 0, -0.8))
        elif name == 'embers':
            embers()
        elif name == 'rift':
            rm, _ = glow('rift2', '#d9b8ff', 22)
            random.seed(5)
            x, z = -6.0, 30.0
            for k in range(12):
                nx, nz = x + random.uniform(-5, 5), z + random.uniform(3, 6)
                ln = math.hypot(nx - x, nz - z)
                box(f'rift{k}', (ln + 0.5, 0.5, 4 - abs(k - 6) * 0.5), ((x + nx) / 2, 90, (z + nz) / 2), rm, 0, rot=rad(0, -math.degrees(math.atan2(nz - z, nx - x)), 0))
                x, z = nx, nz
            light('rift_l', (0, 80, 45), '#c9a8ff', 300000, size=15)
        elif name in ('earths', 'earths_collide'):
            earths(N, name == 'earths_collide')
        elif name == 'explosion':
            explosion(N, _t(N, v[0] if v else 0.4))
        elif name == 'timeline_tree':
            timeline_tree(Vector((0, 30, 0)))
        elif name == 'magic_circle':
            magic_circle(Vector((v[0], v[1], 0.1)) if v else Vector((0, 0, 0.1)))
        elif name == 'beam' and len(v) == 6:
            beam(Vector(v[:3]), Vector(v[3:]))
        elif name == 'throne':
            throne(Vector(v[:2] + [0]) if v else Vector((0, 2, 0)))
        elif name == 'crib':
            crib(Vector(v[:2] + [0]) if v else Vector((0, 3, 0)))
        elif name == 'machine':
            em = machine(Vector(v[:2] + [0]) if v else Vector((0, 6, 0)))
            if spec.get('machine_blow'):
                f0 = _t(N, spec['machine_blow'])
                keyval(em.inputs['Strength'], f0 - 2, 10)
                keyval(em.inputs['Strength'], f0, 200)
                explosion(N, f0, Vector((v[0] if v else 0, v[1] if v else 6, 3)), 0.6)
        elif name == 'holo_table':
            holo_table(Vector(v[:2] + [0]) if v else Vector((0, -1.2, 0)))
        elif name == 'baby':
            baby_franklin(Vector(v[:3]) if len(v) >= 3 else Vector((0, 3, 2.2)))
        elif name == 'flash':
            lt = light('flash', (0, -4, 6), '#ffffff', 0, size=3)
            f0 = _t(N, v[0] if v else 0.1)
            lt.data.keyframe_insert('energy', frame=max(1, f0 - 1))
            lt.data.energy = 20000
            lt.data.keyframe_insert('energy', frame=f0)
            lt.data.energy = 0
            lt.data.keyframe_insert('energy', frame=f0 + 6)
        elif name == 'lightning':
            lm, _ = glow('bolt', '#cfe0ff', 40)
            random.seed(3)
            x, z = 0.0, 40.0
            for k in range(10):
                nx, nz = x + random.uniform(-3, 3), z - random.uniform(3, 5)
                ln = math.hypot(nx - x, nz - z)
                box(f'bolt{k}', (ln, 0.3, 0.3), ((x + nx) / 2, 6, (z + nz) / 2), lm, 0, rot=rad(0, -math.degrees(math.atan2(nz - z, nx - x)), 0))
                x, z = nx, nz
        elif name == 'key':
            light('key_extra', (-6, -8, 9), '#ffe2c0', 2500, 'AREA', 5, target=Vector((0, 0, 3)))
    _town.extras(spec, N, act)
    # a soft key + rim so every character reads, whatever the set
    light('stage_key', (-7, -9, 10), '#ffe8d0', spec.get('key', 1400), 'AREA', 6, target=Vector((0, 0, 3)))
    light('stage_rim', (6, 8, 9), spec.get('rim_color', '#8ab8ff'), spec.get('rim', 900), 'AREA', 4, target=Vector((0, 0, 3)))
    focus = people[spec.get('focus', 0)] if people else None
    kind = spec.get('frame', 'medium')
    main = frame_cam(people, kind, spec.get('angle', 0), spec.get('lens', 35), spec.get('cam', 'push'), N,
                     focus.head if focus else None, spec.get('cam_height'))
    # quick visual switches: a line longer than ~2 s gets cut to a second (and third) angle inside the shot, the way
    # edited reels cut every 1.5-2.5 s. Alternates: a single on the lead, then a wider low angle. 'cuts': false = off.
    every = spec.get('cut_every', 50)
    segs = min(3, int(N // every)) if people and spec.get('cuts', True) and kind not in ('epic',) else 1
    if segs > 1:
        sc = bpy.context.scene
        alts = [([focus], 'close' if kind in ('full', 'wide', 'medium') else 'medium', spec.get('angle', 0) + 22, 'push'),
                (people, 'wide' if kind in ('close', 'ecu', 'medium') else 'full', spec.get('angle', 0) - 25, 'low_push')]
        sc.timeline_markers.new('cut0', frame=1).camera = main
        for k in range(1, segs):
            who, kk, ang, mv = alts[k - 1]
            cam_k = frame_cam(who, kk, ang, spec.get('lens', 35), mv, N, focus.head if focus else None)
            sc.timeline_markers.new(f'cut{k}', frame=1 + int(round(k * N / segs))).camera = cam_k
        sc.camera = main
    # ambient motion: drifting dust/light motes in every set that has no particles of its own
    if spec.get('motion', True) and st not in ('space', 'tibet', 'battlefield') and not any(x.startswith(('snow', 'embers')) for x in spec.get('fx', [])):
        b.snow((40, 40), 10, 500, N, color=spec.get('mote_color', '#ffe6c0'), size=0.045, fall=(0.12, 0, -0.10))
    if spec.get('set') == 'space' or 'earths' in ''.join(spec.get('fx', [])):
        cam = bpy.context.scene.camera
        if not people:
            cam.location = Vector((5, -62, 8))
            cam.constraints[0].target.location = Vector((0, 0, 0))
            key(cam, 'location', 1, Vector((5, -62, 8)))
            key(cam, 'location', N, Vector((2, -52, 5)))
