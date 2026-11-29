"""Pure-data library shared by the Blender renderer and the linter (no bpy imports here).

Coordinates are Y-up: x = right, y = up, z = toward the camera. Units are metres at character scale
(a character is about 1 tall). Rotations are XYZ Euler in radians, three.js convention.
'C' as a colour means "the piece's main colour" (overridable from the episode file).
Materials: clay (default matte), metal, wood, cloth, paper, stone, leaf, glow, glass, plaster, roof.
"""
from math import pi, cos, sin

# ---- part constructors (plain dicts) ----
def B(s, p=(0, 0, 0), r=(0, 0, 0), c="C", m="clay", bevel=0.12): return dict(k="box", s=s, p=p, r=r, c=c, m=m, bevel=bevel)
def S(r, p=(0, 0, 0), s=(1, 1, 1), c="C", m="clay"): return dict(k="ball", rad=r, p=p, s=s, c=c, m=m)
def C(r, h, p=(0, 0, 0), rot=(0, 0, 0), c="C", r2=None, m="clay"): return dict(k="cyl", rad=r, h=h, p=p, r=rot, c=c, r2=r if r2 is None else r2, m=m)
def K(r, h, p=(0, 0, 0), rot=(0, 0, 0), c="C", seg=24, m="clay"): return dict(k="cone", rad=r, h=h, p=p, r=rot, c=c, seg=seg, m=m)
def T(R, r, p=(0, 0, 0), rot=(0, 0, 0), c="C", arc=2 * pi, m="clay"): return dict(k="torus", R=R, rad=r, p=p, r=rot, c=c, arc=arc, m=m)
def G(parts, p=(0, 0, 0), r=(0, 0, 0), s=1.0): return dict(k="group", parts=parts, p=p, r=r, s=s)
def L(p, c="#ffb84a", power=40, rad=0.07): return dict(k="light", p=p, c=c, power=power, rad=rad)
def R(name, p=(0, 0, 0), s=1.0, c=None): return dict(k="ref", name=name, p=p, s=s, c=c)

SHAPES = {
    "fig": [(0, 0), (0.28, 0.05), (0.42, 0.25), (0.44, 0.45), (0.36, 0.68), (0.2, 0.88), (0.08, 1), (0, 1.02)],
    "lemon": [(0, 0), (0.07, 0.02), (0.24, 0.12), (0.37, 0.35), (0.38, 0.55), (0.3, 0.8), (0.14, 0.95), (0.06, 1.0), (0, 1.03)],
    "mango": [(0, 0), (0.3, 0.06), (0.46, 0.3), (0.47, 0.5), (0.38, 0.75), (0.2, 0.93), (0, 1)],
    "radish": [(0, -0.1), (0.05, 0), (0.3, 0.15), (0.42, 0.4), (0.4, 0.65), (0.25, 0.88), (0.08, 1), (0, 1.02)],
    "coconut": [(0, 0), (0.3, 0.07), (0.45, 0.28), (0.48, 0.5), (0.45, 0.72), (0.3, 0.93), (0, 1)],
    "pear": [(0, 0), (0.3, 0.05), (0.46, 0.22), (0.45, 0.42), (0.3, 0.65), (0.22, 0.82), (0.14, 0.95), (0, 1.02)],
    "chili": [(0, 0), (0.1, 0.05), (0.2, 0.3), (0.24, 0.6), (0.22, 0.85), (0.12, 0.97), (0, 1)],
    "onion": [(0, 0), (0.3, 0.05), (0.47, 0.25), (0.48, 0.45), (0.38, 0.68), (0.16, 0.88), (0.05, 1.0), (0, 1.08)],
    "apple": [(0, 0.04), (0.2, 0), (0.4, 0.12), (0.48, 0.4), (0.46, 0.68), (0.32, 0.92), (0.12, 1), (0, 0.94)],
    "tomato": [(0, 0.03), (0.3, 0.02), (0.5, 0.25), (0.52, 0.5), (0.46, 0.75), (0.25, 0.92), (0, 0.9)],
    "strawberry": [(0, 0), (0.12, 0.08), (0.3, 0.35), (0.42, 0.62), (0.42, 0.8), (0.3, 0.95), (0, 1)],
    "carrot": [(0, 0), (0.08, 0.1), (0.18, 0.4), (0.27, 0.75), (0.28, 0.9), (0.18, 1), (0, 1)],
    "potato": [(0, 0), (0.32, 0.05), (0.43, 0.3), (0.4, 0.6), (0.42, 0.8), (0.28, 0.96), (0, 1)],
    "banana": [(0, 0), (0.1, 0.03), (0.19, 0.2), (0.21, 0.5), (0.19, 0.8), (0.09, 0.97), (0.05, 1.05), (0, 1.06)],
}
SHAPE_TOP = {"lemon": 1.03, "onion": 1.08, "apple": 0.97, "tomato": 0.92, "banana": 1.06}

# Skin recipes: how each fruit's surface is shaded (see fruit_render.skin_material).
SKINS = {
    "fig": dict(rough=0.45, sss=0.35, coat=0.15, pores=0.0, speck=0.25, grad=("#3d7a3a", 0.92, 1.05)),
    "lemon": dict(rough=0.42, sss=0.45, coat=0.25, pores=1.0, speck=0.0),
    "mango": dict(rough=0.38, sss=0.45, coat=0.3, pores=0.15, speck=0.2, grad=("#d43a2a", 0.55, 1.0)),
    "radish": dict(rough=0.4, sss=0.5, coat=0.2, pores=0.0, speck=0.0, grad=("#fbeef2", 0.22, -0.05, True)),
    "coconut": dict(rough=0.95, sss=0.05, coat=0.0, pores=0.0, speck=0.4, fibre=1.0),
    "pear": dict(rough=0.42, sss=0.45, coat=0.2, pores=0.1, speck=0.7),
    "chili": dict(rough=0.18, sss=0.4, coat=0.7, pores=0.0, speck=0.0),
    "onion": dict(rough=0.4, sss=0.55, coat=0.25, pores=0.0, speck=0.0, stripes=1.0),
    "apple": dict(rough=0.25, sss=0.4, coat=0.5, pores=0.0, speck=0.5),
    "tomato": dict(rough=0.2, sss=0.5, coat=0.6, pores=0.0, speck=0.0),
    "strawberry": dict(rough=0.35, sss=0.5, coat=0.3, pores=0.8, speck=0.0),
    "carrot": dict(rough=0.5, sss=0.35, coat=0.1, pores=0.0, speck=0.0, stripes=0.6),
    "potato": dict(rough=0.8, sss=0.25, coat=0.0, pores=0.3, speck=0.8),
    "banana": dict(rough=0.45, sss=0.35, coat=0.15, pores=0.0, speck=0.4),
}

EMOTIONS = {
    "neutral": dict(brow=0, browY=0, eye=1, curve=0.25), "happy": dict(brow=-0.12, browY=0.02, eye=1, curve=1),
    "sad": dict(brow=-0.5, browY=0, eye=0.85, curve=-0.8), "angry": dict(brow=0.6, browY=-0.02, eye=0.8, curve=-0.6),
    "smug": dict(brow=0.25, browY=0, eye=0.6, curve=0.7), "scared": dict(brow=-0.4, browY=0.05, eye=1.25, curve=-0.5),
    "shocked": dict(brow=-0.2, browY=0.07, eye=1.4, curve=-0.2), "suspicious": dict(brow=0.35, browY=-0.03, eye=0.5, curve=-0.3),
    "pleading": dict(brow=-0.6, browY=0.03, eye=1.15, curve=-0.5), "determined": dict(brow=0.4, browY=-0.02, eye=0.9, curve=0.1),
}
GESTURES = ["idle", "point", "hold_out", "clutch", "raise", "hands_up", "cover_mouth", "cross_arms", "shrug", "slump",
            "wave", "jump", "tremble", "lean_in", "shake_head", "nod", "turn_away", "walk_in", "walk_out", "peek"]

# ---- props: name -> (default colour, parts). Origin = grip point. ----
def _ring(n, rad, y, part):
    return [dict(part, p=(cos(i * 2 * pi / n) * rad, y, sin(i * 2 * pi / n) * rad)) for i in range(n)]

PROPS = {
    "envelope": ("#c8322b", [B((0.3, 0.2, 0.02), m="paper", bevel=0.2), S(0.035, (0, 0, 0.015), (1, 1, 0.4), "#f2d16b", "metal")]),
    "letter": ("#f3ead2", [B((0.22, 0.3, 0.012), m="paper", bevel=0.2), S(0.03, (0, -0.09, 0.012), (1, 1, 0.4), "#c8322b")]),
    "scroll": ("#e9dcb4", [C(0.04, 0.3, rot=(0, 0, pi / 2), m="paper"), S(0.04, (0, 0, 0.035), (1, 1, 0.5), "#b3402e")]),
    "note": ("#f3ead2", [B((0.2, 0.15, 0.012), m="paper", bevel=0.2), S(0.032, (0.05, -0.03, 0.012), (1, 1.25, 0.4), "#7fae3c")]),
    "ladle": ("#c7772e", [C(0.014, 0.36, (0, 0.1, 0), m="metal"), S(0.07, (0, -0.1, 0.02), (1, 0.7, 1), m="metal")]),
    "key": ("#e0b93a", [C(0.012, 0.2, m="metal"), T(0.04, 0.014, (0, 0.13, 0), m="metal"), B((0.05, 0.02, 0.015), (0.03, -0.08, 0), m="metal")]),
    "coin": ("#e8c13c", [C(0.08, 0.02, rot=(pi / 2, 0, 0), m="metal")]),
    "notebook": ("#3d4a5c", [B((0.13, 0.17, 0.03), m="cloth"), B((0.11, 0.15, 0.032), (0.006, 0, 0), c="#f3ead2", m="paper"),
                             C(0.008, 0.14, (0.09, 0.02, 0.01), (0, 0, 0.5), "#e9b93a")]),
    "lantern": ("#3a3a3a", [C(0.06, 0.14, c="#ffd27a", m="glow"), C(0.07, 0.02, (0, 0.08, 0), m="metal"), C(0.07, 0.02, (0, -0.08, 0), m="metal"),
                            L((0, 0, 0), "#ffb84a", 25, 0.05)]),
    "toolbox": ("#b23a2e", [B((0.3, 0.16, 0.14), (0, -0.1, 0), m="metal"), B((0.16, 0.02, 0.02), (0, 0.02, 0), c="#555555", m="metal")]),
    "sack": ("#d9c8a0", [S(0.16, (0, -0.12, 0), (1, 1.15, 0.85), m="cloth"), C(0.05, 0.07, (0, 0.07, 0), r2=0.08, m="cloth"),
                         T(0.055, 0.012, (0, 0.04, 0), (pi / 2, 0, 0), "#8a6a3a", m="cloth")]),
    "moneybag": ("#6f8f4a", [S(0.15, (0, -0.11, 0), (1, 1.1, 0.9), m="cloth"), C(0.05, 0.07, (0, 0.06, 0), r2=0.08, m="cloth"),
                             S(0.045, (0, -0.1, 0.13), (1, 1, 0.3), "#e8c13c", "metal")]),
    "map": ("#e6d7a8", [B((0.32, 0.22, 0.01), r=(0, 0, 0.06), m="paper", bevel=0.2), B((0.1, 0.012, 0.012), (-0.04, 0.03, 0.006), (0, 0, 0.5), "#b3402e"),
                        S(0.018, (0.07, -0.04, 0.008), c="#b3402e")]),
    "whistle": ("#e0b93a", [B((0.1, 0.05, 0.04), m="metal", bevel=0.3), S(0.03, (-0.04, 0.01, 0), m="metal")]),
    "cane": ("#7a5230", [C(0.018, 0.62, (0, -0.26, 0), m="wood"), T(0.045, 0.018, (0.045, 0.05, 0), arc=pi, m="wood")]),
    "box": ("#a9773f", [B((0.26, 0.2, 0.2), (0, -0.06, 0), m="wood"), B((0.28, 0.03, 0.22), (0, 0.05, 0), c="#8d6030", m="wood")]),
    "bottle": ("#3f8f6a", [C(0.05, 0.18, (0, -0.04, 0), m="glass"), C(0.02, 0.1, (0, 0.1, 0), m="glass")]),
    "photo": ("#b98a3e", [B((0.24, 0.3, 0.02), m="wood"), B((0.18, 0.24, 0.022), c="#dfe9ee", m="paper"), S(0.04, (0, 0.02, 0.014), (1, 1, 0.3), "#e39a4a")]),
    "wrench": ("#9aa3ad", [B((0.035, 0.26, 0.02), m="metal"), T(0.035, 0.015, (0, 0.15, 0), arc=pi * 1.5, m="metal")]),
    "broom": ("#c9a04a", [C(0.014, 0.6, (0, 0.05, 0), c="#7a5230", m="wood"), C(0.08, 0.16, (0, -0.3, 0), r2=0.03, m="cloth")]),
    "pie": ("#d99a4a", [C(0.13, 0.05, r2=0.15), S(0.1, (0, 0.03, 0), (1, 0.35, 1), "#b3402e")]),
    "crown": ("#e8c13c", [C(0.1, 0.07, m="metal")] + _ring(5, 0.1, 0.06, S(0.025, m="metal"))),
    "gem": ("#58b7e8", [K(0.09, 0.12, (0, 0.03, 0), seg=6, m="glass"), K(0.09, 0.08, (0, -0.07, 0), (pi, 0, 0), seg=6, m="glass")]),
    "phone": ("#22262e", [B((0.1, 0.19, 0.015), m="metal", bevel=0.3), B((0.085, 0.16, 0.017), c="#7fc6ff", m="glow")]),
    "scale": ("#c9a13a", [C(0.09, 0.025, (0, -0.135, 0), m="metal"), C(0.014, 0.27, (0, 0, 0), m="metal"), S(0.022, (0, 0.14, 0), m="metal"),
              B((0.34, 0.018, 0.018), (0, 0.12, 0), m="metal", bevel=0.3)]
              + [C(0.004, 0.11, (x, 0.065, 0), c="#5a4a2a", m="metal") for x in (-0.16, 0.16)]
              + [C(0.065, 0.014, (x, 0.005, 0), r2=0.04, c="#e2c56a", m="metal") for x in (-0.16, 0.16)]),
    "bell": ("#d6a93a", [C(0.09, 0.11, r2=0.03, m="metal"), S(0.025, (0, -0.07, 0), c="#7a5a20", m="metal")]),
    "flower": ("#e96a8d", [C(0.01, 0.3, (0, -0.12, 0), c="#4c8b3a", m="leaf")] +
               [S(0.04, (cos(i * 1.257) * 0.05, 0.05 + sin(i * 1.257) * 0.05, 0)) for i in range(5)] + [S(0.03, (0, 0.05, 0.02), c="#f2d16b")]),
    "token": ("#c8322b", [S(0.07, s=(0.6, 1.3, 0.4)), C(0.012, 0.05, (0, 0.1, 0), c="#4c8b3a", m="leaf")]),
}

# ---- set pieces: name -> (default colour, parts). Origin on the ground at the slot. ----
WIN = "#ffe9a8"
def _glow(p, power=60, c="#ffb84a", rad=0.07):
    return [S(rad, p, c="#fff0b0", m="glow"), L(p, c, power, rad)]

ELEMENTS = {
    "house": ("#e7c9a0", [B((1.5, 1.7, 1.2), (0, 0.85, 0), m="plaster", bevel=0.03), K(1.25, 0.9, (0, 2.15, 0), (0, pi / 4, 0), "#a8523a", 4, "roof"),
                          B((0.38, 0.66, 0.06), (-0.3, 0.33, 0.61), c="#7a5230", m="wood", bevel=0.08), S(0.025, (-0.18, 0.33, 0.65), c="#e0b93a", m="metal"),
                          B((0.47, 0.47, 0.05), (0.35, 1.0, 0.6), c="#f6efe0", m="wood", bevel=0.1), B((0.36, 0.36, 0.07), (0.35, 1.0, 0.61), c=WIN, m="glow", bevel=0.05),
                          B((0.04, 0.36, 0.08), (0.35, 1.0, 0.61), c="#f6efe0", m="wood"), B((0.5, 0.1, 0.16), (0.35, 0.74, 0.66), c="#8d6030", m="wood"),
                          S(0.07, (0.25, 0.83, 0.68), c="#e96a8d"), S(0.07, (0.36, 0.85, 0.68), c="#f2c230"), S(0.07, (0.46, 0.83, 0.68), c="#e96a8d"),
                          B((0.24, 0.6, 0.24), (0.4, 2.25, -0.2), c="#a8523a", m="stone", bevel=0.06), B((1.56, 0.1, 1.26), (0, 0.05, 0), c="#9a8f80", m="stone", bevel=0.2)]),
    "tall_house": ("#cfd8c0", [B((1.3, 2.8, 1.1), (0, 1.4, 0), m="plaster", bevel=0.03), K(1.1, 0.9, (0, 3.25, 0), (0, pi / 4, 0), "#6b7fa8", 4, "roof")] +
                   [p for y in (0.7, 1.5, 2.3) for p in (B((0.42, 0.47, 0.05), (0.25, y, 0.55), c="#f6efe0", m="wood", bevel=0.1), B((0.3, 0.35, 0.07), (0.25, y, 0.56), c=WIN, m="glow", bevel=0.05),
                                                           B((0.1, 0.44, 0.04), (-0.01, y, 0.57), c="#5d7f6a", m="wood"), B((0.1, 0.44, 0.04), (0.51, y, 0.57), c="#5d7f6a", m="wood"))] +
                   [B((0.36, 0.7, 0.06), (-0.3, 0.35, 0.56), c="#7a5230", m="wood", bevel=0.08), B((1.36, 0.1, 1.16), (0, 0.05, 0), c="#9a8f80", m="stone", bevel=0.2)]),
    "tree": ("#5c9b45", [C(0.12, 1.1, (0, 0.55, 0), c="#7a5230", r2=0.08, m="wood"), S(0.7, (0, 1.6, 0), m="leaf"), S(0.45, (0.45, 1.25, 0.1), m="leaf"), S(0.4, (-0.4, 1.3, -0.1), m="leaf")]),
    "bush": ("#5c9b45", [S(0.4, (0, 0.3, 0), m="leaf"), S(0.3, (0.35, 0.22, 0.05), m="leaf"), S(0.26, (-0.3, 0.2, 0.08), m="leaf")]),
    "pole_hook": ("#7a5230", [C(0.06, 2.6, (0, 1.3, 0), m="wood"), B((0.5, 0.06, 0.06), (0.22, 2.5, 0), m="wood"),
                              T(0.1, 0.022, (0.42, 2.3, 0), c="#c7772e", arc=pi * 1.4, m="metal")]),
    "board": ("#9a6b3c", [C(0.05, 1.5, (-0.45, 0.75, 0), c="#6b4a2a", m="wood"), C(0.05, 1.5, (0.45, 0.75, 0), c="#6b4a2a", m="wood"), B((1.2, 0.8, 0.07), (0, 1.3, 0), m="wood", bevel=0.05)]),
    "stall": ("#d9483b", [B((1.7, 0.7, 0.7), (0, 0.35, 0), c="#b98a55", m="wood", bevel=0.04)] + [C(0.04, 2.0, (x, 1.0, 0.3), c="#7a5230", m="wood") for x in (-0.8, 0.8)] +
              [B((0.34, 0.06, 1.0), (x, 2.0, 0.15), (0.35, 0, 0), "#f6efe0" if i % 2 else "C", "cloth", 0.2) for i, x in enumerate((-0.68, -0.34, 0, 0.34, 0.68))]),
    "sacks": ("#d9c8a0", [R("sack", (-0.25, 0.3, 0), 1.6), R("sack", (0.25, 0.3, 0.05), 1.6), R("sack", (0, 0.72, 0), 1.5)]),
    "crates": ("#b98a55", [B((0.6, 0.45, 0.5), (0, 0.225, 0), m="wood", bevel=0.05), B((0.5, 0.4, 0.45), (0.1, 0.65, 0), (0, 0.3, 0), "#a9773f", "wood", 0.05)] +
               [S(0.09, (x + 0.08, 0.92, 0), (1, 1.2, 1), "#9bbf4a") for x in (-0.12, 0.05, 0.2)]),
    "barrel": ("#8d6030", [C(0.3, 0.75, (0, 0.375, 0), m="wood"), C(0.31, 0.05, (0, 0.2, 0), c="#555555", m="metal"), C(0.31, 0.05, (0, 0.58, 0), c="#555555", m="metal")]),
    "gate": ("#59483a", [B((0.22, 2.4, 0.22), (x, 1.2, 0), c="#8a8f96", m="stone", bevel=0.06) for x in (-0.9, 0.9)] +
             [C(0.03, 2.0, (x, 1.0, 0), m="metal") for x in (-0.6, -0.3, 0, 0.3, 0.6)] + [B((1.6, 0.06, 0.06), (0, 1.9, 0), m="metal"), B((1.6, 0.06, 0.06), (0, 0.4, 0), m="metal")]),
    "lamp_post": ("#3a3f4a", [C(0.05, 2.2, (0, 1.1, 0), m="metal"), B((0.26, 0.3, 0.26), (0, 2.3, 0), c="#ffd98a", m="glow")] + [L((0, 2.3, 0.3), "#ffb84a", 120, 0.12)]),
    "hanging_lamp": ("#3a3f4a", [C(0.012, 1.2, (0, 3.2, 0.8), m="metal"), C(0.22, 0.18, (0, 2.6, 0.8), r2=0.06, m="metal")] + _glow((0, 2.5, 0.8), 150)),
    "candle": ("#f3ead2", [B((0.4, 0.8, 0.4), (0, 0.4, 0), c="#7a5230", m="wood", bevel=0.05), C(0.05, 0.25, (0, 0.93, 0))] + _glow((0, 1.12, 0), 60, rad=0.04)),
    "shelf": ("#8d6030", [B((1.5, 0.06, 0.35), (0, y, 0), m="wood", bevel=0.2) for y in (0.9, 1.5, 2.1)] + [B((0.06, 2.2, 0.35), (x, 1.1, 0), m="wood") for x in (-0.75, 0.75)] +
              [C(0.1, 0.24, (x, y, 0), c=col, m="glass" if i % 2 else "clay") for i, (x, y, col) in enumerate(
                  [(-0.45, 1.05, "#c8553a"), (0, 1.05, "#e0b93a"), (0.4, 1.65, "#6fa06a"), (-0.3, 1.65, "#d9c8a0"), (0.2, 2.25, "#8fb6d9")])]),
    "table": ("#9a6b3c", [B((1.3, 0.08, 0.7), (0, 0.7, 0), m="wood", bevel=0.2)] + [C(0.04, 0.7, (x, 0.35, z), m="wood") for x, z in ((-0.55, -0.28), (0.55, -0.28), (-0.55, 0.28), (0.55, 0.28))]),
    "counter": ("#6f8fa8", [B((1.8, 0.85, 0.6), (0, 0.425, 0), m="wood", bevel=0.04), B((1.9, 0.07, 0.7), (0, 0.88, 0), c="#e9dcc0", m="stone", bevel=0.3)]),
    "door": ("#7a5230", [B((0.9, 1.9, 0.08), (0, 0.95, 0), m="wood", bevel=0.04), B((1.06, 2.02, 0.05), (0, 1.0, -0.03), c="#e9dcc0", m="plaster", bevel=0.04), S(0.05, (0.3, 0.95, 0.06), c="#e0b93a", m="metal")]),
    "window": (WIN, [B((1.0, 1.0, 0.05), (0, 1.9, 0), c="#e9dcc0", m="wood", bevel=0.05), B((0.86, 0.86, 0.06), (0, 1.9, 0), m="glow", bevel=0.02),
                     B((0.04, 0.86, 0.07), (0, 1.9, 0), c="#e9dcc0", m="wood"), B((0.86, 0.04, 0.07), (0, 1.9, 0), c="#e9dcc0", m="wood"),
                     C(0.018, 1.5, (0, 2.5, 0.07), (0, 0, pi / 2), "#6b4a2a", m="wood"), S(0.04, (-0.75, 2.5, 0.07), c="#6b4a2a", m="wood"), S(0.04, (0.75, 2.5, 0.07), c="#6b4a2a", m="wood"),
                     B((0.3, 1.2, 0.06), (-0.57, 1.88, 0.07), (0, 0, 0.05), "#c8553a", "cloth", 0.3), B((0.3, 1.2, 0.06), (0.57, 1.88, 0.07), (0, 0, -0.05), "#c8553a", "cloth", 0.3),
                     B((1.0, 0.07, 0.16), (0, 1.36, 0.06), c="#e9dcc0", m="wood", bevel=0.3), S(0.07, (0.3, 1.47, 0.08), (1, 0.8, 1), "#b3402e"), S(0.085, (0.3, 1.58, 0.08), (1, 0.9, 1), "#5c9b45", "leaf")]),
    "clock_tower": ("#c9b79a", [B((1.2, 4.2, 1.2), (0, 2.1, 0), m="stone", bevel=0.02), K(1.05, 1.1, (0, 4.75, 0), (0, pi / 4, 0), "#5d6b8a", 4, "roof"),
                                C(0.42, 0.06, (0, 3.4, 0.62), (pi / 2, 0, 0), "#f6efe0"), B((0.04, 0.3, 0.03), (0, 3.52, 0.67), c="#222222"), B((0.2, 0.04, 0.03), (0.09, 3.4, 0.67), c="#222222")]),
    "gears": ("#c79a3a", [G([C(r, 0.12, m="metal"), C(r * 0.25, 0.16, c="#7a5a20", m="metal")] +
                            [B((r * 0.22, 0.12, r * 0.22), (cos(k * 0.628) * r, 0, sin(k * 0.628) * r), (0, -k * 0.628, 0), m="metal") for k in range(10)],
                            (x, y, 0), (pi / 2, 0, 0)) for x, y, r in ((0, 1.3, 0.7), (0.75, 2.0, 0.45), (-0.7, 2.2, 0.5))]),
    "mailboxes": ("#c79a3a", [B((0.36, 0.26, 0.08), (-0.4 + k * 0.4, 1.2 + r * 0.3, 0), m="metal", bevel=0.1) for r in range(3) for k in range(3)]),
    "fence": ("#e9dcc0", [B((0.14, 0.8, 0.05), (x, 0.4, 0), m="wood", bevel=0.2) for x in (-0.9, -0.6, -0.3, 0, 0.3, 0.6, 0.9)] + [B((2.0, 0.07, 0.04), (0, 0.55, -0.03), m="wood")]),
    "stairs": ("#9a6b3c", [B((1.3, 0.22, 0.4), (0, 0.11 + i * 0.22, -i * 0.38), m="wood", bevel=0.05) for i in range(6)] + [C(0.04, 2.2, (0.7, 1.1, -0.9), (0.5, 0, 0), "#6b4a2a", m="wood")]),
    "hanging_onions": ("#e8d7b8", [G([C(0.01, 0.5, (0, 0.35, 0), c="#8a6a3a"), S(0.13, s=(1, 0.9, 1))], (x, 2.5 - i * 0.12, 0)) for i, x in enumerate((-0.3, 0, 0.3))]),
    "bench": ("#7a8f6a", [B((1.3, 0.07, 0.4), (0, 0.45, 0), m="wood", bevel=0.2), B((1.3, 0.45, 0.06), (0, 0.75, -0.18), m="wood", bevel=0.1)] +
              [B((0.07, 0.45, 0.36), (x, 0.225, 0), c="#555555", m="metal") for x in (-0.55, 0.55)]),
    "well": ("#9aa3ad", [C(0.5, 0.6, (0, 0.3, 0), m="stone")] + [C(0.04, 1.2, (x, 1.2, 0), c="#7a5230", m="wood") for x in (-0.45, 0.45)] + [B((1.2, 0.08, 0.7), (0, 1.85, 0), (0.2, 0, 0), "#a8523a", "roof")]),
    "cart": ("#b98a55", [B((1.3, 0.4, 0.7), (0, 0.6, 0), m="wood", bevel=0.05)] + [C(0.26, 0.08, (x, 0.26, 0.4), (pi / 2, 0, 0), "#5a4030", m="wood") for x in (-0.45, 0.45)] +
             [S(0.3, (0, 0.9, 0), (1.8, 0.6, 1), "#e39a4a")]),
    "desk": ("#6b4a2a", [B((1.5, 0.1, 0.7), (0, 0.75, 0), m="wood", bevel=0.2), B((0.4, 0.7, 0.6), (-0.5, 0.35, 0), m="wood", bevel=0.04), B((0.4, 0.7, 0.6), (0.5, 0.35, 0), m="wood", bevel=0.04),
                         B((0.3, 0.04, 0.22), (0.2, 0.83, 0), c="#f3ead2", m="paper")]),
    "bed": ("#8fb6d9", [B((1.4, 0.35, 0.9), (0, 0.3, 0), c="#f3ead2", m="cloth", bevel=0.2), B((0.9, 0.1, 0.92), (0.25, 0.5, 0), m="cloth", bevel=0.4),
                        B((0.1, 0.9, 0.9), (-0.7, 0.45, 0), c="#7a5230", m="wood"), S(0.2, (-0.45, 0.55, 0), (1, 0.5, 1.4), "#ffffff", "cloth")]),
    "stove": ("#5a5f66", [B((0.9, 0.9, 0.6), (0, 0.45, 0), m="metal", bevel=0.04), C(0.22, 0.25, (0, 1.05, 0), c="#c7772e", m="metal"), S(0.07, (0, 1.3, 0), c="#eeeeee")]),
    "fountain": ("#b9c2cc", [C(0.8, 0.3, (0, 0.15, 0), m="stone"), C(0.12, 1.0, (0, 0.7, 0), m="stone"), C(0.4, 0.1, (0, 1.2, 0), m="stone"), C(0.7, 0.05, (0, 0.3, 0), c="#7fc6e8", m="glass")]),
    "bunting": ("#d9483b", [C(0.008, 2.9, (0, 3.02, 0), (0, 0, pi / 2), "#6b4a2a", m="cloth")] + [K(0.14, 0.3, (x, 3.0 - cos(x * 1.2) * 0.25, 0), (0, 0, pi), ("#d9483b", "#f2c230", "#4c9bd6")[i % 3], 3, "cloth")
                            for i, x in enumerate((-1.2, -0.8, -0.4, 0, 0.4, 0.8, 1.2))]),
    "moon": ("#f6f1d6", [S(0.45, (0, 5.2, -3), m="glow")]),
    "sun": ("#ffd76b", [S(0.5, (0, 5.4, -3), m="glow")]),
    "cloud": ("#ffffff", [S(0.4, (0, 4.4, -2)), S(0.3, (0.45, 4.35, -2)), S(0.28, (-0.42, 4.32, -2))]),
    "rug": ("#b3402e", [C(1.1, 0.02, (0, 0.011, 1.6), m="cloth")]),
    "pillar": ("#e9dcc0", [C(0.2, 3.2, (0, 1.6, 0), m="stone"), B((0.6, 0.15, 0.6), (0, 0.075, 0), m="stone"), B((0.6, 0.15, 0.6), (0, 3.25, 0), m="stone")]),
    "safe": ("#59606b", [B((0.9, 1.0, 0.7), (0, 0.5, 0), m="metal", bevel=0.04), C(0.15, 0.06, (0, 0.55, 0.37), (pi / 2, 0, 0), "#c7c7c7", m="metal")]),
}
NO_SLOT_CLASH = ("moon", "sun", "cloud", "bunting", "hanging_lamp", "hanging_onions", "rug")

TIMES = {
    "morning": dict(sky=("#ffd9a8", "#9fd3e6"), sun="#fff1d6", sun_e=4.0, amb=0.55, dir=(3, 5, 4)),
    "noon": dict(sky=("#cfeaf7", "#5fb4e6"), sun="#ffffff", sun_e=4.5, amb=0.6, dir=(1.5, 7, 3)),
    "dusk": dict(sky=("#f6a56b", "#5a4a8a"), sun="#ffb37a", sun_e=3.2, amb=0.45, dir=(-4, 3, 3)),
    "night": dict(sky=("#2a3566", "#0c1026"), sun="#9db4ff", sun_e=1.6, amb=0.3, dir=(-2, 6, 3)),
    "warm": dict(sky=("#e9c79a", "#c99a66"), sun="#ffe2b0", sun_e=3.5, amb=0.5, dir=(2, 5, 4)),
    "dim": dict(sky=("#3b3550", "#1d1a2b"), sun="#ffc27a", sun_e=2.2, amb=0.35, dir=(-2, 4, 3)),
    "cold": dict(sky=("#b9c7d6", "#8496ab"), sun="#e6f0ff", sun_e=3.0, amb=0.55, dir=(2, 6, 3)),
}
SLOT_X = {"far_left": -1.25, "left": -0.56, "center": 0, "right": 0.56, "far_right": 1.25}
BG_SLOT = {"bl": (-1.7, -2.6), "bc": (0, -3.0), "br": (1.7, -2.6), "ml": (-1.75, -1.1), "mr": (1.75, -1.1), "fl": (-2.3, 0.9), "fr": (2.3, 0.9)}
