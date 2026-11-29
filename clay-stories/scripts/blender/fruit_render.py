"""Blender picture renderer for FruitStories. Run by render_episode.py:

  blender -b --factory-startup -P scripts/blender/fruit_render.py -- <scene.json> <out_dir> [--stills N] [--scale 0.5]
          [--samples 32] [--engine eevee|cycles] [--clips 1,4]

Reads the scene description (same contract the linter guards), builds each clip from the data in
library.py, and writes JPEG frames to <out_dir>/clip_NN/f_#####.jpg. With --stills N it renders only
N evenly spaced frames per clip (for the contact sheet) instead of every frame.

Everything is authored Y-up under a root empty rotated +90 deg about X, so coordinates and XYZ Euler
angles in library.py are used verbatim (objects use Blender's 'ZYX' euler mode, which equals
three.js 'XYZ').
"""
import bpy, bmesh, json, math, os, shutil, sys, time
from mathutils import Matrix, Vector, noise as mnoise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import library as LIB
import clay_people as PEOPLE  # sculpted clay people (cast models with kind = person)
import clay_sets as SETS      # hand-made set pieces for the clay look (tiled roofs, clumped trees, planks...)

FPS, LEG = 30, 0.22
# The look. "clay": everything is hand-shaped plasticine photographed as stop motion (lumpy
# shapes, thumb dents, tool strokes, finger marks, poses held on twos). "classic": the earlier
# smooth look. Set from --look / config render.look.
LOOK = "clay"
STEP = 2         # frames each pose is held; 2 = "on twos" (15 poses a second). 1 = a new pose every frame
BOIL_EVERY = 3   # holds between changes of the finger marks on a character (the stop-motion "boil")
BOILING = False  # True while a character is being built: its materials get the moving finger marks
pi, sin, cos = math.pi, math.sin, math.cos
clamp = lambda v, a=0.0, b=1.0: max(a, min(b, v))
lerp = lambda a, b, t: a + (b - a) * t
def ease(t): t = clamp(t); return t * t * (3 - 2 * t)
def ease_back(t): t = clamp(t); c = 1.7; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2
def hash01(n): s = sin(n * 127.1 + 311.7) * 43758.5453; return s - math.floor(s)


def rgb(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c) + (a,)


def shade(h, k):  # darker (k<1) / lighter (k>1) hex
    h = h.lstrip("#")
    return "#" + "".join(f"{int(clamp(int(h[i:i + 2], 16) * k, 0, 255)):02x}" for i in (0, 2, 4))


# ---------------------------------------------------------------- materials
MATS = {}


def _set(bsdf, name, val):
    if name in bsdf.inputs:
        bsdf.inputs[name].default_value = val


def new_mat(key):
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    return m, nt, b


def bump(nt, b, kind="noise", scale=40.0, strength=0.15, dist=0.02):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexVoronoi" if kind == "voronoi" else "ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
    nt.links.new(tex.outputs["Distance" if kind == "voronoi" else "Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return tc, tex, bp


def vary(nt, b, col, dark=0.75, scale=6.0, kind="noise", stretch=None):
    """Base colour = mix(col, darker col) by a texture, so no surface is one flat colour."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if kind == "wave":
        tex = nt.nodes.new("ShaderNodeTexWave")
        tex.inputs["Distortion"].default_value = 3.0
        tex.inputs["Detail"].default_value = 2.0
    else:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Detail"].default_value = 4.0
    tex.inputs["Scale"].default_value = scale
    src = tc.outputs["Object"]
    if stretch:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = stretch
        nt.links.new(src, mp.inputs["Vector"])
        src = mp.outputs["Vector"]
    nt.links.new(src, tex.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.inputs["Color1"].default_value = rgb(col)
    mix.inputs["Color2"].default_value = rgb(shade(col, dark))
    nt.links.new(tex.outputs["Fac"], mix.inputs["Fac"])
    nt.links.new(mix.outputs["Color"], b.inputs["Base Color"])
    return mix


# ---- clay surface: one shared node group gives every material the same hand-made marks ----
# preset -> (dents, strokes, finger prints, grain, roughness, subsurface, coat)
CLAY = {
    "clay": (1.0, 1.0, 1.0, 1.0, 0.62, 0.22, 0.06),
    "skin": (1.0, 1.0, 1.0, 0.8, 0.60, None, None),
    "cloth": (0.6, 0.4, 0.3, 1.6, 0.84, 0.10, 0.0),
    "wood": (0.7, 1.3, 0.3, 0.8, 0.68, 0.08, 0.03),
    "stone": (1.2, 0.6, 0.4, 1.6, 0.86, 0.05, 0.0),
    "plaster": (1.0, 1.2, 0.4, 1.0, 0.80, 0.08, 0.0),
    "roof": (0.8, 0.8, 0.3, 1.0, 0.72, 0.08, 0.03),
    "leaf": (1.0, 0.9, 0.6, 0.6, 0.56, 0.22, 0.08),
    "metal": (0.8, 0.5, 0.5, 0.4, 0.40, None, None),
    "paper": (0.3, 0.2, 0.0, 1.0, 0.80, None, None),
    "ground": (0.8, 0.7, 0.2, 1.4, 0.80, None, None),
}


def _socket(tree, name, kind, out=False):
    tree.interface.new_socket(name=name, in_out="OUTPUT" if out else "INPUT", socket_type=kind)


def boil_group():
    """One number shared by every character material. main() changes it every few holds, which
    moves the finger marks and strokes the way a puppet's surface changes each time it is touched."""
    g = bpy.data.node_groups.get("FS_Boil")
    if g:
        return g
    g = bpy.data.node_groups.new("FS_Boil", "ShaderNodeTree")
    _socket(g, "Offset", "NodeSocketVector", True)
    v = g.nodes.new("ShaderNodeValue"); v.name = "v"
    cx = g.nodes.new("ShaderNodeCombineXYZ")
    for i, k in enumerate((0.37, 0.71, 0.53)):
        mu = g.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = k
        g.links.new(v.outputs[0], mu.inputs[0]); g.links.new(mu.outputs[0], cx.inputs[i])
    out = g.nodes.new("NodeGroupOutput")
    g.links.new(cx.outputs[0], out.inputs[0])
    return g


def set_boil(v):
    g = bpy.data.node_groups.get("FS_Boil")
    if g:
        g.nodes["v"].outputs[0].default_value = float(v)


def clay_group():
    """Height (in scene units) of the marks hands leave on plasticine, at four sizes:
    thumb dents, dragged tool strokes, finger prints (rings inside random cells) and fine grain.
    Also gives Crease (0-1, where colour should darken) and Gloss (0-1, roughness wander)."""
    g = bpy.data.node_groups.get("FS_Clay")
    if g:
        return g
    g = bpy.data.node_groups.new("FS_Clay", "ShaderNodeTree")
    for name in ("Vector", "Offset"):
        _socket(g, name, "NodeSocketVector")
    for name in ("Dents", "Strokes", "Prints", "Grain"):
        _socket(g, name, "NodeSocketFloat")
    for name in ("Height", "Crease", "Gloss"):
        _socket(g, name, "NodeSocketFloat", True)
    N, Lk = g.nodes, g.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")

    def M(op, a, b=None, c=None):
        n = N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: Lk.new(v, n.inputs[i])
        return n.outputs[0]

    def noise(vec, scale, detail=1.0, mapping=None):
        t = N.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = detail
        if mapping:
            mp = N.new("ShaderNodeMapping")
            mp.inputs["Rotation"].default_value, mp.inputs["Scale"].default_value = mapping
            Lk.new(vec, mp.inputs["Vector"]); vec = mp.outputs["Vector"]
        Lk.new(vec, t.inputs["Vector"])
        return t.outputs["Fac"]

    def ramp(v, lo, hi):  # smooth 0-1 between lo and hi (lo may be above hi)
        mr = N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo, hi
        Lk.new(v, mr.inputs["Value"])
        return mr.outputs["Result"]

    co = gi.outputs["Vector"]
    add = N.new("ShaderNodeVectorMath"); add.operation = "ADD"
    Lk.new(co, add.inputs[0]); Lk.new(gi.outputs["Offset"], add.inputs[1])
    cob = add.outputs[0]  # the layers that change when the puppet is handled

    d1, d2 = noise(co, 3.2, 1.0), noise(co, 9.0, 1.0)
    dents = M("ADD", M("MULTIPLY", M("SUBTRACT", d1, 0.5), 0.030), M("MULTIPLY", M("SUBTRACT", d2, 0.5), 0.008))

    sa = noise(cob, 1.0, 2.0, ((0.0, 0.0, 0.35), (36.0, 2.2, 36.0)))
    sb = noise(cob, 1.0, 2.0, ((0.6, 0.3, 1.2), (30.0, 2.0, 30.0)))
    which = ramp(noise(co, 1.8, 0.0), 0.42, 0.58)
    smix = N.new("ShaderNodeMixRGB")
    Lk.new(which, smix.inputs["Fac"]); Lk.new(sa, smix.inputs["Color1"]); Lk.new(sb, smix.inputs["Color2"])
    stroke = smix.outputs["Color"]
    strokes = M("MULTIPLY", M("SUBTRACT", stroke, 0.5), 0.0055)

    vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 6.5
    Lk.new(cob, vor.inputs["Vector"])
    loc = N.new("ShaderNodeVectorMath"); loc.operation = "SUBTRACT"
    Lk.new(cob, loc.inputs[0]); Lk.new(vor.outputs["Position"], loc.inputs[1])
    rings = N.new("ShaderNodeTexWave"); rings.wave_type = "RINGS"; rings.rings_direction = "SPHERICAL"
    rings.inputs["Scale"].default_value = 26.0; rings.inputs["Distortion"].default_value = 2.2
    rings.inputs["Detail"].default_value = 1.0; rings.inputs["Detail Scale"].default_value = 1.4
    Lk.new(loc.outputs[0], rings.inputs["Vector"])
    pmask = M("MULTIPLY", ramp(vor.outputs["Distance"], 0.42, 0.14), ramp(vor.outputs["Color"], 0.46, 0.54))
    prints = M("MULTIPLY", M("MULTIPLY", M("SUBTRACT", rings.outputs["Fac"], 0.5), pmask), 0.0020)

    grain = M("MULTIPLY", M("SUBTRACT", noise(co, 170.0, 2.0), 0.5), 0.0007)

    h = M("ADD", M("MULTIPLY", dents, gi.outputs["Dents"]), M("MULTIPLY", strokes, gi.outputs["Strokes"]))
    h = M("ADD", h, M("MULTIPLY", prints, gi.outputs["Prints"]))
    h = M("ADD", h, M("MULTIPLY", grain, gi.outputs["Grain"]))
    Lk.new(h, go.inputs["Height"])
    crease = M("ADD", M("MULTIPLY", ramp(d1, 0.52, 0.3), 0.55), M("MULTIPLY", M("MULTIPLY", ramp(stroke, 0.46, 0.26), gi.outputs["Strokes"]), 0.3))
    Lk.new(M("MINIMUM", crease, 1.0), go.inputs["Crease"])
    Lk.new(d2, go.inputs["Gloss"])
    return g


def clay_finish(nt, b, preset, boil=False, rough=None):
    """Sculpt a finished material: add the clay marks on top of whatever pattern it already has."""
    dents, strokes, prints, grain, r0, sss, coat = CLAY[preset]
    N, Lk = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    g = N.new("ShaderNodeGroup"); g.node_tree = clay_group()
    Lk.new(tc.outputs["Object"], g.inputs["Vector"])
    for k, v in (("Dents", dents), ("Strokes", strokes), ("Prints", prints), ("Grain", grain)):
        g.inputs[k].default_value = v
    if boil:
        bo = N.new("ShaderNodeGroup"); bo.node_tree = boil_group()
        Lk.new(bo.outputs[0], g.inputs["Offset"])
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.0; bp.inputs["Distance"].default_value = 1.0
    Lk.new(g.outputs["Height"], bp.inputs["Height"])
    if b.inputs["Normal"].links:  # keep the material's own relief (wood grain, pores) underneath
        Lk.new(b.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"])
    Lk.new(bp.outputs["Normal"], b.inputs["Normal"])
    base = b.inputs["Base Color"]  # dents and strokes hold a little shadow: darken the colour there
    mix = N.new("ShaderNodeMixRGB"); mix.blend_type = "MULTIPLY"
    if base.links: Lk.new(base.links[0].from_socket, mix.inputs["Color1"])
    else: mix.inputs["Color1"].default_value = base.default_value
    mix.inputs["Color2"].default_value = (0.55, 0.52, 0.52, 1.0)
    Lk.new(g.outputs["Crease"], mix.inputs["Fac"]); Lk.new(mix.outputs["Color"], base)
    r = r0 if rough is None else rough  # pressed patches are a little shinier than the rest
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = max(0.05, r - 0.12), min(1.0, r + 0.1)
    Lk.new(g.outputs["Gloss"], mr.inputs["Value"]); Lk.new(mr.outputs["Result"], b.inputs["Roughness"])
    if sss is not None:
        _set(b, "Subsurface Weight", sss); _set(b, "Subsurface Scale", 0.05)
    if coat is not None:
        _set(b, "Coat Weight", coat); _set(b, "Coat Roughness", 0.4)
    _set(b, "Diffuse Roughness", 0.4)


def mat(col, preset="clay"):
    clay = LOOK == "clay" and preset in CLAY
    boil = clay and BOILING
    key = f"{preset}:{col}:{LOOK}:{int(boil)}"
    if key in MATS:
        return MATS[key]
    m, nt, b = new_mat(key)
    b.inputs["Base Color"].default_value = rgb(col)
    P = preset
    if clay:  # the same materials, as they would be made for a tabletop set
        if P == "metal":  # painted foil over clay, not polished steel
            _set(b, "Metallic", 0.85)
        elif P == "wood":  # grain scored in with a tool
            vary(nt, b, col, 0.8, 2.5, "wave", (1, 8, 1)); bump(nt, b, "noise", 30, 0.35)
        elif P == "cloth":  # a rolled slab pressed with ribs, like knitting
            vary(nt, b, col, 0.86, 14.0)
            tc = nt.nodes.new("ShaderNodeTexCoord"); w = nt.nodes.new("ShaderNodeTexWave")
            w.bands_direction = "Y"; w.inputs["Scale"].default_value = 9.0; w.inputs["Distortion"].default_value = 0.7
            bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.5; bp.inputs["Distance"].default_value = 0.006
            nt.links.new(tc.outputs["Object"], w.inputs["Vector"]); nt.links.new(w.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
            _set(b, "Sheen Weight", 0.25)
        elif P == "stone":
            vary(nt, b, col, 0.8, 7.0); bump(nt, b, "voronoi", 14, 0.5, 0.03)
        elif P == "plaster":
            vary(nt, b, col, 0.9, 3.0)
        elif P == "roof":  # rows of tiles scored across
            vary(nt, b, col, 0.75, 9.0, "wave", (1, 3, 1)); bump(nt, b, "noise", 14, 0.5, 0.03)
        elif P == "leaf":
            vary(nt, b, col, 0.72, 4.0); bump(nt, b, "noise", 9, 0.5, 0.05)
        elif P == "paper":
            bump(nt, b, "noise", 60, 0.08, 0.004)
        else:
            vary(nt, b, col, 0.93, 5.0)
        clay_finish(nt, b, P, boil)
    elif P == "metal":
        _set(b, "Metallic", 1.0); _set(b, "Roughness", 0.28)
    elif P == "wood":
        vary(nt, b, col, 0.82, 2.5, "wave", (1, 8, 1)); _set(b, "Roughness", 0.6); bump(nt, b, "noise", 30, 0.2)
    elif P == "cloth":
        vary(nt, b, col, 0.88, 14.0); _set(b, "Roughness", 0.95); _set(b, "Sheen Weight", 0.6); bump(nt, b, "noise", 180, 0.25, 0.005)
    elif P == "paper":
        _set(b, "Roughness", 0.8); bump(nt, b, "noise", 60, 0.08, 0.004)
    elif P == "stone":
        vary(nt, b, col, 0.8, 7.0); _set(b, "Roughness", 0.9); bump(nt, b, "noise", 18, 0.5, 0.03)
    elif P == "plaster":
        vary(nt, b, col, 0.9, 3.0); _set(b, "Roughness", 0.92); bump(nt, b, "noise", 25, 0.3, 0.02)
    elif P == "roof":
        vary(nt, b, col, 0.75, 9.0, "wave", (1, 3, 1)); _set(b, "Roughness", 0.7); bump(nt, b, "noise", 14, 0.5, 0.03)
    elif P == "leaf":
        vary(nt, b, col, 0.7, 4.0); _set(b, "Roughness", 0.5); _set(b, "Subsurface Weight", 0.3); _set(b, "Coat Weight", 0.15)
        bump(nt, b, "noise", 9, 0.6, 0.06)
    elif P == "glow":
        _set(b, "Emission Color", rgb(col)); _set(b, "Emission Strength", 4.0)
    elif P == "glass":
        _set(b, "Roughness", 0.06); _set(b, "Transmission Weight", 0.6); _set(b, "Coat Weight", 1.0); _set(b, "IOR", 1.45)
    elif P == "eye":
        _set(b, "Roughness", 0.12); _set(b, "Coat Weight", 1.0); _set(b, "Subsurface Weight", 0.1)
    elif P == "mouth":
        _set(b, "Roughness", 0.5)
    else:  # clay
        vary(nt, b, col, 0.92, 5.0); _set(b, "Roughness", 0.6); _set(b, "Subsurface Weight", 0.1); bump(nt, b, "noise", 22, 0.12, 0.01)
    MATS[key] = m
    return m


def skin_mat(shape, col):
    key = f"skin:{shape}:{col}:{LOOK}:{int(BOILING)}"
    if key in MATS:
        return MATS[key]
    S = LIB.SKINS.get(shape, LIB.SKINS["fig"])
    m, nt, b = new_mat(key)
    N, Lk = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    base = None  # running colour socket

    def const(c):
        n = N.new("ShaderNodeRGB"); n.outputs[0].default_value = rgb(c); return n.outputs[0]

    def mixc(a, bcol, fac):
        mx = N.new("ShaderNodeMixRGB")
        Lk.new(a, mx.inputs["Color1"]); Lk.new(bcol, mx.inputs["Color2"])
        if isinstance(fac, float): mx.inputs["Fac"].default_value = fac
        else: Lk.new(fac, mx.inputs["Fac"])
        return mx.outputs["Color"]

    base = const(col)
    # soft large-scale mottling: real fruit is never one flat colour
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 3.0; n1.inputs["Detail"].default_value = 3.0
    Lk.new(obj, n1.inputs["Vector"])
    r1 = N.new("ShaderNodeMapRange"); r1.inputs["From Min"].default_value = 0.35; r1.inputs["From Max"].default_value = 0.75
    r1.inputs["To Max"].default_value = 0.35
    Lk.new(n1.outputs["Fac"], r1.inputs["Value"])
    base = mixc(base, const(shade(col, 0.78)), r1.outputs["Result"])
    if S.get("grad"):  # colour change along the height (object Y)
        g = S["grad"]
        sep = N.new("ShaderNodeSeparateXYZ"); Lk.new(obj, sep.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = g[1]; mr.inputs["From Max"].default_value = g[2]
        Lk.new(sep.outputs["Y"], mr.inputs["Value"])
        base = mixc(base, const(g[0]), mr.outputs["Result"])
    if S.get("speck"):  # freckles
        v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 55.0
        Lk.new(obj, v.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.14
        mr.inputs["To Min"].default_value = S["speck"] * 0.6; mr.inputs["To Max"].default_value = 0.0
        Lk.new(v.outputs["Distance"], mr.inputs["Value"])
        base = mixc(base, const(shade(col, 0.5)), mr.outputs["Result"])
    if S.get("stripes") or S.get("fibre"):  # vertical veins (onion) / fibres (coconut)
        w = N.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 9.0 if S.get("stripes") else 22.0
        w.inputs["Distortion"].default_value = 1.5 if S.get("stripes") else 6.0; w.inputs["Detail"].default_value = 3.0
        w.bands_direction = "X" if hasattr(w, "bands_direction") else w.bands_direction
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 0.12, 1)
        Lk.new(obj, mp.inputs["Vector"]); Lk.new(mp.outputs["Vector"], w.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["To Max"].default_value = 0.45 * (S.get("stripes") or S.get("fibre"))
        Lk.new(w.outputs["Fac"], mr.inputs["Value"])
        base = mixc(base, const(shade(col, 0.6)), mr.outputs["Result"])
        fibre_h = w.outputs["Fac"]
    Lk.new(base, b.inputs["Base Color"])
    _set(b, "Roughness", S["rough"])
    _set(b, "Subsurface Weight", S["sss"])
    if "Subsurface Radius" in b.inputs:
        c = rgb(col)
        b.inputs["Subsurface Radius"].default_value = (0.25 + c[0] * 0.6, 0.15 + c[1] * 0.4, 0.1 + c[2] * 0.3)
    _set(b, "Subsurface Scale", 0.12)
    _set(b, "Coat Weight", S["coat"]); _set(b, "Coat Roughness", 0.12)
    # surface relief: pores (citrus), fibres, or fine skin grain
    bp = N.new("ShaderNodeBump")
    if S.get("pores", 0) > 0.3:
        v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = 70.0
        Lk.new(obj, v.inputs["Vector"]); Lk.new(v.outputs["Distance"], bp.inputs["Height"])
        bp.inputs["Strength"].default_value = 0.35 * S["pores"]; bp.inputs["Distance"].default_value = 0.012
    elif S.get("fibre"):
        Lk.new(fibre_h, bp.inputs["Height"]); bp.inputs["Strength"].default_value = 0.9; bp.inputs["Distance"].default_value = 0.03
    else:
        n2 = N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 60.0; n2.inputs["Detail"].default_value = 3.0
        Lk.new(obj, n2.inputs["Vector"]); Lk.new(n2.outputs["Fac"], bp.inputs["Height"])
        bp.inputs["Strength"].default_value = 0.08; bp.inputs["Distance"].default_value = 0.006
    Lk.new(bp.outputs["Normal"], b.inputs["Normal"])
    if LOOK == "clay":  # the fruit keeps its colours and pattern but is made of plasticine, not wet skin
        clay_finish(nt, b, "skin", BOILING, rough=0.38 + 0.4 * S["rough"])
        _set(b, "Subsurface Weight", min(S["sss"], 0.3)); _set(b, "Subsurface Scale", 0.06)
        _set(b, "Coat Weight", S["coat"] * 0.25); _set(b, "Coat Roughness", 0.35)
    MATS[key] = m
    return m


def ground_mat(col, indoor):
    key = f"ground:{indoor}:{col}:{LOOK}"
    if key in MATS:
        return MATS[key]
    m, nt, b = new_mat(key)
    N, Lk = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    mix = N.new("ShaderNodeMixRGB")
    bp = N.new("ShaderNodeBump")
    if indoor:  # planks
        br = N.new("ShaderNodeTexBrick")
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Color1"].default_value = rgb(col); br.inputs["Color2"].default_value = rgb(shade(col, 0.82))
        br.inputs["Mortar"].default_value = rgb(shade(col, 0.45)); br.inputs["Mortar Size"].default_value = 0.008
        br.inputs["Brick Width"].default_value = 2.4; br.inputs["Row Height"].default_value = 0.32
        Lk.new(tc.outputs["Object"], br.inputs["Vector"]); Lk.new(br.outputs["Color"], b.inputs["Base Color"])
        Lk.new(br.outputs["Fac"], bp.inputs["Height"]); bp.inputs["Strength"].default_value = 0.4; bp.inputs["Distance"].default_value = -0.01
        _set(b, "Roughness", 0.62)
    else:  # cobbles
        v = N.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 5.5
        v2 = N.new("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value = 5.5
        Lk.new(tc.outputs["Object"], v.inputs["Vector"]); Lk.new(tc.outputs["Object"], v2.inputs["Vector"])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Max"].default_value = 0.06
        Lk.new(v.outputs["Distance"], mr.inputs["Value"])
        tint = N.new("ShaderNodeMixRGB"); tint.inputs["Color1"].default_value = rgb(shade(col, 0.86)); tint.inputs["Color2"].default_value = rgb(shade(col, 1.08))
        Lk.new(v2.outputs["Color"], tint.inputs["Fac"])
        mix.inputs["Color1"].default_value = rgb(shade(col, 0.5))
        Lk.new(mr.outputs["Result"], mix.inputs["Fac"]); Lk.new(tint.outputs["Color"], mix.inputs["Color2"])
        Lk.new(mix.outputs["Color"], b.inputs["Base Color"])
        Lk.new(mr.outputs["Result"], bp.inputs["Height"]); bp.inputs["Strength"].default_value = 0.8; bp.inputs["Distance"].default_value = 0.04
        _set(b, "Roughness", 0.8)
    Lk.new(bp.outputs["Normal"], b.inputs["Normal"])
    if LOOK == "clay":
        clay_finish(nt, b, "ground", rough=0.7 if indoor else 0.82)
    MATS[key] = m
    return m


# ---------------------------------------------------------------- mesh helpers
COL = None   # current collection
ROOT = None  # Y-up root


def _obj(name, mesh, parent, p=(0, 0, 0), r=(0, 0, 0), s=(1, 1, 1), material=None, smooth=True):
    o = bpy.data.objects.new(name, mesh)
    COL.objects.link(o)
    o.parent = parent or ROOT
    o.rotation_mode = "ZYX"
    o.location, o.rotation_euler, o.scale = p, r, (s, s, s) if isinstance(s, (int, float)) else s
    if mesh is not None and hasattr(mesh, "polygons"):
        if smooth:
            for poly in mesh.polygons:
                poly.use_smooth = True
        if material:
            mesh.materials.append(material)
    return o


def empty(parent=None, p=(0, 0, 0), r=(0, 0, 0), s=1.0, name="grp"):
    return _obj(name, None, parent, p, r, s)


def _mesh_from_bm(bm, name):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return me


Y_UP = Matrix.Rotation(-pi / 2, 4, "X")  # turn Blender's Z-axis primitives so their axis is +Y


# ---- hand-made shapes (clay look): nothing a person rolls or presses is exactly round or flat ----
_lump_n = [0]


def lump_off(seed=None):
    if seed is None:
        _lump_n[0] += 1
        seed = _lump_n[0] * 1.37
    return Vector((hash01(seed) * 40, hash01(seed + 0.31) * 40, hash01(seed + 0.77) * 40))


def lump_d(co, size, off, amount=1.0):
    """How far the surface is pushed in or out at a point: two sizes of soft dent, sized to the piece."""
    wl = min(size, 1.2)  # on a big piece the dents stay thumb sized
    a = min(0.014 * size, 0.022) * amount
    p = Vector(co)
    return a * mnoise.noise(p * (2.4 / wl) + off) + 0.35 * a * mnoise.noise(p * (7.0 / wl) + off * 1.7)


def lumpy(bm, amount=1.0):
    if LOOK != "clay" or amount <= 0 or not bm.verts:
        return
    bm.normal_update()
    size = max(max(v.co[i] for v in bm.verts) - min(v.co[i] for v in bm.verts) for i in range(3))
    off = lump_off()
    for v in bm.verts:
        v.co += v.normal * lump_d(v.co, size, off, amount)


def _lathe(pts, seg):
    """Spin (radius, y) points round the Y axis; flat caps close both ends."""
    bm = bmesh.new()
    loops = [[bm.verts.new((r * cos(2 * pi * j / seg), y, r * sin(2 * pi * j / seg))) for j in range(seg)] for r, y in pts]
    for a, b in zip(loops, loops[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(loops[0]); bm.faces.new(loops[-1][::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def m_ball(rad, seg=32, lump=1.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=rad, matrix=Y_UP)
    lumpy(bm, lump)
    return _mesh_from_bm(bm, "ball")


def m_cyl(r_bottom, r_top, h, seg=28, lump=1.0):
    if LOOK != "clay" or min(r_bottom, r_top) < 1e-3 or seg <= 8:  # cones and flat-sided roofs stay simple
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=max(r_bottom, 1e-4), radius2=max(r_top, 1e-4), depth=h, matrix=Y_UP)
        return _mesh_from_bm(bm, "cyl")
    # a rolled piece: rounded rims and enough rings along its length to bend a little
    eb, et = min(r_bottom * 0.45, h * 0.3, 0.05), min(r_top * 0.45, h * 0.3, 0.05)
    pts = [(r_bottom - eb, -h / 2)] + [(r_bottom - eb + eb * sin(a), -h / 2 + eb * (1 - cos(a))) for a in (pi / 6, pi / 3, pi / 2)]
    n = max(1, min(10, int(math.ceil((h - eb - et) / 0.2))))
    pts += [(lerp(r_bottom, r_top, i / n), lerp(-h / 2 + eb, h / 2 - et, i / n)) for i in range(1, n + 1)]
    pts += [(r_top - et + et * cos(a), h / 2 - et * (1 - sin(a))) for a in (pi / 6, pi / 3, pi / 2)]
    bm = _lathe(pts, seg)
    lumpy(bm, lump)
    me = _mesh_from_bm(bm, "cyl")
    me["rounded"] = 1
    return me


def m_box(sx, sy, sz, bevel=0.0, lump=1.0):
    if LOOK != "clay" or bevel <= 0:
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
        return _mesh_from_bm(bm, "box")
    # a pressed slab: rounded edges and corners, and a grid fine enough to carry dents
    h = (sx / 2, sy / 2, sz / 2)
    r = min(bevel, min(h) * 0.9)

    def axis(hh):
        mid = max(1, min(7, int(math.ceil(2 * (hh - r) / 0.24))))
        inner = [-(hh - r) + 2 * (hh - r) * i / mid for i in range(mid + 1)]
        band = [hh - r + r * t for t in (1 / 3, 2 / 3, 1.0)]
        return [-b for b in reversed(band)] + inner + band

    ax = [axis(hh) for hh in h]
    bm = bmesh.new()
    seen = {}

    def vert(p):
        k = (round(p[0], 6), round(p[1], 6), round(p[2], 6))
        if k not in seen:
            seen[k] = bm.verts.new(p)
        return seen[k]

    for a in range(3):
        u, w = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            def pt(i, j):
                p = [0.0, 0.0, 0.0]
                p[a], p[u], p[w] = s * h[a], ax[u][i], ax[w][j]
                return vert(p)
            for i in range(len(ax[u]) - 1):
                for j in range(len(ax[w]) - 1):
                    q = (pt(i, j), pt(i + 1, j), pt(i + 1, j + 1), pt(i, j + 1))
                    bm.faces.new(q if s > 0 else q[::-1])
    for v in bm.verts:  # pull everything within r of an edge onto a round
        inner = Vector([clamp(v.co[i], -(h[i] - r), h[i] - r) for i in range(3)])
        d = v.co - inner
        if d.length > 1e-9:
            v.co = inner + d.normalized() * r
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    lumpy(bm, lump)
    me = _mesh_from_bm(bm, "box")
    me["rounded"] = 1
    return me


def m_torus(R, r, arc=2 * pi, nu=40, nv=12, lump=0.6):
    bm = bmesh.new()
    closed = arc >= 2 * pi - 1e-4
    cols = nu if closed else nu + 1
    rings = [[bm.verts.new(((R + r * cos(2 * pi * j / nv)) * cos(arc * i / nu), (R + r * cos(2 * pi * j / nv)) * sin(arc * i / nu), r * sin(2 * pi * j / nv)))
              for j in range(nv)] for i in range(cols)]
    for i in range(nu):
        a, b = rings[i], rings[(i + 1) % cols]
        for j in range(nv):
            bm.faces.new((a[j], b[j], b[(j + 1) % nv], a[(j + 1) % nv]))
    if not closed:
        bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    lumpy(bm, lump)
    return _mesh_from_bm(bm, "torus")


def profile_radius(shape, y):
    """Catmull-Rom through the control points: a smooth silhouette instead of a polyline."""
    P = LIB.SHAPES.get(shape, LIB.SHAPES["fig"])
    ys = [p[1] for p in P]
    if y <= min(ys) or y >= max(ys):
        return 0.0
    for i in range(1, len(P)):
        if P[i][1] > P[i - 1][1] and P[i - 1][1] <= y <= P[i][1]:
            p0, p1, p2, p3 = P[max(0, i - 2)], P[i - 1], P[i], P[min(len(P) - 1, i + 1)]
            t = (y - p1[1]) / (p2[1] - p1[1])
            r = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t * t + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t ** 3)
            return max(0.0, r)
    return 0.0


def m_revolve(shape, y0=None, y1=None, inflate=0.0, rings=56, seg=64, field=None):
    """`field` = (size, offset) of a character's dent pattern. The skin and every layer wrapped
    round it use the same one, so clothes follow the lumps of the body underneath."""
    P = LIB.SHAPES.get(shape, LIB.SHAPES["fig"])
    lo, hi = min(p[1] for p in P), max(p[1] for p in P)
    a, b = (lo if y0 is None else max(lo, y0)), (hi if y1 is None else min(hi, y1))
    bm = bmesh.new()
    loops = []
    for i in range(rings + 1):
        y = lerp(a, b, i / rings)
        r0 = profile_radius(shape, y)
        r = max(r0 + inflate, 1e-3)
        ring = []
        for j in range(seg):
            c, s = cos(2 * pi * j / seg), sin(2 * pi * j / seg)
            d = lump_d((r0 * c, y, r0 * s), *field) * clamp(r0 / 0.06) if field else 0.0
            ring.append(bm.verts.new(((r + d) * c, y, (r + d) * s)))
        loops.append(ring)
    for i in range(rings):
        for j in range(seg):
            bm.faces.new((loops[i][j], loops[i][(j + 1) % seg], loops[i + 1][(j + 1) % seg], loops[i + 1][j]))
    bm.faces.new(loops[0]); bm.faces.new(loops[-1][::-1])
    return _mesh_from_bm(bm, "body")


def add_bevel(o, width, segs=3):
    if o.data.get("rounded"):  # clay pieces are already built with round edges
        return
    md = o.modifiers.new("bevel", "BEVEL")
    md.width, md.segments, md.limit_method = width, segs, "ANGLE"
    md.angle_limit = math.radians(40)
    try:
        o.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    except Exception:
        pass


def point_light(parent, p, col, power, rad):
    ld = bpy.data.lights.new("pl", "POINT")
    ld.color, ld.energy, ld.shadow_soft_size = rgb(col)[:3], power, max(0.03, rad)
    return _obj("pl", ld, parent, p)


CLEAN = ("eye", "glow", "glass", "mouth")  # materials whose shapes stay exact (beads, lamps, glass)
CHEAP = False  # True while building the far, out-of-focus backdrop: plain shapes are enough there


def build_parts(parts, main, parent):
    """Instantiate library part dicts under `parent`. `main` replaces colour 'C'."""
    for d in parts:
        k = d["k"]
        col = main if d.get("c") in ("C", None) else d["c"]
        m = d.get("m", "clay")
        rich = LOOK == "clay" and not CHEAP  # near enough to be seen: build it the way a model maker would
        if k == "group":
            g = empty(parent, d["p"], d["r"], d["s"])
            build_parts(d["parts"], main, g)
        elif k == "ref":
            g = empty(parent, d["p"], (0, 0, 0), d["s"])
            dc, ps = LIB.PROPS[d["name"]]
            build_parts(ps, d.get("c") or (main if main else dc), g)
        elif k == "light":
            point_light(parent, d["p"], d["c"], d["power"], d["rad"])
        elif k == "box":
            w = max(0.004, min(d["s"]) * d.get("bevel", 0.12))
            if LOOK == "clay":  # softer edges: a slab cut from clay, not a machined block
                w = min(max(w, min(d["s"]) * 0.18), 0.06)
            o = _obj("box", m_box(*d["s"], bevel=0.0 if CHEAP else w, lump=0.0 if m in CLEAN else 1.0), parent, d["p"], d["r"], 1,
                     SETS.material(col, m, d["s"]) if rich else mat(col, m))
            add_bevel(o, w)
        elif k == "ball":
            if rich and m == "leaf" and d["rad"] >= 0.2:  # a tree crown or bush: balled-up lumps, not one smooth ball
                _obj("clump", SETS.clump(d["rad"]), parent, d["p"], (0, 0, 0), d["s"], mat(col, m))
            else:
                _obj("ball", m_ball(d["rad"], lump=0.0 if m in CLEAN or CHEAP else 1.0), parent, d["p"], (0, 0, 0), d["s"], mat(col, m))
        elif k == "cyl":
            wm = SETS.material(col, m, (d["rad"], d["h"] * 10, d["rad"])) if rich else mat(col, m)
            if rich and m == "wood" and d["rad"] >= 0.05 and d["r2"] > 1e-3:  # trunks, posts, barrels: bark or staves
                _obj("trunk", SETS.trunk(d["rad"], d["r2"], d["h"]), parent, d["p"], d["r"], 1, wm)
            else:
                o = _obj("cyl", m_cyl(d["rad"], d["r2"], d["h"], lump=0.0 if m in CLEAN else 1.0), parent, d["p"], d["r"], 1, wm)
                add_bevel(o, min(d["rad"], d["h"]) * 0.12, 2)
        elif k == "cone":
            if rich and m == "roof" and d.get("seg", 24) == 4:  # a house roof: rows of pressed-on tiles over a dark base
                _obj("cone", m_cyl(d["rad"] * 0.97, 0.0, d["h"], 4), parent, d["p"], d["r"], 1, mat(shade(col, 0.55), m), smooth=False)
                _obj("tiles", SETS.roof(d["rad"], d["h"]), parent, d["p"], d["r"], 1, mat(col, m))
            else:
                _obj("cone", m_cyl(d["rad"], 0.0, d["h"], d.get("seg", 24)), parent, d["p"], d["r"], 1, mat(col, m), smooth=d.get("seg", 24) > 8)
        elif k == "torus":
            _obj("torus", m_torus(d["R"], d["rad"], d.get("arc", 2 * pi)), parent, d["p"], d["r"], 1, mat(col, m))


def build_prop(kind, color, parent, p=(0, 0, 0), r=(0, 0, 0), s=1.0):
    dc, parts = LIB.PROPS.get(kind, LIB.PROPS["box"])
    g = empty(parent, p, r, s, "prop")
    build_parts(parts, color or dc, g)
    return g


# ---------------------------------------------------------------- character
def extra(model, name):
    for e in model.get("extras", []):
        if e.split(":")[0] == name:
            return e.split(":")[1] if ":" in e else ""
    return None


class Limb:
    """A bent tube (shoulder -> elbow -> hand) as a bezier curve, re-posed every frame."""

    def __init__(self, parent, color, radius=0.021):
        cu = bpy.data.curves.new("limb", "CURVE")
        if LOOK == "clay":
            radius *= 1.25  # rolled clay over wire is chunkier than a drawn line
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", radius, 5, True
        cu.resolution_u = 10
        sp = cu.splines.new("BEZIER")
        sp.bezier_points.add(2)
        for bp in sp.bezier_points:
            bp.handle_left_type = bp.handle_right_type = "AUTO"
        cu.materials.append(mat(color, "clay"))
        self.pts = sp.bezier_points
        self.obj = _obj("limb", cu, parent)

    def pose(self, a, b, bend):
        a, b = Vector(a), Vector(b)
        mid = (a + b) / 2 + Vector(bend)
        for bp, co in zip(self.pts, (a, mid, b)):
            bp.co = co


class Character:
    def __init__(self, model, st, x, z, other_x, seed, total, speaker):
        self.m, self.st, self.x, self.z, self.other_x, self.seed, self.total, self.is_speaker = model, st, x, z, other_x, seed, total, speaker
        sh = self.shape = model["shape"]
        self.H = model.get("height", 1.0)
        self.faceY = model.get("face", 0.56)
        self.R = profile_radius(sh, 0.42)
        self.Rf = profile_radius(sh, self.faceY)
        self.chest = max(0.2, self.faceY - 0.3)
        self.Rc = profile_radius(sh, self.chest)
        skin, limb = model["color"], model.get("limb", "#4a3a2c")
        global BOILING
        BOILING = True  # a puppet is handled between frames, so its finger marks keep changing
        # One dent pattern per character, the same in every shot: it is the same puppet.
        ident = sum(ord(ch) * (i + 1) for i, ch in enumerate(st["who"])) % 9973
        _lump_n[0] = 1000 + ident
        P = LIB.SHAPES.get(sh, LIB.SHAPES["fig"])
        self.field = None
        if LOOK == "clay":
            self.field = (max(max(p[1] for p in P) - min(p[1] for p in P), 2 * max(p[0] for p in P)), lump_off(ident * 0.731))
        self.root = empty(None, (x, 0, z), s=self.H, name="char")
        self.body = empty(self.root, (0, LEG, 0), name="body")
        _obj("skin", m_revolve(sh, field=self.field), self.body, material=skin_mat(sh, skin))
        w = model.get("wrap")
        if w:
            _obj("wrap", m_revolve(sh, w["from"], w["to"], 0.014, field=self.field), self.body, material=mat(w["color"], "cloth"))
            # a rolled hem so clothing has thickness
            _obj("hem", m_torus(profile_radius(sh, w["to"]) + 0.016, 0.014), self.body, (0, w["to"], 0), (pi / 2, 0, 0), 1, mat(shade(w["color"], 0.9), "cloth"))
            if w.get("straps"):
                for sx in (-0.27, 0.27):
                    yy = w["to"] + 0.09
                    zz = math.sqrt(max(0.001, profile_radius(sh, yy) ** 2 - sx * sx)) * 0.99 + self.dz(sx, yy)
                    o = _obj("strap", m_box(0.05, 0.2, 0.02, bevel=0.006), self.body, (sx, yy, zz), (-0.15, 0, 0), 1, mat(w["color"], "cloth"))
                    add_bevel(o, 0.006)
        self._face(skin)
        self._top()
        self._extras()
        self.armL, self.armR = Limb(self.body, limb), Limb(self.body, limb)
        self.handL, self.handR = self._glove(-1), self._glove(1)
        feet = extra(model, "boots") or limb
        self.legs, self.feet = [], []
        for lx in (-0.11, 0.11):
            self.legs.append(Limb(self.root, limb, 0.023))
            f = empty(self.root, name="foot")
            shoe = extra(model, "boots") or model.get("shoe", "#c8433a")
            _obj("upper", m_ball(0.07), f, (0, 0.012, 0), s=(1, 0.66, 1.6), material=mat(shoe, "cloth"))
            _obj("sole", m_ball(0.074), f, (0, -0.018, 0), s=(1, 0.3, 1.62), material=mat("#f4f1ea", "clay"))
            _obj("toe", m_ball(0.05), f, (0, 0.0, 0.07), s=(1, 0.6, 0.8), material=mat("#f4f1ea", "clay"))
            self.feet.append((lx, f))
        self.prop = build_prop(st["holds"], st.get("holds_color"), self.body, s=1.5 / max(0.75, self.H)) if st.get("holds") else None
        BOILING = False

    def dz(self, x, y):
        """How far this character's lumps push the body surface out at (x, y) on its front."""
        if not self.field:
            return 0.0
        r = profile_radius(self.shape, y)
        return lump_d((x, y, math.sqrt(max(1e-4, r * r - x * x))), *self.field) * clamp(r / 0.06)

    # -- construction
    def _glove(self, side):
        g = empty(self.body, name="hand")
        wm = mat("#f7f4ee", "cloth")
        _obj("palm", m_ball(0.058), g, s=(1, 1.05, 0.9), material=wm)
        _obj("thumb", m_ball(0.026), g, (-side * 0.045, 0.03, 0.02), s=(1, 1.3, 1), material=wm)
        for i, fx in enumerate((-0.03, 0.0, 0.03)):
            _obj("finger", m_ball(0.024), g, (fx, 0.05 - abs(fx) * 0.25, 0.012), s=(1, 1.35, 1), material=wm)
        _obj("cuff", m_torus(0.04, 0.016), g, (0, -0.045, 0), (pi / 2, 0, 0), 1, wm)
        return g

    def _face(self, skin):
        m = self.m
        self.eyeX = min(0.13, self.Rf * 0.42)
        eyeR = self.eyeR = 0.078
        self.eyeZ = math.sqrt(max(1e-4, self.Rf ** 2 - self.eyeX ** 2)) - 0.014 + max(self.dz(-self.eyeX, self.faceY), self.dz(self.eyeX, self.faceY))
        self.eyes = []
        bushy = extra(m, "bushy_brows")
        bcol = bushy or "#2b1d14"
        for s in (-1, 1):
            g = empty(self.body, (s * self.eyeX, self.faceY, self.eyeZ), name="eye")
            _obj("sclera", m_ball(eyeR, lump=0), g, s=(1, 1, 0.78), material=mat("#fbf8f0", "eye"))
            look = empty(g)
            _obj("iris", m_ball(eyeR * 0.58, lump=0), look, (0, 0, eyeR * 0.6), s=(1, 1, 0.5), material=mat(m.get("eye", "#3b2a1c"), "eye"))
            _obj("pupil", m_ball(eyeR * 0.3, lump=0), look, (0, 0, eyeR * 0.86), s=(1, 1, 0.4), material=mat("#050505", "eye"))
            _obj("glint", m_ball(eyeR * 0.1, lump=0), look, (0.02, 0.022, eyeR * 0.99), material=mat("#ffffff", "glow"))
            if LOOK == "clay":  # a rolled rim pressed round each bead eye, the way a clay eye is set in
                _obj("rim", m_torus(eyeR * 0.98, eyeR * 0.17), g, (0, 0, eyeR * 0.2), material=skin_mat(self.shape, skin))
            # upper eyelid: a skin-coloured half shell that rotates down over the eye
            lid = _obj("lid", self._half_shell(eyeR * 1.06), g, s=(1, 1, 0.99), material=skin_mat(self.shape, skin))
            brow = _obj("brow", m_cyl(0.028 if bushy is not None else 0.016, 0.028 if bushy is not None else 0.016, 0.15 if bushy is not None else 0.13),
                        self.body, material=mat(bcol, "cloth" if bushy is not None else "clay"))
            add_bevel(brow, 0.012, 3)
            self.eyes.append((s, g, look, lid, brow))
        for s in (-1, 1):  # cheek blush
            bx = min(self.Rf * 0.72, self.eyeX + 0.13)
            by = self.faceY - 0.11
            bz = math.sqrt(max(1e-4, profile_radius(self.shape, by) ** 2 - bx * bx)) - 0.012 + self.dz(s * bx, by)
            _obj("blush", m_ball(0.05), self.body, (s * bx, by, bz), s=(1, 0.7, 0.35), material=mat("#f08a8a", "clay" if LOOK == "clay" else "paper"))
        my = self.faceY - 0.19
        self.mouth = empty(self.body, (0, my, profile_radius(self.shape, my) - 0.006 + self.dz(0, my)), name="mouth")
        self.m_open = empty(self.mouth)
        _obj("cavity", m_ball(0.075, lump=0), self.m_open, s=(1, 1, 0.32), material=mat("#3a0f14", "mouth"))
        self.teeth = _obj("teeth", m_ball(0.05, lump=0), self.m_open, s=(1, 0.3, 0.3), material=mat("#fbf8f0", "eye"))
        self.tongue = _obj("tongue", m_ball(0.04), self.m_open, s=(1, 0.4, 0.3), material=mat("#d9606a", "clay"))
        self.lips = _obj("lips", m_torus(0.078, 0.012), self.m_open, material=skin_mat(self.shape, shade(skin, 0.8)))
        self.smile = _obj("smile", m_torus(0.075, 0.011, pi * 0.7, 20, 8), self.mouth, material=mat("#3a0f14", "mouth"))

    @staticmethod
    def _half_shell(r):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=r, matrix=Y_UP)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -1e-5], context="VERTS")
        return _mesh_from_bm(bm, "lid")

    def _top(self):
        top = self.m.get("top", {"kind": "stem"})
        p = LIB.SHAPE_TOP.get(self.shape, 1.0)
        c = top.get("color", "#4c8b3a")
        k = top.get("kind", "stem")
        self.top = g = empty(self.body, (0, p - 0.02, 0), name="top")
        leaf = lambda parent, r, pos, sc: _obj("leaf", m_ball(r), parent, pos, s=sc, material=mat(c, "leaf"))
        if k == "leaves":
            for i in range(5):
                leaf(empty(g, r=(0, i * 1.257, 0.75)), 0.11, (0, 0.12, 0), (0.35, 1.25, 0.8))
        elif k == "ponytail":
            g.location = (0, p - 0.02, -0.04); g.rotation_euler = (-0.7, 0, 0)
            for a in (-0.35, 0, 0.35):
                leaf(empty(g, r=(0, 0, a)), 0.12, (0, 0.2, 0), (0.4, 1.7, 0.6))
        elif k == "tuft":
            g.rotation_euler = (-0.25, 0, 0)
            for a in (-0.5, -0.15, 0.2, 0.55):
                _obj("tuft", m_cyl(0.04, 0.005, 0.2), empty(g, r=(0.2, 0, a)), (0, 0.09, 0), material=mat(c, "leaf"))
        elif k == "calyx":
            for i in range(6):
                leaf(empty(g, r=(0, i * 1.047, 1.25)), 0.1, (0, 0.1, 0), (0.4, 1.2, 0.25))
            _obj("stem", m_cyl(0.02, 0.02, 0.08), g, (0, 0.05, 0), material=mat("#6b4a2a", "wood"))
        elif k == "crown":
            for i in range(7):
                _obj("spike", m_cyl(0.05, 0.005, 0.38), empty(g, r=(0, i * 0.9, 0.35 + (i % 2) * 0.2)), (0, 0.19, 0), material=mat(c, "leaf"))
        elif k == "stem":
            g.rotation_euler = (0, 0, 0.15)
            _obj("stem", m_cyl(0.022, 0.032, 0.11), g, (0, 0.05, 0), material=mat(top.get("color", "#6b4a2a"), "wood"))

    def _extras(self):
        m, sh, fy = self.m, self.shape, self.faceY
        pr = lambda y: profile_radius(sh, y)
        if extra(m, "glasses") is not None:
            g = empty(self.body, (0, fy, self.eyeZ + 0.065))
            for s in (-1, 1):
                _obj("rim", m_torus(0.098, 0.011), g, (s * self.eyeX, 0, 0), material=mat("#22242a", "metal"))
            _obj("bridge", m_box(max(0.02, self.eyeX * 2 - 0.19), 0.012, 0.012), g, material=mat("#22242a", "metal"))
        mo = extra(m, "moustache")
        if mo is not None:
            for s in (-1, 1):
                _obj("mo", m_ball(0.05), self.body, (s * 0.05, fy - 0.12, pr(fy - 0.12) + 0.005 + self.dz(s * 0.05, fy - 0.12)), s=(1.3, 0.35, 0.4), material=mat(mo or "#1c1410", "cloth"))

        def ring(y, col, r, n, preset):
            for i in range(n):
                a = -1.15 + 2.3 * i / (n - 1)
                yy = y - 0.05 * cos(a)
                rr = pr(y) + 0.015 + self.dz(sin(a) * pr(yy), yy)
                _obj("bead", m_ball(r, 16, lump=0.0 if preset in CLEAN else 1.0), self.body, (sin(a) * rr, yy, cos(a) * rr), material=mat(col, preset))
        if extra(m, "pearls") is not None: ring(fy - 0.27, "#f6f1e6", 0.027, 11, "eye")
        if extra(m, "chain") is not None: ring(fy - 0.27, "#e0b93a", 0.016, 15, "metal")
        if extra(m, "whistle") is not None:
            ring(fy - 0.33, "#d9d9d9", 0.01, 15, "cloth")
            build_prop("whistle", None, self.body, (0, fy - 0.4, pr(fy - 0.4) + 0.03), s=0.7)
        sc = extra(m, "headscarf")
        if sc is not None:
            col = sc or "#2a9d9d"
            _obj("scarf", m_revolve(sh, fy + 0.17, None, 0.016), self.body, material=mat(col, "cloth"))
            _obj("scarfhem", m_torus(pr(fy + 0.17) + 0.018, 0.018), self.body, (0, fy + 0.17, 0), (pi / 2, 0, 0), 1, mat(shade(col, 0.85), "cloth"))
            _obj("knot", m_ball(0.06), self.body, (pr(fy + 0.2) * 0.9, fy + 0.2, 0.05), s=(1, 1.3, 0.7), material=mat(col, "cloth"))
        bd = extra(m, "bandana")
        if bd is not None:
            col = bd or "#c8322b"
            _obj("band", m_torus(pr(0.9) + 0.012, 0.028), self.body, (0, 0.9, 0), (pi / 2, 0, 0), 1, mat(col, "cloth"))
            _obj("bknot", m_ball(0.04), self.body, (pr(0.9) + 0.03, 0.9, 0.03), material=mat(col, "cloth"))
        bp = extra(m, "backpack")
        if bp is not None:
            o = _obj("pack", m_box(0.3, 0.34, 0.16, bevel=0.04), self.body, (0, 0.42, -pr(0.42) - 0.05), material=mat(bp or "#f2c230", "cloth"))
            add_bevel(o, 0.04, 4)
        ht = extra(m, "hat")
        if ht is not None:
            g = empty(self.body, (0, LIB.SHAPE_TOP.get(sh, 1.0) - 0.06, 0))
            _obj("brim", m_cyl(0.2, 0.2, 0.02), g, material=mat(ht or "#333333", "cloth"))
            _obj("crown", m_cyl(0.12, 0.12, 0.14), g, (0, 0.07, 0), material=mat(ht or "#333333", "cloth"))
        ti = extra(m, "tie")
        if ti is not None:
            _obj("tie", m_box(0.05, 0.16, 0.015, bevel=0.005), self.body, (0, fy - 0.36, pr(fy - 0.36) + 0.02 + self.dz(0, fy - 0.36)), material=mat(ti or "#b3402e", "cloth"))

    # -- per-frame pose
    def update(self, frame, mouth):
        st, R, Rc, chest, fy, seed = self.st, self.R, self.Rc, self.chest, self.faceY, self.seed
        t = frame / FPS
        g = st.get("gesture", "idle")
        e = LIB.EMOTIONS.get(st.get("emotion", "neutral"), LIB.EMOTIONS["neutral"])
        speaking = self.is_speaker and mouth > 0.05
        x = self.x
        bodyY, rotX, rotZ, yawAdd, xOff, walking = 0.0, 0.0, 0.0, 0.0, 0.0, False
        squash = 1 + 0.012 * sin(t * 2.2 + seed) + (0.03 * mouth if self.is_speaker else 0)
        idleL = [-(R + 0.09), 0.3 + 0.012 * sin(t * 2 + seed), 0.08]
        idleR = [R + 0.09, 0.3 + 0.012 * sin(t * 2 + seed + 1), 0.08]
        L, Rh = list(idleL), list(idleR)
        prop_at, prop_rot = None, (0, 0, 0)
        if self.is_speaker:  # talking hands, driven a little by the voice
            k = 0.5 + 0.5 * mouth
            Rh = [R + 0.13, 0.42 + 0.08 * k * sin(t * 5.3 + seed), 0.2]
            L = [-(R + 0.11), 0.36 + 0.05 * k * sin(t * 4.1 + seed + 2), 0.16]
            rotX += 0.04 * mouth
        if st.get("holds"):
            Rh = [R + 0.06, chest, 0.24]; prop_at = [R + 0.08, chest + 0.04, 0.3]
        if g == "point": Rh = [0.16, 0.4 + 0.01 * sin(t * 8), R + 0.42]; rotX += 0.06
        elif g == "hold_out": Rh = [0.1, chest + 0.06, Rc + 0.34]; prop_at = [0.1, chest + 0.1, Rc + 0.4]; prop_rot = (-0.2, 0, 0)
        elif g == "clutch":
            L = [-0.11, chest - 0.04, Rc + 0.05]; Rh = [0.11, chest - 0.04, Rc + 0.05]; prop_at = [0, chest - 0.02, Rc + 0.12]; rotX += 0.05
        elif g == "raise": Rh = [R + 0.16, 0.98, 0.16]; prop_at = [R + 0.16, 1.08, 0.18]
        elif g == "hands_up": L = [-(R + 0.2), 0.95, 0.1]; Rh = [R + 0.2, 0.95, 0.1]; bodyY += 0.03
        elif g == "cover_mouth": Rh = [0.04, fy - 0.17, self.Rf + 0.1]
        elif g == "cross_arms": L = [0.13, 0.38, R + 0.04]; Rh = [-0.13, 0.42, R + 0.07]
        elif g == "shrug": L = [-(R + 0.25), 0.5, 0.1]; Rh = [R + 0.25, 0.5, 0.1]; bodyY += 0.02
        elif g == "slump": L = [-(R + 0.04), 0.14, 0.12]; Rh = [R + 0.04, 0.14, 0.12]; rotX += 0.2; squash *= 0.95
        elif g == "wave": Rh = [R + 0.2 + 0.08 * sin(t * 9), 0.96, 0.1]
        elif g == "jump": bodyY += 0.16 * abs(sin(t * 6.5)); L = [-(R + 0.2), 0.9, 0.1]; Rh = [R + 0.2, 0.9, 0.1]; squash *= 1 + 0.06 * sin(t * 13)
        elif g == "tremble": xOff = (hash01(frame + seed) - 0.5) * 0.03; L = [-0.1, 0.42, R + 0.05]; Rh = [0.1, 0.42, R + 0.05]
        elif g == "lean_in": rotX += 0.22
        elif g == "shake_head": yawAdd = 0.38 * sin(t * 9)
        elif g == "nod": rotX += 0.14 * max(0, sin(t * 7))
        elif g == "turn_away": yawAdd = pi * 0.8 * ease(t / 0.6)
        elif g == "peek": rotZ = -0.18 if x < 0 else 0.18; L = [-(R + 0.05), 0.5, 0.2]; Rh = [R + 0.05, 0.5, 0.2]
        elif g == "walk_in":
            k = ease(frame / (self.total * 0.5)); xOff = lerp(-2.4 if x < 0 else 2.4, 0, k); walking = k < 1
        elif g == "walk_out":
            k = ease((frame - self.total * 0.5) / (self.total * 0.5)); xOff = lerp(0, -2.4 if x < 0 else 2.4, k); walking = k > 0
        # settle into the pose with a small overshoot instead of popping
        k = ease_back(frame / 9.0)
        L = [lerp(a, b, k) for a, b in zip(idleL, L)]
        Rh = [lerp(a, b, k) for a, b in zip(idleR, Rh)]
        if LOOK == "clay":
            # A hand re-poses the puppet for every photo and never lands in exactly the same place:
            # tiny offsets that change on each hold. The one being animated gets more of it.
            hold = frame // max(1, STEP)
            amp = 1.0 if (self.is_speaker or g not in ("idle", "cross_arms", "slump", "lean_in", "peek")) else 0.25
            jit = lambda n: (hash01(hold * 7.13 + seed * 3.7 + n) - 0.5) * amp
            L = [v + jit(i) * 0.012 for i, v in enumerate(L)]
            Rh = [v + jit(i + 3) * 0.012 for i, v in enumerate(Rh)]
            rotX += jit(6) * 0.014; rotZ += jit(7) * 0.014; bodyY += jit(8) * 0.004
        if walking:
            bodyY += 0.035 * abs(sin(t * 9)); rotZ += 0.05 * sin(t * 9)
        yaw = 0.0
        if st.get("look") != "camera" and self.other_x is not None:
            yaw = clamp((self.other_x - x) * 0.55, -0.6, 0.6)
        if g == "walk_in" and walking: yaw = 0.9 if x < 0 else -0.9
        if g == "walk_out" and walking: yaw = -0.9 if x < 0 else 0.9
        yaw += yawAdd

        self.root.location = (x + xOff * self.H, 0, self.z)
        self.body.location = (0, LEG + bodyY, 0)
        self.body.rotation_euler = (rotX, yaw, rotZ)
        q = 1 / math.sqrt(squash)
        self.body.scale = (q, squash, q)

        # eyes: blink, emotion, small saccades
        bt = (t + hash01(seed) * 3) % 3.1
        blink = 0.0 if bt < 0.1 else 1.0
        open_ = e["eye"] * blink
        dart = int(t * 1.3 + seed) if st.get("look") != "camera" else 0
        gx = (hash01(dart * 3.1 + seed) - 0.5) * 0.02 + (-yaw * 0.03 if st.get("look") == "camera" else 0.012 * (1 if yaw > 0 else -1 if yaw < 0 else 0))
        gy = (hash01(dart * 5.7 + seed) - 0.5) * 0.012 + (0.02 if st.get("look") == "up" else -0.02 if st.get("look") == "down" else 0)
        for s, grp, look, lid, brow in self.eyes:
            look.location = (gx, gy, 0 if blink else -0.02)  # tuck the glint behind the closed lid
            lid.rotation_euler = (lerp(pi / 2, -1.15, clamp(open_ / 0.9) ** 0.5), 0, 0)
            brow.location = (s * self.eyeX, fy + self.eyeR * (0.95 + (e["eye"] - 1) * 0.5) + 0.04 + e["browY"], self.eyeZ + 0.02)
            brow.rotation_euler = (0, 0, pi / 2 + s * e["brow"] * 0.7)
        mo = clamp(mouth)
        is_open = mo > 0.1
        for o in self.m_open.children_recursive:
            o.hide_render = not is_open
        self.smile.hide_render = is_open
        if is_open:
            self.m_open.scale = (0.85 + 0.25 * mo, 0.28 + mo * 0.95, 1)
            self.teeth.location = (0, 0.045, 0.012)
            self.teeth.scale = (1, 0.3 / (0.28 + mo * 0.95) * 0.6, 0.3)
            self.tongue.location = (0, -0.03, 0.012)
        else:
            c = e["curve"]
            self.smile.rotation_euler = (0, 0, pi * 1.15 if c >= 0 else pi * 0.15)
            self.smile.location = (0, 0.05 if c >= 0 else -0.05, 0)
            self.smile.scale = (1, max(0.25, abs(c)), 1)
        if self.top:
            self.top.rotation_euler.z = (0.15 if self.m.get("top", {}).get("kind", "stem") == "stem" else 0) + 0.05 * sin(t * 2.4 + seed)

        # arms, hands, legs
        self.armL.pose((-R * 0.93, 0.44, 0), L, (-0.05, -0.06, 0.02))
        self.armR.pose((R * 0.93, 0.44, 0), Rh, (0.05, -0.06, 0.02))
        self.handL.location, self.handR.location = L, Rh
        step = 0.05 * sin(t * 9) if walking else 0.0
        for (lx, foot), limb, s in zip(self.feet, self.legs, (step, -step)):
            limb.pose((lx, LEG + 0.06 + bodyY, 0), (lx, 0.06 + max(0, s), s), (0, 0, 0.015))
            foot.location = (lx, 0.04 + max(0, s), s + 0.035)
        if self.prop and prop_at:
            self.prop.location, self.prop.rotation_euler = prop_at, prop_rot


# ---------------------------------------------------------------- set, lights, camera
def stage_xz(st, clip, cast):
    """Where a character stands (x, z). Clay people stand closer together than the fruit cast."""
    if cast.get(st["who"], {}).get("kind") == "person":
        return PEOPLE.place(st, clip["staging"], cast)
    return LIB.SLOT_X.get(st["at"], 0), (-0.7 if st.get("depth") == "back" else 0.5 if st.get("depth") == "front" else 0)


def prop_x(pl, people):
    """Where a prop standing in the scene goes. With clay people the outer spots are pulled in,
    so the camera does not have to back away to keep the prop in the picture."""
    return LIB.SLOT_X.get(pl["at"], 0) * (0.74 if people else 1.0)


def build_set(sd, people=False):
    T = LIB.TIMES.get(sd.get("time", "noon"), LIB.TIMES["noon"])
    indoor = sd.get("kind") == "indoor"
    ground = sd.get("ground") or ("#b08a5e" if indoor else "#b7b0a0")
    wall = sd.get("wall") or "#d9c7a6"
    # world: vertical sky gradient that also lights the scene softly
    w = bpy.context.scene.world or bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange")
    mix = nt.nodes.new("ShaderNodeMixRGB"); bg = nt.nodes.new("ShaderNodeBackground"); out = nt.nodes.new("ShaderNodeOutputWorld")
    mr.inputs["From Min"].default_value = -0.02; mr.inputs["From Max"].default_value = 0.45
    mix.inputs["Color1"].default_value = rgb(T["sky"][0]); mix.inputs["Color2"].default_value = rgb(T["sky"][1])
    bg.inputs["Strength"].default_value = T["amb"] * (1.6 if indoor else 1.5) * ((0.3 if indoor else 0.7) if people else 1.0)
    if people:  # show more of the sky colour behind a low, close camera
        mr.inputs["From Max"].default_value = 0.2
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], mix.inputs["Fac"]); nt.links.new(mix.outputs["Color"], bg.inputs["Color"]); nt.links.new(bg.outputs[0], out.inputs["Surface"])

    sun = bpy.data.lights.new("sun", "SUN")
    clay = LOOK == "clay"  # a tabletop set is lit by big soft lamps close by: wider, softer shadows
    # strongly coloured light (dusk) turns clay skin orange: with people, pull it a third of the way to white
    sun.color, sun.energy, sun.angle = ([0.35 + 0.65 * c for c in rgb(T["sun"])[:3]] if people else rgb(T["sun"])[:3]), T["sun_e"] * (0.6 if indoor else 1.35) * (0.42 if people else 1), math.radians(34 if people else 24 if clay else 9)
    so = _obj("sun", sun, None)
    look_at(so, T["dir"], (0, 0, 0))
    fill = bpy.data.lights.new("fill", "AREA")
    fill.color, fill.energy, fill.size = rgb(T["sky"][1])[:3], (700 if indoor else 160) * T["amb"] * (1.25 if clay else 1), 5.0
    look_at(_obj("fill", fill, None), (-3.5, 2.5, 5), (0, 0.8, 0))
    rim = bpy.data.lights.new("rim", "AREA")  # back light: separates characters from the set
    rim.color, rim.energy, rim.size = ([0.35 + 0.65 * c for c in rgb(T["sun"])[:3]] if people else rgb(T["sun"])[:3]), 260 * T["amb"], 3.0
    look_at(_obj("rim", rim, None), (2.6, 3.2, -2.6), (0, 0.8, 0))
    if people:  # a tabletop shoot: one big soft lamp close by, front left and above, does most of the work
        soft = bpy.data.lights.new("soft", "AREA")
        soft.color, soft.energy, soft.size = [0.5 + 0.5 * c for c in rgb(T["sun"])[:3]], (0 if indoor else 880) * T["amb"], 4.5
        look_at(_obj("soft", soft, None), (-2.8, 3.6, 4.4), (0, 0.9, 0))
        rim.energy *= 1.8
        fill.energy *= 0.32 if indoor else 0.8

    _obj("ground", m_box(40, 0.2, 40), None, (0, -0.1, 0), material=(SETS.wood(ground, 0, 3.1) if indoor else PEOPLE.ground(ground, indoor)) if people else ground_mat(ground, indoor), smooth=False)
    seed = sum(map(ord, json.dumps(sd, sort_keys=True))) % 997
    SETS.reseed(seed)  # the same place is dressed the same way in every shot
    if indoor:
        wm = SETS.wall(wall) if clay else mat(wall, "plaster")
        _obj("wall", m_box(9, 6, 0.2), None, (0, 3, -3.5), material=wm, smooth=False)
        o = _obj("skirting", m_box(9, 0.22, 0.06, bevel=0.015), None, (0, 0.11, -3.37), material=SETS.wood("#6b4a2a", 1) if clay else mat("#6b4a2a", "wood")); add_bevel(o, 0.015)
        sides = [_obj("side", m_box(6, 6, 0.2), None, (sx * 2.7, 3, -1), (0, -sx * pi / 2.6, 0), material=wm, smooth=False) for sx in (-1, 1)]
        if clay:
            SETS.room(wall, sides)
        ceil = bpy.data.lights.new("ceil", "AREA")
        ceil.color, ceil.energy, ceil.size = rgb(T["sun"])[:3], 2600 * T["amb"] * (0.26 if people else 1), 3.5
        look_at(_obj("ceil", ceil, None), (0, 4.2, 1.5), (0, 0.6, 0))
        key = bpy.data.lights.new("key", "AREA")  # warm "window" key from the front left
        key.color, key.energy, key.size = rgb("#ffd9a8")[:3], 1500 * T["amb"] * (0.6 if people else 1), 3.0 if people else 2.0
        look_at(_obj("key", key, None), (-2.2, 2.4, 3.2), (0, 0.7, 0))
    global CHEAP
    if not indoor:
        CHEAP = True  # the far street is out of focus: plain shapes, no hand-shaping
        hz = lambda i: hash01(seed + i * 1.7)
        if clay:
            SETS.hills()
        pal = ("#e7c9a0", "#d9b8a0", "#cfd8c0", "#e2d3b5", "#c9d3dc")
        for i in range(9):
            px = -7.5 + i * 1.9 + (hz(i) - 0.5) * 0.8
            g = empty(None, (px, 0, -7.5 - hz(i + 20) * 2.5), (0, (hz(i + 40) - 0.5) * 0.8, 0), 1.0 + hz(i + 60) * 0.7, "far")
            if hz(i + 80) < 0.7:
                build_parts(LIB.ELEMENTS["tall_house" if hz(i + 90) < 0.45 else "house"][1], pal[int(hz(i + 100) * 5) % 5], g)
            else:
                build_parts(LIB.ELEMENTS["tree"][1], "#5c9b45", g)
        if sd.get("time") not in ("night",):
            for i in range(3):
                g = empty(None, (-6.5 + i * 6 + hz(i + 200) * 2.5, 9.5 + hz(i + 220) * 3.0, -15 - hz(i + 240) * 3), s=1.5 + hz(i + 260) * 1.0, name="cloudfar")
                build_parts([LIB.S(0.6), LIB.S(0.45, (0.65, -0.08, 0)), LIB.S(0.42, (-0.62, -0.1, 0)), LIB.S(0.38, (0.2, 0.3, 0))], "#ffffff", g)
    CHEAP = False
    for o in bpy.data.objects:
        top = o
        while top.parent and top.parent is not ROOT:
            top = top.parent
        if top.name.startswith(("far", "cloudfar")) and hasattr(o, "visible_shadow"):
            o.visible_shadow = False
            if o.type == "LIGHT":
                o.hide_render = True  # distant window glows stay emissive; their lamps are not worth the cost
    for spec in sd.get("elements", []):
        head, _, color = spec.partition(":")
        name, _, slot = head.partition("@")
        if name not in LIB.ELEMENTS:
            print("WARN unknown set piece", name); continue
        px, pz = LIB.BG_SLOT.get(slot or "bc", LIB.BG_SLOT["bc"])
        rot_y = 0.35 if px < -1 else -0.35 if px > 1 else 0
        g = empty(None, (px, 0, pz), (0, rot_y, 0), name=name)
        dc, parts = LIB.ELEMENTS[name]
        build_parts(parts, color or dc, g)
    if clay and not indoor:
        SETS.scatter(sd)


def look_at(o, pos, target):
    """Aim an object's -Z at target with +Y up (camera / light convention), in the Y-up root space."""
    p, t = Vector(pos), Vector(target)
    z = (p - t).normalized()
    xa = Vector((0, 1, 0)).cross(z)
    xa = xa.normalized() if xa.length > 1e-6 else Vector((1, 0, 0))
    ya = z.cross(xa)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Matrix((xa, ya, z)).transposed().to_quaternion()
    o.location = p


DIST = {"wide": 7.4, "medium": 4.9, "close": 3.3, "extreme_close": 2.2, "low_wide": 6.4}


class Cam:
    def __init__(self, clip, cast):
        self.clip, self.cast = clip, cast
        cd = bpy.data.cameras.new("cam")
        cd.sensor_fit, cd.sensor_height = "VERTICAL", 24.0
        cd.lens = 12.0 / math.tan(math.radians(20))  # 40 deg vertical field of view
        cd.dof.use_dof = True
        self.obj = _obj("cam", cd, None)
        bpy.context.scene.camera = self.obj

    def update(self, frame):
        clip, cast = self.clip, self.cast
        cam = clip.get("camera", {})
        shot, move = cam.get("shot", "medium"), cam.get("move", "static")
        p = frame / (clip["frames"] - 1) if clip["frames"] > 1 else 0
        X = lambda s: stage_xz(s, clip, cast)[0]
        hgt = lambda s: cast.get(s["who"], {}).get("height", 1)
        faceY = lambda s: (LEG + cast.get(s["who"], {}).get("face", 0.56)) * hgt(s)
        people = any(cast.get(s["who"], {}).get("kind") == "person" for s in clip["staging"])
        xs = [X(s) for s in clip["staging"]]
        f = next((s for s in clip["staging"] if s["who"] == cam.get("focus")), None)
        tx = X(f) if f else (min(xs) + max(xs)) / 2
        tz = stage_xz(f, clip, cast)[1] if f else 0.0
        m = cast.get(f["who"]) if f else None
        ty = faceY(f) if f else 0.72
        one = shot in ("close", "extreme_close")
        ang = 0.0
        halfp = max([0] + [abs(prop_x(q, people) - tx) + 0.3 for q in clip.get("placed", [])])
        if people:
            # Clay people are shot like a tabletop set: close, faces in the upper part of the tall
            # frame, a long soft fall-off behind them.
            hh = hgt(f) if f else max(hgt(s) for s in clip["staging"])
            if not f:
                ty = sum(faceY(s) for s in clip["staging"]) / len(clip["staging"])
            if one:  # sized by the head: it fills about 60% of the width in a close shot, 80% in an extreme one
                d = (1.7 if shot == "close" else 1.33) * hh * (m.get("head", 1.0) if m else 1.0)
                lookY = ty - (0.085 if shot == "close" else 0.05) * d
                cy = lookY + 0.07 * d
            else:
                half = max(abs(X(s) - tx) + 0.3 * hgt(s) for s in clip["staging"]) + 0.06
                d = max(max(half, halfp) / 0.2047 / 0.92, 2.2 * hh) * (1.12 if shot in ("wide", "low_wide") else 1.0)
                lookY = ty - 0.05 * d
                cy = lookY + 0.06 * d
                if shot == "low_wide": cy, lookY = 0.22, ty - 0.02 * d
        else:
            if shot == "wide": ty = 1.25
            d, cy, lookY = DIST.get(shot, 4.9), ty + 0.3, ty + 0.12
            if shot == "low_wide": cy, lookY = 0.3, 1.5
            if one: cy = ty + 0.08
            if one and m: d *= 0.5 + 0.5 * m.get("height", 1)
            if not one:
                half = max(abs(X(s) - tx) + 0.5 * hgt(s) for s in clip["staging"]) + 0.1
                d = max(d, max(half, halfp) / 0.2047 / 0.9)
        if move == "push_in": d *= lerp(1, 0.84 if one else 0.9, ease(p))
        elif move == "pull_out": d *= lerp(0.86, 1, ease(p))
        elif move == "orbit_left": ang = lerp(-0.22, 0.06, ease(p))
        elif move == "orbit_right": ang = lerp(0.22, -0.06, ease(p))
        elif move == "tilt_up": lookY += lerp(-0.25, 0.9, p * p)
        elif move == "handheld": tx += 0.03 * sin(frame * 0.21); cy += 0.025 * sin(frame * 0.33 + 1)
        else: d *= lerp(1, 0.97, p)
        pos = (tx + sin(ang) * d, cy, cos(ang) * d)
        look_at(self.obj, pos, (tx, lookY, 0))
        dof = self.obj.data.dof
        if people:
            dof.focus_distance = (Vector(pos) - Vector((tx, ty, tz + 0.18))).length
            dof.aperture_fstop = {"extreme_close": 0.8, "close": 0.6, "medium": 0.38, "wide": 0.7, "low_wide": 0.7}.get(shot, 0.4)
        else:
            dof.focus_distance = (Vector(pos) - Vector((tx, ty, 0.25))).length
            dof.aperture_fstop = {"extreme_close": 1.4, "close": 1.0, "medium": 0.75, "wide": 0.9, "low_wide": 0.9}.get(shot, 0.8)


# ---------------------------------------------------------------- render setup + main
# Quality profiles (config render.profiles overrides them). "auto" picks film when Cycles finds a
# graphics card and laptop when it does not.
PROFILES = {
    "draft": dict(engine="eevee", scale=0.5, samples=16),    # contact-sheet stills
    "fast": dict(engine="eevee", scale=0.75, samples=16),    # 810x1440 upscaled: the quickest full render
    "laptop": dict(engine="eevee", scale=1.0, samples=24),   # integrated graphics, full size (about 5.5 s a photo with the clay people)
    "gpu": dict(engine="eevee", scale=1.0, samples=64),      # a real graphics card, fast: full size, clean shadows
    "film": dict(engine="cycles", scale=1.0, samples=128),   # a real graphics card, best: path traced light and clay
}


def pick_gpu():
    """Switch on the fastest graphics-card backend Cycles can find. Returns its name, or None (CPU only)."""
    try:
        p = bpy.context.preferences.addons["cycles"].preferences
    except Exception:
        return None
    for t in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            p.compute_device_type = t
        except TypeError:
            continue
        for fn in ("refresh_devices", "get_devices"):
            if hasattr(p, fn):
                try: getattr(p, fn)()
                except Exception: pass
                break
        if any(d.type == t for d in p.devices):
            for d in p.devices:
                d.use = d.type == t
            return t
    try: p.compute_device_type = "NONE"
    except Exception: pass
    return None


def setup(scene, W, H, scale, samples, engine, gpu=None):
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, int(scale * 100)
    r.image_settings.file_format, r.image_settings.quality = "JPEG", 93
    r.fps = FPS
    if engine == "cycles":
        r.engine = "CYCLES"
        c = scene.cycles
        c.device = "GPU" if gpu else "CPU"
        c.samples, c.use_denoising = samples, True
        for attr, val in (("use_adaptive_sampling", True), ("adaptive_threshold", 0.03), ("adaptive_min_samples", 16),
                          ("denoiser", "OPTIX" if gpu == "OPTIX" else "OPENIMAGEDENOISE"), ("denoising_use_gpu", bool(gpu)),
                          ("max_bounces", 6), ("diffuse_bounces", 3), ("glossy_bounces", 3), ("transmission_bounces", 4),
                          ("caustics_reflective", False), ("caustics_refractive", False), ("sample_clamp_indirect", 6.0)):
            try: setattr(c, attr, val)
            except Exception: pass
        r.use_persistent_data = True  # keep the scene on the card between frames of a clip
    else:
        for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                r.engine = name; break
            except TypeError:
                continue
        ee = scene.eevee
        hq = samples >= 48  # a real graphics card: spend it on shadows and bounce light
        for attr, val in (("taa_render_samples", samples), ("use_raytracing", True), ("use_gtao", True), ("use_shadows", True),
                          ("shadow_ray_count", 3 if hq else 2), ("shadow_step_count", 8 if hq else 6), ("use_bloom", True), ("use_soft_shadows", True),
                          ("shadow_resolution_scale", 1.0 if hq else None), ("use_fast_gi", True if hq else None), ("fast_gi_ray_count", 4 if hq else None)):
            if val is not None and hasattr(ee, attr):
                try: setattr(ee, attr, val)
                except Exception: pass
        if hq:
            try: ee.ray_tracing_options.resolution_scale = "1"
            except Exception: pass
    vs = scene.view_settings
    for vt in ("AgX", "Filmic", "Standard"):
        try:
            vs.view_transform = vt; break
        except TypeError:
            continue
    for look in ("AgX - Punchy", "Punchy", "Medium High Contrast", "AgX - Medium High Contrast"):
        try:
            vs.look = look; break
        except TypeError:
            continue
    vs.exposure = 0.6
    print("engine", r.engine, "view", vs.view_transform, vs.look, flush=True)


def clear():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.lights, bpy.data.cameras):
        for d in list(coll):
            if d.users == 0:
                coll.remove(d)


def main():
    global COL, ROOT
    a = sys.argv[sys.argv.index("--") + 1:]
    scene_path, out = os.path.abspath(a[0]), os.path.abspath(a[1])
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    global LOOK, STEP
    stills = int(opt("--stills", 0))
    only = [int(x) for x in opt("--clips", "").split(",") if x]
    frange = [int(x) for x in opt("--range", "").split(",") if x]
    S = json.load(open(scene_path, encoding="utf-8"))["scene"]
    R = S.get("render", {})
    LOOK = opt("--look", R.get("look", "clay"))
    STEP = max(1, int(opt("--step", R.get("step", 2) if LOOK == "clay" else 1)))
    gpu = pick_gpu()
    q = opt("--quality", R.get("quality", "laptop"))
    if q == "auto":
        q = "film" if gpu else "laptop"
    prof = dict(PROFILES, **R.get("profiles", {})).get(q) or PROFILES["laptop"]
    engine, scale, samples = opt("--engine", prof["engine"]), float(opt("--scale", prof["scale"])), int(opt("--samples", prof["samples"]))
    print(f"look {LOOK}, quality {q}: {engine}, scale {scale}, {samples} samples, poses held {STEP} frame(s), graphics card: {gpu or 'none found, using the CPU'}", flush=True)
    scene = bpy.context.scene
    COL = scene.collection
    setup(scene, S["width"], S["height"], scale, samples, engine, gpu)
    t0, done, shots = time.time(), 0, 0
    for ci, clip in enumerate(S["clips"], 1):
        if only and ci not in only:
            continue
        clear()
        _lump_n[0] = 0  # the same set is shaped the same way in every shot
        ROOT = bpy.data.objects.new("ROOT", None)
        COL.objects.link(ROOT)
        ROOT.rotation_euler = (pi / 2, 0, 0)
        people = any(S["cast"].get(st["who"], {}).get("kind") == "person" for st in clip["staging"])
        build_set(clip["set"], people)
        scene.view_settings.exposure = 0.3 if people else 0.6  # pale clay and light paving burn out at the old setting
        cam = Cam(clip, S["cast"])
        chars = []
        for i, st in enumerate(clip["staging"]):
            model = S["cast"].get(st["who"])
            if not model:
                continue
            others = [o for o in clip["staging"] if o is not st]
            tgt = next((o for o in others if o["who"] == clip.get("speaker")), others[0] if others else None)
            x, z = stage_xz(st, clip, S["cast"])
            puppet = PEOPLE.Person if model.get("kind") == "person" else Character
            chars.append(puppet(model, st, x, z, stage_xz(tgt, clip, S["cast"])[0] if tgt else None,
                                ci * 7 + i * 3 + hash01(i) * 5, clip["frames"], st["who"] == clip.get("speaker")))
        for pl in clip.get("placed", []):
            build_prop(pl["prop"], pl.get("color"), None, (prop_x(pl, bool(chars) and isinstance(chars[0], PEOPLE.Person)), pl.get("y", 0.25), 0.75), s=pl.get("scale", 1.6))
        n = clip["frames"]
        frames = range(n) if not stills else sorted({int(n * (k + 0.5) / stills) for k in range(stills)})
        if frange:
            frames = range(frange[0], min(n, frange[1]))
        d = os.path.join(out, f"clip_{ci:02d}")
        os.makedirs(d, exist_ok=True)
        mouth = clip.get("mouth") or []
        held, held_path = None, None
        for f in frames:
            path = os.path.join(d, f"f_{f:05d}.jpg")
            pf = f - f % STEP  # the photo this frame shows: every pose is held for STEP frames
            if pf == held and held_path:
                shutil.copyfile(held_path, path)  # same photo again, nothing to render
                done += 1
                continue
            mo = mouth[min(len(mouth) - 1, pf)] if mouth else 0.0
            if mouth and STEP > 1:
                # one mouth per photo: the widest it gets during the hold, snapped to a few
                # shapes the way stop motion swaps in ready-made mouths
                mo = max(mouth[min(len(mouth) - 1, k)] for k in range(pf, pf + STEP))
                mo = 0.0 if mo < 0.12 else 0.4 if mo < 0.45 else 0.7 if mo < 0.75 else 1.0
            elif mouth and 0 < f < len(mouth) - 1:
                # light smoothing so the jaw does not flicker frame to frame
                mo = 0.25 * mouth[f - 1] + 0.5 * mouth[f] + 0.25 * mouth[f + 1]
            set_boil(ci * 17 + (pf // STEP) // BOIL_EVERY)
            for ch in chars:
                ch.update(pf, mo if ch.is_speaker else 0.0)
            cam.update(pf)
            scene.render.filepath = path
            tf = time.time()
            bpy.ops.render.render(write_still=True)
            done += 1; shots += 1
            held, held_path = pf, path
            if frange:
                print(f"frame {f}: {time.time() - tf:.2f}s", flush=True)
        print(f"clip {ci}/{len(S['clips'])} done; {done} frames from {shots} renders, {(time.time() - t0) / max(1, shots):.2f}s/render", flush=True)
    print("RENDER_OK", done, f"{time.time() - t0:.0f}s", flush=True)


PEOPLE.bind(sys.modules[__name__])
SETS.bind(sys.modules[__name__])

if __name__ == "__main__":
    main()
