"""Blocky engine kit for Blender 5.x (Eevee). Imported by render_shot.py inside Blender.

The look is the saved 'lightsaber at 18' reel: R6-style toy people (cube head with a drawn face, box torso,
box limbs), soft bevels, warm key light, glowing emissive props, fog with light shafts, shallow depth of field.
Bloom, grade and grain are added later in post (kit/post.py) so every engine shares one finish.

Units: 1 = one stud. A grown-up is about 5.2 tall (legs 2, torso 2, head 1.2).
"""
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector, Euler

KIT = Path(__file__).resolve().parent
TEX = KIT / 'tex'
SCN = None
_mats = {}


# ------------------------------------------------------------------ scene + render
def reset(frames, res=(1080, 1920), samples=32, fps=24):
    global SCN, _mats
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats = {}
    SCN = bpy.context.scene
    s = SCN
    s.render.engine = 'BLENDER_EEVEE'
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.fps = fps
    s.frame_start, s.frame_end = 1, frames
    e = s.eevee
    e.taa_render_samples = samples
    e.use_raytracing = True
    try:
        e.ray_tracing_options.resolution_scale = '2'
        e.ray_tracing_options.use_denoise = True
    except Exception:
        pass
    e.use_shadows = True
    e.shadow_ray_count = 2
    e.shadow_step_count = 6
    e.use_volumetric_shadows = True
    e.volumetric_tile_size = '8'
    e.volumetric_samples = 64
    e.volumetric_end = 220
    e.use_fast_gi = True
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.35
    try:
        s.view_settings.view_transform = 'AgX'
        s.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        try:
            s.view_settings.look = 'Medium High Contrast'
        except Exception:
            pass
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.compression = 15
    w = bpy.data.worlds.new('World')
    s.world = w
    return s


def output(path):
    SCN.render.filepath = str(Path(path)) + chr(92)


# ------------------------------------------------------------------ materials
def hexc(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x ** 2.2 for x in c) + (a,)


def mat(name, color='#cccccc', rough=0.55, metal=0.0, emit=None, strength=0.0, alpha=1.0, coat=0.0):
    key = (name, color, rough, metal, emit, strength, alpha)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = hexc(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if coat:
        p.inputs['Coat Weight'].default_value = coat
    if emit:
        p.inputs['Emission Color'].default_value = hexc(emit)
        p.inputs['Emission Strength'].default_value = strength
    if alpha < 1:
        p.inputs['Alpha'].default_value = alpha
    _mats[key] = m
    return m


def glow(name, color, strength=12.0):
    """Pure emission (sabers, eyes, portals). Strength is keyframable via the returned node."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = hexc(color)
    em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], o.inputs['Surface'])
    return m, em


def tex_mat(name, image_path, emit_strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(str(image_path), check_existing=True)
    t.interpolation = 'Cubic'
    nt.links.new(t.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(t.outputs['Alpha'], p.inputs['Alpha'])
    p.inputs['Roughness'].default_value = 0.6
    if emit_strength:
        nt.links.new(t.outputs['Color'], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = emit_strength
    return m


def face_mat(name, a, b=None):
    """Face decal; with b, a 'Factor' socket on the returned mix node swaps a->b when keyed 0->1."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value = 0.7
    ta = nt.nodes.new('ShaderNodeTexImage')
    ta.image = bpy.data.images.load(str(TEX / f'face_{a}.png'), check_existing=True)
    mix = None
    if b:
        tb = nt.nodes.new('ShaderNodeTexImage')
        tb.image = bpy.data.images.load(str(TEX / f'face_{b}.png'), check_existing=True)
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mixa = nt.nodes.new('ShaderNodeMix')
        mixa.data_type = 'FLOAT'
        nt.links.new(ta.outputs['Color'], mix.inputs['A'])
        nt.links.new(tb.outputs['Color'], mix.inputs['B'])
        nt.links.new(ta.outputs['Alpha'], mixa.inputs['A'])
        nt.links.new(tb.outputs['Alpha'], mixa.inputs['B'])
        mix.inputs['Factor'].default_value = 0
        mixa.inputs['Factor'].default_value = 0
        mix = (mix, mixa)
        nt.links.new(mix[0].outputs['Result'], p.inputs['Base Color'])
        nt.links.new(mix[1].outputs['Result'], p.inputs['Alpha'])
    else:
        nt.links.new(ta.outputs['Color'], p.inputs['Base Color'])
        nt.links.new(ta.outputs['Alpha'], p.inputs['Alpha'])
    return m, mix


# ------------------------------------------------------------------ primitives
def _link(o, parent=None):
    SCN.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    o.location = loc
    return _link(o, parent)


def box(name, size, loc=(0, 0, 0), m=None, bevel=0.08, parent=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new('bev', 'BEVEL')
        b.width = bevel
        b.segments = 3
        b.limit_method = 'ANGLE'
    if m:
        o.data.materials.append(m)
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


def ball(name, r, loc=(0, 0, 0), m=None, sub=3, smooth=False, parent=None):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    if smooth:
        bpy.ops.object.shade_smooth()
    if m:
        o.data.materials.append(m)
    o.parent = parent
    o.location = loc
    return o


def cyl(name, r, h, loc=(0, 0, 0), m=None, rot=(0, 0, 0), verts=24, parent=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    if m:
        o.data.materials.append(m)
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


def plane(name, w, h, loc=(0, 0, 0), m=None, rot=(0, 0, 0), parent=None):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.scale = (w, h, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if m:
        o.data.materials.append(m)
    o.parent = parent
    o.location = loc
    o.rotation_euler = rot
    return o


def torus(name, R, r, loc=(0, 0, 0), m=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot,
                                     major_segments=64, minor_segments=16)
    o = bpy.context.active_object
    o.name = name
    bpy.ops.object.shade_smooth()
    if m:
        o.data.materials.append(m)
    return o


# ------------------------------------------------------------------ animation helpers
def key(o, path, f, v, interp='BEZIER'):
    setattr(o, path, v) if not isinstance(path, tuple) else None
    if isinstance(path, tuple):
        attr, idx = path
        getattr(o, attr)[idx] = v
        o.keyframe_insert(attr, index=idx, frame=f)
    else:
        o.keyframe_insert(path, frame=f)
    ad = o.animation_data
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for kp in fc.keyframe_points:
                if kp.co[0] == f:
                    kp.interpolation = interp
                    kp.easing = 'AUTO'


def _fcurves(action):
    try:
        return list(action.fcurves)
    except Exception:
        out = []
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    out += list(cb.fcurves)
        return out


def keyval(sock, f, v):
    sock.default_value = v
    sock.keyframe_insert('default_value', frame=f)


def noise(o, path='location', strength=0.02, scale=18.0, seed=0):
    """Hand-held / idle wobble on an already keyed (or static) property."""
    if not (o.animation_data and o.animation_data.action):
        o.keyframe_insert(path, frame=1)
    for fc in _fcurves(o.animation_data.action):
        if fc.data_path == path:
            m = fc.modifiers.new('NOISE')
            m.strength = strength
            m.scale = scale
            m.phase = seed + fc.array_index * 7.3


def rad(*d):
    return tuple(math.radians(x) for x in d)


# ------------------------------------------------------------------ people
SKIN = '#f2c39a'


class Person:
    """R6 toy figure. Pivots: root (feet), hips, chest, neck, shoulders, legs. Face decal on the head front (-Y)."""

    def __init__(self, name, loc=(0, 0, 0), rot_z=0, shirt='#2b2f3a', pants='#1e1f24', skin=SKIN, hair=None,
                 hair_color='#2a1d17', face='neutral', face_b=None, scale=1.0, kid=False, shoes='#141414'):
        self.name = name
        self.root = empty(name, loc)
        self.root.rotation_euler = (0, 0, math.radians(rot_z))
        self.root.scale = (scale,) * 3
        k = 0.82 if kid else 1.0
        ms, mp, mk = mat(name + '_shirt', shirt, 0.65), mat(name + '_pants', pants, 0.7), mat(name + '_skin', skin, 0.5)
        self.hips = empty(name + '_hips', (0, 0, 2.0 * k), self.root)
        self.legs = []
        for sx in (-1, 1):
            piv = empty(f'{name}_leg{sx}', (0.5 * sx, 0, 0), self.hips)
            box(f'{name}_legm{sx}', (0.96, 1.0, 2.0 * k), (0, 0, -1.0 * k), mp, 0.06, piv)
            box(f'{name}_shoe{sx}', (0.98, 1.06, 0.3), (0, -0.02, -2.0 * k + 0.15), mat('shoe', shoes, 0.5), 0.05, piv)
            self.legs.append(piv)
        self.chest = empty(name + '_chest', (0, 0, 0), self.hips)
        self.torso = box(name + '_torso', (2.0, 1.0, 2.0 * k), (0, 0, 1.0 * k), ms, 0.08, self.chest)
        self.arms = []
        for sx in (-1, 1):
            piv = empty(f'{name}_arm{sx}', (1.5 * sx, 0, 1.75 * k), self.chest)
            box(f'{name}_sleeve{sx}', (0.96, 0.96, 1.1 * k), (0, 0, -0.45 * k), ms, 0.06, piv)
            box(f'{name}_hand{sx}', (0.92, 0.92, 0.95 * k), (0, 0, -1.45 * k), mk, 0.08, piv)
            self.arms.append(piv)
        self.neck = empty(name + '_neck', (0, 0, 2.0 * k), self.chest)
        hs = 1.25 if not kid else 1.45
        self.head = box(name + '_head', (hs, hs, hs * 0.96), (0, 0, hs * 0.5 + 0.05), mk, 0.16, self.neck)
        self.hs = hs
        self.face_mix = None
        if face:
            fm, self.face_mix = face_mat(name + '_face', face, face_b)
            plane(name + '_face', hs * 0.92, hs * 0.92, (0, -hs / 2 - 0.012, hs * 0.5 + 0.02), fm, rad(90, 0, 0), self.neck)
        if hair:
            self.add_hair(hair, hair_color)

    def add_hair(self, style, color):
        m = mat(self.name + '_hair', color, 0.75)
        hs, z = self.hs, self.hs * 0.5 + 0.05
        n = self.name + '_hair'
        if style in ('short', 'long', 'swept'):
            box(n + 'top', (hs * 1.08, hs * 1.08, hs * 0.32), (0, 0.03, z + hs * 0.43), m, 0.1, self.neck)
            box(n + 'back', (hs * 1.08, hs * 0.3, hs * 0.75), (0, hs * 0.42, z + 0.1), m, 0.08, self.neck)
            box(n + 'fringe', (hs * 1.08, hs * 0.2, hs * 0.22), (0.1 if style == 'swept' else 0, -hs * 0.48, z + hs * 0.3), m, 0.06, self.neck)
        if style == 'long':
            box(n + 'long', (hs * 1.12, hs * 0.5, hs * 1.4), (0, hs * 0.35, z - 0.45), m, 0.1, self.neck)
            for sx in (-1, 1):
                box(n + f'side{sx}', (hs * 0.18, hs * 0.9, hs * 1.2), (sx * hs * 0.56, 0.05, z - 0.3), m, 0.06, self.neck)
        if style == 'grey_sides':
            box(n + 'top', (hs * 1.08, hs * 1.08, hs * 0.3), (0, 0.03, z + hs * 0.44), m, 0.1, self.neck)
            g = mat(self.name + '_grey', '#9a9a9e', 0.7)
            for sx in (-1, 1):
                box(n + f'side{sx}', (hs * 0.12, hs * 0.8, hs * 0.5), (sx * hs * 0.54, 0.1, z + 0.18), g, 0.05, self.neck)
            box(n + 'back', (hs * 1.08, hs * 0.25, hs * 0.6), (0, hs * 0.44, z + 0.12), m, 0.06, self.neck)

    # -- outfits
    def cape(self, color='#9b1c1c', length=4.2, collar=True, wave=0.12, inner=None):
        m = mat(self.name + '_cape', color, 0.6)
        c = plane(self.name + '_cape', 2.3, length, (0, 0.62, 1.95 - length / 2), m, rad(90, 0, 0), self.chest)
        bpy.context.view_layer.objects.active = c
        sub = c.modifiers.new('sub', 'SUBSURF')
        sub.levels = 0
        sub.subdivision_type = 'SIMPLE'
        sub.render_levels = 3
        sol = c.modifiers.new('sol', 'SOLIDIFY')
        sol.thickness = 0.06
        wv = c.modifiers.new('wave', 'WAVE')
        wv.use_x, wv.use_y = False, True
        wv.height, wv.width, wv.speed = wave, 1.4, 0.06
        wv.start_position_y = 2.0
        if collar:
            for sx in (-1, 1):
                box(self.name + f'_collar{sx}', (0.18, 0.7, 0.9), (sx * 0.95, 0.15, 2.3), m, 0.05, self.chest, rad(0, sx * -15, 0))
        if inner:
            c.data.materials.append(mat(self.name + '_capein', inner, 0.5, emit=inner, strength=1.5))
        return c

    def sash(self, color):
        m = mat(self.name + '_sash', color, 0.4)
        box(self.name + '_sash', (2.06, 1.06, 0.32), (0, 0, 1.1), m, 0.04, self.chest, rad(0, 35, 0))

    def belt(self, color='#3b2a1e'):
        box(self.name + '_belt', (2.04, 1.04, 0.28), (0, 0, 0.15), mat(self.name + '_belt', color, 0.5), 0.04, self.chest)

    # -- poses (degrees; arm X<0 raises forward)
    def pose(self, f, arm_l=None, arm_r=None, leg_l=None, leg_r=None, head=None, chest=None, root_z=None, interp='BEZIER'):
        for piv, v in ((self.arms[0], arm_l), (self.arms[1], arm_r), (self.legs[0], leg_l), (self.legs[1], leg_r),
                       (self.neck, head), (self.chest, chest)):
            if v is not None:
                piv.rotation_euler = rad(*v)
                piv.keyframe_insert('rotation_euler', frame=f)
        if root_z is not None:
            self.root.rotation_euler[2] = math.radians(root_z)
            self.root.keyframe_insert('rotation_euler', index=2, frame=f)

    def at(self, f, loc):
        self.root.location = loc
        self.root.keyframe_insert('location', frame=f)

    def face_to(self, f, v):
        if self.face_mix:
            for n in self.face_mix:
                keyval(n.inputs['Factor'], f, v)

    def idle(self, f0, f1, amp=1.0, seed=0):
        """Breathing + small sway so nobody is ever frozen."""
        for o, s in ((self.chest, 1.2), (self.neck, 2.0), (self.arms[0], 2.0), (self.arms[1], 2.0)):
            if not (o.animation_data and o.animation_data.action):
                o.keyframe_insert('rotation_euler', frame=f0)
            for fc in _fcurves(o.animation_data.action):
                if fc.data_path == 'rotation_euler':
                    m = fc.modifiers.new('NOISE')
                    m.strength = 0.03 * s * amp
                    m.scale = 30
                    m.phase = seed * 3.1 + fc.array_index * 5.7

    def walk(self, f0, f1, start, end, step=10):
        self.at(f0, start)
        self.at(f1, end)
        for f in range(f0, f1 + 1, step):
            ph = 1 if ((f - f0) // step) % 2 == 0 else -1
            self.pose(f, arm_l=(25 * ph, 0, 0), arm_r=(-25 * ph, 0, 0), leg_l=(-28 * ph, 0, 0), leg_r=(28 * ph, 0, 0))


def doom(loc=(0, 0, 0), rot_z=0, eye_strength=18.0, scale=1.0, hood=True):
    """Doctor Doom as a toy: riveted iron cube mask with glowing green slits, armour, green hooded cloak."""
    p = Person('doom', loc, rot_z, shirt='#4a4e55', pants='#3a3d43', skin='#6b6f76', face=None, scale=scale)
    iron = mat('iron', '#6e737b', 0.32, 1.0)
    dark = mat('iron_dark', '#2e3136', 0.4, 1.0)
    green = mat('doom_green', '#163f1e', 0.85)
    hs = p.hs
    z = hs * 0.5 + 0.05
    p.head.data.materials.clear()
    p.head.data.materials.append(iron)
    eye_m, eye_em = glow('doom_eyes', '#59ff7a', eye_strength)
    for sx in (-1, 1):
        box(f'doom_slit{sx}', (0.34, 0.06, 0.09), (sx * 0.28, -hs / 2 - 0.01, z + 0.12), eye_m, 0.0, p.neck)
        box(f'doom_brow{sx}', (0.5, 0.12, 0.1), (sx * 0.28, -hs / 2 - 0.03, z + 0.26), dark, 0.02, p.neck, rad(0, sx * -12, 0))
    for i in range(4):
        box(f'doom_grill{i}', (0.06, 0.05, 0.3), (-0.18 + i * 0.12, -hs / 2 - 0.02, z - 0.28), dark, 0.0, p.neck)
    box('doom_nose', (0.12, 0.12, 0.4), (0, -hs / 2 - 0.04, z - 0.02), iron, 0.03, p.neck)
    for sx in (-1, 1):
        for zz in (0.36, -0.36):
            ball(f'doom_rivet{sx}{zz}', 0.04, (sx * 0.5, -hs / 2 - 0.02, z + zz), dark, 1, parent=p.neck)
    if hood:
        box('doom_hood_top', (hs * 1.3, hs * 1.25, 0.18), (0, 0.06, z + hs * 0.6), green, 0.06, p.neck)
        box('doom_hood_back', (hs * 1.3, 0.2, hs * 1.3), (0, hs * 0.64, z + 0.05), green, 0.06, p.neck)
        for sx in (-1, 1):
            box(f'doom_hood{sx}', (0.18, hs * 1.15, hs * 1.25), (sx * hs * 0.63, 0.05, z + 0.02), green, 0.06, p.neck)
    # armour detail: green tunic panel, shoulder plates, belt
    box('doom_tunic', (1.7, 0.08, 1.6), (0, -0.52, 0.85), green, 0.03, p.chest)
    for sx in (-1, 1):
        box(f'doom_pauldron{sx}', (1.15, 1.15, 0.45), (0, 0, 0.12), iron, 0.1, p.arms[0 if sx < 0 else 1])
    p.belt('#2a2c30')
    box('doom_buckle', (0.4, 0.06, 0.3), (0, -0.54, 0.15), mat('gold', '#c9a23a', 0.25, 1.0), 0.02, p.chest)
    p.cape('#1d4f26', length=4.3, collar=False, wave=0.14)
    p.eyes = eye_em
    return p


def strange(loc=(0, 0, 0), rot_z=0, face='stern', face_b=None):
    p = Person('strange', loc, rot_z, shirt='#22357a', pants='#22357a', face=face + '_goatee',
               face_b=(face_b + '_goatee') if face_b else None, hair='grey_sides', hair_color='#1b1612', shoes='#3a2618')
    p.belt('#c38a2a')
    p.sash('#6a4a2a')
    p.cape('#b01f24', length=4.2, collar=True, wave=0.1)
    ball('strange_amulet', 0.17, (0, -0.56, 1.6), mat('amulet', '#d2a640', 0.3, 1.0, emit='#7dff7a', strength=2), 1, parent=p.chest)
    return p


def clea(loc=(0, 0, 0), rot_z=0, face='worried', face_b=None):
    p = Person('clea', loc, rot_z, shirt='#1e1530', pants='#1e1530', face=face, face_b=face_b, hair='long', hair_color='#5b2b86')
    p.cape('#120d22', length=4.4, collar=True, wave=0.1, inner='#7f6bff')
    p.sash('#8e6bd8')
    return p


def hero(name, loc, rot_z, suit, trim, hair='short', hair_color='#2a1d17', face='angry', face_b=None, cape=None):
    p = Person(name, loc, rot_z, shirt=suit, pants=trim, face=face, face_b=face_b, hair=hair, hair_color=hair_color)
    p.belt(trim)
    if cape:
        p.cape(cape, length=3.8, collar=False, wave=0.1)
    return p


def franklin(loc=(0, 0, 0), rot_z=0, face='shock', face_b=None):
    p = Person('franklin', loc, rot_z, shirt='#2f6fd1', pants='#2a3550', face=face + '_kid', face_b=(face_b + '_kid') if face_b else None,
               hair='short', hair_color='#c5662a', scale=0.62, kid=True)
    box('franklin_4', (0.5, 0.06, 0.5), (0, -0.53, 1.1), mat('ff_white', '#f2f2f2', 0.5), 0.02, p.chest)
    return p


def sentinel(loc=(0, 0, 0), rot_z=0, scale=6.0):
    """Giant mutant-hunting robot: purple armour, magenta plates, red glowing eyes."""
    p = Person('sentinel', loc, rot_z, shirt='#5a2a8a', pants='#5a2a8a', skin='#8a3fb5', face=None, scale=scale)
    mag = mat('sent_mag', '#b0306e', 0.35, 0.7)
    pur = mat('sent_pur', '#4b2275', 0.35, 0.7)
    hs = p.hs
    z = hs * 0.5 + 0.05
    p.head.data.materials.clear()
    p.head.data.materials.append(pur)
    eye_m, eye_em = glow('sent_eyes', '#ff2a2a', 30)
    box('sent_visor', (hs * 0.9, 0.06, 0.18), (0, -hs / 2 - 0.02, z + 0.08), eye_m, 0.0, p.neck)
    box('sent_face', (hs * 0.7, 0.06, 0.4), (0, -hs / 2 - 0.02, z - 0.28), mag, 0.02, p.neck)
    box('sent_crest', (0.3, hs * 1.1, 0.5), (0, 0, z + hs * 0.6), mag, 0.05, p.neck)
    box('sent_chest', (1.8, 0.1, 1.2), (0, -0.52, 1.2), mag, 0.04, p.chest)
    for sx in (-1, 1):
        box(f'sent_pad{sx}', (1.3, 1.3, 0.6), (0, 0, 0.1), mag, 0.08, p.arms[0 if sx < 0 else 1])
    p.eyes = eye_em
    return p


def bubble(name, text_png, loc, parent=None, size=1.6):
    """Emoji-style thought bubble (a camera-facing card), as in the reel."""
    m = tex_mat(name, text_png, emit_strength=0.6)
    o = plane(name, size, size, loc, m, rad(90, 0, 0), parent)
    return o


# ------------------------------------------------------------------ worlds, lights, camera
def sky(top='#0b1430', horizon='#3b5a8a', stars=0.0, strength=1.0, volume=0.0, vol_color='#9fb4d8', anis=0.5,
        vol_box=(260, 260, 90), vol_center=(0, 40, 40)):
    """Gradient sky by view direction (+ optional stars), and fog as a bounded volume box.
    (A world-wide volume blacks out Eevee's sun and sky, so fog lives in a box around the action.)"""
    w = SCN.world
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    neg = nt.nodes.new('ShaderNodeVectorMath')
    neg.operation = 'SCALE'
    neg.inputs['Scale'].default_value = -1.0
    nt.links.new(geo.outputs['Incoming'], neg.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(neg.outputs[0], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = hexc(horizon)
    ramp.color_ramp.elements[1].position = 0.6
    ramp.color_ramp.elements[1].color = hexc(top)
    col = ramp.outputs['Color']
    if stars:
        vor = nt.nodes.new('ShaderNodeTexVoronoi')
        vor.inputs['Scale'].default_value = 260
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = 0.0
        mr.inputs['From Max'].default_value = 0.08
        mr.inputs['To Min'].default_value = stars * 3
        mr.inputs['To Max'].default_value = 0.0
        mr.clamp = True
        nt.links.new(neg.outputs[0], vor.inputs['Vector'])
        nt.links.new(vor.outputs['Distance'], mr.inputs['Value'])
        add = nt.nodes.new('ShaderNodeMix')
        add.data_type = 'RGBA'
        add.blend_type = 'ADD'
        add.inputs['Factor'].default_value = 1.0
        nt.links.new(col, add.inputs['A'])
        nt.links.new(mr.outputs['Result'], add.inputs['B'])
        col = add.outputs['Result']
    nt.links.new(col, bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    if volume:
        m = bpy.data.materials.new('fog')
        m.use_nodes = True
        mt = m.node_tree
        mt.nodes.clear()
        mo = mt.nodes.new('ShaderNodeOutputMaterial')
        v = mt.nodes.new('ShaderNodeVolumePrincipled')
        v.inputs['Density'].default_value = volume
        v.inputs['Color'].default_value = hexc(vol_color)
        v.inputs['Anisotropy'].default_value = anis
        mt.links.new(v.outputs[0], mo.inputs['Volume'])
        fog = box('fog', vol_box, vol_center, m, 0)
        fog.visible_shadow = False


def sun(rot=(50, 0, 30), color='#ffe2b8', energy=3.0, soft=1.5):
    d = bpy.data.lights.new('sun', 'SUN')
    d.energy, d.color, d.angle = energy, hexc(color)[:3], math.radians(soft)
    o = bpy.data.objects.new('sun', d)
    o.rotation_euler = rad(*rot)
    return _link(o)


def light(name, loc, color='#ffffff', energy=500, kind='POINT', size=0.5, rot=(0, 0, 0), spot=45, target=None):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, hexc(color)[:3]
    d.shadow_soft_size = size
    if kind == 'SPOT':
        d.spot_size = math.radians(spot)
        d.spot_blend = 0.4
    if kind == 'AREA':
        d.size = size
    o = bpy.data.objects.new(name, d)
    o.location = loc
    o.rotation_euler = rad(*rot)
    _link(o)
    if target is not None:
        look_at(o, target)
    return o


def look_at(o, target):
    t = Vector(target.location if hasattr(target, 'location') else target)
    d = t - o.location
    o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def camera(loc, target, lens=40, fstop=2.0, focus=None, sensor=36):
    c = bpy.data.cameras.new('cam')
    c.lens = lens
    c.sensor_width = sensor
    c.clip_start, c.clip_end = 0.1, 2000
    o = bpy.data.objects.new('cam', c)
    _link(o)
    o.location = loc
    tgt = empty('cam_target', target)
    tr = o.constraints.new('TRACK_TO')
    tr.target = tgt
    tr.track_axis, tr.up_axis = 'TRACK_NEGATIVE_Z', 'UP_Y'
    c.dof.use_dof = fstop > 0
    c.dof.aperture_fstop = max(fstop, 0.1)
    c.dof.focus_object = focus or tgt
    SCN.camera = o
    return o, tgt


def cam_move(cam, tgt, f0, f1, loc0, loc1, t0=None, t1=None, lens=None, interp='BEZIER'):
    key(cam, 'location', f0, Vector(loc0), interp)
    key(cam, 'location', f1, Vector(loc1), interp)
    if t0 is not None:
        key(tgt, 'location', f0, Vector(t0), interp)
        key(tgt, 'location', f1, Vector(t1), interp)
    if lens:
        cam.data.lens = lens[0]
        cam.data.keyframe_insert('lens', frame=f0)
        cam.data.lens = lens[1]
        cam.data.keyframe_insert('lens', frame=f1)


def handheld(cam, amt=0.03):
    noise(cam, 'location', amt, 22, seed=random.random() * 100)


def shake(cam, f, amt=0.25, dur=10):
    """A hit: quick decaying shake starting at frame f."""
    base = Vector(cam.location)
    for i in range(dur):
        a = amt * (1 - i / dur)
        key(cam, 'location', f + i, base + Vector((random.uniform(-a, a), random.uniform(-a, a) * 0.3, random.uniform(-a, a))), 'LINEAR')
    key(cam, 'location', f + dur, base)


def snow(area=(60, 60), z=30, count=1800, frames=200, color='#ffffff', size=0.08, fall=(0, 0, -0.7)):
    em = plane('snow_emitter', area[0], area[1], (0, 0, z))
    em.hide_render = True
    flake = box('flake', (size, size, size), (0, 0, -500), mat('flake', color, 0.5, emit=color, strength=0.6), 0)
    ps = em.modifiers.new('snow', 'PARTICLE_SYSTEM').particle_system
    st = ps.settings
    st.count = count
    st.frame_start, st.frame_end = -200, frames
    st.lifetime = 400
    st.emit_from = 'FACE'
    st.normal_factor = 0
    st.object_align_factor = fall
    st.effector_weights.gravity = 0.0
    st.render_type = 'OBJECT'
    st.instance_object = flake
    st.particle_size = 1.0
    st.size_random = 0.6
    st.use_rotations = True
    st.rotation_factor_random = 1.0
    st.brownian_factor = 0.15
    return em


def ground(size=400, color='#d9dde4', rough=0.35, z=0):
    return plane('ground', size, size, (0, 0, z), mat('ground', color, rough))
