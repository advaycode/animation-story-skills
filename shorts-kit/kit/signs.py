"""Writes the text textures for in-world signs and scoreboards used by town.py (Blender has no Pillow).

    python kit/signs.py shorts/T01_x      (RUN_SHORT step 1 runs it for every Short; no signs = no-op)
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
TEX = Path(__file__).resolve().parent / 'tex' / 'signs'
F = 'C:/Windows/Fonts/'


def key(s):
    return '|'.join(str(s.get(k, '')) for k in ('text', 'bg', 'fg', 'title', 'left', 'right', 'a', 'b'))


def path(s, kind):
    import hashlib
    return TEX / f"{kind}_{hashlib.md5((kind + '|' + key(s)).encode()).hexdigest()[:12]}.png"


def fit(d, txt, fname, maxw, size):
    f = ImageFont.truetype(F + fname, size)
    while d.textlength(txt, font=f) > maxw and size > 20:
        size -= 4
        f = ImageFont.truetype(F + fname, size)
    return f


def sign_png(s):
    w, h = s.get('w', 8), s.get('h', 2.6)
    W, H = 1024, max(200, int(1024 * h / w))
    im = Image.new('RGB', (W, H), s.get('bg', '#ffd23a'))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, W - 13, H - 13], outline=s.get('fg', '#1a1a1a'), width=14)
    lines = str(s['text']).split('|')
    lh = (H - 60) / len(lines)
    for i, ln in enumerate(lines):
        f = fit(d, ln, 'ariblk.ttf', W - 90, int(lh * 0.78))
        d.text((W / 2, 30 + lh * (i + 0.5)), ln, font=f, fill=s.get('fg', '#1a1a1a'), anchor='mm')
    return im


def board_png(s):
    W, H = 1100, 605
    im = Image.new('RGB', (W, H), '#121216')
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 11, H - 11], outline='#f4f4f4', width=10)
    if s.get('title'):
        d.text((W / 2, 80), str(s['title']), font=fit(d, str(s['title']), 'ariblk.ttf', W - 80, 64), fill='#f4f4f4', anchor='mm')
    for sx, nm, val in ((-1, s.get('left', 'HOME'), s.get('a', 0)), (1, s.get('right', 'GUEST'), s.get('b', 0))):
        cx = W / 2 + sx * W / 4
        d.text((cx, 190), str(nm), font=fit(d, str(nm), 'ariblk.ttf', W / 2 - 60, 60), fill='#f4f4f4', anchor='mm')
        d.text((cx, 390), str(val), font=ImageFont.truetype(F + 'impact.ttf', 230), fill='#ffd23a', anchor='mm')
    return im


def main(short):
    story = json.loads((Path(short) / 'story.json').read_text(encoding='utf-8-sig'))
    TEX.mkdir(parents=True, exist_ok=True)
    n = 0
    for sh in story['shots']:
        st = sh.get('stage') or {}
        for s in st.get('signs', []):
            p = path(s, 'sign')
            if not p.exists():
                sign_png(s).save(p)
                n += 1
        if st.get('board'):
            p = path(st['board'], 'board')
            if not p.exists():
                board_png(st['board']).save(p)
                n += 1
    print('signs written:', n)


if __name__ == '__main__':
    main(sys.argv[1])
