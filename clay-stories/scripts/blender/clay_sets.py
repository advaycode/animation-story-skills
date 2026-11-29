"""Hand-made set dressing for the clay look.

The library describes set pieces as boxes, balls, cylinders and cones. This module turns the ones
that matter into what a model maker would build on a tabletop set: roofs covered in rows of
pressed-on tiles, tree crowns made of balled-up lumps, trunks and barrels with bark and staves,
wood scored into planks, stone walls pressed into blocks, plaster with brick showing through,
wallpapered rooms with a wainscot, hills behind the town, and tufts, flowers and pebbles on the
ground. fruit_render.py calls it from build_parts / build_set when the look is clay.
"""
import bpy, math
from mathutils import Matrix, Vector
import clay_people as P

pi, sin, cos = math.pi, math.sin, math.cos
F = None  # the renderer module
_n = [0]


def bind(mod):
    global F
    F = mod


def reseed(v):
    """Every shot of the same place must be dressed the same way: start from the place's own number."""
    _n[0] = int(v) * 31 + 7


def rnd():
    _n[0] += 1
    return F.hash01(_n[0] * 2.399 + 0.37)


# ---------------------------------------------------------------- shapes
def roof(rad, h):
    """A four-sided roof covered in rows of clay tiles, each one pressed on by hand."""
    mb = P.MB()
    apex = Vector((0, h / 2, 0))
    cs = [Vector((rad * cos(pi / 2 * k), -h / 2, rad * sin(pi / 2 * k))) for k in range(4)]
    for k in range(4):
        c0, c1 = cs[k], cs[(k + 1) % 4]
        mid = (c0 + c1) / 2
        ex, ey = (c1 - c0).normalized(), (apex - mid).normalized()
        ez = ex.cross(ey)
        if ez.dot(Vector((mid.x, 0, mid.z))) < 0:
            ex, ez = -ex, -ez  # outward, and still a right-handed frame
        sl, w0 = (apex - mid).length, (c1 - c0).length
        rows = max(3, round(sl / 0.2))
        for r in range(rows):
            v = (r + 0.42) / rows
            w = w0 * (1 - v)
            n = max(1, round(w / 0.21))
            us = [(j + 0.5) / n for j in range(n)] if r % 2 == 0 else [j / n for j in range(n + 1)]
            a, b = w / n * 0.58, sl / rows * 0.8
            for u in us:
                p = (c0 + (c1 - c0) * u) * (1 - v) + apex * v
                th, tw = 0.16 + 0.06 * (rnd() - 0.5), (rnd() - 0.5) * 0.16
                eyt, ezt = ey * cos(th) - ez * sin(th), ez * cos(th) + ey * sin(th)  # lower edge lifts off the row below
                exr, eyr = ex * cos(tw) + eyt * sin(tw), eyt * cos(tw) - ex * sin(tw)
                mb.ball(p + ez * 0.018, (a * (0.94 + 0.12 * rnd()), b, 0.024), 10, Matrix((exr, eyr, ezt)).transposed())
    for c in cs:  # a rolled ridge over each corner seam, and a pinched cap
        out = Vector((c.x, 0, c.z)).normalized()
        pts = [c.lerp(apex, t) + out * 0.02 + Vector((0, 0.03, 0)) for t in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        mb.sweep(pts, lambda t: 0.045 * (1 - 0.35 * t), 8)
    mb.ball(apex + Vector((0, 0.03, 0)), (0.085, 0.07, 0.085), 14)
    return mb.mesh("roof")


def clump(rad):
    """A tree crown or bush: one ball with smaller balls pressed all over it."""
    mb = P.MB()
    mb.ball((0, 0, 0), rad * 0.86, 24)
    n = 14 if rad < 0.35 else 18 if rad < 0.55 else 24
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        rr, a = math.sqrt(max(0.0, 1 - y * y)), i * 2.39996 + rnd() * 0.5
        d = Vector((rr * cos(a), y, rr * sin(a)))
        r = rad * (0.33 + 0.13 * rnd())
        mb.ball(d * rad * (0.66 + 0.1 * rnd()), (r, r * (0.85 + 0.2 * rnd()), r), 14)
    return mb.mesh("clump")


def trunk(rb, rt, h):
    """A rolled trunk, post or barrel with ridges pressed down its length (bark, or staves)."""
    lobes = max(7, round(2 * pi * rb / 0.16))
    flare = 1.25 if rb > rt * 1.2 else 1.0
    prof = [(rb * flare, -h / 2), (rb, -h / 2 + 0.12 * h), ((rb + rt) / 2, 0.0), (rt, h / 2 - 0.06 * h), (rt * 1.06, h / 2)]
    ph = rnd() * 6
    wave = lambda az, y: 0.07 * abs(sin(lobes * az / 2 + ph + 0.5 * sin(y * 4.0))) ** 0.8 - 0.035
    mb = P.MB()
    mb.lathe(prof, seg=max(40, lobes * 8), rings=10, wave=wave)
    return mb.mesh("trunk")


# ---------------------------------------------------------------- materials
def _start(key):
    m, nt, b = F.new_mat(key)
    X = P.NB(nt)
    tc = X.N.new("ShaderNodeTexCoord")
    bp = X.N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 1.0; bp.inputs["Distance"].default_value = 1.0
    return m, nt, b, X, tc.outputs["Object"], bp


def _finish(key, m, nt, b, X, bp, base, height, preset):
    X.L.new(height, bp.inputs["Height"]); X.L.new(bp.outputs["Normal"], b.inputs["Normal"])
    X.L.new(base, b.inputs["Base Color"])
    F.clay_finish(nt, b, preset)
    F.MATS[key] = m
    return m


def _cell(X, v):  # 0 in the middle of each unit, 1 at its edges
    return X.m("MULTIPLY", X.m("ABSOLUTE", X.m("SUBTRACT", X.m("FRACT", v), 0.5)), 2.0)


def wood(col, across=0, planks=6.3):
    """Wood as clay: scored along the grain with a tool, with deeper cuts between planks.
    across = the axis (0 x, 1 y, 2 z of the piece) the cuts are spaced along; planks = planks per unit."""
    key = f"SW:{col}:{across}:{planks}"
    if key in F.MATS:
        return F.MATS[key]
    m, nt, b, X, obj, bp = _start(key)
    mp = X.N.new("ShaderNodeMapping")  # turn the piece so `across` reads as x: one shader for every direction
    mp.inputs["Rotation"].default_value = ((0, 0, 0), (0, 0, -pi / 2), (0, pi / 2, 0))[across]
    X.L.new(obj, mp.inputs["Vector"])
    sep = X.N.new("ShaderNodeSeparateXYZ"); X.L.new(mp.outputs["Vector"], sep.inputs[0])
    x = sep.outputs["X"]
    st = X.N.new("ShaderNodeMapping"); st.inputs["Scale"].default_value = (26.0, 2.2, 2.2)
    X.L.new(mp.outputs["Vector"], st.inputs["Vector"])
    base = X.mix(X.col(col), X.col(F.shade(col, 0.76)), X.ramp(X.noise(st.outputs["Vector"], 1.0, 2.0), 0.35, 0.75))
    base = X.mix(base, X.col(F.shade(col, 1.12)), X.m("MULTIPLY", X.ramp(X.noise(obj, 9.0, 1.0), 0.55, 0.85), 0.3))
    wob = X.m("MULTIPLY", X.m("SUBTRACT", X.noise(obj, 5.0, 1.0), 0.5), 0.8)
    fine = X.ramp(_cell(X, X.m("ADD", X.m("MULTIPLY", x, 44.0), wob)), 0.72, 1.0)
    seam = X.ramp(_cell(X, X.m("ADD", X.m("MULTIPLY", x, planks), X.m("MULTIPLY", wob, 0.2))), 0.9, 1.0)
    h = X.m("ADD", X.m("MULTIPLY", fine, -0.003), X.m("MULTIPLY", seam, -0.009))
    base = X.mix(base, X.col("#6b5a50"), X.m("MINIMUM", X.m("ADD", X.m("MULTIPLY", fine, 0.35), X.m("MULTIPLY", seam, 0.7)), 1.0), "MULTIPLY")
    return _finish(key, m, nt, b, X, bp, base, h, "wood")


def stone(col):
    """Stone as clay: rounded blocks pressed side by side, darker in the joints."""
    key = f"SS:{col}"
    if key in F.MATS:
        return F.MATS[key]
    m, nt, b, X, obj, bp = _start(key)
    v = X.N.new("ShaderNodeTexVoronoi"); v.feature = "DISTANCE_TO_EDGE"; v.inputs["Scale"].default_value = 6.0
    v2 = X.N.new("ShaderNodeTexVoronoi"); v2.inputs["Scale"].default_value = 6.0
    X.L.new(obj, v.inputs["Vector"]); X.L.new(obj, v2.inputs["Vector"])
    body = X.ramp(v.outputs["Distance"], 0.0, 0.08)
    sep = X.N.new("ShaderNodeSeparateXYZ"); X.L.new(v2.outputs["Color"], sep.inputs[0])
    tint = X.mix(X.col(F.shade(col, 0.86)), X.col(F.shade(col, 1.08)), sep.outputs["X"])
    base = X.mix(X.col(F.shade(col, 0.6)), tint, body)
    return _finish(key, m, nt, b, X, bp, base, X.m("MULTIPLY", body, 0.022), "stone")


def plaster(col):
    """A plastered wall where patches have come away and the brick shows."""
    key = f"SP:{col}"
    if key in F.MATS:
        return F.MATS[key]
    m, nt, b, X, obj, bp = _start(key)
    base = X.mix(X.col(col), X.col(F.shade(col, 0.86)), X.ramp(X.noise(obj, 2.2, 3.0), 0.35, 0.75))
    patch = X.ramp(X.noise(obj, 1.15, 2.0), 0.6, 0.66)
    sep = X.N.new("ShaderNodeSeparateXYZ"); X.L.new(obj, sep.inputs[0])
    cmb = X.N.new("ShaderNodeCombineXYZ")  # x + z, so the courses run round the corners of a house
    X.L.new(X.m("ADD", sep.outputs["X"], sep.outputs["Z"]), cmb.inputs[0]); X.L.new(sep.outputs["Y"], cmb.inputs[1])
    br = X.N.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 4.6; br.inputs["Mortar Size"].default_value = 0.03
    br.inputs["Color1"].default_value = F.rgb("#b0583e"); br.inputs["Color2"].default_value = F.rgb("#c9765a")
    br.inputs["Mortar"].default_value = F.rgb(F.shade(col, 0.62))
    X.L.new(cmb.outputs[0], br.inputs["Vector"])
    base = X.mix(base, br.outputs["Color"], patch)
    h = X.m("MULTIPLY", patch, X.m("ADD", X.m("MULTIPLY", br.outputs["Fac"], -0.007), -0.004))
    return _finish(key, m, nt, b, X, bp, base, h, "plaster")


def wall(col):
    """Wallpaper for a room: soft stripes in two tones with a small pressed dot in a regular pattern."""
    key = f"SR:{col}"
    if key in F.MATS:
        return F.MATS[key]
    m, nt, b, X, obj, bp = _start(key)
    sep = X.N.new("ShaderNodeSeparateXYZ"); X.L.new(obj, sep.inputs[0])
    x, y = sep.outputs["X"], sep.outputs["Y"]
    base = X.mix(X.col(col), X.col(F.shade(col, 0.88)), X.ramp(X.noise(obj, 1.6, 3.0), 0.35, 0.75))
    band = X.ramp(_cell(X, X.m("MULTIPLY", x, 1.3)), 0.46, 0.54)
    base = X.mix(base, X.col(F.shade(col, 0.9)), X.m("MULTIPLY", band, 0.9))
    du, dv = _cell(X, X.m("ADD", X.m("MULTIPLY", x, 2.6), 0.5)), _cell(X, X.m("ADD", X.m("MULTIPLY", y, 2.6), 0.5))
    dot = X.ramp(X.m("SQRT", X.m("ADD", X.m("MULTIPLY", du, du), X.m("MULTIPLY", dv, dv))), 0.24, 0.13)
    base = X.mix(base, X.col(P.mixhex(col, "#a8553f", 0.45)), X.m("MULTIPLY", dot, 0.85))
    return _finish(key, m, nt, b, X, bp, base, X.m("MULTIPLY", dot, -0.005), "plaster")


def material(col, kind, dims=None):
    """The set-piece version of a library material; dims = (x, y, z) size of the piece."""
    if kind == "wood":
        d = dims or (1, 1, 1)
        along = max(range(3), key=lambda i: d[i])
        return wood(col, max((i for i in range(3) if i != along), key=lambda i: d[i]))
    if kind == "stone":
        return stone(col)
    if kind == "plaster":
        return plaster(col)
    return F.mat(col, kind)


# ---------------------------------------------------------------- dressing a set
def room(wall_col, sides):
    """Wainscot and rail round an indoor set, so the walls are not bare slabs."""
    wc = P.mixhex(wall_col, "#7a5230", 0.55)
    panel, rail = wood(wc, 0), wood(F.shade(wc, 0.82), 1)
    F._obj("wainscot", F.m_box(9, 1.05, 0.05, bevel=0.012), None, (0, 0.525, -3.385), material=panel)
    F._obj("rail", F.m_box(9, 0.075, 0.1, bevel=0.03), None, (0, 1.08, -3.36), material=rail)
    for sw in sides:
        F._obj("wainscot", F.m_box(6, 1.05, 0.05, bevel=0.012), sw, (0, -2.475, 0.115), material=panel)
        F._obj("rail", F.m_box(6, 0.075, 0.1, bevel=0.03), sw, (0, -1.92, 0.14), material=rail)


def hills():
    """Rolling clay hills far behind an outdoor set: out of focus they become soft green bands."""
    g = F.empty(None, name="farhills")
    cols = ("#7fae58", "#6c9f4e", "#8fb866", "#5f9548")
    for i in range(4):
        R = 5.5 + 3.5 * rnd()
        F._obj("hill", F.m_ball(1.0, 32, lump=0.0), g, (-9 + i * 6 + (rnd() - 0.5) * 3, -0.4, -15 - 4 * rnd()), s=(R, R * (0.28 + 0.12 * rnd()), R * 0.5),
               material=F.mat(cols[i % 4], "leaf"))


def scatter(sd):
    """Small things on the ground of an outdoor set: tufts of grass, a few flowers, pebbles.
    Kept clear of where the puppets stand and of the set pieces."""
    ground = sd.get("ground") or "#b7b0a0"
    r, g, b = [int(ground.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    grassy = g > r * 1.04 and g > b * 1.15
    used = [F.LIB.BG_SLOT.get(spec.partition(":")[0].partition("@")[2] or "bc", (0, -3.0)) for spec in sd.get("elements", [])]

    def free(x, z):
        if (x / 1.8) ** 2 + ((z - 0.1) / 0.62) ** 2 < 1:
            return False
        return all((x - px) ** 2 + (z - pz) ** 2 > 0.8 for px, pz in used)

    spots, tries = [], 0
    while len(spots) < 78 and tries < 900:
        tries += 1
        x, z = (rnd() - 0.5) * 5.0, -2.3 + rnd() * 3.9
        if free(x, z):
            spots.append((x, z))
    n_tuft = 50 if grassy else 20
    greens = (P.mixhex(ground, "#4f8f3a", 0.55), P.mixhex(ground, "#8cc04e", 0.55)) if grassy else ("#6a9c48", "#86b05a")
    tufts = [P.MB(), P.MB()]
    for i, (x, z) in enumerate(spots[:n_tuft]):
        nb = 4 + int(rnd() * 3)
        for q in range(nb):
            a, lean, hgt = 2 * pi * q / nb + rnd(), 0.25 + 0.5 * rnd(), 0.07 + 0.1 * rnd()
            pts = [Vector((x + cos(a) * lean * hgt * t * t + cos(a) * 0.012, hgt * t, z + sin(a) * lean * hgt * t * t + sin(a) * 0.012)) for t in (0, 0.25, 0.5, 0.75, 1.0)]
            tufts[i % 2].sweep(pts, lambda t: 0.014 * (1 - 0.85 * t), 6)
    for mb, c in zip(tufts, greens):
        if mb.v:
            F._obj("tuft", mb.mesh("tuft"), None, material=F.mat(c, "leaf"))
    petals = {c: P.MB() for c in ("#f2c230", "#f3efe4", "#e96a8d")}
    stems, hearts = P.MB(), P.MB()
    for i, (x, z) in enumerate(spots[n_tuft:n_tuft + 14]):
        hgt, c = 0.09 + 0.07 * rnd(), list(petals)[i % 3]
        top = Vector((x + (rnd() - 0.5) * 0.03, hgt, z + 0.02))
        stems.sweep([Vector((x, 0, z)), Vector((x, hgt * 0.5, z + 0.008)), top], 0.008, 6)
        for q in range(5):
            a = 2 * pi * q / 5 + rnd() * 0.3
            petals[c].ball(top + Vector((cos(a) * 0.028, 0.004, sin(a) * 0.028 * 0.8 + 0.006)), (0.02, 0.012, 0.02), 10)
        hearts.ball(top + Vector((0, 0.012, 0.006)), (0.014, 0.012, 0.014), 10)
    for c, mb in petals.items():
        if mb.v:
            F._obj("petals", mb.mesh("petals"), None, material=F.mat(c, "clay"))
    if stems.v:
        F._obj("stems", stems.mesh("stems"), None, material=F.mat(greens[0], "leaf"))
        F._obj("hearts", hearts.mesh("hearts"), None, material=F.mat("#e39a2a", "clay"))
    stones = P.MB()
    for x, z in spots[n_tuft + 14:]:
        s = 0.035 + 0.05 * rnd()
        stones.ball((x, s * 0.35, z), (s, s * (0.4 + 0.25 * rnd()), s * (0.7 + 0.5 * rnd())), 12, fn=lambda d: 1 + 0.12 * sin(d.x * 5 + d.z * 3))
    if stones.v:
        F._obj("pebbles", stones.mesh("pebbles"), None, material=F.mat(P.mixhex(ground, "#9a958c", 0.6) if grassy else F.shade(ground, 0.8), "clay"))
