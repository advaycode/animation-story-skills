"""Scene builders for K01 'What if Doctor Doom is right?'. Each takes N (frames) and builds + animates one shot.

Convention: characters face -Y (toward a camera standing at negative Y). Z is up.
"""
import math
import random

from mathutils import Vector

import blocky as b
from blocky import rad, mat, glow, box, ball, cyl, plane, key, keyval, light, camera, cam_move

TEX = b.TEX


def _t(N, x):
    """Frame at fraction x of the shot."""
    return max(1, int(round(1 + (N - 1) * x)))


# ------------------------------------------------------------------ shared pieces
def stone_floor(size=80, color='#3a3c42'):
    return plane('floor', size, size, (0, 0, 0), mat('stone_floor', color, 0.45))


def castle_hall(depth=40):
    stone = mat('hall_stone', '#2c2e34', 0.6)
    stone_floor(120, '#25272c')
    box('hall_back', (60, 1, 40), (0, depth, 20), stone, 0.1)
    win_m, _ = glow('window', '#5a78c0', 1.0)
    for x in (-14, -5, 5, 14):
        box(f'win{x}', (3.2, 0.3, 14), (x, depth - 0.7, 14), win_m, 0.0)
        box(f'pillar{x}', (2.2, 2.2, 40), (x * 1.6 if abs(x) > 6 else x * 2.6, depth * 0.45, 20), stone, 0.15)
    ban = mat('banner_green', '#1f6a2c', 0.8)
    for x in (-9.5, 9.5):
        bn = plane(f'banner{x}', 3, 10, (x, depth - 1.2, 18), ban, rad(90, 0, 0))
        w = bn.modifiers.new('w', 'WAVE')
        w.height, w.width, w.speed = 0.12, 2.5, 0.03
        sub = bn.modifiers.new('s', 'SUBSURF')
        sub.subdivision_type, sub.levels, sub.render_levels = 'SIMPLE', 3, 4
        bn.modifiers.move(1, 0)
    for x in (-7, 7):
        cyl(f'torch{x}', 0.15, 1.4, (x, depth * 0.45 - 1.3, 7), mat('wood', '#3b2618', 0.8))
        fl, _ = glow(f'flame{x}', '#ff9a3c', 25)
        ball(f'flame{x}', 0.3, (x, depth * 0.45 - 1.3, 7.9), fl, 2)
        lt = light(f'torchl{x}', (x, depth * 0.45 - 2.0, 8.2), '#ff9a3c', 900, size=0.4)


def earth_mat(name, seed=0.0, land='#3f8a3a', ocean='#1f58b8'):
    m = b.bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 2.2
    nz.inputs['Detail'].default_value = 3
    try:
        nz.noise_dimensions = '4D'
        nz.inputs['W'].default_value = seed
    except Exception:
        nz.inputs['Roughness'].default_value = 0.4 + (seed % 3) * 0.1
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, b.hexc(ocean)
    e[1].position, e[1].color = 0.47, b.hexc(land)
    e3 = e.new(0.66)
    e3.color = b.hexc('#e9eef2')
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 0.55
    return m


def earth(name, r, loc, seed):
    o = ball(name, r, loc, earth_mat(name + '_m', seed), sub=4)
    atm, _ = glow(name + '_atm', '#6fb6ff', 0.9)
    a = ball(name + '_atm', r * 1.04, (0, 0, 0), None, sub=4, smooth=True, parent=o)
    am = mat(name + '_atmm', '#7ab8ff', 0.2, emit='#5aa0ff', strength=0.7, alpha=0.18)
    a.data.materials.append(am)
    return o


def mask_rig(red=False, split=False):
    """Close-up rig on Doom's mask. Returns (doom, cam, tgt)."""
    b.sky('#020304', '#06080a', volume=0.008, vol_color='#9fb0a8', vol_box=(14, 14, 10), vol_center=(0, 2, 4))
    d = b.doom((0, 0, 0), eye_strength=0.0)
    hz = d.hips.location.z + d.neck.location.z + d.hs * 0.5 + 0.05
    if split:
        light('rim_g', (2.6, 1.6, hz + 0.6), '#4dff6e', 900, 'AREA', 1.2, target=Vector((0, 0, hz)))
        light('fill', (-3, -3, hz), '#101418', 20, 'AREA', 2, target=Vector((0, 0, hz)))
    else:
        light('key', (-2.4, -3.0, hz + 1.6), '#ff4630' if red else '#ffd7a8', 700 if red else 420, 'AREA', 1.6, target=Vector((0, 0, hz)))
        light('rim', (2.4, 2.2, hz + 1.0), '#4dff6e', 700, 'AREA', 1.0, target=Vector((0, 0, hz)))
        light('rim2', (-2.6, 2.0, hz + 0.5), '#ff3020' if red else '#3a7cff', 300, 'AREA', 1.0, target=Vector((0, 0, hz)))
    cam, tgt = camera((0.35 if not split else 1.6, -6.0, hz - 0.1), (0, 0, hz - 0.1), lens=50, fstop=2.8)
    return d, cam, tgt, hz


# ------------------------------------------------------------------ shots
def mask_close(N):
    d, cam, tgt, hz = mask_rig()
    keyval(d.eyes.inputs['Strength'], 1, 0.0)
    keyval(d.eyes.inputs['Strength'], 7, 60.0)
    keyval(d.eyes.inputs['Strength'], 14, 22.0)
    eyel = light('eye_glow', (0, -1.4, hz + 0.12), '#59ff7a', 0, size=0.2)
    eyel.data.energy = 0
    eyel.data.keyframe_insert('energy', frame=1)
    eyel.data.energy = 8
    eyel.data.keyframe_insert('energy', frame=7)
    cam_move(cam, tgt, 1, N, (0.45, -6.2, hz - 0.2), (0.15, -4.6, hz))
    d.pose(1, head=(4, 0, 6))
    d.pose(N, head=(-3, 0, -2))
    b.handheld(cam, 0.01)


def mask_red(N):
    d, cam, tgt, hz = mask_rig(red=True)
    keyval(d.eyes.inputs['Strength'], 1, 25.0)
    cam_move(cam, tgt, 1, 6, (0.4, -8.0, hz - 0.3), (0.1, -4.4, hz), interp='LINEAR')
    key(cam, 'location', N, Vector((0.05, -4.0, hz)))
    d.pose(1, head=(0, 0, 25))
    d.pose(5, head=(0, 0, 0))
    b.shake(cam, 6, 0.06, 6)


def mask_split(N):
    d, cam, tgt, hz = mask_rig(split=True)
    keyval(d.eyes.inputs['Strength'], 1, 22.0)
    d.root.rotation_euler = rad(0, 0, -18)
    cam_move(cam, tgt, 1, N, (1.6, -6.0, hz - 0.1), (1.0, -4.4, hz))
    d.pose(1, head=(0, 0, 0))
    d.pose(N, head=(-5, 0, 6))
    b.handheld(cam, 0.008)


def doom_turn(N):
    b.sky('#05070a', '#11161d', volume=0.025, vol_color='#c8d0d8', vol_box=(60, 60, 40), vol_center=(0, 10, 20))
    castle_hall(26)
    d = b.doom((0, 0, 0), rot_z=165, eye_strength=22)
    hz = 4.7
    light('key', (-5, -6, 8), '#ffd2a0', 1500, 'AREA', 3, target=Vector((0, 0, 4)))
    light('rim', (4, 4, 7), '#4dff6e', 700, 'AREA', 2, target=Vector((0, 0, 4)))
    flash = light('flash', (0, -2, 5), '#59ff7a', 0, size=1.0)
    for f, e in ((1, 0), (5, 2500), (12, 0)):
        flash.data.energy = e
        flash.data.keyframe_insert('energy', frame=f)
    d.pose(1, root_z=165, head=(0, 0, 0), arm_l=(0, 0, 0), arm_r=(0, 0, 0))
    d.pose(6, root_z=10, head=(-4, 0, -6), arm_l=(-10, 0, -15), arm_r=(-5, 0, 10))
    d.pose(N, root_z=0, head=(-2, 0, 0))
    cam, tgt = camera((0.6, -13, 4.0), (0, 0, 3.4), lens=35, fstop=2.4)
    cam_move(cam, tgt, 1, 6, (0.6, -13, 4.0), (0.3, -9.0, 4.4), (0, 0, 3.4), (0, 0, 4.0), interp='LINEAR')
    key(cam, 'location', N, Vector((0.25, -8.4, 4.5)))
    b.shake(cam, 6, 0.12, 8)


def balcony(N):
    b.sky('#2a3f78', '#f0a878', stars=0.0, strength=1.3, volume=0.0025, vol_color='#f0d8c8', anis=0.6, vol_box=(300, 300, 80), vol_center=(0, 120, 30))
    b.sun((62, 0, -40), '#ffc48a', 5.0, 3)
    light('fill_b', (-6, 0, 9), '#ffd0a0', 1800, 'AREA', 6, target=Vector((0, 8.5, 4)))
    light('rim_b', (3, 14, 8), '#6dff8a', 900, 'AREA', 3, target=Vector((0, 8.5, 4)))
    stone = mat('castle_stone', '#7a7f88', 0.6)
    plane('balcony', 20, 14, (0, 4, 0), mat('bal_floor', '#8a8f98', 0.5))
    for i in range(-4, 5):
        box(f'parapet{i}', (1.6, 1.0, 1.8 if i % 2 else 2.6), (i * 2.0, 10.5, 1.0), stone, 0.12)
    for x in (-14, 14):
        cyl(f'tower{x}', 3.2, 30, (x, 18, 6), stone, verts=12)
        bpy_cone = b.bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=4, depth=8, location=(x, 18, 25))
        b.bpy.context.active_object.data.materials.append(mat('roof', '#1f5a2a', 0.5))
        bn = plane(f'tban{x}', 2.4, 8, (x, 14.7, 12), mat('banner_green', '#1f6a2c', 0.8), rad(90, 0, 0))
        w = bn.modifiers.new('w', 'WAVE')
        w.height, w.width, w.speed = 0.25, 2.0, 0.05
    snowm = mat('snowpeak', '#eef3fa', 0.6)
    random.seed(3)
    for i in range(14):
        x = random.uniform(-220, 220)
        y = random.uniform(260, 420)
        h = random.uniform(30, 75)
        b.bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=h * 0.7, depth=h, location=(x, y, h / 2 - 8))
        b.bpy.context.active_object.data.materials.append(snowm)
    # the second Earth looming in a cracked sky
    e = earth('sky_earth', 70, (60, 520, 150), 4.0)
    key(e, 'location', 1, Vector((60, 520, 150)))
    key(e, 'location', N, Vector((52, 510, 150)))
    crack, cem = glow('crack', '#6dff8a', 14)
    random.seed(7)
    x, z = -40, 220
    for i in range(14):
        nx, nz = x + random.uniform(4, 16), z + random.uniform(-14, 10)
        ln = math.hypot(nx - x, nz - z)
        ang = math.degrees(math.atan2(nz - z, nx - x))
        box(f'crack{i}', (ln, 0.8, 1.2), ((x + nx) / 2, 480, (z + nz) / 2), crack, 0.0, rot=rad(0, -ang, 0))
        x, z = nx, nz
    light('crack_glow', (20, 440, 200), '#6dff8a', 80000, size=40)
    d = b.doom((0, 8.5, 0), rot_z=0, eye_strength=20)
    d.idle(1, N, 1.0, 2)
    d.pose(1, head=(6, 0, 0), arm_l=(0, 0, -6), arm_r=(0, 0, 6))
    b.snow((90, 90), 40, 2500, N, size=0.09, fall=(0, 0, -0.9))
    cam, tgt = camera((0.6, 2.0, 5.0), (0, 8.5, 4.9), lens=30, fstop=3.0, focus=d.head)
    cam_move(cam, tgt, 1, N, (0.6, 2.0, 5.0), (1.5, -11, 3.5), (0, 8.5, 4.9), (2, 40, 20))
    b.handheld(cam, 0.02)


def _earths(N, gap0, gap1, contact=None):
    b.sky('#000002', '#020408', stars=1.6)
    b.sun((60, 0, -35), '#fff1dc', 4.5, 0.6)
    e1 = earth('earth_a', 6, (-gap0, 0, 0), 1.0)
    e2 = earth('earth_b', 6, (gap0, 0, 0), 7.0)
    key(e1, 'location', 1, Vector((-gap0, 0, 0.4)))
    key(e1, 'location', N, Vector((-gap1, 0, 0)))
    key(e2, 'location', 1, Vector((gap0, 0, -0.4)))
    key(e2, 'location', N, Vector((gap1, 0, 0)))
    key(e1, 'rotation_euler', 1, Vector(rad(10, 0, 0)))
    key(e1, 'rotation_euler', N, Vector(rad(10, 0, 40)))
    key(e2, 'rotation_euler', 1, Vector(rad(-12, 0, 0)))
    key(e2, 'rotation_euler', N, Vector(rad(-12, 0, -35)))
    return e1, e2


def _shards(name, f0, N, n=70, color='#ffcf7a', speed=0.5, size=0.5, seed=1):
    random.seed(seed)
    gm, _ = glow(name, color, 18)
    rock = mat(name + '_rock', '#5a4a3a', 0.8)
    for i in range(n):
        o = box(f'{name}{i}', (size * random.uniform(0.4, 1.2),) * 3, (0, 0, 0), gm if i % 3 == 0 else rock, 0.03)
        d = Vector((random.uniform(-1, 1), random.uniform(-0.6, 0.4), random.uniform(-1, 1))).normalized()
        key(o, 'scale', 1, Vector((0, 0, 0)), 'CONSTANT')
        key(o, 'scale', f0, Vector((1, 1, 1)), 'CONSTANT')
        key(o, 'location', f0, d * 1.0, 'LINEAR')
        key(o, 'location', N, d * (2 + speed * (N - f0) * random.uniform(0.4, 1.0)), 'LINEAR')
        key(o, 'rotation_euler', f0, Vector((0, 0, 0)), 'LINEAR')
        key(o, 'rotation_euler', N, Vector((random.uniform(-6, 6),) * 3), 'LINEAR')


def earths_collide(N):
    e1, e2 = _earths(N, 9.5, 5.6)
    fc = _t(N, 0.62)
    core, cem = glow('impact', '#ffe9b0', 0)
    c = ball('impact', 1.0, (0, 0, 0), core, 3, smooth=True)
    key(c, 'scale', 1, Vector((0.01,) * 3))
    key(c, 'scale', fc, Vector((0.3,) * 3))
    key(c, 'scale', N, Vector((2.6, 2.0, 2.6)))
    keyval(cem.inputs['Strength'], fc - 2, 0)
    keyval(cem.inputs['Strength'], N, 60)
    lt = light('impact_l', (0, -3, 0), '#ffb860', 0, size=1)
    lt.data.keyframe_insert('energy', frame=fc)
    lt.data.energy = 60000
    lt.data.keyframe_insert('energy', frame=N)
    _shards('shard', fc, N, 60, speed=0.25)
    cam, tgt = camera((5, -62, 8), (0, 0, 0), lens=45, fstop=0)
    cam_move(cam, tgt, 1, N, (5, -62, 8), (2, -50, 4))
    b.handheld(cam, 0.05)
    b.shake(cam, fc, 0.25, 12)


def earths_explode(N):
    e1, e2 = _earths(N, 5.6, 5.2)
    fb = _t(N, 0.22)
    core, cem = glow('blast', '#ffffff', 0)
    c = ball('blast', 1.0, (0, 0, 0), core, 3, smooth=True)
    key(c, 'scale', 1, Vector((2.4, 2, 2.4)))
    key(c, 'scale', fb, Vector((3,) * 3))
    key(c, 'scale', fb + 6, Vector((14,) * 3))
    key(c, 'scale', fb + 16, Vector((0.01,) * 3))
    keyval(cem.inputs['Strength'], 1, 25)
    keyval(cem.inputs['Strength'], fb, 90)
    keyval(cem.inputs['Strength'], fb + 10, 5)
    keyval(cem.inputs['Strength'], N, 0)
    ring_m, rem = glow('ring', '#ffd27a', 40)
    r = b.torus('shock', 1, 0.05, (0, 0, 0), ring_m, rad(80, 0, 0))
    key(r, 'scale', 1, Vector((0.01,) * 3))
    key(r, 'scale', fb, Vector((1,) * 3))
    key(r, 'scale', N, Vector((60, 60, 10)))
    for o in (e1, e2):
        key(o, 'scale', fb, Vector((1,) * 3))
        key(o, 'scale', min(N, fb + 10), Vector((0.0,) * 3))
    _shards('debris', fb, N, 120, '#ffb060', speed=0.9, size=0.7, seed=4)
    lt = light('blast_l', (0, -6, 0), '#ffffff', 20000, size=2)
    lt.data.keyframe_insert('energy', frame=1)
    lt.data.energy = 200000
    lt.data.keyframe_insert('energy', frame=fb + 2)
    lt.data.energy = 5000
    lt.data.keyframe_insert('energy', frame=N)
    cam, tgt = camera((2, -50, 4), (0, 0, 0), lens=45, fstop=0)
    key(cam, 'location', N, Vector((1.0, -80, 2.0)))
    b.shake(cam, fb, 0.6, 16)


def nyc_rift(N):
    b.sky('#060816', '#3a3a78', stars=0.3, strength=1.2, volume=0.012, vol_color='#9aa3d8', anis=0.4, vol_box=(60, 300, 90), vol_center=(0, 100, 45))
    plane('street', 30, 400, (0, 60, 0), mat('asphalt', '#1c1d22', 0.35))
    for sx in (-1, 1):
        plane(f'walk{sx}', 6, 400, (sx * 12, 60, 0.15), mat('walk', '#3a3c44', 0.5))
    winm = b.bpy.data.materials.new('windows')
    winm.use_nodes = True
    nt = winm.node_tree
    p = nt.nodes['Principled BSDF']
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = b.hexc('#ffcf7a')
    br.inputs['Color2'].default_value = b.hexc('#1a1d2a')
    br.inputs['Mortar'].default_value = b.hexc('#3a3f52')
    br.inputs['Mortar Size'].default_value = 0.12
    br.offset = 0.0
    br.inputs['Brick Width'].default_value = 0.9
    br.inputs['Row Height'].default_value = 1.2
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sxyz = nt.nodes.new('ShaderNodeSeparateXYZ')
    cxyz = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(tc.outputs['Object'], sxyz.inputs[0])
    nt.links.new(sxyz.outputs['Y'], cxyz.inputs['X'])          # street-facing walls are the +-X faces: windows on (y, z)
    nt.links.new(sxyz.outputs['Z'], cxyz.inputs['Y'])
    nt.links.new(cxyz.outputs[0], br.inputs['Vector'])
    br.inputs['Scale'].default_value = 0.32
    nt.links.new(br.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(br.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 1.4
    random.seed(11)
    for sx in (-1, 1):
        y = -10
        while y < 250:
            w = random.uniform(10, 18)
            h = random.uniform(25, 90)
            box(f'bld{sx}{int(y)}', (14, w, h), (sx * 23, y + w / 2, h / 2), winm, 0.05)
            y += w + random.uniform(1, 4)
    carm = mat('car', '#9a1f1f', 0.25, 0.6, coat=1)
    hl, _ = glow('headlight', '#fff3d0', 30)
    for i, (x, y0, y1) in enumerate(((-4, 120, 10), (4, 20, 140))):
        cr = box(f'car{i}', (3, 6, 2), (x, y0, 1.1), carm, 0.25)
        for sx in (-1, 1):
            box(f'hl{i}{sx}', (0.6, 0.2, 0.4), (sx * 1.0, -3.05 if y1 < y0 else 3.05, 0.2), hl, 0, cr)
        key(cr, 'location', 1, Vector((x, y0, 1.1)), 'LINEAR')
        key(cr, 'location', N, Vector((x, y0 + (y1 - y0) * 0.35, 1.1)), 'LINEAR')
    # the rift
    rim, rem = glow('rift', '#d9b8ff', 22)
    core, _ = glow('rift_core', '#ffffff', 40)
    random.seed(5)
    pts = [(0, 0)]
    for i in range(16):
        pts.append((pts[-1][0] + random.uniform(-7, 7), pts[-1][1] + random.uniform(4, 7)))
    for i in range(len(pts) - 1):
        (x0, z0), (x1, z1) = pts[i], pts[i + 1]
        ln = math.hypot(x1 - x0, z1 - z0)
        ang = math.degrees(math.atan2(z1 - z0, x1 - x0))
        wdt = 6.0 - abs(i - 8) * 0.55
        box(f'rift{i}', (ln + 0.6, 0.5, wdt), ((x0 + x1) / 2 - 6, 140, (z0 + z1) / 2 + 40), rim, 0, rot=rad(0, -ang, 0))
        box(f'riftc{i}', (ln + 0.4, 0.4, wdt * 0.3), ((x0 + x1) / 2 - 6, 139.6, (z0 + z1) / 2 + 40), core, 0, rot=rad(0, -ang, 0))
    keyval(rem.inputs['Strength'], 1, 14)
    keyval(rem.inputs['Strength'], N, 30)
    earth('rift_earth', 30, (-10, 260, 70), 9.0)
    light('rift_l', (-6, 120, 60), '#c9a8ff', 900000, size=20)
    light('street_l', (0, -4, 9), '#ffd9a8', 900, 'AREA', 6, target=Vector((0, 1, 3)))
    cl = b.clea((-1.4, 0.4, 0), rot_z=-15, face='worried', face_b='shock')
    st = b.strange((1.5, 1.0, 0), rot_z=10, face='stern', face_b='worried')
    cl.pose(1, arm_r=(-20, 0, 5), head=(0, 0, 0))
    cl.pose(_t(N, 0.25), arm_r=(-160, 0, -10), head=(-25, 0, -8))
    st.pose(1, head=(0, 0, -20))
    st.pose(_t(N, 0.45), head=(-30, 0, 5))
    st.face_to(_t(N, 0.4), 0)
    st.face_to(_t(N, 0.5), 1)
    cl.face_to(_t(N, 0.6), 0)
    cl.face_to(_t(N, 0.7), 1)
    cl.idle(1, N, 1, 1)
    st.idle(1, N, 1, 2)
    cam, tgt = camera((0.5, -10, 2.2), (0, 0, 4.5), lens=28, fstop=2.8, focus=st.head)
    cam_move(cam, tgt, 1, N, (0.5, -10, 2.2), (0.2, -12, 1.6), (0, 0, 4.5), (-4, 140, 52))
    b.handheld(cam, 0.03)


EMO = {}


def heroes_argue(N):
    b.sky('#4f7fc8', '#f2dcc0', strength=1.0, volume=0.002, vol_color='#e8dccb', anis=0.6, vol_box=(160, 160, 40), vol_center=(0, 30, 20))
    b.sun((50, 0, -30), '#ffe0b8', 3.0, 2)
    light('fill_h', (0, -12, 8), '#c8d8ff', 1200, 'AREA', 10, target=Vector((0, 0, 3)))
    plane('plaza', 200, 200, (0, 0, 0), mat('plaza', '#6a645a', 0.6))
    rub = mat('rubble', '#8f877b', 0.7)
    random.seed(2)
    for i in range(40):
        x, y = random.uniform(-40, 40), random.uniform(6, 60)
        if abs(x) < 8 and y < 14:
            continue
        s = random.uniform(0.6, 3)
        box(f'rub{i}', (s, s * random.uniform(0.6, 1.4), s * random.uniform(0.4, 1)), (x, y, s * 0.3), rub, 0.1,
            rot=rad(random.uniform(-15, 15), random.uniform(-15, 15), random.uniform(0, 90)))
    for i in range(6):
        cyl(f'col{i}', 1.2, random.uniform(6, 16), ((-1) ** i * (14 + i * 3), 22 + i * 6, 4), mat('colm', '#cfc7b8', 0.5), verts=16)
    pm, pem = glow('portal', '#56c8ff', 16)
    dm = mat('portal_disc', '#0b2a4a', 0.1, emit='#2a8cff', strength=4, alpha=0.85)
    for i, (x, y) in enumerate(((-14, 30), (10, 40), (26, 24))):
        t = b.torus(f'portal{i}', 4.5, 0.35, (x, y, 7), pm, rad(90, 0, 0))
        cyl(f'pdisc{i}', 4.4, 0.1, (x, y, 7), dm, rad(90, 0, 0), 48)
        key(t, 'rotation_euler', 1, Vector(rad(90, 0, 0)), 'LINEAR')
        key(t, 'rotation_euler', N, Vector(rad(90, 40, 0)), 'LINEAR')
        light(f'pl{i}', (x, y - 2, 7), '#56c8ff', 6000, size=3)
    team_a = [b.hero('h_star', (-2.3, 0.4, 0), -40, '#2a4c9c', '#b8212b', 'short', '#d8b25a', 'shout', 'angry'),
              b.hero('h_iron', (-3.6, 2.4, 0), -35, '#a3191d', '#d6a432', 'short', '#2a1d17', 'angry', 'shout'),
              b.hero('h_widow', (-4.0, -1.0, 0), -45, '#1a1a1e', '#2b2b30', 'long', '#a6311b', 'stern', 'angry')]
    team_b = [b.hero('h_thunder', (2.3, 0.6, 0), 40, '#3b3f47', '#2a2c31', 'long', '#e2c06a', 'shout', 'angry', cape='#a01e22'),
              b.hero('h_panther', (3.7, 2.6, 0), 35, '#121214', '#6b4fb3', 'short', '#121214', 'angry', 'shout'),
              b.hero('h_green', (4.0, -0.8, 0), 45, '#5a2a7a', '#3a1a52', 'short', '#1a1a1a', 'angry', 'shout')]
    for i, h in enumerate(team_a + team_b):
        sx = -1 if h in team_a else 1
        ph = i * 5
        for f in range(1 + ph % 8, N, 16):
            up = ((f // 16) + i) % 2 == 0
            h.pose(f, arm_l=(-95 if up else -20, 0, 10 if up else 0), arm_r=(-30 if up else -110, 0, -10),
                   chest=(8 if up else -4, 0, 0), head=(6 if up else -8, 0, 0))
            h.face_to(f, 1 if up else 0)
        h.idle(1, N, 1.3, i)
    for i, (who, txt) in enumerate(((team_a[0], 'anger'), (team_b[0], 'anger'), (team_b[1], 'excl'), (team_a[1], 'excl'))):
        bb = b.bubble(f'bub{i}', TEX / f'bubble_{txt}.png', (0, -0.2, 6.6), who.root, 1.8)
        bb.parent = None
        bb.location = who.root.location + Vector((0, -0.4, 7.0))
        key(bb, 'scale', 1, Vector((0, 0, 0)))
        key(bb, 'scale', _t(N, 0.15 + i * 0.12), Vector((0, 0, 0)))
        key(bb, 'scale', _t(N, 0.15 + i * 0.12) + 4, Vector((1.15, 1.15, 1.15)))
        key(bb, 'scale', _t(N, 0.15 + i * 0.12) + 7, Vector((1, 1, 1)))
    cam, tgt = camera((-2, -18, 5.5), (0, 0.5, 3.6), lens=34, fstop=3.2)
    cam_move(cam, tgt, 1, N, (-4.0, -15.5, 5.8), (3.0, -16.0, 5.0))
    b.handheld(cam, 0.03)


def hall_map(N):
    b.sky('#05070a', '#0d1116', volume=0.025, vol_color='#c8d0d8', anis=0.5, vol_box=(60, 60, 40), vol_center=(0, 10, 20))
    castle_hall(30)
    tbl = cyl('table', 3.2, 2.4, (0, -1.2, 1.2), mat('table_stone', '#3a3d44', 0.4, 0.2), verts=40)
    cyl('table_top', 3.4, 0.2, (0, -1.2, 2.45), mat('table_top', '#1a1c20', 0.2, 0.8), verts=40)
    holo, hem = glow('holo_core', '#6dffb0', 8)
    core = ball('holo_core', 0.3, (0, -1.2, 3.4), holo, 2, smooth=True)
    light('holo_l', (0, -1.2, 3.6), '#6dffb0', 1500, size=1)
    d = b.doom((0, 2.6, 0), rot_z=0, eye_strength=20)
    fr = _t(N, 0.45)
    fc = _t(N, 0.7)
    d.pose(1, arm_r=(-10, 0, 0), arm_l=(-10, 0, 0), head=(18, 0, 0))
    d.pose(fr, arm_r=(-110, 0, -10), head=(8, 0, 0))
    d.pose(fc, arm_r=(-125, 0, -10), head=(0, 0, 0))
    d.idle(1, N, 0.8, 4)
    random.seed(9)
    cols = ['#1f7bff', '#16e04a', '#ffb000', '#ff3a2a', '#9a3aff', '#00e0c8', '#ff4fd0', '#7dff00']
    for i in range(8):
        m = mat(f'world{i}', cols[i], 0.3, emit=cols[i], strength=1.6)
        w = ball(f'world{i}', 0.17, (0, 0, 0), m, 2, smooth=True)
        r0, a0, z0 = random.uniform(0.7, 1.9), random.uniform(0, 6.28), random.uniform(-0.35, 0.45)
        ang1 = i / 8 * 6.28
        for f in range(1, N + 1, 3):
            t = (f - 1) / max(1, N - 1)
            a = a0 + t * 3.0
            if f < fc:
                pos = Vector((r0 * math.cos(a), -1.2 + r0 * math.sin(a), 3.4 + z0 * math.cos(a * 2)))
            else:
                u = min(1, (f - fc) / 10)
                p0 = Vector((r0 * math.cos(a), -1.2 + r0 * math.sin(a), 3.4 + z0 * math.cos(a * 2)))
                p1 = Vector((1.5 * math.cos(ang1 + t * 2), -1.2 + 1.5 * math.sin(ang1 + t * 2), 3.4))
                pos = p0.lerp(p1, u * u * (3 - 2 * u))
            key(w, 'location', f, pos, 'LINEAR')
    keyval(hem.inputs['Strength'], fc, 8)
    keyval(hem.inputs['Strength'], fc + 4, 40)
    keyval(hem.inputs['Strength'], N, 18)
    light('key', (-6, -8, 9), '#ffd2a0', 1200, 'AREA', 3, target=Vector((0, 2.6, 4)))
    light('rim', (5, 8, 8), '#4dff6e', 900, 'AREA', 3, target=Vector((0, 2.6, 4)))
    cam, tgt = camera((0.8, -11.5, 5.2), (0, 0.5, 4.2), lens=32, fstop=4.0, focus=core)
    cam_move(cam, tgt, 1, N, (0.8, -11.5, 5.2), (0.3, -8.2, 5.0))
    b.handheld(cam, 0.015)


def _battleworld(r=30):
    m = b.bpy.data.materials.new('patchwork')
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    v = nt.nodes.new('ShaderNodeTexVoronoi')
    v.inputs['Scale'].default_value = 9.0
    ve = nt.nodes.new('ShaderNodeTexVoronoi')
    ve.feature = 'DISTANCE_TO_EDGE'
    ve.inputs['Scale'].default_value = 9.0
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.interpolation = 'CONSTANT'
    cols = ['#3f7d3a', '#c9b06a', '#e9eef2', '#2a5fa8', '#7a3a2a', '#5a8a4a', '#b8762a', '#3a3a48']
    els = ramp.color_ramp.elements
    els[0].color = b.hexc(cols[0])
    els[1].position = 0.99
    els[1].color = b.hexc(cols[-1])
    for i, c in enumerate(cols[1:-1]):
        e = els.new((i + 1) / len(cols))
        e.color = b.hexc(c)
    nt.links.new(v.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    seam = nt.nodes.new('ShaderNodeMapRange')
    seam.inputs['From Min'].default_value = 0.0
    seam.inputs['From Max'].default_value = 0.025
    seam.inputs['To Min'].default_value = 7.0
    seam.inputs['To Max'].default_value = 0.0
    seam.clamp = True
    nt.links.new(ve.outputs['Distance'], seam.inputs['Value'])
    p.inputs['Emission Color'].default_value = b.hexc('#59ff7a')
    nt.links.new(seam.outputs['Result'], p.inputs['Emission Strength'])
    p.inputs['Roughness'].default_value = 0.7
    pl = ball('battleworld', r, (0, 0, 0), m, 5)
    return pl


def battleworld(N, wide=False):
    b.sky('#010204', '#04060c', stars=1.4)
    b.sun((40, 0, 150), '#fff1dc', 3.5, 1)
    pl = _battleworld(30)
    key(pl, 'rotation_euler', 1, Vector(rad(15, 0, 0)), 'LINEAR')
    key(pl, 'rotation_euler', N, Vector(rad(15, 0, 25)), 'LINEAR')
    atm = ball('bw_atm', 31.2, (0, 0, 0), mat('bw_atm', '#6dff8a', 0.3, emit='#3aff6a', strength=0.3, alpha=0.06), 4)
    d = b.doom((0, 0, 33), rot_z=0, eye_strength=26)
    d.pose(1, arm_l=(-20, 0, -40), arm_r=(-20, 0, 40), leg_l=(5, 0, 0), leg_r=(-5, 0, 0), head=(10, 0, 0))
    d.pose(N, arm_l=(-35, 0, -70), arm_r=(-35, 0, 70), head=(0, 0, 0))
    key(d.root, 'location', 1, Vector((0, 0, 33)))
    key(d.root, 'location', N, Vector((0, 0, 33.8)))
    aura, aem = glow('aura', '#59ff7a', 3)
    light('doom_aura', (0, -3, 36), '#59ff7a', 1200, size=2)
    light('doom_key', (-6, -8, 40), '#ffe2c0', 4000, 'AREA', 4, target=Vector((0, 0, 36)))
    if wide:
        cam, tgt = camera((10, -95, 30), (0, 0, 8), lens=40, fstop=0)
        cam_move(cam, tgt, 1, N, (10, -95, 30), (4, -92, 26))
    else:
        cam, tgt = camera((2.5, -9, 33), (0, 0, 35.5), lens=30, fstop=0)
        cam_move(cam, tgt, 1, N, (2.5, -9, 33), (14, -70, 48), (0, 0, 35.5), (0, 0, 20))
    b.handheld(cam, 0.03)


def battleworld_reveal(N):
    b.sky('#010204', '#04060c', stars=1.4)
    b.sun((40, 0, 150), '#fff1dc', 3.5, 1)
    pl = _battleworld(30)
    d = b.doom((0, -2, 33), rot_z=180, eye_strength=20)
    d.pose(1, arm_l=(0, 0, -15), arm_r=(0, 0, 15), head=(25, 0, 0))
    d.idle(1, N, 0.8, 6)
    light('rim', (0, 8, 40), '#59ff7a', 6000, 'AREA', 4, target=Vector((0, -2, 36)))
    cam, tgt = camera((2.5, -15, 38.5), (0, -2, 36.5), lens=35, fstop=2.8, focus=d.head)
    cam_move(cam, tgt, 1, N, (2.5, -15, 38.5), (8, -21, 47), (0, -2, 36.5), (0, 8, 26))
    b.handheld(cam, 0.02)


def card_secretwars(N):
    battleworld(N, wide=True)


def sentinel(N):
    b.sky('#060816', '#3a4878', stars=0.3, strength=1.3, volume=0.009, vol_color='#b8c0dd', anis=0.7, vol_box=(120, 120, 70), vol_center=(0, 30, 35))
    plane('lawn', 300, 300, (0, 0, 0), mat('lawn', '#1d2a1e', 0.8))
    wall = mat('mansion', '#6a5e54', 0.7)
    random.seed(21)
    for i in range(-5, 6):
        h = random.uniform(3, 16) if i % 3 else random.uniform(1, 5)
        box(f'wall{i}', (4.2, 1.6, h), (i * 4.4, 18, h / 2), wall, 0.12)
        if random.random() < 0.6:
            box(f'win{i}', (1.6, 0.3, 2.4), (i * 4.4, 17.1, min(h - 1.6, 6)), glow(f'fire{i}', '#ff8a3a', 4)[0], 0)
    for i in range(30):
        s = random.uniform(0.6, 2.4)
        box(f'deb{i}', (s, s, s * 0.6), (random.uniform(-22, 22), random.uniform(6, 16), s * 0.3), wall, 0.1,
            rot=rad(random.uniform(-20, 20), random.uniform(-20, 20), random.uniform(0, 90)))
    se = b.sentinel((0, 32, -24), rot_z=0, scale=5.0)
    fu = _t(N, 0.55)
    key(se.root, 'location', 1, Vector((0, 32, -26)))
    key(se.root, 'location', fu, Vector((0, 32, -2)))
    key(se.root, 'location', N, Vector((0, 31, 0)))
    se.pose(1, head=(20, 0, 0), arm_l=(0, 0, -10), arm_r=(0, 0, 10))
    se.pose(fu, head=(-5, 0, 0))
    se.pose(N, head=(10, 0, 8), arm_r=(-40, 0, 10))
    keyval(se.eyes.inputs['Strength'], 1, 0)
    keyval(se.eyes.inputs['Strength'], _t(N, 0.3), 0)
    keyval(se.eyes.inputs['Strength'], _t(N, 0.3) + 3, 80)
    keyval(se.eyes.inputs['Strength'], N, 40)
    sp = light('search', (0, -1.0, 0), '#ff4a4a', 0, 'SPOT', 0.2, spot=18)
    sp.parent = se.neck
    sp.location = (0, -1.0, 0.7)
    sp.rotation_euler = rad(80, 0, 0)
    sp.data.energy = 0
    sp.data.keyframe_insert('energy', frame=_t(N, 0.3))
    sp.data.energy = 6e5
    sp.data.keyframe_insert('energy', frame=_t(N, 0.3) + 3)
    light('moon', (-40, -20, 60), '#8fa8ff', 2.5e5, size=10)
    light('sent_rim', (10, 50, 30), '#b08aff', 4e5, size=8)
    light('fire_glow', (0, 14, 3), '#ff8a3a', 2e4, size=6)
    cam, tgt = camera((2, -14, 1.6), (0, 18, 6), lens=24, fstop=0)
    cam_move(cam, tgt, 1, N, (2, -14, 1.6), (1, -18, 1.2), (0, 18, 6), (0, 30, 30))
    b.handheld(cam, 0.04)
    b.shake(cam, _t(N, 0.2), 0.15, 8)
    b.shake(cam, fu, 0.3, 12)


def franklin(N):
    b.sky('#020203', '#050608', volume=0.05, vol_color='#9fb0a8', anis=0.6, vol_box=(12, 40, 16), vol_center=(0, 12, 8))
    stone_floor(80, '#1c1d21')
    wall = mat('corr', '#2a2b31', 0.7)
    for sx in (-1, 1):
        box(f'cwall{sx}', (1, 60, 14), (sx * 5, 20, 7), wall, 0.1)
    box('door_l', (3.5, 1, 12), (-3.2, 22, 6), wall, 0.1)
    box('door_r', (3.5, 1, 12), (3.2, 22, 6), wall, 0.1)
    box('door_t', (10, 1, 4), (0, 22, 12), wall, 0.1)
    light('door_back', (0, 30, 5), '#59ff7a', 12000, 'AREA', 4, rot=(90, 0, 0))
    fk = b.franklin((-1.1, 0, 0), rot_z=10, face='worried', face_b='shock')
    fk.pose(1, arm_l=(-10, 0, 0), arm_r=(-10, 0, 0), head=(0, 0, 0))
    fk.pose(_t(N, 0.55), head=(0, 0, 160 if False else 0))
    fk.face_to(_t(N, 0.5), 0)
    fk.face_to(_t(N, 0.58), 1)
    fk.pose(_t(N, 0.6), arm_l=(-40, 0, -20), arm_r=(-40, 0, 20), chest=(-6, 0, 0))
    fk.idle(1, N, 1.4, 3)
    d = b.doom((0, 26, 0), rot_z=0, eye_strength=30)
    d.walk(1, N, (1.6, 20, 0), (1.4, 9, 0), step=14)
    d.pose(_t(N, 0.6), arm_r=(-70, 0, -10))
    d.pose(N, arm_r=(-85, 0, -12))
    light('kid_key', (-2.5, -4, 6), '#a8c4ff', 160, 'AREA', 2, target=Vector((0, 0, 2)))
    light('doom_rim2', (4, 14, 9), '#59ff7a', 1500, 'AREA', 3, target=Vector((1.4, 10, 3)))
    light('kid_warm', (2.5, -4, 4), '#ffcf9a', 120, 'AREA', 2, target=Vector((-1.1, 0, 2)))
    cam, tgt = camera((0.6, -7.5, 2.0), (0, 2, 3.4), lens=35, fstop=2.2, focus=fk.head)
    cam_move(cam, tgt, 1, N, (0.6, -7.5, 2.0), (0.3, -5.8, 2.1))
    b.handheld(cam, 0.012)


SCENES = dict(mask_close=mask_close, doom_turn=doom_turn, balcony=balcony, earths_collide=earths_collide, nyc_rift=nyc_rift,
              earths_explode=earths_explode, heroes_argue=heroes_argue, hall_map=hall_map, battleworld_reveal=battleworld_reveal,
              battleworld=battleworld, card_secretwars=card_secretwars, mask_red=mask_red, sentinel=sentinel, franklin=franklin,
              mask_split=mask_split, end_card=mask_split)
