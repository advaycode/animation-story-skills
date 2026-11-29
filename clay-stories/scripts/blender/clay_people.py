"""Sculpted clay people for the FruitStories renderer (cast models with "kind": "person").

Each puppet is built the way a plasticine one is made by hand: a big egg of a head with bead eyes
pressed in under rolled lids, a stuck-on nose and ears, hair laid on as ropes of clay, and clothes
that are thick slabs, ribbed or scored with a tool. All of it is real geometry (not a texture on a
ball), so it holds up when the camera is close.

Local space: Y up, the puppet stands on y = 0 and is 1 unit tall before its `height` scale.
fruit_render.py owns the scene; it calls bind() so both files share one set of globals.
"""
import bpy, math
from mathutils import Euler, Quaternion, Vector

pi, sin, cos = math.pi, math.sin, math.cos
F = None  # the renderer module


def bind(mod):
    global F
    F = mod


A, B, C = 0.255, 0.215, 0.235  # head: half width, half height, half depth
NECK, HIP, SH = 0.56, 0.255, 0.495  # heights of the neck top, the hip bend and the shoulders
# the trunk as (radius, height) points, bottom to top
T0 = [(0.085, 0.215), (0.122, 0.235), (0.128, 0.29), (0.124, 0.37), (0.121, 0.44), (0.104, 0.505), (0.066, 0.542), (0.046, 0.562)]
COAT = [(0.135, 0.105), (0.158, 0.12), (0.156, 0.16), (0.142, 0.24), (0.13, 0.30), (0.124, 0.37), (0.121, 0.44), (0.104, 0.505), (0.066, 0.542), (0.046, 0.562)]
SKIRT = [(0.1, 0.13), (0.2, 0.138), (0.218, 0.165), (0.196, 0.235), (0.15, 0.305), (0.119, 0.345)]
BODICE = [(0.1, 0.31), (0.121, 0.335), (0.123, 0.38), (0.121, 0.44), (0.104, 0.505), (0.066, 0.542), (0.046, 0.562)]
HIPS = [(0.03, 0.185), (0.105, 0.195), (0.124, 0.235), (0.126, 0.27), (0.1, 0.3)]


def lerp(a, b, t): return a + (b - a) * t
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def smooth(t): t = clamp(t); return t * t * (3 - 2 * t)


def mixhex(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    return "#" + "".join(f"{int(round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t)):02x}" for i in (0, 2, 4))


def crom(P, t):
    """Catmull-Rom through tuples P at parameter t in [0, len(P) - 1]."""
    i = min(int(t), len(P) - 2)
    u = t - i
    p0, p1, p2, p3 = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
    return tuple(0.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3)
                 for a, b, c, d in zip(p0, p1, p2, p3))


def prof_r(prof, y):
    """Radius of a (radius, height) profile at height y."""
    best, bd = prof[0][0], 1e9
    n = (len(prof) - 1) * 12
    for i in range(n + 1):
        r, yy = crom(prof, i / 12)
        if abs(yy - y) < bd:
            best, bd = r, abs(yy - y)
    return best


def slerp(a, b, t):
    d = clamp(a.dot(b), -1.0, 1.0)
    w = math.acos(d)
    if w < 1e-4:
        return a.copy()
    return (a * sin((1 - t) * w) + b * sin(t * w)) / sin(w)


def dirv(az, y):
    """Unit direction from the head's centre: az 0 = front, +pi/2 = the puppet's left (+x), y = height."""
    y = clamp(y, -0.999, 0.999)
    h = math.sqrt(1 - y * y)
    return Vector((sin(az) * h, y, cos(az) * h))


def face(fx, fy):
    """Unit direction to a point on the front of the head, as fractions of its half width / half height."""
    return Vector((fx, fy, math.sqrt(max(0.02, 1 - fx * fx - fy * fy)))).normalized()


def lump(p, field, amt=1.0):
    return F.lump_d(p, field[0], field[1], amt) if field else 0.0


# ---------------------------------------------------------------- mesh builder
class MB:
    """Collects pieces into one mesh: vertices, faces, and a UV for every face corner.
    UV convention: u runs round a piece (0-1), v runs along it in scene units."""

    def __init__(self):
        self.v, self.f, self.uv = [], [], []

    def grid(self, rows, uvr, wrap=True, skip=None):
        base, n = len(self.v), len(rows[0])
        for r in rows:
            self.v.extend((p[0], p[1], p[2]) for p in r)
        for i in range(len(rows) - 1):
            for j in range(n if wrap else n - 1):
                if skip and skip(i, j):
                    continue
                j2 = (j + 1) % n
                self.f.append((base + i * n + j, base + i * n + j2, base + (i + 1) * n + j2, base + (i + 1) * n + j))
                self.uv.append((uvr[i][j], uvr[i][j + 1], uvr[i + 1][j + 1], uvr[i + 1][j]))
        return base

    def fan(self, tip, ring, flip=False):
        ti = len(self.v)
        self.v.append((tip[0], tip[1], tip[2]))
        n = len(ring)
        for j in range(n):
            t = (ring[j], ring[(j + 1) % n], ti)
            self.f.append(t[::-1] if flip else t)
            self.uv.append(((0.5, 0.0),) * 3)

    def sweep(self, pts, rad, sides=10, normals=None, flat=1.0, wide=1.0, closed=False, tip=0.6):
        """A rope of clay along pts. rad = number or f(0-1). normals (one per point) say which way
        is 'up' off the surface it lies on; flat/wide squash it against that surface."""
        P = [Vector(p) for p in pts]
        n = len(P)
        rows, uvr, ends, L, prev = [], [], [], 0.0, None
        for i, p in enumerate(P):
            t = (P[(i + 1) % n] - P[i - 1]) if closed else (P[min(n - 1, i + 1)] - P[max(0, i - 1)])
            t = t.normalized() if t.length > 1e-9 else Vector((0, 1, 0))
            if normals is not None:
                nn = Vector(normals[i])
            elif prev is None:
                nn = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            else:
                nn = prev
            nn = nn - t * nn.dot(t)
            nn = nn.normalized() if nn.length > 1e-9 else Vector((0, 0, 1))
            prev = nn
            bb = t.cross(nn)
            r = rad(i / max(1, n - 1)) if callable(rad) else rad
            ends.append((r, t))
            if i:
                L += (p - P[i - 1]).length
            rows.append([p + (nn * (cos(2 * pi * j / sides) * flat) + bb * (sin(2 * pi * j / sides) * wide)) * r for j in range(sides)])
            uvr.append([(j / sides, L) for j in range(sides + 1)])
        if closed:
            rows.append(rows[0])
            uvr.append([(j / sides, L + (P[0] - P[-1]).length) for j in range(sides + 1)])
        base = self.grid(rows, uvr)
        if not closed:
            self.fan(P[0] - ends[0][1] * ends[0][0] * tip, [base + j for j in range(sides)], flip=True)
            self.fan(P[-1] + ends[-1][1] * ends[-1][0] * tip, [base + (n - 1) * sides + j for j in range(sides)])
        return base

    def ball(self, c=(0, 0, 0), r=1.0, seg=20, rot=None, fn=None):
        c = Vector(c)
        r3 = (r, r, r) if isinstance(r, (int, float)) else r
        nv = max(6, seg // 2)

        def pt(th, az):
            d = Vector((cos(th) * sin(az), sin(th), cos(th) * cos(az)))
            p = Vector((d.x * r3[0], d.y * r3[1], d.z * r3[2])) * (fn(d) if fn else 1.0)
            return (rot @ p if rot else p) + c

        rows = [[pt(-pi / 2 + pi * i / nv, 2 * pi * j / seg) for j in range(seg)] for i in range(1, nv)]
        uvr = [[(j / seg, i / nv) for j in range(seg + 1)] for i in range(1, nv)]
        base = self.grid(rows, uvr)
        self.fan(pt(-pi / 2, 0), [base + j for j in range(seg)], flip=True)
        self.fan(pt(pi / 2, 0), [base + (nv - 2) * seg + j for j in range(seg)])
        return base

    def lathe(self, prof, seg=72, rings=24, sx=1.0, sz=1.0, wave=None, skip=None, field=None, amt=1.0, inflate=0.0, caps=(True, True)):
        """Spin a (radius, height) profile (bottom to top) into an oval-section piece.
        wave(az, y) pushes the surface in and out (ribs, pleats); skip(az, y) leaves a gap."""
        rows, uvr, ys = [], [], []
        for i in range(rings + 1):
            r, y = crom(prof, i / rings * (len(prof) - 1))
            r = max(1e-4, r + inflate)
            row = []
            for j in range(seg):
                az = -pi + 2 * pi * j / seg  # the seam is at the back
                k = 1 + (wave(az, y) if wave else 0.0)
                p = Vector((r * k * sx * sin(az), y, r * k * sz * cos(az)))
                if field:
                    d = lump(p, field, amt)
                    p.x += sin(az) * d; p.z += cos(az) * d
                row.append(p)
            rows.append(row); ys.append(y)
            uvr.append([(j / seg, y) for j in range(seg + 1)])
        sk = (lambda i, j: skip(-pi + 2 * pi * (j + 0.5) / seg, (ys[i] + ys[i + 1]) / 2)) if skip else None
        base = self.grid(rows, uvr, skip=sk)
        if caps[0]:
            self.fan((0, ys[0], 0), [base + j for j in range(seg)], flip=True)
        if caps[1]:
            self.fan((0, ys[-1], 0), [base + rings * seg + j for j in range(seg)])
        return base

    def mesh(self, name="clay", attrs=None):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        flat = [c for fc in self.uv for uv in fc for c in uv]
        uvl = me.uv_layers.new(name="UVMap")
        try:
            uvl.data.foreach_set("uv", flat)
        except Exception:
            uvl.uv.foreach_set("vector", flat)
        for k, vals in (attrs or {}).items():
            me.attributes.new(name=k, type="FLOAT", domain="POINT").data.foreach_set("value", vals)
        me.update()
        return me


def one(build, name="clay"):
    """Mesh from a single builder call: one(lambda mb: mb.ball(...))."""
    mb = MB()
    build(mb)
    return mb.mesh(name)


class Tube:
    """An arm or a leg: a rolled piece bent through a middle point, re-posed for every photo."""

    def __init__(self, parent, material, r0, r1, n=18, sides=14, cuff=0.0, length=0.24):
        self.n, self.sides, self.r0, self.r1, self.cuff = n, sides, r0, r1, cuff
        mb = MB()
        rows = [[(0.0, 0.0, 0.0)] * sides for _ in range(n)]
        uvr = [[(j / sides, length * i / (n - 1)) for j in range(sides + 1)] for i in range(n)]
        base = mb.grid(rows, uvr)
        mb.fan((0, 0, 0), [base + j for j in range(sides)], flip=True)
        mb.fan((0, 0, 0), [base + (n - 1) * sides + j for j in range(sides)])
        self.me = mb.mesh("tube")
        self.obj = F._obj("tube", self.me, parent, material=material)

    def pose(self, a, b, bend, frac=1.0):
        a, b = Vector(a), Vector(b)
        c = (a + b) / 2 + Vector(bend) * 2  # control point: the curve passes through middle + bend
        n, sides = self.n, self.sides
        P = []
        for i in range(n):
            t = frac * i / (n - 1)
            P.append(a * (1 - t) ** 2 + c * (2 * t * (1 - t)) + b * (t * t))
        co, prev, t_first, t_last = [], None, None, None
        for i, p in enumerate(P):
            t = P[min(n - 1, i + 1)] - P[max(0, i - 1)]
            t = t.normalized() if t.length > 1e-9 else Vector((0, -1, 0))
            nn = prev if prev is not None else (Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0)))
            nn = nn - t * nn.dot(t)
            nn = nn.normalized() if nn.length > 1e-9 else Vector((1, 0, 0))
            prev = nn
            bb = t.cross(nn)
            s = i / (n - 1)
            r = lerp(self.r0, self.r1, s) * (1 + self.cuff * smooth((s - 0.8) / 0.08)) * (0.82 + 0.18 * smooth(s / 0.1))
            for j in range(sides):
                q = p + (nn * cos(2 * pi * j / sides) + bb * sin(2 * pi * j / sides)) * r
                co.extend((q.x, q.y, q.z))
            if i == 0: t_first = t
            if i == n - 1: t_last = t
        e0, e1 = P[0] - t_first * self.r0 * 0.5, P[-1] + t_last * self.r1 * 0.5
        co.extend((e0.x, e0.y, e0.z, e1.x, e1.y, e1.z))
        self.me.vertices.foreach_set("co", co)
        self.me.update()
        return P[-1], (P[-1] - P[-3]).normalized()


# ---------------------------------------------------------------- materials
KIND = {  # dents, tool strokes, finger prints, grain, roughness, subsurface, coat
    "skin": (0.5, 0.9, 0.6, 0.7, 0.5, 0.2, 0.1),
    "lid": (0.2, 0.3, 0.0, 0.5, 0.5, 0.2, 0.1),
    "cloth": (0.45, 1.0, 1.1, 1.5, 0.72, 0.06, 0.0),
    "hair": (0.3, 1.3, 0.5, 0.8, 0.54, 0.04, 0.06),
    "shoe": (0.4, 0.8, 0.9, 0.6, 0.42, 0.04, 0.16),
    "white": (0.06, 0.15, 0.35, 0.2, 0.32, 0.1, 0.35),
}


class NB:
    """Short-hand for wiring shader nodes."""

    def __init__(self, nt):
        self.N, self.L = nt.nodes, nt.links

    def m(self, op, a, b=None, c=None):
        n = self.N.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: self.L.new(v, n.inputs[i])
        return n.outputs[0]

    def noise(self, vec, scale, detail=1.0):
        t = self.N.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = detail
        self.L.new(vec, t.inputs["Vector"])
        return t.outputs["Fac"]

    def ramp(self, v, lo, hi):
        mr = self.N.new("ShaderNodeMapRange"); mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = lo, hi
        self.L.new(v, mr.inputs["Value"])
        return mr.outputs["Result"]

    def col(self, c):
        n = self.N.new("ShaderNodeRGB"); n.outputs[0].default_value = F.rgb(c)
        return n.outputs[0]

    def mix(self, a, b, fac, blend="MIX"):
        mx = self.N.new("ShaderNodeMixRGB"); mx.blend_type = blend
        self.L.new(a, mx.inputs["Color1"]); self.L.new(b, mx.inputs["Color2"])
        if isinstance(fac, (int, float)): mx.inputs["Fac"].default_value = fac
        else: self.L.new(fac, mx.inputs["Fac"])
        return mx.outputs["Color"]


def pmat(col, kind="cloth", pattern="plain", col2=None, n=(30.0, 60.0), depth=0.004, boil=True):
    """Plasticine in one colour. pattern = marks pressed in with a tool, laid out on the piece's UVs:
    score_v / score_h / cross (thin cuts), rib_v / rib_h (rolled ribs), dots (poked holes),
    stripes (two colours in bands). n = how many across u (round the piece) and per unit of v."""
    key = f"P:{kind}:{col}:{pattern}:{col2}:{n[0]}:{n[1]}:{depth}:{int(boil)}"
    if key in F.MATS:
        return F.MATS[key]
    m, nt, b = F.new_mat(key)
    X = NB(nt)
    dents, strokes, prints, grain, rough, sss, coat = KIND[kind]
    tc = X.N.new("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    tone = lambda c: X.mix(X.mix(X.col(c), X.col(F.shade(c, 0.84)), X.m("MULTIPLY", X.ramp(X.noise(obj, 4.0, 2.0), 0.4, 0.75), 0.6)),
                           X.col(F.shade(c, 1.1)), X.m("MULTIPLY", X.ramp(X.noise(obj, 13.0, 1.0), 0.55, 0.8), 0.25))
    base, ph, mask = tone(col), None, None
    if pattern != "plain":
        sep = X.N.new("ShaderNodeSeparateXYZ"); X.L.new(tc.outputs["UV"], sep.inputs[0])
        wob = X.m("MULTIPLY", X.m("SUBTRACT", X.noise(obj, 7.0, 1.0), 0.5), 0.7)  # hand-drawn, never ruler straight
        u = X.m("ADD", X.m("MULTIPLY", sep.outputs["X"], n[0]), wob)
        v = X.m("ADD", X.m("MULTIPLY", sep.outputs["Y"], n[1]), wob)
        cell = lambda x: X.m("MULTIPLY", X.m("ABSOLUTE", X.m("SUBTRACT", X.m("FRACT", x), 0.5)), 2.0)  # 0 mid-cell, 1 at its edge
        cut = lambda x, w=0.24: X.ramp(cell(x), 1.0 - w, 1.0)
        rib = lambda x: X.m("POWER", cell(x), 2.6)
        if pattern == "score_v": mask = cut(u)
        elif pattern == "score_h": mask = cut(v)
        elif pattern == "cross": mask = X.m("MAXIMUM", cut(u), cut(v))
        elif pattern == "rib_v": mask = rib(u)
        elif pattern == "rib_h": mask = rib(v)
        elif pattern == "knit": mask = X.m("MAXIMUM", rib(u), X.m("MULTIPLY", cut(v, 0.3), 0.7))
        elif pattern == "dots":
            du, dv = cell(u), cell(v)
            mask = X.ramp(X.m("SQRT", X.m("ADD", X.m("MULTIPLY", du, du), X.m("MULTIPLY", dv, dv))), 0.5, 0.22)
        elif pattern == "stripes":
            band = X.m("GREATER_THAN", X.m("FRACT", X.m("MULTIPLY", v, 0.5)), 0.5)
            base = X.mix(base, tone(col2 or "#f3ead2"), band)
            mask = cut(v, 0.16)
        ph = X.m("MULTIPLY", X.m("MULTIPLY", mask, -depth), X.m("ADD", X.m("MULTIPLY", X.noise(obj, 19.0, 1.0), 0.7), 0.65))
    if kind in ("skin", "lid"):  # rosy cheeks are worked into the surface, painted per vertex as "blush"
        at = X.N.new("ShaderNodeAttribute"); at.attribute_name = "blush"
        base = X.mix(base, X.col(mixhex(col, "#e2574f", 0.62)), X.m("MULTIPLY", at.outputs["Fac"], 0.8))
    g = X.N.new("ShaderNodeGroup"); g.node_tree = F.clay_group()
    X.L.new(obj, g.inputs["Vector"])
    for k, val in (("Dents", dents), ("Strokes", strokes), ("Prints", prints), ("Grain", grain)):
        g.inputs[k].default_value = val
    if boil:
        bo = X.N.new("ShaderNodeGroup"); bo.node_tree = F.boil_group()
        X.L.new(bo.outputs[0], g.inputs["Offset"])
    h = g.outputs["Height"] if ph is None else X.m("ADD", g.outputs["Height"], ph)
    bp = X.N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.0; bp.inputs["Distance"].default_value = 1.0
    X.L.new(h, bp.inputs["Height"]); X.L.new(bp.outputs["Normal"], b.inputs["Normal"])
    dark = X.m("MULTIPLY", g.outputs["Crease"], 0.45)
    if mask is not None:
        dark = X.m("MINIMUM", X.m("ADD", dark, X.m("MULTIPLY", mask, min(0.6, depth * 150))), 1.0)
    X.L.new(X.mix(base, X.col("#8a7f7f"), dark, "MULTIPLY"), b.inputs["Base Color"])
    mr = X.N.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = max(0.05, rough - 0.12), min(1.0, rough + 0.1)
    X.L.new(g.outputs["Gloss"], mr.inputs["Value"]); X.L.new(mr.outputs["Result"], b.inputs["Roughness"])
    F._set(b, "Subsurface Weight", sss); F._set(b, "Subsurface Scale", 0.04)
    if "Subsurface Radius" in b.inputs:
        c = F.rgb(col)
        b.inputs["Subsurface Radius"].default_value = (0.3 + c[0] * 0.7, 0.2 + c[1] * 0.4, 0.15 + c[2] * 0.3)
    F._set(b, "Coat Weight", coat); F._set(b, "Coat Roughness", 0.35)
    F._set(b, "Diffuse Roughness", 0.4)
    if kind == "cloth":
        F._set(b, "Sheen Weight", 0.12)
    F.MATS[key] = m
    return m


# ---------------------------------------------------------------- hair
# line/over = (front, side, back): how low the hair starts on the head and how far the tips go past it.
HAIR = {
    "fringe": dict(mode="radial", crown=(0, 0.96, -0.25), line=(0.68, 0.12, -0.5), over=(0.17, 0.08, 0.04), n=30, r=0.036, vol=0.012, jag=0.5),
    "sidepart": dict(mode="radial", crown=(-0.42, 0.89, 0.12), line=(0.7, 0.2, -0.45), over=(0.07, 0.04, 0.03), n=28, r=0.034, vol=0.014, jag=0.3),
    "quiff": dict(mode="radial", crown=(0, 0.45, -0.88), line=(0.74, 0.22, -0.4), over=(-0.02, 0.02, 0.0), n=28, r=0.036, vol=0.032, jag=0.15, tip_lift=0.032),
    "bob": dict(mode="radial", crown=(0, 0.98, -0.1), line=(0.7, 0.05, -0.5), over=(0.13, 0.05, 0.05), n=32, r=0.038, vol=0.014, jag=0.35,
                hang=(0.0, 0.17, 0.14), curl=0.03),
    "long": dict(mode="radial", crown=(0, 0.98, -0.1), line=(0.72, 0.05, -0.5), over=(0.02, 0.05, 0.05), n=32, r=0.038, vol=0.014, jag=0.2,
                 hang=(0.0, 0.3, 0.32), curl=0.02),
    "bun": dict(mode="pulled", knots=[(0, 1.0, -0.16)], line=(0.72, 0.2, -0.5), n=30, r=0.034, vol=0.01, bun=0.1),
    "backbun": dict(mode="pulled", knots=[(0, 0.35, -0.93)], line=(0.72, 0.2, -0.5), n=30, r=0.034, vol=0.01, bun=0.08),
    "pigtails": dict(mode="pulled", knots=[(-0.93, 0.36, -0.05), (0.93, 0.36, -0.05)], line=(0.72, 0.15, -0.5), n=30, r=0.034, vol=0.008, tail=0.2, bangs=5),
    "ponytail": dict(mode="pulled", knots=[(0, 0.5, -0.86)], line=(0.72, 0.18, -0.5), n=30, r=0.034, vol=0.01, tail=0.26, bangs=0),
    "bald": dict(mode="ring", top=0.4, line=(0.4, -0.02, -0.5), over=(0.0, 0.05, 0.03), n=30, r=0.032, vol=0.012, jag=0.3),
}


def tri(vals, az):
    """Blend (front, side, back) values round the head."""
    a = abs(az)
    if a < pi / 2:
        return lerp(vals[0], vals[1], smooth(a / (pi / 2)))
    return lerp(vals[1], vals[2], smooth((a - pi / 2) / (pi / 2)))


# ---------------------------------------------------------------- the puppet
class Person:
    def __init__(self, model, st, x, z, other_x, seed, total, speaker):
        self.m, self.st, self.x, self.z, self.other_x, self.seed, self.total, self.is_speaker = model, st, x, z, other_x, seed, total, speaker
        m = model
        self.H = m.get("height", 1.2)
        self.g = m.get("girth", 1.0)
        self.hs = m.get("head", 1.0)
        self.skin = m.get("skin", "#e8b28c")
        ident = sum(ord(ch) * (i + 1) for i, ch in enumerate(st["who"])) % 9973
        self._rn = ident  # the same puppet in every shot: its lumps and loose hairs never change
        self.field = (1.0, F.lump_off(ident * 0.731))
        F.BOILING = True
        self.skinm = pmat(self.skin, "skin")
        self.root = F.empty(None, (x, 0, z), s=self.H, name="char")
        self.body = F.empty(self.root, name="body")
        self.cy = NECK + B * self.hs - 0.028
        self.head = F.empty(self.body, (0, self.cy, 0.012), s=self.hs, name="head")
        self._torso()
        self._head()
        self._mouths()
        self._hair()
        self._limbs()
        self._extras()
        self.prop = F.build_prop(st["holds"], st.get("holds_color"), self.body, s=0.66) if st.get("holds") else None
        F.BOILING = False

    def rnd(self):
        self._rn += 1
        return F.hash01(self._rn * 1.618)

    # -- the head as a surface: everything on it is placed by direction from its centre
    def hk(self, d):
        cheek = 0.05 * math.exp(-((abs(d.x) - 0.6) ** 2 + (d.y + 0.32) ** 2) / 0.1) * clamp(d.z + 0.5)
        chin = 0.035 * math.exp(-((d.y + 0.8) ** 2) / 0.08) * clamp(d.z + 0.2)
        return 1 + cheek + chin - 0.035 * clamp((d.y - 0.55) / 0.45)

    def hn(self, d):
        return Vector((d.x / A, d.y / B, d.z / C)).normalized()

    def hp(self, d, lift=0.0):
        d = Vector(d).normalized()
        p = Vector((A * d.x, B * d.y, C * d.z)) * self.hk(d)
        return p + self.hn(d) * (lump(p, self.field, 0.95) + lift)

    # -- construction
    def _head(self):
        m, eR = self.m, 0.062 * self.m.get("eyes", 1.0)
        self.eR = eR
        mb, seg, nv = MB(), 96, 48
        rows, uvr, blush = [], [], []
        for i in range(1, nv):
            th = -pi / 2 + pi * i / nv
            row = []
            for j in range(seg):
                d = Vector((cos(th) * sin(2 * pi * j / seg), sin(th), cos(th) * cos(2 * pi * j / seg)))
                row.append(self.hp(d))
                blush.append(math.exp(-((abs(d.x) - 0.56) ** 2 + (d.y + 0.3) ** 2) / 0.03) * clamp(d.z * 2.5))
            rows.append(row)
            uvr.append([(j / seg, i / nv) for j in range(seg + 1)])
        base = mb.grid(rows, uvr)
        mb.fan(self.hp((0, -1, 0)), [base + j for j in range(seg)], flip=True)
        mb.fan(self.hp((0, 1, 0)), [base + (nv - 2) * seg + j for j in range(seg)])
        F._obj("head", mb.mesh("head", {"blush": blush + [0.0, 0.0]}), self.head, material=self.skinm)
        F._obj("neck", one(lambda q: q.lathe([(0.046, 0.5), (0.044, 0.56), (0.047, 0.62)], 24, 6)), self.body, material=self.skinm)

        lidm = pmat(F.shade(self.skin, 0.96), "lid")
        hair = m.get("hair", {}).get("color", "#5a3a26")
        bushy = F.extra(m, "bushy_brows")
        bcol = bushy or m.get("brow", F.shade(hair, 0.8))
        self.eyes = []
        for s in (-1, 1):
            d = face(s * 0.4 + (self.rnd() - 0.5) * 0.02, 0.02 + (self.rnd() - 0.5) * 0.03)
            eR = self.eR * (0.97 + 0.06 * self.rnd())
            E = self.hp(d) - self.hn(d) * eR * 0.5
            g = F.empty(self.head, E, name="eye")
            F._obj("white", one(lambda q: q.ball(r=eR, seg=28)), g, material=pmat("#f4efe6", "white", boil=False))
            look = F.empty(g)
            F._obj("pupil", one(lambda q: q.ball(r=eR * 0.5, seg=20)), look, (0, 0, eR * 0.9), s=(1, 1, 0.34), material=F.mat("#0b0a0a", "eye"))
            lid = F._obj("lid", self._lid(eR * 1.1, eR * 0.11, True), g, material=lidm)
            F._obj("low", self._lid(eR * 1.07, eR * 0.06, False), g, r=(1.18, 0, 0), material=lidm)
            # brow: a flattened rope pressed on above the eye
            bd = face(E.x / A, (E.y + eR * 1.42) / B)
            bn = self.hn(bd)
            k = 1.7 if bushy is not None else 1.0
            pts = [(t * 0.058, 0.01 * (1 - t * t), 0) for t in (-1, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 1)]
            bm = one(lambda q: q.sweep(pts, lambda t: 0.013 * k * (1 - 0.55 * abs(2 * t - 1) ** 3), 10, [(0, 0, 1)] * 9, flat=0.7))
            brow = F._obj("brow", bm, self.head, material=pmat(bcol, "hair", "rib_v", n=(3.0, 1.0), depth=0.002))
            brow.rotation_mode = "QUATERNION"
            q0 = Vector((0, 0, 1)).rotation_difference(bn)
            self.eyes.append((s, g, look, lid, brow, self.hp(bd, 0.005), q0))
        nd = face(0, -0.2)
        nose = one(lambda q: q.ball(r=(0.037, 0.033, 0.07), seg=20, fn=lambda d: 1 - 0.42 * max(0.0, d.z)))
        F._obj("nose", nose, self.head, self.hp(nd) - self.hn(nd) * 0.012 + Vector(((self.rnd() - 0.5) * 0.008, 0, 0)), (-0.28, (self.rnd() - 0.5) * 0.2, (self.rnd() - 0.5) * 0.3), material=pmat(mixhex(self.skin, "#e0703c", 0.68), "skin"))
        for s in (-1, 1):
            p = self.hp(Vector((s * 0.985, -0.08 + (self.rnd() - 0.5) * 0.06, -0.12)))
            F._obj("ear", one(lambda q: q.ball(r=(0.022, 0.052, 0.042), seg=18)), self.head, p + Vector((s * 0.004, 0, 0)), material=self.skinm)
            F._obj("earin", one(lambda q: q.ball(r=(0.009, 0.03, 0.022), seg=14)), self.head, p + Vector((s * 0.019, 0, 0.004)),
                   material=pmat(F.shade(self.skin, 0.78), "skin"))

    @staticmethod
    def _lid(r, rim, up):
        """Half a shell that turns over the eye, with a rolled edge like a real clay eyelid."""
        mb, seg, nv = MB(), 24, 8
        ths = [(pi / 2) * i / nv for i in range(nv)] if up else [-(pi / 2) + (pi / 2) * (i + 1) / nv for i in range(nv)]
        rows = [[Vector((cos(th) * sin(2 * pi * j / seg), sin(th), cos(th) * cos(2 * pi * j / seg))) * r for j in range(seg)] for th in ths]
        uvr = [[(j / seg, i / nv) for j in range(seg + 1)] for i in range(nv)]
        base = mb.grid(rows, uvr)
        if up: mb.fan((0, r, 0), [base + (nv - 1) * seg + j for j in range(seg)])
        else: mb.fan((0, -r, 0), [base + j for j in range(seg)], flip=True)
        ring = [Vector((sin(2 * pi * j / 28), 0, cos(2 * pi * j / 28))) for j in range(28)]
        mb.sweep([q * r for q in ring], rim, 8, ring, closed=True)
        return mb.mesh("lid")

    def _mouths(self):
        """Ready-made mouths swapped between photos, the way stop motion does it: one closed line
        shaped by the mood, and three open shapes for speech."""
        e = F.LIB.EMOTIONS.get(self.st.get("emotion", "neutral"), F.LIB.EMOTIONS["neutral"])
        c, f0 = e["curve"], -0.56
        w = 0.2 + 0.05 * abs(c)
        pts, nrm = [], []
        for i in range(13):
            s = -1 + 2 * i / 12
            d = face(s * w, f0 + c * 0.085 * (s * s - 0.4))
            pts.append(self.hp(d, -0.002)); nrm.append(self.hn(d))
        dark = F.mat("#4a1d1c", "mouth")
        closed = F._obj("mouth", one(lambda q: q.sweep(pts, lambda t: 0.0075 * (1 - 0.7 * abs(2 * t - 1) ** 3), 8, nrm, flat=0.8)), self.head, material=dark)
        self.mouths = [(0.0, [closed])]
        lipm = pmat(mixhex(self.skin, "#c2504a", 0.45), "skin")
        K = 22
        for lv, (w, h) in ((0.4, (0.13, 0.07)), (0.7, (0.15, 0.125)), (1.0, (0.17, 0.18))):
            cen = f0 - h * 0.3
            ang = [-2 * pi * j / K for j in range(K)]
            pt = lambda q, a, lift: self.hp(face(q * w * cos(a), cen + q * h * sin(a)), lift)
            mb = MB()
            rows = [[pt(q, a, 0.003) for a in ang] for q in (0.3, 0.65, 1.0)]
            base = mb.grid(rows, [[(0, 0)] * (K + 1)] * 3)
            mb.fan(pt(0, 0, 0.003), [base + j for j in range(K)], flip=True)
            objs = [F._obj("cavity", mb.mesh("cavity"), self.head, material=dark)]
            loop = [pt(1.0, a, 0.004) for a in ang]
            ln = [self.hn(face(w * cos(a), cen + h * sin(a))) for a in ang]
            objs.append(F._obj("lips", one(lambda q: q.sweep(loop, 0.0085, 8, ln, closed=True)), self.head, material=lipm))
            if lv >= 0.7:
                td = face(0, cen - h * 0.5)
                tn = self.hn(td)
                objs.append(F._obj("tongue", one(lambda q: q.ball(r=(w * A * 0.5, h * B * 0.32, 0.007), seg=14)), self.head, self.hp(td, 0.004),
                                   (-math.atan2(tn.y, tn.z), 0, 0), material=pmat("#d86a72", "skin", boil=False)))
            if lv >= 1.0:
                td = face(0, cen + h * 0.62)
                tn = self.hn(td)
                objs.append(F._obj("teeth", one(lambda q: q.ball(r=(w * A * 0.6, h * B * 0.17, 0.006), seg=14)), self.head, self.hp(td, 0.004),
                                   (-math.atan2(tn.y, tn.z), 0, 0), material=pmat("#f4efe6", "white", boil=False)))
            self.mouths.append((lv, objs))

    def _strand(self, mb, root, tip, r0, vol=0.01, hang=0.0, tip_lift=0.0, blunt=False, curl=0.0, K=12):
        pts, nrm = [], []
        for i in range(K + 1):
            s = i / K
            d = slerp(root, tip, s)
            pts.append(self.hp(d, r0 * 0.42 + vol * max(0.0, sin(pi * s)) ** 0.8 + tip_lift * s ** 3))
            nrm.append(self.hn(d))
        if hang > 0:
            last = pts[-1]
            out = Vector((tip.x, 0, tip.z))
            out = out.normalized() if out.length > 1e-6 else Vector((0, 0, -1))
            for k in range(1, 7):
                q = k / 6
                pts.append(last + Vector((0, -hang * q, 0)) + out * (0.012 * sin(pi * q) - curl * q * q))
                nrm.append(out)

        def rad(t):
            a = min(1.0, 0.5 + 3.0 * t)
            return r0 * a * (min(1.0, 0.5 + 3.0 * (1 - t)) if blunt else max(0.08, (1 - t ** 5) ** 0.6))
        mb.sweep(pts, rad, 8, nrm, flat=0.6, wide=1.15)

    def _hair(self):
        hd = self.m.get("hair", {})
        col = hd.get("color", "#5a3a26")
        S = dict(HAIR["fringe"], **HAIR.get(hd.get("style", "fringe"), {}))
        mode, n, r0, line = S["mode"], S["n"], S["r"], S["line"]
        hl = lambda az: tri(line, az)
        mb = MB()
        if mode == "radial":
            crown = Vector(S["crown"]).normalized()
            hang = S.get("hang", (0, 0, 0))
            for i in range(n):
                az = -pi + 2 * pi * (i + 0.5) / n + (self.rnd() - 0.5) * 0.08
                tip = dirv(az, hl(az) - tri(S["over"], az) * (1 - S["jag"] * self.rnd()))
                root = (crown + 0.2 * Vector((sin(az), 0, cos(az)))).normalized()
                self._strand(mb, root, tip, r0 * (0.85 + 0.3 * self.rnd()), S["vol"], tri(hang, az) * (0.85 + 0.3 * self.rnd()), S.get("tip_lift", 0.0), curl=S.get("curl", 0.0))
        elif mode == "ring":  # bald on top: a band round the sides and back
            for i in range(n):
                az = -pi + 2 * pi * (i + 0.5) / n
                if abs(az) < 0.95:
                    continue
                self._strand(mb, dirv(az, S["top"] + 0.06 * self.rnd()), dirv(az, hl(az) - tri(S["over"], az) * (1 - S["jag"] * self.rnd())), r0, S["vol"], K=8)
        else:  # pulled back to one or two knots, then a bun or tails
            knots = [Vector(k).normalized() for k in S["knots"]]
            for i in range(n):
                az = -pi + 2 * pi * (i + 0.5) / n
                start = dirv(az, hl(az) - 0.03)
                k = max(knots, key=lambda q: q.dot(start)) if len(knots) == 1 or abs(start.x) > 0.08 else knots[i % 2]
                self._strand(mb, start, k, r0 * (0.9 + 0.2 * self.rnd()), S["vol"], blunt=True)
            for i in range(S.get("bangs", 0)):  # a few loose ones over the forehead
                az = -0.5 + 1.0 * (i + 0.5) / S["bangs"]
                self._strand(mb, dirv(az * 0.5, 0.93), dirv(az, hl(az) - 0.14 * (0.6 + 0.4 * self.rnd())), r0 * 0.9, 0.012)
            tie = hd.get("tie", "#e9b93a")
            for k in knots:
                P, ax = self.hp(k), self.hn(k)
                e1 = ax.cross(Vector((0, 1, 0)))
                e1 = e1.normalized() if e1.length > 1e-4 else Vector((1, 0, 0))
                e2 = ax.cross(e1)
                if S.get("bun"):  # a coiled rope, like a cinnamon roll
                    b0 = S["bun"]
                    pts, nrm = [], []
                    for i in range(46):
                        t = i / 45
                        a, rho = t * 2.6 * 2 * pi, b0 * (1 - 0.82 * t)
                        pts.append(P + e1 * (rho * cos(a)) + e2 * (rho * sin(a)) + ax * (b0 * (0.25 + 0.75 * sin(t * pi / 2))))
                        nrm.append((ax + (e1 * cos(a) + e2 * sin(a)) * 0.6).normalized())
                    mb.sweep(pts, lambda t: b0 * 0.33 * (1 - 0.4 * t), 8, nrm)
                if S.get("tail"):
                    L = S["tail"]
                    side = Vector((k.x, 0, k.z))
                    side = side.normalized() if side.length > 1e-4 else Vector((0, 0, -1))
                    for q in range(3):
                        sp = (q - 1) * 0.5
                        pts = [P + ax * 0.02 + side * (0.09 * sin(t * pi * 0.6) + 0.015 * sin(t * 9 + q)) + e1 * (sp * 0.035 * t) + Vector((0, -L * t * t - 0.02 * t, 0))
                               for t in [i / 10 for i in range(11)]]
                        mb.sweep(pts, lambda t: r0 * 1.25 * (0.6 + 0.8 * t) * max(0.1, (1 - t ** 4) ** 0.6), 8)
                    F._obj("bobble", one(lambda q: q.ball(r=0.03, seg=14)), self.head, P + ax * 0.018, material=pmat(tie, "cloth"))
        # a thin cap under the strands so no scalp shows between them
        seg, nv = 48, 24
        rows = [[self.hp(dirv(-pi + 2 * pi * j / seg, sin(-pi / 2 + pi * i / nv)), 0.004) for j in range(seg)] for i in range(1, nv)]

        def bare(i, j):
            az, y = -pi + 2 * pi * (j + 0.5) / seg, sin(-pi / 2 + pi * (i + 1.5) / nv)
            if mode == "ring":
                return abs(az) < 1.0 or y > S["top"] + 0.03 or y < hl(az) - 0.02
            return y < hl(az) - 0.01
        base = mb.grid(rows, [[(0.0, 0.0)] * (seg + 1)] * (nv - 1), skip=bare)
        if mode != "ring":
            mb.fan(self.hp((0, 1, 0), 0.004), [base + (nv - 2) * seg + j for j in range(seg)])
        F._obj("hair", mb.mesh("hair"), self.head, material=pmat(col, "hair", "rib_v", n=(3.0, 1.0), depth=0.0028))

    def _torso(self):
        m, g = self.m, self.g
        top = m.get("top", {})
        kind, col = top.get("kind", "sweater"), top.get("color", "#d9a441")
        col2, pat = top.get("color2", "#f3ead2"), top.get("pattern", "rib")
        sx, sz = g, 0.8 * g
        self.sx, self.sz = sx, sz
        self.tprof = T0
        add = lambda mesh, mat: F._obj("cloth", mesh, self.body, material=mat)
        ring = lambda y, r, lift=0.0, tilt=0.0: [Vector((r * sx * sin(a), y + lift - tilt * cos(a), r * sz * cos(a))) for a in [2 * pi * j / 40 for j in range(40)]]
        rn = lambda pts: [Vector((p.x, 0, p.z)).normalized() for p in pts]
        ribs = 30
        ribw = lambda az, y: 0.05 * abs(sin(ribs * az / 2)) ** 0.7 - 0.025
        if kind == "dress":
            sk = top.get("skirt", col)
            pleat = lambda az, y: 0.06 * cos(9 * az) * clamp((0.33 - y) / 0.15)
            add(one(lambda q: q.lathe(SKIRT, 144, 22, sx, sz, wave=pleat, field=self.field, amt=0.5)), pmat(sk, "cloth", "score_h", n=(1.0, 58.0), depth=0.0045))
            add(one(lambda q: q.lathe(BODICE, 72, 18, sx, sz, field=self.field, amt=0.5)), pmat(col, "cloth", top.get("pattern", "dots"), n=(34.0, 46.0), depth=0.004))
            p = ring(0.338, 0.126)
            add(one(lambda q: q.sweep(p, 0.012, 8, rn(p), closed=True)), pmat(F.shade(sk, 0.85), "cloth", "rib_h", n=(1.0, 80.0)))
            self.tprof = BODICE
        elif kind in ("jacket", "cardigan", "coat"):
            prof = COAT if kind == "coat" else T0
            self.tprof = prof
            y0 = prof[1][1]
            add(one(lambda q: q.lathe(T0, 72, 22, sx, sz, field=self.field, amt=0.5)),
                pmat(col2, "cloth", top.get("pattern2", "stripes" if top.get("stripe") else "score_h"), top.get("stripe"), n=(30.0, 34.0), depth=0.003))
            gap = lambda y: 0.15 + 0.36 * smooth((y - 0.3) / 0.24)
            wave = ribw if pat == "rib" else None
            add(one(lambda q: q.lathe(prof, 180 if wave else 108, 28, sx, sz, wave=wave, skip=lambda az, y: abs(az) < gap(y), field=self.field, amt=0.5, inflate=0.016)),
                pmat(col, "cloth", "score_h" if wave else "score_v", n=(44.0, 50.0), depth=0.004))
            em = pmat(F.shade(col, 0.9), "cloth", "rib_h", n=(1.0, 70.0))
            for s in (-1, 1):  # the rolled front edges, thicker toward the collar
                ys = [lerp(y0 - 0.005, 0.536, i / 16) for i in range(17)]
                pts = [Vector(((prof_r(prof, y) + 0.02) * sx * sin(s * gap(y)), y, (prof_r(prof, y) + 0.02) * sz * cos(s * gap(y)))) for y in ys]
                add(one(lambda q: q.sweep(pts, lambda t: 0.012 + 0.009 * smooth((t - 0.55) / 0.35), 8, rn(pts), flat=0.75, wide=1.3)), em)
            cp = [Vector((0.07 * sx * sin(a), 0.548 + 0.012 * abs(cos(a / 2)) - 0.012, 0.07 * sz * cos(a))) for a in [lerp(0.5, 2 * pi - 0.5, i / 24) for i in range(25)]]
            add(one(lambda q: q.sweep(cp, 0.017, 8, rn(cp), flat=0.8, wide=1.2)), em)
            if kind == "coat":
                p = ring(0.345, prof_r(prof, 0.345) + 0.02)
                add(one(lambda q: q.sweep(p, 0.012, 8, rn(p), closed=True, flat=0.6, wide=1.5)), pmat(F.shade(col, 0.82), "cloth"))
            for i in range(top.get("buttons", 3 if kind != "jacket" else 2)):
                y = 0.3 + 0.07 * i
                a = -gap(y) - 0.07
                rr = prof_r(prof, y) + 0.03
                F._obj("button", one(lambda q: q.ball(r=(0.012, 0.012, 0.007), seg=12)), self.body, (rr * sx * sin(a), y, rr * sz * cos(a)), (0, a, 0),
                       material=pmat(top.get("button", F.shade(col, 0.6)), "shoe"))
        else:  # sweater, shirt, tracksuit, overalls: one pulled-on piece
            base = col2 if kind == "overalls" else col
            wave = ribw if pat == "rib" else None
            pm = {"rib": "score_h", "plain": "plain", "stripes": "stripes"}.get(pat, pat)
            add(one(lambda q: q.lathe(T0, 180 if wave else 72, 26, sx, sz, wave=wave, field=self.field, amt=0.5)),
                pmat(base, "cloth", pm, top.get("stripe"), n=(30.0, 30.0 if pm == "stripes" else 46.0), depth=0.0035))
            band = pmat(top.get("trim", F.shade(base, 0.9)), "cloth", "rib_h", n=(1.0, 80.0))
            p = ring(0.236, 0.131)
            add(one(lambda q: q.sweep(p, 0.014, 8, rn(p), closed=True)), band)
            p = ring(0.548, 0.064, tilt=0.012)
            add(one(lambda q: q.sweep(p, 0.016, 8, rn(p), closed=True, flat=0.8)), band)
            if kind == "tracksuit":  # a zip line and a stripe down the front
                pts = [Vector((0, y, (prof_r(T0, y) + 0.004) * sz)) for y in [lerp(0.245, 0.535, i / 10) for i in range(11)]]
                add(one(lambda q: q.sweep(pts, 0.006, 6, [(0, 0, 1)] * 11)), pmat(top.get("trim", "#d22a22"), "cloth"))
            if kind == "overalls":
                self._panel(col, -0.62, 0.62, 0.222, 0.455, 0.014)
                for s in (-1, 1):  # straps over the shoulders
                    pts = []
                    for i in range(15):
                        t = i / 14
                        a = s * lerp(0.42, pi - 0.5, smooth((t - 0.3) / 0.4))
                        y = lerp(0.45, 0.535, smooth(t / 0.35)) if t < 0.5 else lerp(0.535, 0.4, smooth((t - 0.65) / 0.35))
                        rr = prof_r(T0, y) + 0.018
                        pts.append(Vector((rr * sx * sin(a), y, rr * sz * cos(a))))
                    add(one(lambda q: q.sweep(pts, 0.014, 8, rn(pts), flat=0.5, wide=1.4)), pmat(col, "cloth", "score_v", n=(2.0, 1.0)))
                    rr = prof_r(T0, 0.44) + 0.03
                    F._obj("button", one(lambda q: q.ball(r=(0.014, 0.014, 0.008), seg=12)), self.body, (rr * sx * sin(s * 0.42), 0.44, rr * sz * cos(s * 0.42)), (0, s * 0.42, 0),
                           material=pmat("#e9b93a", "shoe"))

    def _panel(self, col, a0, a1, y0, y1, lift, prof=None, pattern="score_v"):
        """A slab laid on the front of the trunk (a bib, an apron), with a rolled edge."""
        prof = prof or self.tprof
        sx, sz = self.sx, self.sz
        pt = lambda a, y: Vector(((prof_r(prof, y) + lift) * sx * sin(a), y, (prof_r(prof, y) + lift) * sz * cos(a)))
        na, ny = 22, 14
        rows = [[pt(lerp(a0, a1, j / na), lerp(y0, y1, i / ny)) for j in range(na + 1)] for i in range(ny + 1)]
        uvr = [[(j / na, lerp(y0, y1, i / ny)) for j in range(na + 1)] for i in range(ny + 1)]
        mb = MB()
        mb.grid(rows, uvr, wrap=False)
        F._obj("panel", mb.mesh("panel"), self.body, material=pmat(col, "cloth", pattern, n=(16.0, 50.0), depth=0.0025 if pattern == "cross" else 0.004))
        edge = [pt(lerp(a0, a1, j / na), y0) for j in range(na + 1)] + [pt(a1, lerp(y0, y1, i / ny)) for i in range(1, ny + 1)] \
            + [pt(lerp(a1, a0, j / na), y1) for j in range(1, na + 1)] + [pt(a0, lerp(y1, y0, i / ny)) for i in range(1, ny)]
        en = [Vector((p.x, 0, p.z)).normalized() for p in edge]
        F._obj("edge", one(lambda q: q.sweep(edge, 0.009, 8, en, closed=True)), self.body, material=pmat(F.shade(col, 0.9), "cloth"))

    def _limbs(self):
        m, g = self.m, self.g
        top, bot = m.get("top", {}), m.get("bottom", {})
        kind = top.get("kind", "sweater")
        tcol = top.get("color2", "#f3ead2") if kind == "overalls" else top.get("color", "#d9a441")
        rib = top.get("pattern", "rib") == "rib" and kind not in ("dress",)
        sleeve = pmat(tcol, "cloth", "rib_v" if rib else ("dots" if kind == "dress" else "score_v"), n=(12.0, 46.0) if rib else (10.0, 46.0), depth=0.004)
        self.short = top.get("sleeve") == "short"
        self.SX = 0.118 * g + 0.012
        self.arms = [Tube(self.body, sleeve, 0.045, 0.039, cuff=0.0 if self.short else 0.16) for _ in range(2)]
        self.forearms = [Tube(self.body, self.skinm, 0.034, 0.031) for _ in range(2)] if self.short else None
        self.hands = []
        for s in (-1, 1):
            mb = MB()
            mb.ball((0, 0.034, 0), (0.036, 0.04, 0.025), 16)
            for i, fx in enumerate((-0.026, -0.009, 0.009, 0.026)):
                mb.ball((fx, 0.07 - abs(fx) * 0.25, 0.002), (0.0105, 0.022, 0.012), 10)
            mb.ball((-s * 0.036, 0.04, 0.012), (0.012, 0.022, 0.013), 10, Euler((0, 0, -s * 0.6)).to_matrix())
            h = F._obj("hand", mb.mesh("hand"), self.body, material=self.skinm)
            h.rotation_mode = "QUATERNION"
            self.hands.append(h)
        # hips, legs and shoes stand on the ground and do not lean with the body
        bk = bot.get("kind", "none" if kind == "dress" else "trousers")
        bcol = top.get("color") if kind == "overalls" else bot.get("color", "#3f4f6b")
        self.lx = 0.062 * g
        self.bare = bk in ("none", "skirt")
        if bk == "skirt":
            pleat = lambda az, y: 0.05 * cos(9 * az) * clamp((0.3 - y) / 0.12)
            F._obj("skirt", one(lambda q: q.lathe([(0.1, 0.15), (0.17, 0.158), (0.18, 0.18), (0.15, 0.25), (0.128, 0.3)], 144, 16, self.sx, self.sz, wave=pleat)),
                   self.root, material=pmat(bcol, "cloth", "score_h", n=(1.0, 58.0)))
        elif not self.bare:
            F._obj("hips", one(lambda q: q.lathe(HIPS, 48, 10, self.sx, self.sz)), self.root, material=pmat(bcol, "cloth", "score_v", n=(40.0, 50.0)))
        legm = pmat(m.get("tights", self.skin), "skin") if self.bare else pmat(bcol, "cloth", "score_v", n=(12.0, 50.0), depth=0.0035)
        r = (0.037, 0.033) if self.bare else (0.062, 0.052)
        self.legs = [Tube(self.root, legm, r[0], r[1], cuff=0.0 if self.bare else 0.1) for _ in range(2)]
        shoe = F.extra(m, "boots") or m.get("shoe", "#7a4a2b")
        self.feet = []
        for s in (-1, 1):
            f = F.empty(self.root, name="foot")
            F._obj("shoe", one(lambda q: q.ball((0, 0.036, 0.03), (0.052, 0.038, 0.08), 18, fn=lambda d: 1 - 0.12 * max(0.0, -d.z))), f, material=pmat(shoe, "shoe"))
            F._obj("sole", one(lambda q: q.ball((0, 0.011, 0.03), (0.056, 0.013, 0.085), 18)), f, material=pmat(F.shade(shoe, 0.45), "shoe"))
            if F.extra(m, "boots"):
                F._obj("bootleg", one(lambda q: q.lathe([(0.05, 0.03), (0.05, 0.1), (0.054, 0.125)], 20, 6)), f, material=pmat(shoe, "shoe"))
            self.feet.append((s, f))

    def _extras(self):
        m, sx, sz = self.m, self.sx, self.sz
        if F.extra(m, "glasses") is not None:
            gm = pmat("#2b2724", "shoe", boil=False)
            for s, g, *_ in self.eyes:
                F._obj("rim", F.m_torus(self.eR * 1.22, 0.007, lump=0), g, (0, 0, self.eR * 0.78), material=gm)
            a, b = self.eyes[0][1].location, self.eyes[1][1].location
            z = a.z + self.eR * 0.78
            F._obj("bridge", one(lambda q: q.sweep([(a.x + self.eR * 1.2, a.y, z), (0, a.y + 0.008, z + 0.012), (b.x - self.eR * 1.2, b.y, z)], 0.006, 6)), self.head, material=gm)
        mo = F.extra(m, "moustache")
        if mo is not None:
            mm = pmat(mo or "#1c1410", "hair", "rib_v", n=(3.0, 1.0), depth=0.002)
            for s in (-1, 1):
                ds = [face(s * (0.03 + 0.3 * t), -0.4 - 0.07 * t * t) for t in [i / 8 for i in range(9)]]
                F._obj("moustache", one(lambda q: q.sweep([self.hp(d, 0.008) for d in ds], lambda t: 0.019 * (1 - 0.8 * t * t), 8, [self.hn(d) for d in ds], flat=0.7)), self.head, material=mm)
        if F.extra(m, "pearls") is not None:
            pm = pmat("#f6f1e6", "white", boil=False)
            for i in range(11):
                a = -1.3 + 2.6 * i / 10
                F._obj("pearl", one(lambda q: q.ball(r=0.0145, seg=12)), self.body, (0.082 * sx * sin(a), 0.545 - 0.03 * cos(a), 0.085 * sz * cos(a) + 0.012), material=pm)
        if F.extra(m, "earrings") is not None:
            for s in (-1, 1):
                F._obj("earring", one(lambda q: q.ball(r=0.016, seg=12)), self.head, self.hp(Vector((s * 0.985, -0.3, -0.1))) + Vector((s * 0.012, -0.01, 0)), material=pmat(F.extra(m, "earrings") or "#e9b93a", "shoe"))
        ap = F.extra(m, "apron")
        if ap is not None:
            both = lambda y: max(prof_r(BODICE, y) if y > 0.335 else 0.0, prof_r(SKIRT, y) * 1.03 if y < 0.345 else 0.0)
            prof = [(both(y), y) for y in [lerp(0.16, 0.48, i / 12) for i in range(13)]]
            self._panel(ap or "#f3efe4", -0.8, 0.8, 0.165, 0.475, 0.016, prof, "cross")
            self._panel(ap or "#f3efe4", -0.3, 0.3, 0.195, 0.275, 0.026, prof, "cross")  # a pocket
            p = [Vector(((prof_r(BODICE, 0.345) + 0.02) * sx * sin(a), 0.345, (prof_r(BODICE, 0.345) + 0.02) * sz * cos(a))) for a in [2 * pi * j / 40 for j in range(40)]]
            F._obj("tie", one(lambda q: q.sweep(p, 0.009, 8, [Vector((v.x, 0, v.z)).normalized() for v in p], closed=True)), self.body, material=pmat(F.shade(ap or "#f6f3ea", 0.9), "cloth"))
        bd = F.extra(m, "bandana")
        if bd is not None:
            ds = [dirv(a, 0.5 + 0.22 * cos(a)) for a in [2 * pi * j / 48 for j in range(48)]]
            F._obj("band", one(lambda q: q.sweep([self.hp(d, 0.03) for d in ds], 0.022, 8, [self.hn(d) for d in ds], flat=0.55, wide=1.7, closed=True)), self.head,
                   material=pmat(bd or "#c8322b", "cloth", "dots", n=(2.0, 30.0), depth=0.003))
            k = self.hp(dirv(2.2, 0.36), 0.04)
            for off in ((0, 0.02, 0), (0.02, -0.03, -0.02)):
                F._obj("knot", one(lambda q: q.ball(r=(0.028, 0.036, 0.022), seg=12)), self.head, k + Vector(off), material=pmat(bd or "#c8322b", "cloth"))
        bp = F.extra(m, "backpack")
        if bp is not None:
            F._obj("pack", one(lambda q: q.ball((0, 0.4, -0.14), (0.11, 0.12, 0.065), 20, fn=lambda d: 1 + 0.12 * (abs(d.x) ** 4 + abs(d.y) ** 4))), self.body,
                   material=pmat(bp or "#f2c230", "cloth", "cross", n=(10.0, 40.0)))
            for s in (-1, 1):
                pts = []
                for i in range(11):
                    t = i / 10
                    y = lerp(0.33, 0.53, sin(t * pi / 2) ** 0.8) if t < 0.6 else lerp(0.53, 0.47, (t - 0.6) / 0.4)
                    a = s * lerp(0.55, 2.4, smooth((t - 0.35) / 0.5))
                    rr = prof_r(self.tprof, y) + 0.022
                    pts.append(Vector((rr * sx * sin(a), y, rr * sz * cos(a))))
                F._obj("strap", one(lambda q: q.sweep(pts, 0.012, 8, [Vector((p.x, 0, p.z)).normalized() for p in pts], flat=0.5, wide=1.3)), self.body,
                       material=pmat(F.shade(bp or "#f2c230", 0.85), "cloth"))
        for name, col, r, y0 in (("chain", "#e0b93a", 0.008, 0.4), ("whistle", "#d9d9d9", 0.006, 0.42)):
            if F.extra(m, name) is None:
                continue
            pts = [Vector(((prof_r(self.tprof, 0.5) + 0.03) * sx * sin(a) * 0.8, lerp(0.535, y0, (1 - abs(a) / 2.4) ** 1.5), (prof_r(self.tprof, 0.45) + 0.034) * sz * cos(a)))
                   for a in [lerp(-2.4, 2.4, i / 20) for i in range(21)]]
            F._obj(name, one(lambda q: q.sweep(pts, r, 6)), self.body, material=pmat(col, "shoe", "rib_h", n=(1.0, 160.0), boil=False))
            if name == "whistle":
                F.build_prop("whistle", None, self.body, (0, y0 - 0.02, (prof_r(self.tprof, y0) + 0.045) * sz), s=0.42)
        ti = F.extra(m, "tie")
        if ti is not None:
            F._obj("tie", one(lambda q: q.ball((0, 0.44, (prof_r(self.tprof, 0.44) + 0.012) * sz), (0.022, 0.085, 0.01), 14, fn=lambda d: 1 + 0.5 * max(0.0, -d.y))), self.body,
                   material=pmat(ti or "#b3402e", "cloth", "score_v", n=(4.0, 1.0)))

    # -- per-photo pose
    def update(self, frame, mouth):
        st, seed, SX = self.st, self.seed, self.SX
        t = frame / F.FPS
        g = st.get("gesture", "idle")
        e = F.LIB.EMOTIONS.get(st.get("emotion", "neutral"), F.LIB.EMOTIONS["neutral"])
        x = self.x
        bodyY, rotX, rotZ, yawAdd, xOff, walking = 0.0, 0.0, 0.0, 0.0, 0.0, False
        hX, hY, hZ = 0.0, 0.0, 0.0  # the head nods (x), turns (y) and tilts (z) on its neck
        chest = 0.41
        cz = (prof_r(self.tprof, chest) + 0.03) * self.sz  # just in front of the chest
        idleL, idleR = [-(SX + 0.045), 0.275, 0.03], [SX + 0.045, 0.275, 0.03]
        L, Rh = list(idleL), list(idleR)
        prop_at, prop_rot = None, (0, 0, 0)
        if self.is_speaker:  # talking hands, driven a little by the voice
            k = 0.5 + 0.5 * mouth
            Rh = [SX + 0.07, 0.38 + 0.05 * k * sin(t * 5.3 + seed), cz + 0.04]
            L = [-(SX + 0.06), 0.33 + 0.03 * k * sin(t * 4.1 + seed + 2), cz - 0.02]
            hX += 0.05 * mouth * sin(t * 6.1 + seed); hZ += 0.03 * sin(t * 2.3 + seed)
        if st.get("holds"):
            Rh = [SX + 0.02, chest - 0.02, cz + 0.03]
        if g == "point": Rh = [0.1, 0.47, cz + 0.2]; rotX += 0.05
        elif g == "hold_out": Rh = [0.07, chest, cz + 0.13]; prop_rot = (-0.2, 0, 0)
        elif g == "clutch":
            L = [-0.06, chest - 0.02, cz + 0.01]; Rh = [0.06, chest - 0.02, cz + 0.01]; prop_at = [0, chest + 0.01, cz + 0.05]; rotX += 0.04; hX += 0.1
        elif g == "raise": Rh = [0.3, 0.74, 0.07]
        elif g == "hands_up": L = [-0.31, 0.74, 0.06]; Rh = [0.31, 0.74, 0.06]; bodyY += 0.012
        elif g == "cover_mouth": Rh = [0.035, self.cy - 0.115 * self.hs, 0.25 * self.hs]
        elif g == "cross_arms": L = [0.07, 0.39, cz + 0.005]; Rh = [-0.07, 0.42, cz + 0.02]
        elif g == "shrug": L = [-(SX + 0.13), 0.44, 0.05]; Rh = [SX + 0.13, 0.44, 0.05]; bodyY += 0.01; hZ += 0.12
        elif g == "slump": L = [-(SX + 0.03), 0.25, 0.05]; Rh = [SX + 0.03, 0.25, 0.05]; rotX += 0.12; hX += 0.28
        elif g == "wave": Rh = [0.3 + 0.045 * sin(t * 9), 0.76, 0.06]
        elif g == "jump": bodyY += 0.1 * abs(sin(t * 6.5)); L = [-0.3, 0.72, 0.06]; Rh = [0.3, 0.72, 0.06]
        elif g == "tremble": xOff = (F.hash01(frame + seed) - 0.5) * 0.02; L = [-0.06, 0.43, cz]; Rh = [0.06, 0.43, cz]
        elif g == "lean_in": rotX += 0.16; hX -= 0.08
        elif g == "shake_head": hY += 0.42 * sin(t * 9)
        elif g == "nod": hX += 0.24 * max(0, sin(t * 7))
        elif g == "turn_away": yawAdd = pi * 0.8 * F.ease(t / 0.6)
        elif g == "peek": rotZ = -0.15 if x < 0 else 0.15; hZ += -0.12 if x < 0 else 0.12
        elif g == "walk_in":
            k = F.ease(frame / (self.total * 0.5)); xOff = lerp(-2.4 if x < 0 else 2.4, 0, k); walking = k < 1
        elif g == "walk_out":
            k = F.ease((frame - self.total * 0.5) / (self.total * 0.5)); xOff = lerp(0, -2.4 if x < 0 else 2.4, k); walking = k > 0
        k = F.ease_back(frame / 9.0)  # settle into the pose with a small overshoot
        L = [lerp(a, b, k) for a, b in zip(idleL, L)]
        Rh = [lerp(a, b, k) for a, b in zip(idleR, Rh)]
        # A hand re-poses the puppet for every photo and never lands in exactly the same place.
        hold = frame // max(1, F.STEP)
        amp = 1.0 if (self.is_speaker or g not in ("idle", "cross_arms", "slump", "lean_in", "peek")) else 0.3
        jit = lambda n: (F.hash01(hold * 7.13 + seed * 3.7 + n) - 0.5) * amp
        L = [v + jit(i) * 0.008 for i, v in enumerate(L)]
        Rh = [v + jit(i + 3) * 0.008 for i, v in enumerate(Rh)]
        rotX += jit(6) * 0.012; rotZ += jit(7) * 0.012; hX += jit(8) * 0.02; hZ += jit(9) * 0.02
        if walking:
            bodyY += 0.02 * abs(sin(t * 9)); rotZ += 0.05 * sin(t * 9)
        yaw = 0.0
        if st.get("look") != "camera" and self.other_x is not None:
            yaw = clamp((self.other_x - x) * 0.55, -0.6, 0.6)
        if g == "walk_in" and walking: yaw = 0.9 if x < 0 else -0.9
        if g == "walk_out" and walking: yaw = -0.9 if x < 0 else 0.9
        hY += yaw * 0.45
        yaw = yaw * 0.55 + yawAdd

        self.root.location = (x + xOff * self.H, 0, self.z)
        self.root.rotation_euler = (0, yaw, 0)
        piv = Vector((0, HIP, 0))
        self.body.rotation_euler = (rotX, 0, rotZ)
        self.body.location = piv - Euler((rotX, 0, rotZ), "ZYX").to_matrix() @ piv + Vector((0, bodyY, 0))
        neck = Vector((0, NECK, 0))
        self.head.rotation_euler = (hX, hY, hZ)
        self.head.location = neck + Euler((hX, hY, hZ), "ZYX").to_matrix() @ (Vector((0, self.cy, 0.012)) - neck)

        # eyes: blink, mood, where they look
        bt = (t + F.hash01(seed) * 3) % 3.1
        open_ = e["eye"] * (0.0 if bt < 0.1 else 1.0)
        dart = int(t * 1.3 + seed)
        gy = (F.hash01(dart * 3.1 + seed) - 0.5) * 0.12 + (0.0 if st.get("look") == "camera" else clamp(yaw * 0.6, -0.3, 0.3))
        gx = (F.hash01(dart * 5.7 + seed) - 0.5) * 0.08 + (0.28 if st.get("look") == "up" else -0.28 if st.get("look") == "down" else 0)
        for s, grp, look, lid, brow, bp, q0 in self.eyes:
            look.rotation_euler = (-gx, gy, 0)
            lid.rotation_euler = (lerp(pi / 2, -1.12, clamp(open_ / 0.9) ** 0.5), 0, 0)
            brow.location = bp + Vector((0, e["browY"] * 0.6 + (e["eye"] - 1) * self.eR * 0.5, 0))
            brow.rotation_quaternion = q0 @ Quaternion((0, 0, 1), s * e["brow"] * 0.75)
        mo = clamp(mouth)
        pick = 0.0 if mo < 0.12 else 0.4 if mo < 0.45 else 0.7 if mo < 0.75 else 1.0
        for lv, objs in self.mouths:
            for o in objs:
                o.hide_render = lv != pick

        # arms and hands
        for i, (s, tgt) in enumerate(((-1, L), (1, Rh))):
            sh = Vector((s * self.SX, SH, 0))
            tg = Vector(tgt)
            d = tg - sh
            bend = Vector((s * 0.03, -0.035, -0.02)) * clamp(1.6 - d.length / 0.2)
            end, tan = self.arms[i].pose(sh, tg, bend, 0.5 if self.short else 1.0)
            if self.forearms:
                end, tan = self.forearms[i].pose(sh, tg, bend)
            h = self.hands[i]
            h.location = tg - tan * 0.012
            h.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(tan)
        step = 0.045 * sin(t * 9) if walking else 0.0
        for (s, foot), leg, sz in zip(self.feet, self.legs, (step, -step)):
            lx = s * self.lx
            top_y = (0.2 if self.bare else HIP - 0.02) + bodyY
            leg.pose((lx, top_y, 0), (lx, 0.05 + max(0, sz), sz), (0, 0, 0.008))
            foot.location = (lx, max(0, sz), sz)
        if self.prop:  # whatever it holds stays in the right hand unless the pose says otherwise
            self.prop.location = prop_at or (Rh[0] + 0.01, Rh[1] + 0.045, Rh[2] + 0.04)
            self.prop.rotation_euler = prop_rot


def place(st, staging, cast):
    """Where a puppet stands: people stand shoulder to shoulder, and with three the middle one
    steps forward if it is the smallest and back if it is not, like a family photo."""
    people = [s for s in staging if cast.get(s["who"], {}).get("kind") == "person"]
    x = F.LIB.SLOT_X.get(st["at"], 0)
    z = -0.7 if st.get("depth") == "back" else 0.5 if st.get("depth") == "front" else 0.0
    if len(people) < 2 or st.get("depth"):
        return x, z
    hs = [cast[s["who"]].get("height", 1.2) for s in people]
    k = 0.8 * sum(hs) / len(hs) / 1.25
    x *= k
    if len(people) >= 3 and st["at"] == "center":
        h = cast[st["who"]].get("height", 1.2)
        z = 0.24 if h <= min(hs) + 1e-6 else -0.3
    return x, z


def ground(col, indoor):
    """The table top the set stands on: clay grass scored with a tool when the colour is green,
    big soft paving stones otherwise. Indoors the renderer's plank floor is used."""
    r, g, b = [int(col.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    grass = g > r * 1.04 and g > b * 1.15
    if indoor:
        return F.ground_mat(col, indoor)
    key = f"PG:{col}:{grass}"
    if key in F.MATS:
        return F.MATS[key]
    m, nt, bs = F.new_mat(key)
    X = NB(nt)
    tc = X.N.new("ShaderNodeTexCoord")
    obj = tc.outputs["Object"]
    bp = X.N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.0; bp.inputs["Distance"].default_value = 1.0
    if grass:
        base = X.mix(X.col(col), X.col(F.shade(col, 0.74)), X.ramp(X.noise(obj, 1.1, 3.0), 0.35, 0.7))
        base = X.mix(base, X.col(mixhex(col, "#d8d36a", 0.45)), X.m("MULTIPLY", X.ramp(X.noise(obj, 5.0, 2.0), 0.5, 0.8), 0.5))
        h = None
        for rot, sc in ((0.4, (16.0, 1.0, 120.0)), (-0.9, (120.0, 1.0, 14.0)), (1.9, (13.0, 1.0, 90.0))):
            mp = X.N.new("ShaderNodeMapping")
            mp.inputs["Rotation"].default_value = (0, rot, 0); mp.inputs["Scale"].default_value = sc
            X.L.new(obj, mp.inputs["Vector"])
            n = X.m("MULTIPLY", X.m("SUBTRACT", X.noise(mp.outputs["Vector"], 1.0, 2.0), 0.5), 0.016)
            h = n if h is None else X.m("ADD", h, n)
        X.L.new(h, bp.inputs["Height"])
        base = X.mix(base, X.col("#6d7a55"), X.ramp(h, 0.0, -0.012), "MULTIPLY")
        rough = 0.78
    else:
        v = X.N.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 2.8
        v2 = X.N.new("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value = 2.8
        X.L.new(obj, v.inputs["Vector"]); X.L.new(obj, v2.inputs["Vector"])
        stone = X.ramp(v.outputs["Distance"], 0.0, 0.09)
        sep = X.N.new("ShaderNodeSeparateXYZ"); X.L.new(v2.outputs["Color"], sep.inputs[0])
        tint = X.mix(X.col(F.shade(col, 0.88)), X.col(F.shade(col, 1.08)), sep.outputs["X"])
        tint = X.mix(tint, X.col(F.shade(col, 0.8)), X.m("MULTIPLY", X.ramp(X.noise(obj, 3.0, 2.0), 0.4, 0.8), 0.5))
        base = X.mix(X.col(F.shade(col, 0.72)), tint, stone)
        X.L.new(X.m("MULTIPLY", stone, 0.035), bp.inputs["Height"])
        rough = 0.82
    X.L.new(base, bs.inputs["Base Color"])
    X.L.new(bp.outputs["Normal"], bs.inputs["Normal"])
    F.clay_finish(nt, bs, "ground", rough=rough)
    F.MATS[key] = m
    return m
