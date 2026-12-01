"""Character library for the blocky kit. Every character is the same R6 toy body (blocky.Person) plus colours,
hair, a face sticker and a few accessories, so anyone added later automatically matches everyone else.

    make('loki', loc=(0,0,0), rot_z=0, face='smirk', face_b='angry')  ->  Person

Add a character: one entry in CHARS (colours/hair/face style) and, if it needs props, a function in EXTRAS.
Faces: '<expr>' normal, '<expr>_goatee', '<expr>_kid'. Expressions: neutral angry shout worried shock smirk smile stern.
"""
import math

import blocky as b
from blocky import mat, glow, box, ball, cyl, rad

# who: shirt, pants, skin, hair style, hair colour, face style ('' | goatee | kid | None = masked), scale, cape, sash/belt
CHARS = {
    'victor':      dict(shirt='#1f4a2a', pants='#2a2c31', hair='swept', hair_color='#1a1410', belt='#3a2a1a'),
    'victor_scar': dict(shirt='#1f4a2a', pants='#2a2c31', hair='swept', hair_color='#1a1410', belt='#3a2a1a', scar=True),
    'cynthia':     dict(shirt='#2a5a3a', pants='#2a5a3a', hair='long', hair_color='#2a1810', cape='#173a24'),
    'monk':        dict(shirt='#d27a1e', pants='#a85a14', hair=None, skin='#d9a87a', sash='#8a2a14'),
    'reed':        dict(shirt='#2a5ad8', pants='#2a5ad8', hair='grey_sides', hair_color='#3a2a1e', belt='#111111', four=True),
    'sue':         dict(shirt='#2a5ad8', pants='#2a5ad8', hair='long', hair_color='#e8c46a', belt='#111111', four=True),
    'johnny':      dict(shirt='#2a5ad8', pants='#2a5ad8', hair='swept', hair_color='#e8c46a', belt='#111111', four=True),
    'ben':         dict(shirt='#d8792a', pants='#2a3a8a', skin='#d8792a', hair=None, scale=1.25, rock=True),
    'franklin':    dict(shirt='#2f6fd1', pants='#2a3550', hair='short', hair_color='#c5662a', kid=True, scale=0.62),
    'galactus':    dict(shirt='#6a2a9a', pants='#3a2a7a', skin='#9aa0a8', hair=None, scale=7.0, face_style=None),
    'surfer':      dict(shirt='#cfd6de', pants='#cfd6de', skin='#cfd6de', hair=None, metal=True),
    'loki':        dict(shirt='#1f5a2a', pants='#1a1a1e', hair='long', hair_color='#141010', cape='#1a4a24', horns=True),
    'mobius':      dict(shirt='#7a5a3a', pants='#5a4a3a', hair='short', hair_color='#8a7a6a', goatee=True, tie='#2a2a2a'),
    'steve':       dict(shirt='#6a4a2e', pants='#2a3550', hair='short', hair_color='#c9a05a', goatee=True),
    'cap_steve':   dict(shirt='#2a4c9c', pants='#2a4c9c', hair='short', hair_color='#c9a05a', belt='#7a5a2a', star=True, shield=True),
    'sam':         dict(shirt='#e8e8ee', pants='#2a4c9c', skin='#7a4a2e', hair='short', hair_color='#111111', belt='#b8212b', star=True, wings=True, shield=True),
    'bucky':       dict(shirt='#1a1c22', pants='#1a1c22', hair='long', hair_color='#2a1d17', metal_arm=True),
    'yelena':      dict(shirt='#2a3a2a', pants='#1a1a1a', hair='long', hair_color='#e8d08a', belt='#3a3a3a'),
    'thor':        dict(shirt='#3b3f47', pants='#2a2c31', hair='long', hair_color='#e2c06a', cape='#a01e22', goatee=True, hammer=True),
    'shuri':       dict(shirt='#121214', pants='#121214', skin='#121214', hair=None, face_style=None, panther=True),
    'namor':       dict(shirt='#1a6a5a', pants='#1a6a5a', skin='#b07a5a', hair='short', hair_color='#111111', ankle_wings=True),
    'antman':      dict(shirt='#a3191d', pants='#1a1a1e', hair=None, face_style=None, antman=True),
    'deadpool':    dict(shirt='#a3141a', pants='#a3141a', skin='#a3141a', hair=None, face_style=None, deadpool=True, belt='#2a2a2a'),
    'wolverine':   dict(shirt='#e8c22a', pants='#2a4c9c', hair=None, face_style='', claws=True, wolvie=True, belt='#c22a2a'),
    'profx':       dict(shirt='#2a2c34', pants='#2a2c34', hair=None, sitting=True, tie='#7a1a1a'),
    'magneto':     dict(shirt='#7a1a2a', pants='#7a1a2a', hair=None, cape='#5a1a6a', magneto=True, goatee=False),
    'cyclops':     dict(shirt='#2a3a7a', pants='#2a3a7a', hair='short', hair_color='#5a3a20', visor=True, belt='#e8c22a'),
    'beast':       dict(shirt='#2a3ab8', pants='#2a2c34', skin='#2a3ab8', hair='short', hair_color='#1a2a8a', scale=1.2),
    'mystique':    dict(shirt='#2a5ad8', pants='#2a5ad8', skin='#2a5ad8', hair='short', hair_color='#c22a1a'),
    'nightcrawler': dict(shirt='#2a2a3a', pants='#2a2a3a', skin='#1a2a6a', hair='short', hair_color='#0a0a2a', tail=True),
    'gambit':      dict(shirt='#6a4a2a', pants='#2a2a3a', hair='long', hair_color='#3a2a1a', coat='#6a4a2a'),
    'strange':     dict(special='strange'),
    'clea':        dict(special='clea'),
    'doom':        dict(special='doom'),
    'sentinel':    dict(special='sentinel'),
    'hwr':         dict(shirt='#5a3a7a', pants='#2a1a3a', hair='swept', hair_color='#141010', cape='#3a1a5a'),
    'sylvie':      dict(shirt='#1f4a2a', pants='#1a1a1e', hair='long', hair_color='#e8d08a', cape='#1a3a24'),
    'peggy':       dict(shirt='#1a2a5a', pants='#1a2a5a', hair='long', hair_color='#5a3a20', belt='#1a1a2a'),
    'steve_old':   dict(shirt='#6a4a2e', pants='#3a3a40', hair='short', hair_color='#d8d8dc', goatee=True),
    'victor_kid':  dict(shirt='#1f4a2a', pants='#2a2c31', hair='swept', hair_color='#1a1410', kid=True, scale=0.66),
    'cassandra':   dict(shirt='#1a1a1e', pants='#1a1a1e', hair=None, belt='#5a1a5a'),
    'civ_a':       dict(shirt='#c2502a', pants='#2a3a5a', hair='short', hair_color='#2a1d17'),
    'civ_b':       dict(shirt='#3a8a5a', pants='#3a3a3a', hair='long', hair_color='#7a4a1a'),
    'civ_c':       dict(shirt='#d8c23a', pants='#4a3a2a', hair='swept', hair_color='#111111'),
    'civ_d':       dict(shirt='#6a3aa8', pants='#2a2a2a', hair='short', hair_color='#c9a05a'),
    'tva':         dict(shirt='#5a4a3a', pants='#4a3a2a', hair='short', hair_color='#2a1d17', tie='#c2702a'),
    'kid':         dict(shirt='#3aa87a', pants='#2a3a5a', hair='short', hair_color='#2a1d17', kid=True, scale=0.62),
}


def make(who, loc=(0, 0, 0), rot_z=0, face='neutral', face_b=None, name=None):
    c = CHARS[who]
    sp = c.get('special')
    if sp == 'doom':
        return b.doom(loc, rot_z)
    if sp == 'strange':
        return b.strange(loc, rot_z, face=face, face_b=face_b)
    if sp == 'clea':
        return b.clea(loc, rot_z, face=face, face_b=face_b)
    if sp == 'sentinel':
        return b.sentinel(loc, rot_z)
    style = c.get('face_style', 'kid' if c.get('kid') else ('goatee' if c.get('goatee') else ''))
    fa = None if style is None else (face + ('_' + style if style else ''))
    fb = None if (style is None or not face_b) else (face_b + ('_' + style if style else ''))
    p = b.Person(name or who, loc, rot_z, shirt=c.get('shirt', '#444444'), pants=c.get('pants', '#222222'),
                 skin=c.get('skin', b.SKIN), hair=c.get('hair'), hair_color=c.get('hair_color', '#2a1d17'),
                 face=fa, face_b=fb, scale=c.get('scale', 1.0), kid=c.get('kid', False))
    p.who = who
    if c.get('cape'):
        p.cape(c['cape'], length=4.0, collar=who in ('magneto', 'loki'), wave=0.12)
    if c.get('belt'):
        p.belt(c['belt'])
    if c.get('sash'):
        p.sash(c['sash'])
    for k, fn in EXTRAS.items():
        if c.get(k):
            fn(p, c)
    return p


# ------------------------------------------------------------------ accessories
def _head_z(p):
    return p.hs * 0.5 + 0.05


def horns(p, c):
    gold = mat('loki_gold', '#d6a432', 0.25, 1.0)
    z = _head_z(p)
    box(p.name + '_band', (p.hs * 1.1, p.hs * 1.1, 0.2), (0, 0, z + p.hs * 0.32), gold, 0.04, p.neck)
    for sx in (-1, 1):
        box(p.name + f'_horn{sx}a', (0.18, 0.18, 0.9), (sx * 0.38, -0.3, z + 0.95), gold, 0.05, p.neck, rad(-25, sx * -12, 0))
        box(p.name + f'_horn{sx}b', (0.14, 0.14, 0.8), (sx * 0.48, -0.05, z + 1.6), gold, 0.05, p.neck, rad(30, sx * -15, 0))


def four(p, c):
    disc = mat('ff_white', '#f2f2f2', 0.4)
    box(p.name + '_ff', (0.55, 0.06, 0.55), (0, -0.53, 1.35), disc, 0.03, p.chest)
    box(p.name + '_ff4', (0.12, 0.08, 0.36), (0, -0.56, 1.35), mat('ff_blue', '#1a3a9a', 0.4), 0, p.chest)


def rock(p, c):
    m = mat('rock_dark', '#a8541a', 0.9)
    for i, (x, z) in enumerate(((-0.5, 1.5), (0.4, 0.8), (-0.2, 0.4), (0.6, 1.7))):
        box(p.name + f'_rk{i}', (0.5, 0.08, 0.35), (x, -0.53, z), m, 0.05, p.chest, rad(0, i * 20, 0))
    fm, p.face_mix = b.face_mat(p.name + '_rface', 'stern')
    b.plane(p.name + '_rface', p.hs * 0.9, p.hs * 0.9, (0, -p.hs / 2 - 0.012, _head_z(p) + 0.02), fm, rad(90, 0, 0), p.neck)


def metal(p, c):
    for o in p.root.children_recursive:
        if o.type == 'MESH' and o.data.materials and 'face' not in o.name:
            o.data.materials.clear()
            o.data.materials.append(mat('silver', '#d8dee6', 0.12, 1.0))
    board = box(p.name + '_board', (1.6, 4.2, 0.18), (0, 0, -0.1), mat('board', '#e8eef6', 0.08, 1.0), 0.3, p.root)
    fm, p.face_mix = b.face_mat(p.name + '_sface', 'stern')
    b.plane(p.name + '_sface', p.hs * 0.9, p.hs * 0.9, (0, -p.hs / 2 - 0.012, _head_z(p) + 0.02), fm, rad(90, 0, 0), p.neck)


def tie(p, c):
    box(p.name + '_tie', (0.28, 0.06, 1.1), (0, -0.54, 1.25), mat(p.name + '_tie', c['tie'], 0.5), 0.02, p.chest)


def star(p, c):
    m, _ = glow(p.name + '_star', '#ffffff', 1.5)
    box(p.name + '_star', (0.5, 0.06, 0.5), (0, -0.54, 1.4), m, 0.0, p.chest, rad(0, 45, 0))
    box(p.name + '_stripe', (2.04, 1.04, 0.3), (0, 0, 0.75), mat('cap_red', '#b8212b', 0.4), 0.03, p.chest)


def shield(p, c):
    arm = p.arms[0]
    for i, (r, col) in enumerate(((1.15, '#b8212b'), (0.9, '#e8e8ee'), (0.65, '#b8212b'), (0.42, '#2a4c9c'))):
        cyl(p.name + f'_sh{i}', r, 0.12 + i * 0.02, (-0.62 - i * 0.012, 0, -1.2), mat('shield' + col, col, 0.25, 0.6), rad(0, 90, 0), 32, arm)
    m, _ = glow('shield_star', '#ffffff', 1.0)
    box(p.name + '_shstar', (0.06, 0.4, 0.4), (-0.72, 0, -1.2), m, 0, arm, rad(45, 0, 0))


def wings(p, c):
    m = mat('wing', '#c8ccd6', 0.2, 0.9)
    for sx in (-1, 1):
        box(p.name + f'_wing{sx}', (2.4, 0.12, 0.8), (sx * 1.6, 0.6, 1.5), m, 0.04, p.chest, rad(0, sx * 25, 0))


def metal_arm(p, c):
    for o in p.arms[0].children:
        if o.type == 'MESH':
            o.data.materials.clear()
            o.data.materials.append(mat('vibranium', '#3a3c42', 0.2, 1.0))


def hammer(p, c):
    arm = p.arms[1]
    cyl(p.name + '_handle', 0.12, 1.4, (0, -0.2, -2.1), mat('leather', '#4a2e1a', 0.7), (0, 0, 0), 12, arm)
    box(p.name + '_hhead', (0.9, 0.55, 0.55), (0, -0.2, -2.9), mat('steel', '#8a9098', 0.25, 1.0), 0.05, arm)


def panther(p, c):
    z = _head_z(p)
    silver = mat('panther_silver', '#b8bcc8', 0.2, 1.0)
    m, _ = glow('panther_eyes', '#e8e8ff', 4)
    for sx in (-1, 1):
        box(p.name + f'_eye{sx}', (0.32, 0.05, 0.1), (sx * 0.27, -p.hs / 2 - 0.01, z + 0.1), m, 0, p.neck, rad(0, sx * -10, 0))
        box(p.name + f'_ear{sx}', (0.2, 0.2, 0.3), (sx * 0.45, 0, z + p.hs * 0.55), p.head.data.materials[0], 0.05, p.neck)
    for i in range(7):
        a = math.radians(-60 + i * 20)
        box(p.name + f'_neck{i}', (0.14, 0.14, 0.14), (math.sin(a) * 0.9, -0.5 * math.cos(a), 2.0), silver, 0.02, p.chest)
    m2, _ = glow('panther_purple', '#9a5aff', 2.0)
    box(p.name + '_glint', (0.08, 0.06, 1.4), (0.5, -0.53, 1.0), m2, 0, p.chest)


def ankle_wings(p, c):
    m = mat('namor_wing', '#e8e8ee', 0.4)
    for leg in p.legs:
        for sx in (-1, 1):
            box(p.name + f'_aw{leg.name}{sx}', (0.5, 0.08, 0.25), (sx * 0.6, 0, -1.7), m, 0.02, leg, rad(0, sx * 30, 0))


def antman(p, c):
    z = _head_z(p)
    silver = mat('ant_silver', '#9aa0a8', 0.25, 1.0)
    p.head.data.materials.clear()
    p.head.data.materials.append(mat('ant_red', '#a3191d', 0.35, 0.3))
    m, _ = glow('ant_eyes', '#ff6a3a', 4)
    for sx in (-1, 1):
        ball(p.name + f'_eye{sx}', 0.24, (sx * 0.3, -p.hs / 2 - 0.05, z + 0.1), m, 2, True, p.neck)
        box(p.name + f'_ant{sx}', (0.06, 0.06, 0.7), (sx * 0.3, 0, z + p.hs * 0.75), silver, 0, p.neck, rad(0, sx * 15, 0))
    box(p.name + '_mouth', (0.6, 0.08, 0.3), (0, -p.hs / 2 - 0.03, z - 0.32), silver, 0.04, p.neck)


def deadpool(p, c):
    z = _head_z(p)
    blk = mat('dp_black', '#111111', 0.5)
    wht = mat('dp_white', '#f2f2f2', 0.4)
    for sx in (-1, 1):
        box(p.name + f'_patch{sx}', (0.5, 0.04, 0.55), (sx * 0.28, -p.hs / 2 - 0.01, z + 0.08), blk, 0.08, p.neck)
        box(p.name + f'_eye{sx}', (0.22, 0.05, 0.12), (sx * 0.28, -p.hs / 2 - 0.03, z + 0.1), wht, 0.03, p.neck, rad(0, sx * -15, 0))
    for sx in (-1, 1):
        cyl(p.name + f'_katana{sx}', 0.06, 3.0, (sx * 0.5, 0.6, 2.0), mat('katana', '#c8ccd6', 0.15, 1.0), rad(0, sx * 20, 0), 8, p.chest)


def wolvie(p, c):
    z = _head_z(p)
    yel = mat('wolv_yellow', '#e8c22a', 0.4)
    blk = mat('wolv_black', '#1a1a1e', 0.4)
    box(p.name + '_cowl', (p.hs * 1.06, p.hs * 1.06, p.hs * 0.5), (0, 0.02, z + p.hs * 0.27), yel, 0.08, p.neck)
    for sx in (-1, 1):
        box(p.name + f'_fin{sx}', (0.2, 0.5, 0.9), (sx * 0.55, 0.0, z + p.hs * 0.7), blk, 0.04, p.neck, rad(0, sx * -25, 0))


def claws(p, c):
    m = mat('adamantium', '#d8dee6', 0.1, 1.0)
    for arm in p.arms:
        for i in (-1, 0, 1):
            box(p.name + f'_claw{arm.name}{i}', (0.06, 0.06, 1.2), (i * 0.22, -0.25, -2.5), m, 0, arm)


def sitting(p, c):
    """Professor X: seated in a wheelchair."""
    p.hips.location.z -= 0.9
    for leg in p.legs:
        leg.rotation_euler = rad(-80, 0, 0)
    blk = mat('chair', '#1a1a1e', 0.3, 0.6)
    box(p.name + '_seat', (2.4, 2.2, 0.3), (0, 0.2, 1.0), blk, 0.05, p.root)
    box(p.name + '_back', (2.4, 0.25, 2.2), (0, 1.25, 2.1), blk, 0.05, p.root)
    for sx in (-1, 1):
        cyl(p.name + f'_wheel{sx}', 1.1, 0.15, (sx * 1.35, 0.5, 1.1), mat('tyre', '#111111', 0.6), rad(0, 90, 0), 24, p.root)


def magneto(p, c):
    z = _head_z(p)
    red = mat('mag_red', '#8a1a2a', 0.3, 0.4)
    box(p.name + '_helm', (p.hs * 1.12, p.hs * 1.12, p.hs * 0.55), (0, 0.04, z + p.hs * 0.3), red, 0.1, p.neck)
    for sx in (-1, 1):
        box(p.name + f'_cheek{sx}', (0.16, p.hs * 0.9, p.hs * 0.8), (sx * p.hs * 0.58, 0.05, z - 0.05), red, 0.04, p.neck)
        box(p.name + f'_fin{sx}', (0.12, 0.6, 0.6), (sx * p.hs * 0.62, 0, z + 0.55), red, 0.03, p.neck, rad(30, 0, 0))


def visor(p, c):
    m, _ = glow('cyc_visor', '#ff2a3a', 12)
    z = _head_z(p)
    box(p.name + '_visor', (p.hs * 1.08, 0.12, 0.26), (0, -p.hs / 2 - 0.04, z + 0.1), m, 0.03, p.neck)
    box(p.name + '_vband', (p.hs * 1.1, p.hs * 1.1, 0.2), (0, 0.02, z + 0.1), mat('cyc_band', '#e8c22a', 0.3, 0.5), 0.03, p.neck)


def tail(p, c):
    cyl(p.name + '_tail', 0.1, 3.0, (0, 1.4, 0.4), mat('nc_tail', '#1a2a6a', 0.5), rad(70, 0, 0), 8, p.chest)


def coat(p, c):
    box(p.name + '_coat', (2.2, 1.2, 3.4), (0, 0.05, 0.3), mat('trench', c['coat'], 0.7), 0.06, p.chest)


def scar(p, c):
    m = mat('scar', '#a84a3a', 0.6)
    box(p.name + '_scar', (0.08, 0.04, 0.6), (0.3, -p.hs / 2 - 0.03, _head_z(p) + 0.05), m, 0, p.neck, rad(0, 20, 0))


EXTRAS = dict(horns=horns, four=four, rock=rock, metal=metal, tie=tie, star=star, shield=shield, wings=wings, metal_arm=metal_arm,
              hammer=hammer, panther=panther, ankle_wings=ankle_wings, antman=antman, deadpool=deadpool, wolvie=wolvie, claws=claws,
              sitting=sitting, magneto=magneto, visor=visor, tail=tail, coat=coat, scar=scar)


def galactus_extras(p):
    pur = mat('gal_purple', '#5a2a8a', 0.35, 0.4)
    z = _head_z(p)
    box(p.name + '_helm', (p.hs * 1.15, p.hs * 1.15, p.hs * 0.6), (0, 0.02, z + p.hs * 0.3), pur, 0.08, p.neck)
    for sx in (-1, 1):
        box(p.name + f'_prong{sx}', (0.3, 0.3, 1.6), (sx * 0.9, 0, z + 0.4), pur, 0.05, p.neck, rad(0, sx * -35, 0))
    m, _ = glow('gal_eyes', '#9ae8ff', 20)
    for sx in (-1, 1):
        box(p.name + f'_geye{sx}', (0.3, 0.05, 0.12), (sx * 0.28, -p.hs / 2 - 0.02, z + 0.08), m, 0, p.neck)
    box(p.name + '_gface', (p.hs * 0.9, 0.04, p.hs * 0.45), (0, -p.hs / 2 - 0.005, z - 0.15), mat('gal_face', '#7a8088', 0.4, 0.8), 0.02, p.neck)
