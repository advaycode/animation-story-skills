"""Code layer, step 1: draw the 2D faces that go on the cube heads (runs in the normal venv, needs Pillow).

    python kit/faces.py            -> kit/tex/face_<name>.png (512x512, transparent)

The look copies the saved 'lightsaber' reel: small black rounded eyes with a white glint, thick short brows,
a simple mouth line. Expressions are only brows + mouth, so they read at phone size.
"""
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent / 'tex'
S = 512
INK = (24, 20, 22, 255)


def eyes(d, y=250, gap=95, w=46, h=62, look=(0, 0)):
    for sx in (-1, 1):
        cx = S // 2 + sx * gap + look[0]
        cy = y + look[1]
        d.rounded_rectangle([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], radius=w // 2, fill=INK)
        d.ellipse([cx - 6, cy - h // 2 + 10, cx + 10, cy - h // 2 + 26], fill=(255, 255, 255, 255))


def brows(d, tilt=0, y=175, gap=95, color=INK, thick=20, lift=0):
    """tilt > 0: angry (inner ends down). tilt < 0: worried (inner ends up)."""
    for sx in (-1, 1):
        cx = S // 2 + sx * gap
        inner, outer = cx - sx * 42, cx + sx * 42
        d.line([(inner, y + tilt - lift), (outer, y - tilt - lift)], fill=color, width=thick)


def mouth(d, kind='flat', y=380, w=70):
    c = S // 2
    if kind == 'flat':
        d.line([(c - w // 2, y), (c + w // 2, y)], fill=INK, width=14)
    elif kind == 'smile':
        d.arc([c - w, y - 60, c + w, y + 20], 20, 160, fill=INK, width=14)
    elif kind == 'frown':
        d.arc([c - w, y, c + w, y + 70], 200, 340, fill=INK, width=14)
    elif kind == 'open':
        d.rounded_rectangle([c - 34, y - 22, c + 34, y + 34], radius=26, fill=INK)
        d.rectangle([c - 22, y - 16, c + 22, y - 6], fill=(240, 240, 240, 255))
    elif kind == 'o':
        d.ellipse([c - 22, y - 18, c + 22, y + 30], fill=INK)
    elif kind == 'smirk':
        d.arc([c - w, y - 50, c + w // 2, y + 20], 30, 120, fill=INK, width=13)


def goatee(d):
    """Strange: thin moustache over the mouth, pointed beard under it, grey temples."""
    c = S // 2
    hair = (46, 36, 32, 255)
    d.rounded_rectangle([c - 70, 338, c + 70, 352], radius=6, fill=hair)
    d.polygon([(c - 26, 432), (c + 26, 432), (c + 16, 462), (c, 486), (c - 16, 462)], fill=hair)
    d.polygon([(c - 120, 335), (c - 80, 345), (c - 70, 370), (c - 115, 360)], fill=(110, 110, 112, 255))
    d.polygon([(c + 120, 335), (c + 80, 345), (c + 70, 370), (c + 115, 360)], fill=(110, 110, 112, 255))


def freckles(d):
    for x, y in [(150, 320), (175, 335), (160, 345), (350, 320), (335, 335), (360, 345)]:
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(190, 110, 80, 255))


FACES = {
    'neutral': dict(tilt=0, mouth='flat'),
    'angry': dict(tilt=22, mouth='frown'),
    'shout': dict(tilt=26, mouth='open'),
    'worried': dict(tilt=-22, mouth='frown', lift=10),
    'shock': dict(tilt=-18, mouth='o', lift=18),
    'smirk': dict(tilt=8, mouth='smirk'),
    'smile': dict(tilt=-4, mouth='smile'),
    'stern': dict(tilt=14, mouth='flat'),
}


def make(name, tilt, mouth_kind, lift=0, extra=None, look=(0, 0), brow=INK):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    eyes(d, look=look)
    brows(d, tilt=tilt, lift=lift, color=brow)
    if extra == 'goatee':
        goatee(d)
        mouth(d, mouth_kind, y=372, w=56)
    else:
        mouth(d, mouth_kind)
    if extra == 'freckles':
        freckles(d)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(OUT / f'face_{name}.png')


def bubbles():
    """Comic thought bubbles for the argue shot: an anger vein and a '!?'."""
    for kind in ('anger', 'excl'):
        im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([40, 40, 472, 400], fill=(255, 255, 255, 255), outline=INK, width=14)
        d.polygon([(200, 380), (260, 380), (170, 480)], fill=(255, 255, 255, 255), outline=INK)
        d.line([(200, 392), (170, 480), (262, 392)], fill=INK, width=12)
        if kind == 'anger':
            red = (220, 40, 40, 255)
            for ang in range(4):
                cx, cy = 256, 220
                pts = {0: [(cx - 20, cy - 20), (cx - 20, cy - 90), (cx - 60, cy - 60)],
                       1: [(cx + 20, cy - 20), (cx + 90, cy - 20), (cx + 60, cy - 60)],
                       2: [(cx + 20, cy + 20), (cx + 20, cy + 90), (cx + 60, cy + 60)],
                       3: [(cx - 20, cy + 20), (cx - 90, cy + 20), (cx - 60, cy + 60)]}[ang]
                d.line(pts, fill=red, width=26, joint='curve')
        else:
            try:
                from PIL import ImageFont
                f = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 230)
            except Exception:
                f = None
            d.text((256, 225), '!?', fill=INK, font=f, anchor='mm')
        im.save(OUT / f'bubble_{kind}.png')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for k, v in FACES.items():
        make(k, v['tilt'], v['mouth'], v.get('lift', 0))
        make(k + '_goatee', v['tilt'], v['mouth'], v.get('lift', 0), extra='goatee', brow=(40, 34, 30, 255))
        make(k + '_kid', v['tilt'], v['mouth'], v.get('lift', 0), extra='freckles', brow=(150, 70, 30, 255))
        make(k + '_up', v['tilt'], v['mouth'], v.get('lift', 0), look=(0, -14))
    bubbles()
    print('faces ->', OUT)


if __name__ == '__main__':
    main()
