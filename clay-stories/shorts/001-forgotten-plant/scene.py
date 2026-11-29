"""Comparison short 001, "The forgotten plant": one unbroken shot, no dialogue.

A three-storey clay house seen as a cutaway. On each floor a neighbour of Orchard Row fusses over a
seedling in their own way (waters it, talks to it, holds a lamp over it). Outside, a pot nobody is
looking after grows up past all three floors and flowers above the roof.

Run by shorts/make_short.py:
  blender -b --factory-startup -P scene.py -- <out_dir> [--quality draft|fast|laptop] [--stills 0.5,5,10.6]

It reuses the FruitStories clay renderer (scripts/blender): the same puppets, materials, lights and
stop-motion timing as the episodes, so the short looks like the same series. Everything is authored
Y-up under the renderer's root, x to the right, z towards the camera.
"""
import bpy, json, math, os, shutil, sys, time
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
FS = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(FS, "scripts", "blender"))
import fruit_render as F  # noqa: E402

PEOPLE, SETS, LIB = F.PEOPLE, F.SETS, F.LIB
pi, sin, cos = math.pi, math.sin, math.cos
clamp, lerp, ease, ease_back, hash01 = F.clamp, F.lerp, F.ease, F.ease_back, F.hash01

FPS = 30
SECONDS = 13.0
W, H = 1080, 1920

# ---- the house (inner faces of the walls) ------------------------------------------------------
XL, XR = -2.0, 0.6
ZB, ZF = -1.05, 0.75
ROOMH, SLAB = 1.5, 0.12
PITCH = ROOMH + SLAB
F0 = 0.14
FLOORS = [F0 + i * PITCH for i in range(3)]  # top surface of each floor, ground floor first
TOP = FLOORS[2] + ROOMH + SLAB
XC, ZC = (XL + XR) / 2, (ZB + ZF) / 2
WALLPAPER = ["#dd9c84", "#8fb0b8", "#e9c98a"]  # ground, middle, top
PERSON_X = XL + 0.85

# ---- the forgotten pot, outside on the grass ---------------------------------------------------
PX, PZ = 1.47, 0.3
POT_TOP = 0.36
Y0, Y1 = POT_TOP + 0.13, 6.2  # tip of the seedling at the start, and where it flowers
T_GROW, T_TOP = 1.2, 10.0      # when it starts to climb, and when it reaches the top
T_BLOOM = 10.0
T_REACT = [10.95, 10.75, 10.55]  # ground, middle, top floor: the top floor sees it first
T_SHRUG = (7.3, 8.7)             # the middle neighbour gives the camera a look
T_DROOP = 8.4                    # the watered seedling flops over

# ---- who lives where: floor, cast id, what they start out doing --------------------------------
ROLES = [
    dict(floor=2, who="pear", act="water", st=dict(gesture="idle", emotion="determined", holds="watering_can")),
    dict(floor=1, who="coconut", act="talk", st=dict(gesture="lean_in", emotion="happy")),
    dict(floor=0, who="fig", act="lamp", st=dict(gesture="idle", emotion="determined", holds="grow_lamp")),
]

# A hand lamp: a grip, a flared shade and a glowing bulb. Origin = the grip; the light comes out of the top.
LIB.PROPS["grow_lamp"] = ("#2f8f8a", [
    LIB.C(0.016, 0.17, (0, 0.0, 0), c="#3a3a3a"),
    LIB.K(0.105, 0.12, (0, 0.14, 0), (0, 0, pi)),
    LIB.S(0.062, (0, 0.2, 0), c="#fff3bf", m="glow"),
    LIB.L((0, 0.24, 0), "#ffcf7a", 130, 0.06),
])

# A watering can, built from the same clay parts as the library's props. Origin = the grip.
LIB.PROPS["watering_can"] = ("#4f86b8", [
    LIB.C(0.075, 0.14, (0.03, -0.03, 0)),
    LIB.C(0.016, 0.2, (0.15, 0.0, 0), (0, 0, -0.95)),
    LIB.C(0.034, 0.025, (0.235, 0.06, 0), (0, 0, -0.95), c="#3b6c97"),
    LIB.B((0.02, 0.12, 0.035), (-0.075, -0.02, 0), c="#3b6c97"),
    LIB.B((0.06, 0.02, 0.035), (-0.045, 0.035, 0), c="#3b6c97"),
    LIB.B((0.06, 0.02, 0.035), (-0.045, -0.075, 0), c="#3b6c97"),
])
SPOUT = Vector((0.25, 0.07, 0.0))  # the rose of the can, in the can's own space


def box(name, size, pos, material, parent=None, bevel=0.02, lump=1.0):
    o = F._obj(name, F.m_box(*size, bevel=bevel, lump=lump), parent, pos, material=material, smooth=False)
    F.add_bevel(o, bevel)
    return o


def cyl(name, r0, r1, h, pos, material, parent=None, lump=1.0):
    return F._obj(name, F.m_cyl(r0, r1, h, lump=lump), parent, pos, material=material)


def aim_light(name, kind, pos, target, energy, size, col="#ffffff"):
    lt = bpy.data.lights.new(name, kind)
    lt.energy, lt.color = energy, F.rgb(col)[:3]
    if kind == "AREA":
        lt.size = size
    o = F._obj(name, lt, None)
    F.look_at(o, pos, target)
    return o


def pot(parent, at, r=0.12, h=0.17, col="#c4683f"):
    """A terracotta pot standing at `at` (its base). Returns an empty at the soil for the plant."""
    x, y, z = at
    cyl("pot", r * 0.72, r, h, (x, y + h / 2, z), F.mat(col, "clay"), parent)
    cyl("rim", r * 1.1, r * 1.1, h * 0.2, (x, y + h * 0.92, z), F.mat(F.shade(col, 1.08), "clay"), parent)
    cyl("soil", r * 0.9, r * 0.9, 0.02, (x, y + h + 0.004, z), F.mat("#4a3324", "clay"), parent)
    return F.empty(parent, (x, y + h + 0.01, z), name="plant")


def seedling(parent, seed):
    """Two small leaves on a stalk, the same on every floor and in the pot outside."""
    g = F.empty(parent, name="seedling")
    F._obj("stalk", F.m_cyl(0.011, 0.008, 0.12), g, (0, 0.06, 0), material=F.mat("#5a9a45", "leaf"))
    for s in (-1, 1):
        F._obj("leaf", F.m_ball(0.055, 16), g, (s * 0.045, 0.13, 0.004 * s), (0, 0.3 * s, s * 0.45), (1.0, 0.6, 0.3),
               F.mat("#6fb04c" if s > 0 else "#5fa043", "leaf"))
    return g


def build_house():
    wood = SETS.wood("#8d6030", 2, 3.1)
    wall_out = SETS.plaster("#efe3cc")
    wide, deep = XR - XL, ZF - ZB
    box("plinth", (wide + 0.34, F0 - 0.05, deep + 0.2), (XC, (F0 - 0.05) / 2, ZC), SETS.stone("#b9b2a4"), bevel=0.03)
    box("boards", (wide + 0.02, 0.07, deep + 0.02), (XC, F0 - 0.035, ZC), wood, bevel=0.01, lump=0.3)
    for i in (1, 2):
        box("floor", (wide + 0.26, SLAB, deep + 0.08), (XC, FLOORS[i] - SLAB / 2, ZC), wood, bevel=0.02)
    box("ceiling", (wide + 0.3, SLAB, deep + 0.12), (XC, TOP - SLAB / 2, ZC), wood, bevel=0.02)
    for i in range(3):
        box("back", (wide, ROOMH, 0.1), (XC, FLOORS[i] + ROOMH / 2, ZB - 0.05), SETS.wall(WALLPAPER[i]), bevel=0.01, lump=0.4)
        box("skirting", (wide, 0.1, 0.04), (XC, FLOORS[i] + 0.05, ZB + 0.02), SETS.wood("#6b4a2a", 1), bevel=0.012)
    for x in (XL - 0.06, XR + 0.06):
        box("side", (0.12, TOP - 0.02, deep + 0.06), (x, (TOP - 0.02) / 2, ZC), wall_out, bevel=0.02)
    # roof: the library's tiled house roof, stretched over a wide house
    hgt = 0.95
    g = F.empty(None, (XC, TOP + hgt / 2 - 0.02, ZC), s=(1.0, 1.0, 0.68), name="roof")
    F.build_parts([LIB.K(2.3, hgt, (0, 0, 0), (0, pi / 4, 0), "#a8523a", 4, "roof")], "#a8523a", g)
    box("chimney", (0.3, 0.62, 0.3), (XL + 0.55, TOP + 0.5, ZC - 0.2), SETS.plaster("#d9b8a0"), bevel=0.03)
    box("cap", (0.38, 0.07, 0.38), (XL + 0.55, TOP + 0.83, ZC - 0.2), SETS.stone("#a59c8c"), bevel=0.02)
    # a lamp in every room so the faces read under the floor above
    for i in range(3):
        aim_light("room", "AREA", (XC - 0.2, FLOORS[i] + ROOMH - 0.06, 0.55), (XC - 0.3, FLOORS[i] + 0.55, -0.3), 95, 1.5, "#ffe7c4")


class Vine:
    """The plant nobody waters: a clay coil that climbs past the house, puts out leaves, and flowers."""

    def __init__(self):
        n = 150
        self.ys = [lerp(POT_TOP, Y1, i / (n - 1)) for i in range(n)]
        self.pts = [self.at(y) for y in self.ys]
        self.cum = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.cum.append(self.cum[-1] + (b - a).length)
        cu = bpy.data.curves.new("vine", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", 0.05, 5, True
        cu.bevel_factor_mapping_start = cu.bevel_factor_mapping_end = "SPLINE"
        sp = cu.splines.new("POLY")
        sp.points.add(n - 1)
        for p, v in zip(sp.points, self.pts):
            p.co = (v.x, v.y, v.z, 1.0)
        cu.materials.append(F.mat("#5a9a45", "leaf"))
        self.cu = cu
        o = bpy.data.objects.new("vine", cu)
        F.COL.objects.link(o)
        o.parent = F.ROOT
        soil = pot(None, (PX, 0, PZ), 0.2, POT_TOP - 0.02, "#b85c38")
        self.base = seedling(soil, 3)
        self.base.scale = (1.5, 1.5, 1.5)
        self.bud = F._obj("bud", F.m_ball(0.07, 20), None, material=F.mat("#86c25a", "leaf"))
        self.leaves = []
        k, y = 0, 0.95
        while y < Y1 - 0.45:
            s = 1 if k % 2 == 0 else -1
            c = self.at(y)
            g = F.empty(None, (c.x, c.y, c.z), (0, 0, 0), 1.0, "leafgrp")
            F._obj("leaf", F.m_ball(0.2, 24), g, (s * 0.25, 0.03, 0.03), (0.0, 0.3 * s * (hash01(k * 3.3) - 0.2), s * 0.32), (1.3, 0.6, 0.2),
                   F.mat("#6fb04c" if k % 3 else "#5a9a45", "leaf"))
            self.leaves.append((g, self.t_at(y + 0.1), k, s))
            k, y = k + 1, y + 0.5 + 0.06 * hash01(k * 1.7)
        # the flower: a sunflower head facing the camera
        tip = self.at(Y1)
        self.head = F.empty(None, (tip.x, tip.y + 0.1, tip.z + 0.06), name="flower")
        F._obj("heart", F.m_ball(0.17, 24), self.head, (0, 0, 0.02), (0, 0, 0), (1, 1, 0.45), F.mat("#6b3a1e", "clay"))
        self.petals = []
        for j in range(13):
            a = 2 * pi * j / 13
            p = F._obj("petal", F.m_ball(0.15, 18), self.head, (cos(a) * 0.29, sin(a) * 0.29, -0.015 + 0.01 * (j % 2)), (0, 0, a - pi / 2), (0.44, 1.0, 0.2),
                       F.mat("#f2c230" if j % 2 else "#f6d04a", "clay"))
            self.petals.append(p)

    @staticmethod
    def at(y):
        k = clamp((y - POT_TOP) / 0.8)
        return Vector((PX + 0.16 * sin(1.55 * y + 0.4) * k, y, PZ + 0.06 * sin(2.2 * y + 1.0) * k))

    @staticmethod
    def tip_y(t):
        return lerp(Y0, Y1, clamp((t - T_GROW) / (T_TOP - T_GROW)) ** 1.7)

    @staticmethod
    def t_at(y):
        return T_GROW + (T_TOP - T_GROW) * clamp((y - Y0) / (Y1 - Y0)) ** (1 / 1.7)

    def update(self, t, hold):
        ty = self.tip_y(t)
        i = min(len(self.ys) - 2, max(0, int((ty - POT_TOP) / (Y1 - POT_TOP) * (len(self.ys) - 1))))
        f = (ty - self.ys[i]) / (self.ys[i + 1] - self.ys[i])
        self.cu.bevel_factor_end = clamp((self.cum[i] + f * (self.cum[i + 1] - self.cum[i])) / self.cum[-1], 0.0005, 1.0)
        tip = self.at(ty)
        blooming = t >= T_BLOOM
        self.bud.hide_render = blooming
        self.bud.location = (tip.x, tip.y + 0.02, tip.z)
        self.bud.scale = [0.55 + 0.45 * clamp((ty - Y0) / 0.6)] * 3
        self.base.rotation_euler = (0, 0, 0.04 * sin(t * 2.1))
        for g, t0, k, s in self.leaves:
            v = ease_back((t - t0) / 0.33) if t >= t0 else 0.0
            g.scale = (v, v, v)
            g.hide_render = v <= 0.001
            g.rotation_euler = (0, 0, 0.05 * sin(t * 2.6 + k) + (hash01(hold * 3.1 + k) - 0.5) * 0.03)
        v = ease_back((t - T_BLOOM) / 0.45) if blooming else 0.0
        self.head.scale = (v, v, v)
        self.head.rotation_euler = (0, 0, 0.06 * sin(t * 2.2))
        for j, p in enumerate(self.petals):
            q = ease_back((t - T_BLOOM - 0.025 * j) / 0.35) if t >= T_BLOOM + 0.025 * j else 0.0
            p.scale = (0.44 * q, 1.0 * q, 0.2 * max(q, 0.001))
            p.hide_render = (not blooming) or q <= 0.001
        for o in self.head.children:
            if o.name.startswith("heart"):
                o.hide_render = not blooming


class Neighbour:
    """One floor: a puppet from the cast, a little table, a pot with a seedling, and what they do to it."""

    def __init__(self, role, cast, total):
        self.role, self.i = role, role["floor"]
        m = dict(cast[role["who"]]["person"], kind="person")
        self.Hh = m.get("height", 1.2)
        self.lane = F.empty(None, (0, FLOORS[self.i], 0), name="lane")
        self.pot_x = PERSON_X + 0.62 * self.Hh
        th = 0.40 * self.Hh
        wood = SETS.wood("#9a6b3c", 0, 6.3)
        cyl("tabletop", 0.24, 0.24, 0.045, (self.pot_x, th - 0.022, 0.12), wood, self.lane)
        cyl("tableleg", 0.035, 0.05, th - 0.04, (self.pot_x, (th - 0.04) / 2, 0.12), wood, self.lane)
        cyl("tablefoot", 0.15, 0.17, 0.03, (self.pot_x, 0.015, 0.12), wood, self.lane)
        soil = pot(self.lane, (self.pot_x, th, 0.12))
        self.soil_y = th + 0.18
        self.sprout = seedling(soil, self.i)
        st = dict(role["st"], who=role["who"], at="center")
        self.p = PEOPLE.Person(m, st, PERSON_X, 0.0, self.pot_x, 11 + self.i * 7, total, role["act"] == "talk")
        self.p.root.parent = self.lane
        if role["act"] == "lamp":  # big enough to read as a lamp from across the street
            self.p.prop.scale = (1.35, 1.35, 1.35)
        self.drops = []
        if role["act"] == "water":
            for k in range(4):
                self.drops.append(F._obj("drop", F.m_ball(0.016, 10, lump=0.0), self.lane, material=F.mat("#9fd8f2", "glass")))

    def arm(self, side, tgt):
        """Put one hand where this short needs it (the renderer's own gestures do the rest)."""
        p, i, s = self.p, (0 if side < 0 else 1), side
        sh = Vector((s * p.SX, PEOPLE.SH, 0))
        tg = Vector(tgt)
        d = tg - sh
        bend = Vector((s * 0.03, -0.035, -0.02)) * clamp(1.6 - d.length / 0.2)
        end, tan = p.arms[i].pose(sh, tg, bend, 0.5 if p.short else 1.0)
        if p.forearms:
            end, tan = p.forearms[i].pose(sh, tg, bend)
        h = p.hands[i]
        h.location = tg - tan * 0.012
        h.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(tan)

    def carry(self, hand, rot=(0, 0, 0)):
        if self.p.prop:
            self.p.prop.location = (hand[0] + 0.01, hand[1] + 0.045, hand[2] + 0.04)
            self.p.prop.rotation_euler = rot

    def turn_head(self, extra_y, extra_x=0.0):
        p = self.p
        r = p.head.rotation_euler
        rx, ry, rz = r.x + extra_x, r.y + extra_y, r.z
        neck = Vector((0, PEOPLE.NECK, 0))
        p.head.rotation_euler = (rx, ry, rz)
        p.head.location = neck + Euler((rx, ry, rz), "ZYX").to_matrix() @ (Vector((0, p.cy, 0.012)) - neck)

    def update(self, frame, t, hold):
        p, st, act = self.p, self.p.st, self.role["act"]
        jit = lambda n: (hash01(hold * 5.3 + self.i * 9.1 + n) - 0.5)
        shocked = t >= T_REACT[self.i]
        mouth, pour = 0.0, 0.0
        if shocked:
            st["gesture"], st["emotion"], st["look"] = "hands_up", "shocked", "up"
            mouth = 1.0
        elif act == "water":
            sad = t >= T_DROOP + 0.35
            st["gesture"], st["emotion"] = ("slump", "sad") if sad else ("idle", "determined")
        elif act == "talk":
            shrug = T_SHRUG[0] <= t < T_SHRUG[1]
            st["gesture"], st["emotion"], st["look"] = ("shrug", "neutral", "camera") if shrug else ("lean_in", "happy", "other")
            if not shrug:  # chatting away: bursts of syllables with little pauses
                mouth = (0.5 + 0.5 * sin(t * 12.5)) * (1.0 if sin(t * 2.3 + 0.6) > -0.45 else 0.0)
        elif act == "lamp":
            st["gesture"], st["emotion"] = "idle", ("suspicious" if t >= 6.4 else "determined")
        p.is_speaker = act == "talk" and not shocked and st["gesture"] != "shrug"
        p.update(frame, mouth)

        if not shocked and act == "water" and st["gesture"] == "idle":
            # tip the can, wait, tip it again: she has done this every day
            ph = (t % 2.5) / 2.5
            pour = ease(clamp(ph / 0.16)) * (1 - ease(clamp((ph - 0.6) / 0.16)))
            hand = [0.37 + 0.006 * jit(1), 0.63 + 0.03 * pour + 0.006 * jit(2), 0.17]
            self.arm(1, hand)
            self.carry(hand, (0, 0, -(0.12 + 0.72 * pour)))
        elif not shocked and act == "lamp":
            near = ease(clamp((t - 6.4) / 0.5))  # later he pushes the lamp right up to it
            hand = [lerp(0.36, 0.43, near) + 0.012 * sin(t * 1.7) + 0.006 * jit(1), lerp(0.74, 0.7, near) + 0.012 * sin(t * 2.3) + 0.006 * jit(2), 0.18]
            self.arm(1, hand)
            self.carry(hand, (0, 0, -(2.0 + 0.08 * sin(t * 1.3))))  # the shade points down at the seedling
            self.arm(-1, [-(p.SX + 0.02), 0.34, 0.13])  # the other hand on his hip
            self.turn_head(0.0, 0.1 * near)
        if shocked:
            self.turn_head(0.42, -0.12)

        # the seedling: it hardly changes, whatever they do
        g = 1.0 + 0.08 * ease(t / 9.0)
        self.sprout.scale = (g, g, g)
        flop = ease(clamp((t - T_DROOP) / 0.3)) if act == "water" else 0.0
        self.sprout.rotation_euler = (0, 0, -1.25 * flop + 0.03 * sin(t * 2.0 + self.i))

        # water from the rose of the can to the soil
        if self.drops:
            show = pour > 0.75 and not shocked
            if show:
                bpy.context.view_layer.update()
                a = self.lane.matrix_world.inverted() @ (p.prop.matrix_world @ SPOUT)
                b = Vector((self.pot_x, self.soil_y, 0.12))
            for k, d in enumerate(self.drops):
                d.hide_render = not show
                if show:
                    u = (t * 2.6 + k / len(self.drops)) % 1.0
                    d.location = (lerp(a.x, b.x, u), lerp(a.y, b.y, u * u), lerp(a.z, b.z, u))


def main():
    a = sys.argv[sys.argv.index("--") + 1:]
    out = os.path.abspath(a[0])
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    q = opt("--quality", "laptop")
    stills = [float(x) for x in opt("--stills", "").split(",") if x]
    prof = F.PROFILES[q]
    scene = bpy.context.scene
    F.COL = scene.collection
    F.LOOK, F.STEP = "clay", 2
    F.setup(scene, W, H, prof["scale"], prof["samples"], prof["engine"], None)
    F.clear()
    F._lump_n[0] = 0
    F.ROOT = bpy.data.objects.new("ROOT", None)
    F.COL.objects.link(F.ROOT)
    F.ROOT.rotation_euler = (pi / 2, 0, 0)

    # the street: the renderer's own outdoor set (sky, sun, far houses, hills), on a lawn
    F.build_set({"kind": "outdoor", "time": "noon", "ground": "#8fb86a", "elements": []}, True)
    scene.view_settings.exposure = 0.3
    for n in scene.world.node_tree.nodes:
        if n.type == "MAP_RANGE":  # this camera looks level, so bring the blue of the sky down to the horizon
            n.inputs["From Max"].default_value = 0.07
    for o in bpy.data.objects:
        base = o.name.split(".")[0]
        if base in ("tuft", "petals", "stems", "hearts", "pebbles"):
            o.location = (0, 0, 3.0)  # the grass and flowers go in front of the house, not under it
        if base == "far" and o.parent is F.ROOT:
            o.location[2] -= 7.0  # the street behind stays a soft backdrop
        if base == "cloudfar" and o.parent is F.ROOT:
            o.location = (-60, 0, 0)  # the sky above the roof is kept clear for the flower
    F.CHEAP = True
    for cx, cy, cz, cs in ((-3.4, 8.9, -15.0, 1.7), (4.3, 3.9, -17.0, 1.5)):
        g = F.empty(None, (cx, cy, cz), s=cs, name="cloud")
        F.build_parts([LIB.S(0.6), LIB.S(0.45, (0.65, -0.08, 0)), LIB.S(0.42, (-0.62, -0.1, 0)), LIB.S(0.38, (0.2, 0.3, 0))], "#ffffff", g)
    F.CHEAP = False
    for o in bpy.data.objects:
        base = o.name.split(".")[0]
        if base == "soft":  # the big soft lamp, moved back so it covers three floors evenly
            F.look_at(o, (-5.5, 7.5, 11.0), (-0.4, 2.7, 0)); o.data.energy *= 4.4; o.data.size = 7.0
        if base == "fill":
            F.look_at(o, (5.0, 3.2, 10.0), (0, 2.6, 0)); o.data.energy *= 3.6; o.data.size = 6.0
        if base == "rim":
            F.look_at(o, (4.6, 6.5, -4.0), (0.8, 3.0, 0)); o.data.energy *= 2.2

    build_house()
    total = int(round(SECONDS * FPS))
    cast = json.load(open(os.path.join(FS, "config", "cast.json"), encoding="utf-8"))
    people = [Neighbour(r, cast, total) for r in ROLES]
    vine = Vine()

    # camera: far back on a long lens, like a photograph of a model house; it does not move
    cd = bpy.data.cameras.new("cam")
    cd.sensor_fit, cd.sensor_height = "VERTICAL", 24.0
    fov = 24.0
    cd.lens = 12.0 / math.tan(math.radians(fov / 2))
    y_lo, y_hi = -1.35, 7.45
    dist = (y_hi - y_lo) / 2 / math.tan(math.radians(fov / 2))
    look = Vector((-0.02, (y_lo + y_hi) / 2, 0.0))
    pos = Vector((-0.02, look.y + 1.4, dist))
    cam = F._obj("cam", cd, None)
    scene.camera = cam
    F.look_at(cam, pos, look)
    cd.dof.use_dof, cd.dof.focus_distance, cd.dof.aperture_fstop = True, (pos - look).length, 0.16
    cd.clip_end = 400

    # where the labels go, in pixels: one per room, and one beside the flower
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()

    def px(x, y, z=ZB):
        v = world_to_camera_view(scene, cam, F.ROOT.matrix_world @ Vector((x, y, z)))
        return [round(v.x * W, 1), round((1 - v.y) * H, 1)]

    layout = {"rooms": [dict(floor=i, top_right=px(XR - 0.08, FLOORS[i] + ROOMH - 0.1), top_left=px(XL + 0.08, FLOORS[i] + ROOMH - 0.1),
                             floor_y=px(XC, FLOORS[i])[1], ceil_y=px(XC, FLOORS[i] + ROOMH)[1]) for i in range(3)],
              "flower": px(PX, Y1 + 0.1, PZ), "pot": px(PX, POT_TOP, PZ), "roof_peak": px(XC, TOP + 0.9, ZC), "house_left": px(XL, 0, ZF)[0],
              "house_right": px(XR, 0, ZF)[0], "ground_front": px(XC, 0, ZF)[1], "seconds": SECONDS, "fps": FPS,
              # when things happen, for the sound: each leaf opening, the seedling flopping, the flower, the three reactions
              "events": {"leaves": [round(t0, 3) for _, t0, _, _ in vine.leaves], "droop": T_DROOP, "shrug": T_SHRUG[0], "bloom": T_BLOOM,
                         "react": sorted(T_REACT), "grow": T_GROW}}
    os.makedirs(out, exist_ok=True)
    json.dump(layout, open(os.path.join(out, "layout.json"), "w"), indent=1)
    if "--layout-only" in a:
        print("LAYOUT_OK", flush=True)
        return

    t0, shots = time.time(), 0
    if stills:
        jobs = [(int(round(t * FPS)) // F.STEP * F.STEP, os.path.join(out, "stills", f"t_{int(round(t * 100)):05d}.jpg")) for t in stills]
    else:
        jobs = [(f, os.path.join(out, "frames", f"f_{f:05d}.jpg")) for f in range(total)]
    os.makedirs(os.path.dirname(jobs[0][1]), exist_ok=True)
    held, held_path = None, None
    for f, path in jobs:
        pf = f - f % F.STEP
        if pf == held and held_path:
            shutil.copyfile(held_path, path)
            continue
        hold = pf // F.STEP
        t = pf / FPS
        F.set_boil(17 + hold // F.BOIL_EVERY)
        for n in people:
            n.update(pf, t, hold)
        vine.update(t, hold)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        shots += 1
        held, held_path = pf, path
        if shots % 10 == 0 or stills:
            print(f"photo {shots}: t={t:.2f}s, {(time.time() - t0) / shots:.1f}s each", flush=True)
    print("RENDER_OK", shots, f"{time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
