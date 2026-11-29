"""Comparison short 002, "Sharpen the axe": two lanes, the same man and the same tree in each.

Lane a (top) never stops chopping. Lane b (bottom) stops after four blows, sharpens his axe, then
fells the tree in three. The timeline is in short.json and was written from the sound (PLAN.md).

Run by shorts/make_short.py:
  blender -b --factory-startup -P scene.py -- <work dir> [--quality draft|laptop] [--stills 0.5,5,10.2]

Both lanes stand on the same spot of the same set under the same lights; for each photo the lane
that is not being photographed is slid out of the way, so the two pictures match exactly.
"""
import json, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import shortlib as S  # noqa: E402

F, LIB, SETS = S.F, S.LIB, S.SETS
sin, cos, pi = math.sin, math.cos, math.pi
clamp, lerp, ease, ease_back, hash01 = S.clamp, S.lerp, S.ease, S.ease_back, S.hash01

SPEC = json.load(open(os.path.join(HERE, "short.json"), encoding="utf-8"))
T = SPEC["timeline"]
SECONDS = SPEC["seconds"]
W = 1080
WIDTH = 2.5                      # stage units across the frame: the man is nearly half a lane tall
GROUND_PX = {"a": 745, "b": 690}  # how far below the top of its lane the ground line sits
MAN_X, TREE_X, R, CUT_Y = -0.62, 0.33, 0.17, 0.50
BOOM = T["boom"]

LIB.PROPS["axe"] = ("#9a6b3c", [
    LIB.C(0.016, 0.5, (0, 0.19, 0), m="wood"),
    LIB.B((0.13, 0.1, 0.036), (0.065, 0.38, 0), c="#7d8187", m="metal"),
    LIB.B((0.03, 0.125, 0.022), (0.136, 0.38, 0), c="#c3c7ce", m="metal"),
])
AXE = 1.25                  # the axe is built a little oversize so it reads from across the street
HEAD = 0.38 * AXE           # how far up the handle the axe head sits, in the body's space


def handle(a):
    """Direction the axe handle points for a tilt of a radians (0 = straight up, negative = towards the tree)."""
    return Vector((-sin(a), cos(a), 0.0))


# poses: (right hand, axe tilt, lean of the body). The body's own space: x right, y up, z to the camera.
REST = (Vector((0.30, 0.36, 0.16)), -0.55, 0.0)
WIND = (Vector((-0.12, 0.72, 0.08)), 0.95, 0.10)
HIT = (Vector((0.31, 0.34, 0.16)), -1.15, -0.12)
WIND_BIG = (Vector((-0.16, 0.8, 0.06)), 1.15, 0.17)
HIT_BIG = (Vector((0.32, 0.33, 0.16)), -1.2, -0.19)


def mix(a, b, u):
    return (a[0].lerp(b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u))


def swing(t, chops):
    """Where the hands and the axe are at time t for a list of (time, big) blows."""
    nxt = next(((tc, big) for tc, big in chops if tc > t), None)
    prv = next(((tc, big) for tc, big in reversed(chops) if tc <= t), None)
    if nxt:
        tc, big = nxt
        gap = tc - prv[0] if prv else 0.7
        k = clamp(gap / 0.7, 0.5, 1.0)
        wind, hit = (WIND_BIG, HIT_BIG) if big else (WIND, HIT)
        dt = tc - t
        if dt <= 0.10 * k:
            return mix(wind, hit, (1 - dt / (0.10 * k)) ** 2)
        if dt <= 0.40 * k:
            base = (HIT_BIG if prv and prv[1] else HIT) if prv and t - prv[0] < 0.10 else REST
            return mix(base, wind, ease(1 - (dt - 0.10 * k) / (0.30 * k)))
    if prv:
        since = t - prv[0]
        hit = HIT_BIG if prv[1] else HIT
        if since < 0.10:
            return hit
        if since < 0.28:
            return mix(hit, REST, ease((since - 0.10) / 0.18))
    return REST


class Tree:
    """A clay tree with a cut that grows blow by blow. It can come down."""

    def __init__(self, lane, falls):
        self.falls = falls
        bark = SETS.material("#7a5230", "wood", (R, 25.0, R))
        pale = F.mat("#ecd09a", "clay")
        self.g = F.empty(lane, name="tree")
        F._obj("stump", SETS.trunk(R * 1.1, R, CUT_Y), self.g, (TREE_X, CUT_Y / 2, 0), material=bark)
        S.cyl("cut", R * 0.93, R * 0.93, 0.02, (TREE_X, CUT_Y + 0.004, 0), pale, self.g, lump=0.3)
        self.hinge = F.empty(self.g, (TREE_X + 0.13, CUT_Y, 0), name="hinge")
        up = 2.6
        F._obj("trunk", SETS.trunk(R, R * 0.8, up), self.hinge, (-0.13, up / 2, 0), material=bark)
        S.cyl("cut", R * 0.93, R * 0.93, 0.02, (-0.13, 0.004, 0), pale, self.hinge, lump=0.3)
        for i, (dx, dy, dz, rad) in enumerate(((0.0, 2.75, 0.0, 0.8), (-0.55, 2.45, 0.1, 0.55), (0.5, 2.5, -0.05, 0.6), (0.05, 3.3, 0.05, 0.6))):
            F._obj("crown", SETS.clump(rad), self.hinge, (-0.13 + dx, dy, dz), material=F.mat("#4f8a3c" if i % 2 else "#5c9b45", "leaf"))
        # the cut: a pale bite on the side the man stands, with a dark heart, growing with every blow
        self.bite = S.ball("bite", 1.0, (TREE_X - R + 0.01, CUT_Y, 0.03), pale, self.g, lump=0.0)
        self.dark = S.ball("heart", 1.0, (TREE_X - R + 0.0, CUT_Y, 0.07), F.mat("#5a3a22", "clay"), self.g, lump=0.0)
        self.chips = [S.box("chip", (0.045, 0.02, 0.03), (0, -5, 0), pale, self.g, bevel=0.004) for _ in range(7)]
        self.dust = [S.ball("dust", 0.085, (0, -5, 0), F.mat("#efe6d2", "clay"), self.g, lump=0.8) for _ in range(0)] if falls else []

    def update(self, t, hold, blows):
        """blows = [(time, how much of the trunk that blow cuts, big)]."""
        done = [(tc, amt, big) for tc, amt, big in blows if tc <= t]
        depth = clamp(sum(a for _, a, _ in done))
        if self.falls and t >= T["fall"][0]:
            depth = 1.0
        k = 0.12 + 0.88 * depth
        self.bite.scale = (0.035 + 0.06 * k, 0.05 + 0.21 * k, 0.15)
        self.dark.scale = (0.02 + 0.04 * k, 0.012 + 0.11 * k * k, 0.09)
        gone = self.falls and t >= T["fall"][0] + 0.25
        self.bite.location[1] = -5 if gone else CUT_Y
        self.dark.location[1] = -5 if gone else CUT_Y
        # chips fly off the last blow
        last = done[-1] if done else None
        for i, c in enumerate(self.chips):
            n = 6 if last and last[2] else 3
            age = t - last[0] if last else 9
            if not last or i >= n or age > 0.5:
                c.location = (0, -5, 0)
                continue
            h = hash01(i * 7.3 + last[0] * 3.1)
            vx, vy = -(0.5 + 1.1 * h) * (1.6 if last[2] else 1.0), (1.0 + 1.2 * hash01(i * 2.9 + last[0])) * (1.4 if last[2] else 1.0)
            c.location = (TREE_X - R - 0.02 + vx * age, max(0.02, CUT_Y + vy * age - 4.5 * age * age), 0.12 + 0.2 * (h - 0.5))
            c.rotation_euler = (age * 9 * h, age * 7, age * 11 * (h - 0.5))
        if self.falls:
            f0, f1 = T["fall"]
            u = clamp((t - f0) / (f1 - f0))
            ang = -1.9 * u ** 2.6
            if t >= f1:  # it lands, bounces once and lies still
                b = t - f1
                ang = -1.84 - 0.06 * math.exp(-b / 0.09) * cos(b * 26)
            self.hinge.rotation_euler = (0, 0, ang)
            for i, d in enumerate(self.dust):
                b = t - f1
                if b < 0 or b > 0.8:
                    d.location = (0, -5, 0)
                    continue
                s = ease_back(b / 0.18) * clamp(1.3 - b / 0.6) * (0.6 + 0.7 * hash01(i * 3.3))
                d.scale = (s, s * 0.8, s)
                d.location = (TREE_X + 0.3 + 0.13 * i + 0.3 * b * (hash01(i) - 0.3), 0.06 + 0.35 * b + 0.05 * hash01(i * 5.1), 0.28 + 0.25 * hash01(i * 1.7))


class Woodcutter:
    def __init__(self, lane, who, total, sharpens):
        self.sharpens = sharpens
        self.a = S.Actor(who, dict(gesture="idle", emotion="determined", holds="axe"), MAN_X, 0.0, TREE_X, 11, total, False, prop_scale=AXE)
        self.a.p.root.parent = lane
        self.lane = lane
        body = self.a.p.body
        if sharpens:
            self.stone = S.box("stone", (0.12, 0.05, 0.06), (0, -5, 0), F.mat("#d8d2c4", "clay"), body, bevel=0.012)
            self.spark = F.empty(body, (0, -5, 0), name="spark")
            for r in (0.0, pi / 2, pi / 4, -pi / 4):
                F._obj("ray", F.m_box(0.01, 0.13 if abs(r) != pi / 4 else 0.08, 0.01, bevel=0.003, lump=0.0), self.spark, (0, 0, 0), (0, 0, r), material=F.mat("#fffbe6", "glow"), smooth=False)
            # the glint on a sharp edge: a small bright star that rides the blade
            self.glint = F.empty(self.a.p.prop, (0.15, 0.38, 0.03), name="glint")
            for r in (0.0, pi / 2, pi / 4, -pi / 4):
                F._obj("ray", F.m_box(0.012, 0.2 if abs(r) != pi / 4 else 0.11, 0.012, bevel=0.003, lump=0.0), self.glint, (0, 0, 0), (0, 0, r), material=F.mat("#fffbe6", "glow"), smooth=False)
            self.glint.scale = (0, 0, 0)
        else:
            self.sweat = [S.ball("sweat", 0.02, (0, -5, 0), F.mat("#9fd8f2", "glass"), lane, lump=0.0, seg=10) for _ in range(3)]
        self.chops = [(t, False) for t in T["both"]] + ([(t, True) for t in T["sharp"]] if sharpens else [(t, False) for t in T["a_more"]])

    def blows(self):
        """How much of the trunk each blow takes: a blunt axe barely marks it, a sharp one bites deep."""
        if self.sharpens:
            return [(t, 0.012, False) for t in T["both"]] + [(t, a, True) for t, a in zip(T["sharp"], (0.34, 0.34, 0.4))]
        return [(t, 0.012, False) for t in T["both"]] + [(t, 0.009, False) for t in T["a_more"]]

    def grip(self, hand, tilt, lean, both=True, z_axe=0.03):
        a = self.a
        a.lean(0.02, lean)
        a.hand(1, hand)
        if both:
            a.hand(-1, hand + handle(tilt) * 0.14 + Vector((0, 0, 0.012)))
        a.prop((hand.x, hand.y, hand.z + z_axe), (0, 0, tilt))

    def update(self, pf, t, hold):
        a, st = self.a, self.a.st
        jit = lambda n: (hash01(hold * 5.3 + n + (3.0 if self.sharpens else 0.0)) - 0.5)
        mouth = 0.0
        st["gesture"], st["look"] = "idle", "other"
        if self.sharpens:
            self._sharpener(pf, t, hold, jit)
            return
        stop, drop = T["quiet"], T["a_drop"]
        if t < stop + 0.2:
            frantic = clamp((t - T["both"][-1]) / 2.5)
            st["emotion"] = "determined" if frantic < 0.5 else "angry"
            a.update(pf, 0.0)
            a.yaw(0.28)
            hand, tilt, lean = swing(t, self.chops)
            self.grip(hand + Vector((0.006 * jit(1), 0.006 * jit(2) + 0.01 * frantic * sin(t * 31), 0)), tilt, lean)
            a.head(0.08 + 0.05 * frantic, 0.2)
        else:
            spent = clamp((t - stop - 0.2) / 0.35)
            shock = BOOM + 0.05 <= t < BOOM + 0.75
            st["emotion"] = "shocked" if shock else "sad"
            st["look"] = "camera" if shock else "down"
            mouth = 1.0 if shock else (0.7 if sin(t * 7.5) > 0.1 else 0.4)  # he is out of breath
            a.update(pf, mouth)
            a.yaw(0.28)
            dropped = t >= drop
            a.lean(0.06 + 0.1 * spent + (0.08 if dropped else 0.0), -0.03, 0.008 * sin(t * 7.5))
            if not dropped:  # the axe head rests on the ground; the other hand wipes his brow
                hand = REST[0].lerp(Vector((0.26, 0.42, 0.2)), spent)
                tilt = lerp(REST[1], -2.3, spent)
                a.hand(1, hand)
                a.prop((hand.x, hand.y, hand.z + 0.03), (0, 0, tilt))
                wipe = Vector((-0.05 + 0.04 * sin(t * 5.0), 0.9, 0.33)) if not shock else Vector((-0.2, 0.5, 0.12))
                a.hand(-1, Vector((-0.17, 0.3, 0.05)).lerp(wipe, spent))
            else:  # he lets it fall
                k = ease(clamp((t - drop) / 0.12))
                tip = 0.06 + 0.1 * spent + 0.08
                a.prop((lerp(0.26, 0.16, k), lerp(0.42, 0.05 + 0.44 * math.tan(tip), k), lerp(0.23, 0.44, k)), (-tip * k, 0, lerp(-2.3, -pi / 2, k)))
                a.hand(1, Vector((0.2, 0.27, 0.05)))
                a.hand(-1, Vector((-0.2, 0.27, 0.05)))
            a.head(0.16 * spent if not shock else -0.1, 0.0 if not shock else -0.1)
        # sweat flies off him once he is hacking flat out
        for i, s in enumerate(self.sweat):
            on = T["a_more"][2] <= t < stop + 2.2
            ph = (t * 1.7 + i / 3) % 1.0
            if not on:
                s.location = (0, -5, 0)
                continue
            side = -1 if i % 2 else 1
            s.location = (MAN_X + side * (0.2 + 0.22 * ph), 0.98 + 0.25 * ph - 0.6 * ph * ph, 0.18)
            s.scale = [1.0 - 0.6 * ph] * 3

    def _sharpener(self, pf, t, hold, jit):
        a, st = self.a, self.a.st
        last4, glint_t, first_big = T["both"][-1], T["glint"], T["sharp"][0]
        fall0 = T["fall"][0]
        self.stone.location = (0, -5, 0)
        self.spark.location = (0, -5, 0)
        g = 0.0
        if t < last4 + 0.38:  # the same four blows as the other man
            st["emotion"] = "determined"
            a.update(pf, 0.0)
            a.yaw(0.28)
            hand, tilt, lean = swing(t, self.chops[:4])
            self.grip(hand + Vector((0.006 * jit(1), 0.006 * jit(2), 0)), tilt, lean)
            a.head(0.08, 0.2)
        elif t < T["strokes"][0] - 0.12:  # he stops and looks at the edge
            st["emotion"] = "suspicious"
            a.update(pf, 0.0)
            a.yaw(0.12)
            u = ease(clamp((t - last4 - 0.38) / 0.3))
            hand = REST[0].lerp(Vector((0.17, 0.5, 0.22)), u)
            a.lean(0.03, 0.0)
            a.hand(1, hand)
            a.prop((hand.x, hand.y, hand.z + 0.03), (0, 0, lerp(REST[1], -0.5, u)))
            a.hand(-1, Vector((-0.17, 0.3, 0.05)).lerp(Vector((0.26, 0.74, 0.27)), u))
            a.head(0.02, 0.32 * u)
        elif t < glint_t - 0.1:  # he sharpens it: axe held up in one hand, the stone drawn along the edge
            st["emotion"] = "determined"
            a.update(pf, 0.0)
            a.yaw(0.05)
            tilt = -0.2
            at = Vector((0.1, 0.07, 0.26))
            a.lean(0.07, 0.0)
            a.prop((at.x, at.y, at.z), (0, 0, tilt))
            a.hand(-1, at + handle(tilt) * 0.3 + Vector((0, 0, -0.01)))
            edge = at + handle(tilt) * HEAD + Vector((0.17 * cos(tilt), 0.17 * sin(tilt), 0.03))
            s, lit = 0.0, 0.0
            for i, ts in enumerate(T["strokes"]):
                if ts - 0.05 <= t:
                    d = 1 if i % 2 == 0 else -1
                    u = clamp((t - ts + 0.05) / 0.26)
                    s = d * lerp(-0.09, 0.09, ease(u))
                    lit = sin(pi * u) if u < 1 else 0.0
            hand = edge + handle(tilt) * s + Vector((0.035, 0, 0.02))
            a.hand(1, hand)
            self.stone.location = (hand.x - 0.03, hand.y, hand.z + 0.01)
            self.stone.rotation_euler = (0, 0, tilt + pi / 2)
            self.spark.location = (hand.x - 0.07, hand.y + 0.02, hand.z + 0.05) if lit > 0.05 else (0, -5, 0)
            self.spark.scale = [0.4 + 0.9 * lit] * 3
            self.spark.rotation_euler = (0, 0, t * 9)
            a.head(0.3, 0.12)
        elif t < first_big - 0.42:  # he holds it up and the edge catches the light
            st["emotion"] = "happy"
            a.update(pf, 0.0)
            a.yaw(0.12)
            u = ease(clamp((t - glint_t + 0.1) / 0.2))
            hand = Vector((0.17, 0.5, 0.2)).lerp(Vector((0.26, 0.76, 0.12)), u)
            a.lean(0.0, 0.03)
            a.hand(1, hand)
            a.prop((hand.x, hand.y, hand.z + 0.03), (0, 0, -0.22))
            a.hand(-1, Vector((-0.17, 0.32, 0.08)))
            a.head(-0.16 * u, 0.22 * u)
            g = ease_back(clamp((t - glint_t) / 0.16)) * (1.0 + 0.25 * sin((t - glint_t) * 30))
        elif t < fall0 + 0.1:  # three clean blows
            st["emotion"] = "determined"
            a.update(pf, 0.0)
            a.yaw(0.28)
            hand, tilt, lean = swing(t, self.chops[4:])
            self.grip(hand + Vector((0.005 * jit(1), 0.005 * jit(2), 0)), tilt, lean)
            a.head(0.08, 0.2)
            g = 0.3
        else:  # he steps back, watches it go, and leans on the axe
            done = clamp((t - fall0 - 0.1) / 0.5)
            st["emotion"] = "happy"
            a.update(pf, 0.0)
            a.yaw(lerp(0.28, 0.1, done))
            planted = ease(clamp((t - BOOM - 0.3) / 0.35))
            hand = HIT_BIG[0].lerp(REST[0], ease(done)).lerp(Vector((0.33, 0.46, 0.15)), planted)
            tilt = lerp(lerp(HIT_BIG[1], REST[1], ease(done)), -pi, planted)
            a.lean(0.0, lerp(-0.1, 0.02, done))
            a.hand(1, hand)
            if planted > 0.5:  # the axe stands head down beside him, his hand on the end of the handle
                a.prop((hand.x, hand.y - 0.02, hand.z + 0.03), (0, 0, tilt))
                a.hand(-1, Vector((-0.16, 0.33, 0.13)))
            else:
                a.prop((hand.x, hand.y, hand.z + 0.03), (0, 0, tilt))
                a.hand(-1, hand + handle(tilt) * 0.12 + Vector((0, 0, 0.012)))
            a.head(-0.04, lerp(0.34, 0.0, planted))
            g = 0.3 * (1 - planted)
        self.glint.scale = (g, g, g)
        self.glint.rotation_euler = (0, 0, t * 1.5)


def main():
    a, opt = S.args()
    out = os.path.abspath(a[0])
    q = opt("--quality", "laptop")
    stills = [float(x) for x in opt("--stills", "").split(",") if x]
    scene, prof = S.start(q)
    S.outdoors(scene, opt("--when", "morning"), "#86b565", horizon=0.05)
    total = int(round(SECONDS * S.FPS))
    lanes = {}
    for spec in SPEC["lanes"]:
        k = spec["id"]
        lane = F.empty(None, name="lane_" + k)
        man = Woodcutter(lane, "fig", total, sharpens=(k == "b"))
        tree = Tree(lane, falls=(k == "b"))
        lanes[k] = dict(root=lane, man=man, tree=tree, height=spec["height"])
    cam, frame = S.lane_camera(scene, WIDTH, cam_y=0.9, dist=14.0, fstop=1.6)

    # Both lanes stand on the same spot. For each photo the other lane is hidden (not moved: a lane
    # parked far away stretches the shadow maps over the whole distance and the render crawls).
    # The puppets hide and show their own mouths, so what each object wants is noted after posing.
    members = {k: list(L["root"].children_recursive) for k, L in lanes.items()}
    wanted = {}

    def update(pf, t, hold):
        for objs in members.values():
            for o in objs:
                o.hide_render = False
        for L in lanes.values():
            L["man"].update(pf, t, hold)
            L["tree"].update(t, hold, L["man"].blows())
        for objs in members.values():
            for o in objs:
                wanted[o.name] = o.hide_render

    def shoot(k):
        def prepare(pf, t):
            for j, objs in members.items():
                for o in objs:
                    o.hide_render = True if j != k else wanted.get(o.name, False)
            b = t - BOOM  # the ground jumps when the tree lands; the man next door feels it too
            amp = (0.035 if k == "b" else 0.014) * math.exp(-b / 0.13) if 0 <= b < 0.6 else 0.0
            frame(W, lanes[k]["height"], GROUND_PX[k] / (W / WIDTH), prof["scale"], (amp * sin(b * 47), amp * cos(b * 53)))
        return prepare

    os.makedirs(out, exist_ok=True)
    px = W / WIDTH
    layout = {"seconds": SECONDS, "fps": S.FPS, "ground_px": GROUND_PX, "px_per_unit": px,
              "lanes": [dict(id=s["id"], height=s["height"]) for s in SPEC["lanes"]],
              "man_px": round((MAN_X + WIDTH / 2) * px), "tree_px": round((TREE_X + WIDTH / 2) * px)}
    json.dump(layout, open(os.path.join(out, "layout.json"), "w"), indent=1)
    if "--layout-only" in a:
        print("LAYOUT_OK", flush=True)
        return
    S.render_passes(scene, out, total, [(k, shoot(k)) for k in lanes], update, stills, prof["scale"])


if __name__ == "__main__":
    main()
