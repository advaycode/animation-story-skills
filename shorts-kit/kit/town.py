"""IN THIS TOWN look: the bright Roblox-style toy town of the viral "In this town..." stories (synelite1, jexario, herrorbit,
goopie.yt, zaylento.yt). Plugs into stage.py: new sets, moods, townsfolk and in-world props (signs, scoreboards, money
rain, confetti, crowds), so a shot is still one small JSON stage spec.

sets:  town  town_square  school  home  kitchen  night_town  hills  street_shop  stadium_town  bank
moods: sunny  golden  night_red  overcast_town
cast:  me  mom  dad  sis  mayor  granny  grandpa  teacher  bully  bff  cop  doctor  scientist  kid1..kid6  man1..man4  woman1..woman3
extra spec keys (all optional):
  "signs":  [{"text": "NECK SHRINKING MACHINE", "at": [x, y, z], "w": 8, "h": 2.4, "turn": 0, "bg": "#ffd23a", "fg": "#1a1a1a"}]
  "board":  {"title": "CLASS PRESIDENT", "left": "LILY", "right": "MAX", "a": 49, "b": 50, "at": [x, y, z], "w": 9}
  "crowd":  {"n": 24, "area": [x0, y0, x1, y1], "do": ["cheer"], "face": "smile"}
  "money": true   "confetti": true   "balloons": true   "bunting": true   "spotlight": [x, y]
Sign / board textures are written by kit/signs.py (venv, Pillow) before Blender runs; RUN_SHORT does that in step 1.
"""
import hashlib
import math
import random
from pathlib import Path

import bpy
from mathutils import Vector

import blocky as b
import cast as C
from blocky import rad, mat, box, ball, cyl, plane, key, light

TEX = Path(__file__).resolve().parent / 'tex' / 'signs'

MOODS = {
    'sunny':         ('#1f78f0', '#8fd0ff', (48, 0, -35), '#fff3dc', 2.6, 0.0, '#e0f0ff', 0.9),
    'golden':        ('#3a5cc8', '#ffb070', (72, 0, -55), '#ffc28a', 2.5, 0.0, '#ffe2c4', 0.9),
    'overcast_town': ('#8a9aac', '#d8dee4', (50, 0, -30), '#eef2f6', 2.0, 0.003, '#dfe4ea', 1.3),
    'party':         ('#1a0a3a', '#6a2a9a', (60, 0, -30), '#b08aff', 0.8, 0.0, '#3a1a5a', 1.0),
    'night_red':     ('#05081a', '#1a0a20', (60, 0, -30), '#5a6aff', 0.6, 0.0, '#20101a', 1.0),
}

TOWNSFOLK = {
    'me':        dict(shirt='#2f7fe0', pants='#2a3550', hair='short', hair_color='#5a3a1e', kid=True, scale=0.7),
    'bff':       dict(shirt='#e8b02a', pants='#3a4a6a', hair='swept', hair_color='#1a1410', kid=True, scale=0.7),
    'sis':       dict(shirt='#e86aa0', pants='#4a3a6a', hair='long', hair_color='#c88a3a', kid=True, scale=0.64),
    'bully':     dict(shirt='#c2302a', pants='#1a1a1e', hair='short', hair_color='#e0c060', kid=True, scale=0.78),
    'mom':       dict(shirt='#d85a8a', pants='#3a3a5a', hair='long', hair_color='#7a4a1a'),
    'dad':       dict(shirt='#4a8a5a', pants='#3a3a40', hair='short', hair_color='#3a2a1a', goatee=True),
    'mayor':     dict(shirt='#1e2a5a', pants='#1a1a22', hair='grey_sides', hair_color='#c8c8c8', goatee=True, tie='#c22a2a', tophat=True, sash='#c22a2a'),
    'granny':    dict(shirt='#a87ac8', pants='#6a5a7a', hair='long', hair_color='#e8e8ec', glasses=True),
    'grandpa':   dict(shirt='#8a6a4a', pants='#4a4a50', hair='grey_sides', hair_color='#e0e0e4', glasses=True),
    'teacher':   dict(shirt='#e8e2d4', pants='#4a4a5a', hair='swept', hair_color='#3a2a1a', tie='#2a5ad8', glasses=True),
    'cop':       dict(shirt='#2a3a7a', pants='#1a1e30', hair='short', hair_color='#1a1410', cap='#1a1e30', belt='#111111'),
    'doctor':    dict(shirt='#f0f0f0', pants='#5a8aa0', hair='short', hair_color='#2a1d17', coat='#f4f4f4'),
    'scientist': dict(shirt='#f4f4f4', pants='#3a3a40', hair='grey_sides', hair_color='#e0e0e0', coat='#f4f4f4', glasses=True),
}
_pal = ['#e8452a', '#2a9ae8', '#3ac85a', '#f0c02a', '#a85ae8', '#f08a2a', '#2ac8b8', '#e85a9a', '#5a6ae8', '#c8e02a']
_hair = ['#1a1410', '#5a3a1e', '#c88a3a', '#e0c060', '#2a1d17', '#8a2a1a']
TOWNSFOLK['hoodie'] = dict(shirt='#2a5ad8', pants='#2a5ad8', hair=None, kid=True, scale=0.72, cap='#2448b8')   # the huss kid: blue hoodie + beanie
TOWNSFOLK['swish'] = dict(shirt='#e8702a', pants='#2a3550', hair='short', hair_color='#1a1410', kid=True, scale=0.7, cap='#2a5ac8')
TOWNSFOLK['coach'] = dict(shirt='#c8302a', pants='#2a2a30', hair='grey_sides', hair_color='#d8d8d8', cap='#c8302a', belt='#111111')
for i in range(1, 4):                      # the rival team: same jersey, so they read as one squad
    TOWNSFOLK[f'rival{i}'] = dict(shirt='#6a2ac8', pants='#6a2ac8', hair=['short', 'swept', 'short'][i - 1], hair_color=_hair[i + 1])
for i in range(1, 7):
    TOWNSFOLK[f'kid{i}'] = dict(shirt=_pal[i], pants=_pal[(i * 3) % 10], hair=['short', 'swept', 'long'][i % 3], hair_color=_hair[i % 6], kid=True,
                                scale=0.66 + 0.02 * (i % 3))
for i in range(1, 5):
    TOWNSFOLK[f'man{i}'] = dict(shirt=_pal[(i * 2) % 10], pants='#2a3040', hair=['short', 'swept', 'grey_sides', 'short'][i - 1], hair_color=_hair[i])
for i in range(1, 4):
    TOWNSFOLK[f'woman{i}'] = dict(shirt=_pal[(i * 2 + 3) % 10], pants='#3a3550', hair='long', hair_color=_hair[(i + 2) % 6])


# ------------------------------------------------------------------ accessories
def tophat(p, c):
    m = mat('tophat', '#141418', 0.4)
    z = p.hs + 0.1
    cyl(p.name + '_brim', p.hs * 0.75, 0.12, (0, 0, z), m, parent=p.neck)
    cyl(p.name + '_crown', p.hs * 0.5, 1.2, (0, 0, z + 0.65), m, parent=p.neck)
    cyl(p.name + '_band', p.hs * 0.51, 0.22, (0, 0, z + 0.2), mat('hatband', '#c22a2a', 0.5), parent=p.neck)


def capp(p, c):
    m = mat(p.name + '_cap', c['cap'], 0.5)
    box(p.name + '_capt', (p.hs * 1.06, p.hs * 1.06, 0.35), (0, 0, p.hs + 0.15), m, 0.08, p.neck)
    box(p.name + '_capb', (p.hs * 0.9, 0.7, 0.1), (0, -p.hs * 0.75, p.hs + 0.02), m, 0.04, p.neck)


def glasses(p, c):
    m = mat('glasses', '#1a1a1a', 0.3)
    for sx in (-1, 1):
        box(p.name + f'_lens{sx}', (0.42, 0.04, 0.32), (sx * 0.28, -p.hs / 2 - 0.04, p.hs * 0.55), m, 0.02, p.neck)
    box(p.name + '_bridge', (0.2, 0.04, 0.05), (0, -p.hs / 2 - 0.04, p.hs * 0.58), m, 0, p.neck)


def install(stage):
    C.CHARS.update(TOWNSFOLK)
    C.EXTRAS.update(tophat=tophat, cap=capp, glasses=glasses)
    stage.MOODS.update(MOODS)
    stage.SETS.update(town=set_town, town_square=set_square, school=set_school, home=set_home, kitchen=set_kitchen,
                      night_town=set_night_town, hills=set_hills, court=set_court, street_shop=set_shops, stadium_town=set_stadium, bank=set_bank)


# ------------------------------------------------------------------ building blocks
def M(name, col, r=0.6, **k):
    return mat(name, col, r, **k)


def clouds(seed=1, n=16):
    rnd = random.Random(seed)
    w = M('cloud', '#ffffff', 0.9, emit='#ffffff', strength=0.35)
    for i in range(n):
        cx, cy, cz = rnd.uniform(-160, 160), rnd.uniform(120, 320), rnd.uniform(55, 110)
        for k in range(rnd.randint(4, 7)):
            r = rnd.uniform(6, 13)
            o = ball('cloud', r, (cx + rnd.uniform(-14, 14), cy + rnd.uniform(-4, 4), cz + rnd.uniform(-3, 5)), w, sub=2, smooth=True)
            o.scale = (1.3, 0.8, 0.75)


def grass(size=700):
    plane('grass', size, size, (0, 0, -0.02), M('grass', '#5cc84a', 0.9))


def road(length=600, y0=0, width=16):
    box('road', (width, length, 0.04), (0, y0, 0), M('road', '#4a4e58', 0.8), 0)
    for i in range(int(length // 12)):
        box('dash', (0.4, 4, 0.05), (0, y0 - length / 2 + i * 12, 0.01), M('dash', '#f4f0e0', 0.5), 0)
    for sx in (-1, 1):
        box('curb', (5, length, 0.35), (sx * (width / 2 + 2.5), y0, 0.17), M('sidewalk', '#d8d4cc', 0.8), 0.03)


def tree(at, s=1.0, col=None, rnd=None):
    rnd = rnd or random
    col = col or rnd.choice(['#3aa83a', '#4cbc3c', '#2f9a44', '#5ac840'])
    box('trunk', (0.9 * s, 0.9 * s, 4 * s), (at[0], at[1], 2 * s), M('trunk', '#7a5232', 0.9), 0.1)
    for k in range(3):
        r = (2.6 - k * 0.5) * s
        o = ball('leaves', r, (at[0] + rnd.uniform(-0.8, 0.8) * s, at[1] + rnd.uniform(-0.8, 0.8) * s, (5 + k * 1.6) * s),
                 M('leaf' + col, col, 0.8), sub=2, smooth=False)


def house(at, turn=0, wall=None, roof=None, w=14, d=12, h=9, rnd=None, lit=0.0):
    rnd = rnd or random
    wall = wall or rnd.choice(['#f2e6c8', '#a8d8f0', '#f4b8c8', '#c8e8b0', '#f8d890', '#e8e8f0', '#d0b8f0'])
    roof = roof or rnd.choice(['#c83a2a', '#3a5ac8', '#5a3a2a', '#2a8a5a', '#8a3a8a'])
    root = b.empty('house', (at[0], at[1], 0))
    root.rotation_euler = rad(0, 0, turn)
    box('hwall', (w, d, h), (0, 0, h / 2), M('wall' + wall, wall, 0.7), 0.1, parent=root)
    for sx in (-1, 1):
        box('hroof', (w / 2 * 1.22, d + 1.6, 0.7), (sx * w * 0.24, 0, h + w * 0.18), M('roof' + roof, roof, 0.6), 0.1,
            parent=root, rot=rad(0, sx * -34, 0))
    box('gable', (w * 0.7, d * 0.98, w * 0.25), (0, 0, h + w * 0.1), M('wall' + wall, wall, 0.7), 0.05, parent=root)
    box('chimney', (1.4, 1.4, 4), (w * 0.28, d * 0.2, h + 3), M('brick', '#b0503a', 0.8), 0.05, parent=root)
    box('door', (2.2, 0.3, 4.2), (0, -d / 2 - 0.1, 2.1), M('door', rnd.choice(['#8a4a2a', '#2a4a8a', '#c8302a', '#2a7a4a']), 0.5), 0.05, parent=root)
    gl = M('glass_lit' if lit else 'glass', '#a8e0ff', 0.08, emit='#ffd890' if lit else None, strength=lit)
    for sx in (-1, 1):
        for z in (3.2, 7.0):
            box('win', (2.6, 0.25, 2.2), (sx * w * 0.3, -d / 2 - 0.08, z), gl, 0.03, parent=root)
            box('frame', (3.0, 0.15, 2.6), (sx * w * 0.3, -d / 2 - 0.02, z), M('frame', '#ffffff', 0.5), 0.03, parent=root)
    fm = M('fence', '#ffffff', 0.6)
    for i in range(-6, 7):
        box('picket', (0.35, 0.3, 2.0), (i * 1.2, -d / 2 - 6, 1.0), fm, 0.06, parent=root)
    box('rail', (15.6, 0.2, 0.3), (0, -d / 2 - 6, 1.3), fm, 0.03, parent=root)
    box('mailbox', (0.8, 1.2, 0.8), (w * 0.42, -d / 2 - 6.6, 2.0), M('mailbox', '#2a5ac8', 0.4), 0.15, parent=root)
    return root


def bunting(p0, p1, n=16, seed=0):
    rnd = random.Random(seed)
    p0, p1 = Vector(p0), Vector(p1)
    for i in range(n):
        u = (i + 0.5) / n
        pos = p0.lerp(p1, u)
        pos.z -= math.sin(u * math.pi) * 1.6
        col = rnd.choice(_pal)
        o = box('flag', (0.9, 0.06, 1.1), pos, M('flag' + col, col, 0.6), 0.02, rot=rad(0, 45, 0))


def lamp(at):
    box('lamppole', (0.35, 0.35, 7), (at[0], at[1], 3.5), M('lamppole', '#3a3e48', 0.4, metal=0.5), 0.05)
    ball('lampbulb', 0.6, (at[0], at[1], 7.2), b.glow('lampglow', '#fff0c0', 3)[0])


def car(at, turn=0, col=None, rnd=None):
    rnd = rnd or random
    col = col or rnd.choice(['#e8452a', '#2a9ae8', '#f0c02a', '#3ac85a', '#ffffff', '#a85ae8'])
    root = b.empty('car', (at[0], at[1], 0))
    root.rotation_euler = rad(0, 0, turn)
    box('cbody', (3.6, 7, 1.6), (0, 0, 1.4), M('car' + col, col, 0.25, coat=0.8), 0.4, parent=root)
    box('ccab', (3.2, 3.6, 1.4), (0, 0.4, 2.8), M('carglass', '#2a3a4a', 0.1), 0.3, parent=root)
    for x in (-1.75, 1.75):
        for y in (-2.3, 2.3):
            cyl('wheel', 0.8, 0.6, (x, y, 0.8), M('tyre', '#1a1a1a', 0.8), rot=(0, 90, 0), parent=root)
    return root


# ------------------------------------------------------------------ sets
def set_town(m, lit=0.0):
    rnd = random.Random(21)
    grass()
    road(700, 120)
    if m not in ('night_red',):
        clouds(3)
    for sx in (-1, 1):
        for i in range(12):
            y = -20 + i * 22
            house((sx * 26, y), 0 if sx < 0 else 180, rnd=rnd, lit=lit)
            tree((sx * 14, y + 11), rnd.uniform(0.8, 1.1), rnd=rnd)
            if i % 2:
                lamp((sx * 11.5, y))
    for i in range(5):
        car((rnd.choice([-4, 4]), rnd.uniform(10, 200)), rnd.choice([0, 180]), rnd=rnd)
    bunting((-12, 40, 11), (12, 40, 11), seed=2)
    rnd2 = random.Random(5)
    for i in range(10):                                          # low-poly mountains far away (herrorbit look)
        r = rnd2.uniform(40, 90)
        mt = cyl('mountain', r, r * 1.2, (rnd2.uniform(-260, 260), rnd2.uniform(380, 520), r * 0.5), M('mount', '#7a8aa8', 0.9), verts=5)
        cyl('snowcap', r * 0.32, r * 0.3, (mt.location.x, mt.location.y, r * 1.08), M('snowcap', '#f4f8ff', 0.6), verts=5)


def set_night_town(m):
    set_town('night_red', lit=2.5)
    for i in range(8):
        light('redglow', ((-1) ** i * 9, 6 + i * 12, 1.2), '#ff2a1a', 6000, 'POINT', 2)
    light('moonfill', (-30, -30, 50), '#6a7aff', 60000, 'AREA', 40, target=Vector((0, 20, 0)))
    light('rimblue', (20, 40, 20), '#3a5aff', 25000, 'AREA', 20, target=Vector((0, 0, 3)))


def set_square(m):
    rnd = random.Random(8)
    grass()
    tiles = bpy.data.materials.new('plaza_tiles')
    tiles.use_nodes = True
    nt = tiles.node_tree
    br = nt.nodes.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = b.hexc('#b8ad9a')
    br.inputs['Color2'].default_value = b.hexc('#a89c88')
    br.inputs['Mortar'].default_value = b.hexc('#857a68')
    br.inputs['Scale'].default_value = 0.6
    nt.links.new(br.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    plane('plaza', 120, 120, (0, 30, 0.01), tiles)
    if m not in ('night_red',):
        clouds(5)
    th = M('townhall', '#f4ecd8', 0.7)
    box('hall', (44, 18, 18), (0, 62, 9), th, 0.1)
    box('hall_top', (20, 14, 10), (0, 62, 23), th, 0.1)
    cyl('clockface', 3.2, 0.5, (0, 54.8, 23), M('clock', '#ffffff', 0.4), rot=(90, 0, 0))
    box('hall_roof', (48, 20, 1.4), (0, 62, 18.6), M('hallroof', '#3a5ac8', 0.5), 0.1)
    for i in range(6):
        cyl('column', 0.9, 14, (-15 + i * 6, 52.5, 7), M('column', '#ffffff', 0.5))
    box('steps', (36, 4, 1.2), (0, 50, 0.6), M('steps', '#d8d0c0', 0.7), 0.05)
    cyl('fountain', 7, 1.4, (0, 22, 0.7), M('fountain', '#c8c0b0', 0.6), verts=24)
    cyl('water', 6.4, 0.3, (0, 22, 1.4), M('water', '#5ac8f0', 0.05), verts=24)
    cyl('fountain_mid', 1.2, 5, (0, 22, 3), M('fountain', '#c8c0b0', 0.6))
    for sx in (-1, 1):
        for i in range(4):
            house((sx * 40, 4 + i * 20), 90 if sx < 0 else -90, rnd=rnd)
        for i in range(3):
            tree((sx * 22, 10 + i * 14), 1.0, rnd=rnd)
    for k in range(4):
        bunting((-30, 8 + k * 12, 12), (30, 8 + k * 12, 12), 22, seed=k)


def set_school(m):
    rnd = random.Random(4)
    grass()
    road(400, 60)
    clouds(7)
    brick = M('schoolbrick', '#c8503a', 0.8)
    box('school', (70, 20, 20), (0, 70, 10), brick, 0.1)
    box('school_trim', (72, 21, 1.2), (0, 70, 20.6), M('trim', '#f4f0e8', 0.6), 0.05)
    for r in range(2):
        for i in range(9):
            box('swin', (4, 0.3, 4), (-30 + i * 7.5, 59.8, 6 + r * 8), M('glass', '#a8e0ff', 0.08), 0.05)
    box('sdoor', (8, 0.4, 8), (0, 59.7, 4), M('sdoor', '#2a5ac8', 0.4), 0.05)
    cyl('flagpole', 0.25, 26, (-26, 50, 13), M('pole', '#d8d8d8', 0.3, metal=0.8))
    box('flag', (6, 0.1, 4), (-23, 50, 23.5), M('flagred', '#e8452a', 0.6), 0)
    plane('court', 30, 22, (22, 28, 0.03), M('court', '#e88a3a', 0.6))
    box('hoop_pole', (0.5, 0.5, 10), (22, 40, 5), M('pole', '#d8d8d8', 0.3, metal=0.8), 0)
    box('backboard', (5, 0.3, 3.4), (22, 39.6, 10.5), M('bb', '#ffffff', 0.4), 0.05)
    for i in range(6):
        tree((rnd.choice([-1, 1]) * rnd.uniform(40, 60), rnd.uniform(20, 60)), 1.1, rnd=rnd)


def _room(wallc, floorc, w=30, d=26, h=14):
    box('floor', (w, d, 0.4), (0, d / 2 - 6, -0.2), M('floor' + floorc, floorc, 0.5), 0)
    box('wall_b', (w, 0.5, h), (0, d - 6, h / 2), M('w' + wallc, wallc, 0.8), 0)
    box('wall_l', (0.5, d, h), (-w / 2, d / 2 - 6, h / 2), M('w' + wallc, wallc, 0.8), 0)
    box('wall_r', (0.5, d, h), (w / 2, d / 2 - 6, h / 2), M('w' + wallc, wallc, 0.8), 0)
    box('window', (8, 0.2, 6), (-6, d - 6.3, 7.5), b.glow('skywin', '#bfe8ff', 2.2)[0], 0.02)
    box('winframe', (8.8, 0.15, 6.8), (-6, d - 6.2, 7.5), M('frame', '#ffffff', 0.5), 0.02)
    light('room_key', (-8, -12, 16), '#fff4e0', 6000, 'AREA', 10, target=Vector((0, 6, 3)))
    light('room_fill', (10, 4, 13), '#e0f0ff', 2500, 'AREA', 8, target=Vector((0, 6, 2)))


def set_home(m):
    _room('#a8d8f0', '#c89a6a')
    box('bed', (8, 12, 2.4), (9, 12, 1.2), M('bed', '#f4f4f4', 0.9), 0.4)
    box('blanket', (8.2, 8, 0.6), (9, 10, 2.5), M('blanket', '#e8452a', 0.9), 0.3)
    box('desk', (8, 4, 0.5), (-9, 16, 4.2), M('desk', '#d8a868', 0.5), 0.05)
    box('monitor', (4, 0.4, 2.6), (-9, 17, 6.2), b.glow('screen', '#5ab0ff', 1.6)[0], 0.05)
    box('shelf', (6, 2, 0.4), (-9, 19.5, 9.5), M('shelf', '#d8a868', 0.5), 0.05)
    box('rug', (10, 8, 0.1), (0, 6, 0.05), M('rug', '#f0c02a', 0.9), 0.05)


def set_kitchen(m):
    _room('#f4e8c8', '#e8e0d8')
    box('counter', (20, 4, 4), (2, 17.5, 2), M('counter', '#ffffff', 0.4), 0.1)
    box('countertop', (20.4, 4.4, 0.4), (2, 17.5, 4.2), M('top', '#5a5a6a', 0.3), 0.05)
    box('fridge', (4.5, 4, 10), (11.5, 17.5, 5), M('fridge', '#e8eef4', 0.25, metal=0.3), 0.2)
    box('table', (9, 6, 0.5), (-2, 6, 4), M('table', '#c8884a', 0.5), 0.1)
    for sx in (-1, 1):
        box('tleg', (0.5, 0.5, 4), (-2 + sx * 4, 6, 2), M('table', '#c8884a', 0.5), 0.05)


def set_hills(m):
    rnd = random.Random(9)
    grass(900)
    clouds(11, 20)
    for i in range(14):
        r = rnd.uniform(30, 70)
        hill = ball('hill', r, (rnd.uniform(-200, 200), rnd.uniform(120, 300), -r * 0.55), M('hill', rnd.choice(['#4cb83c', '#5ac84a', '#3aa83a']), 0.9),
                    sub=3, smooth=True)
        hill.scale = (1.6, 1.0, 0.7)
    box('path', (5, 300, 0.05), (0, 120, 0.02), M('path', '#d8b878', 0.9), 0)
    for i in range(20):
        tree((rnd.choice([-1, 1]) * rnd.uniform(8, 60), rnd.uniform(0, 200)), rnd.uniform(0.8, 1.3), rnd=rnd)
    rnd2 = random.Random(5)
    for i in range(8):
        r = rnd2.uniform(50, 100)
        mt = cyl('mountain', r, r * 1.3, (rnd2.uniform(-300, 300), rnd2.uniform(420, 560), r * 0.6), M('mount', '#7a8aa8', 0.9), verts=5)
        cyl('snowcap', r * 0.32, r * 0.3, (mt.location.x, mt.location.y, r * 1.2), M('snowcap', '#f4f8ff', 0.6), verts=5)


def set_shops(m):
    rnd = random.Random(12)
    grass()
    road(500, 100)
    clouds(13)
    for sx in (-1, 1):
        for i in range(8):
            col = rnd.choice(['#f4b8c8', '#a8d8f0', '#f8d890', '#c8e8b0', '#e8e8f0'])
            sh = box('shop', (14, 12, 12), (sx * 24, i * 18, 6), M('shop' + col, col, 0.7), 0.1)
            box('awning', (14.5, 4, 0.6), (sx * 16.8, i * 18, 8.5), M('awn' + str(i % 3), ['#e8452a', '#2a9ae8', '#3ac85a'][i % 3], 0.6), 0.05,
                rot=rad(sx * 15, 0, 90))
            box('shopwin', (0.3, 9, 5), (sx * 16.9, i * 18, 4), M('glass', '#a8e0ff', 0.08), 0.03)
            if i % 2:
                lamp((sx * 11.5, i * 18 + 9))


def set_bank(m):
    _room('#f0e8d8', '#c8b898', w=40, d=32, h=18)
    for i in range(5):
        cyl('bcol', 1.2, 18, (-16 + i * 8, 22, 9), M('column', '#ffffff', 0.5))
    box('vault', (10, 1, 10), (0, 25.4, 5), M('vault', '#a8aab0', 0.25, metal=0.9), 0.1)
    cyl('vaultwheel', 2.4, 0.6, (0, 24.6, 5), M('vaultw', '#d8c060', 0.25, metal=0.9), rot=(90, 0, 0))
    box('teller', (24, 3, 4), (0, 14, 2), M('teller', '#8a5a3a', 0.5), 0.1)


def set_stadium(m):
    grass(500)
    clouds(17)
    plane('field', 60, 90, (0, 40, 0.02), M('field', '#3ab84a', 0.9))
    rnd = random.Random(3)
    for ring in range(5):
        for i in range(40):
            a = i / 40 * math.tau
            x, y = math.cos(a) * (55 + ring * 4), 40 + math.sin(a) * (70 + ring * 4)
            box('stand', (5, 4, 1.5), (x, y, 1 + ring * 2.4), M('seat' + str(i % 4), rnd.choice(_pal), 0.7), 0.1, rot=rad(0, 0, math.degrees(a)))


def hoop(at, turn=0):
    x, y = at
    root = b.empty('hoop', (x, y, 0))
    root.rotation_euler = rad(0, 0, turn)
    white = M('hoopwhite', '#f4f4f4', 0.4)
    box('hpole', (0.6, 0.6, 11), (0, 1.6, 5.5), M('hpole', '#3a3e48', 0.4, metal=0.6), 0.05, parent=root)
    box('hboard', (6, 0.3, 3.8), (0, 0.8, 11.2), white, 0.05, parent=root)
    box('hsquare', (2.2, 0.32, 1.6), (0, 0.78, 10.6), M('hred', '#e8452a', 0.5), 0.02, parent=root)
    r = b.torus('hrim', 0.9, 0.08, (0, -0.4, 10.0), M('rim', '#e8702a', 0.3, metal=0.4))
    r.parent = root
    n = cyl('hnet', 0.8, 1.4, (0, -0.4, 9.3), M('net', '#ffffff', 0.8), verts=12, parent=root)
    return root


def set_court(m):
    rnd = random.Random(31)
    grass()
    if m not in ('night_red',):
        clouds(19)
    plane('court', 34, 56, (0, 12, 0.02), M('courtblue', '#2a6ac8', 0.5))
    plane('key1', 12, 14, (0, 33, 0.03), M('courtorange', '#e8702a', 0.5))
    plane('key2', 12, 14, (0, -9, 0.03), M('courtorange', '#e8702a', 0.5))
    lm = M('courtline', '#f4f4f4', 0.5)
    box('mid', (34, 0.3, 0.05), (0, 12, 0.04), lm, 0)
    b.torus('ccircle', 4, 0.15, (0, 12, 0.05), lm)
    hoop((0, 40), 0)
    hoop((0, -16), 180)
    fm = M('chainfence', '#8a9098', 0.6, metal=0.4)
    for sx in (-1, 1):
        box('fence', (0.2, 60, 6), (sx * 19, 12, 3), fm, 0)
        for k in range(4):
            box('bleach', (5, 50, 1), (sx * (24 + k * 2.5), 12, 1 + k * 1.6), M('bleach', '#c8c8cc', 0.6), 0.05)
    for i in range(6):
        house((rnd.choice([-1, 1]) * rnd.uniform(40, 60), rnd.uniform(-10, 60), ), rnd.choice([90, -90]), rnd=rnd)
    for i in range(8):
        tree((rnd.choice([-1, 1]) * rnd.uniform(32, 38), rnd.uniform(-20, 50)), 1.0, rnd=rnd)
    for i in range(4):
        lamp((rnd.choice([-1, 1]) * 20, -10 + i * 16))


def ball_prop(s, N):
    """An orange basketball. {'from': [x,y,z], 'to': [x,y,z], 't0': .2, 't1': .8, 'arc': 6} flies on an arc
    (to the default hoop at 0,39.6,10 = a swish); {'dribble': [x, y]} bounces beside a player."""
    m = M('ballorange', '#e8702a', 0.6)
    o = ball('basketball', 0.6, (0, 0, 1), m, sub=3, smooth=True)
    if 'dribble' in s:
        x, y = s['dribble']
        for k, f in enumerate(range(1, N + 1, 6)):
            o.location = Vector((x, y, 0.6 if k % 2 == 0 else 2.6))
            o.keyframe_insert('location', frame=f)
        return
    p0, p1 = Vector(s.get('from', [0, 0, 3])), Vector(s.get('to', [0, 39.6, 10.0]))
    f0, f1 = max(1, int(N * s.get('t0', 0.15))), max(2, int(N * s.get('t1', 0.85)))
    arc = s.get('arc', 6)
    for f in range(1, N + 1, 2):
        u = min(1, max(0, (f - f0) / max(1, f1 - f0)))
        q = p0.lerp(p1, u)
        q.z += math.sin(u * math.pi) * arc
        if f > f1:                                   # through the net and down
            q = p1.copy()
            q.z -= min(9.4, (f - f1) * 0.5)
        o.location = q
        o.keyframe_insert('location', frame=f)
        o.rotation_euler = Vector((f * 0.4, 0, 0))
        o.keyframe_insert('rotation_euler', frame=f)


# ------------------------------------------------------------------ props
def _tex(text, kind):
    h = hashlib.md5((kind + '|' + text).encode()).hexdigest()[:12]
    return TEX / f'{kind}_{h}.png'


def sign(s, idx):
    w, h = s.get('w', 8), s.get('h', 2.6)
    x, y, z = (s.get('at', [0, 8, 6]) + [6])[:3]
    p = _tex(json_key(s), 'sign')
    if p.exists():
        m = b.tex_mat(f'sign{idx}', p, 0.25)
    else:
        m = M('signplain', s.get('bg', '#ffd23a'), 0.5)
    root = b.empty(f'signroot{idx}', (x, y, z))
    root.rotation_euler = rad(0, 0, s.get('turn', 0))
    box(f'signback{idx}', (w + 0.4, 0.3, h + 0.4), (0, 0.2, 0), M('signframe', '#2a2a2e', 0.5), 0.05, parent=root)
    plane(f'signface{idx}', w, h, (0, -0.02, 0), m, rad(90, 0, 0), root)
    if s.get('post', True) and z > 2:
        for sx in (-1, 1):
            box(f'signpost{idx}', (0.4, 0.4, z), (sx * w * 0.35, 0.3, -z / 2), M('signpost', '#5a4a3a', 0.7), 0.05, parent=root)


def json_key(s):
    return '|'.join(str(s.get(k, '')) for k in ('text', 'bg', 'fg', 'title', 'left', 'right', 'a', 'b'))


def board(s, N):
    w = s.get('w', 10)
    x, y, z = (s.get('at', [0, 14, 9]) + [9])[:3]
    p = _tex(json_key(s), 'board')
    m = b.tex_mat('board', p, 0.6) if p.exists() else M('boardplain', '#111111', 0.5)
    box('boardback', (w + 0.6, 0.6, w * 0.55 + 0.6), (x, y + 0.35, z), M('boardframe', '#1a1a1e', 0.4), 0.1)
    plane('boardface', w, w * 0.55, (x, y, z), m, rad(90, 0, 0))
    for sx in (-1, 1):
        box('boardleg', (0.6, 0.6, z), (x + sx * w * 0.3, y + 0.4, z / 2 - w * 0.27), M('pole', '#d8d8d8', 0.3, metal=0.8), 0)


def crowd(s, N, spread):
    rnd = random.Random(s.get('seed', 3))
    x0, y0, x1, y1 = s.get('area', [-16, 12, 16, 30])
    pool = [k for k in TOWNSFOLK if k.startswith(('kid', 'man', 'woman'))]
    for i in range(int(s.get('n', 16))):
        who = rnd.choice(pool)
        p = C.make(who, (rnd.uniform(x0, x1), rnd.uniform(y0, y1), 0), rnd.uniform(150, 210) + s.get('turn', 0),
                   s.get('face', rnd.choice(['smile', 'neutral', 'shock'])), name=f'crowd{i}')
        for a in s.get('do', ['idle']):
            spread(p, a, N, i + 20)


def money(N):
    rnd = random.Random(2)
    m = M('bill', '#6ac85a', 0.6, emit='#3a8a2a', strength=0.2)
    for i in range(90):
        o = box('bill', (1.4, 0.7, 0.04), (rnd.uniform(-16, 16), rnd.uniform(-2, 30), rnd.uniform(12, 30)), m, 0, rot=rad(rnd.uniform(0, 90), rnd.uniform(0, 90), 0))
        key(o, 'location', 1, o.location.copy())
        e = o.location.copy()
        e.z = rnd.uniform(-2, 8)
        e.x += rnd.uniform(-3, 3)
        key(o, 'location', N, e)
        key(o, 'rotation_euler', 1, o.rotation_euler.copy())
        key(o, 'rotation_euler', N, Vector((o.rotation_euler.x + 6, o.rotation_euler.y + 4, 0)))


def confetti(N):
    rnd = random.Random(4)
    for i in range(160):
        col = rnd.choice(_pal)
        o = box('conf', (0.35, 0.35, 0.04), (rnd.uniform(-18, 18), rnd.uniform(-4, 30), rnd.uniform(14, 34)), M('c' + col, col, 0.5), 0)
        key(o, 'location', 1, o.location.copy())
        e = o.location.copy()
        e.z = rnd.uniform(0, 6)
        key(o, 'location', N, e)
        key(o, 'rotation_euler', N, Vector((rnd.uniform(4, 12), rnd.uniform(4, 12), 0)))


def balloons(N):
    rnd = random.Random(6)
    for i in range(14):
        col = rnd.choice(_pal)
        o = ball('balloon', 1.1, (rnd.uniform(-18, 18), rnd.uniform(6, 36), rnd.uniform(4, 10)), M('bl' + col, col, 0.25, coat=0.6), sub=3, smooth=True)
        o.scale = (1, 1, 1.2)
        key(o, 'location', 1, o.location.copy())
        e = o.location.copy()
        e.z += rnd.uniform(10, 20)
        key(o, 'location', N, e)


def extras(spec, N, act):
    if spec.get('mood') in MOODS or spec.get('set') in ('town', 'town_square', 'school', 'home', 'kitchen', 'night_town', 'hills', 'court',
                                                         'street_shop', 'stadium_town', 'bank'):
        vs = bpy.context.scene.view_settings                    # punchy toy colours like the Roblox renders (AgX greys them out)
        try:
            vs.view_transform = 'Standard'
            vs.look = 'None'
            vs.exposure = spec.get('exposure', -0.75)          # toned down 2026-11-30: T01 clipped 40-70% of each frame
        except Exception:
            pass
    for i, s in enumerate(spec.get('signs', [])):
        sign(s, i)
    if spec.get('board'):
        board(spec['board'], N)
    if spec.get('crowd'):
        crowd(spec['crowd'], N, act)
    if spec.get('ball'):
        ball_prop(spec['ball'], N)
    if spec.get('money'):
        money(N)
    if spec.get('confetti'):
        confetti(N)
    if spec.get('balloons'):
        balloons(N)
    if spec.get('party'):                          # party night: coloured spinning lights + disco ball + bunting glow
        cols = ['#ff3ac8', '#3ad8ff', '#ffd23a', '#7a3aff', '#3aff8a']
        for i in range(6):
            L = light('partyL', ((-1) ** i * 8, 6 + i * 5, 9), cols[i % 5], 9000, 'SPOT', 1, spot=35, target=Vector((0, 10, 0)))
            key(L, 'rotation_euler', 1, Vector((0.4, 0.3 * (-1) ** i, i)))
            key(L, 'rotation_euler', N, Vector((0.9, -0.3 * (-1) ** i, i + 3)))
        ball('discoball', 1.2, (0, 14, 12), M('disco', '#e8e8f0', 0.05, metal=1.0), sub=2)
        confetti(N)
    if spec.get('barbell'):
        x, y = spec['barbell'].get('at', [0, 2])
        z = spec['barbell'].get('z', 1.2)
        box('bar', (7, 0.35, 0.35), (x, y, z), M('barsteel', '#3a3c44', 0.35, metal=0.5), 0.05)
        for sx in (-1, 1):
            cyl('plate', 1.5, 0.6, (x + sx * 2.9, y, z), M('plate', '#1a1a1e', 0.5), rot=(0, 90, 0))
            cyl('plate2', 1.2, 0.45, (x + sx * 2.4, y, z), M('plate2', '#c8302a', 0.5), rot=(0, 90, 0))
    if spec.get('spotlight'):
        x, y = spec['spotlight']
        light('spot', (x, y - 6, 22), '#fff4d8', 30000, 'SPOT', 1, spot=24, target=Vector((x, y, 0)))
