"""Per-look finishing for the v2 Shorts: post filter, captions, name tags, the on-screen hook title, cards.

The film JSON's look_style says which: post (none|film|facet|anime|comic|pixel), captions (pop|group|box), tag and
hookbox colours. A film without look_style (v1) is finished exactly as before by stitch.py's own code.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps

_RNG = np.random.default_rng(3)
_GRAIN = None
_VIG = {}


def _vignette(h, w, k):
    key = (h, w, k)
    if key not in _VIG:
        yy, xx = np.mgrid[0:h, 0:w]
        r = np.hypot((xx - w / 2) / (w / 2), (yy - h / 2) / (h / 2))
        _VIG[key] = (1 - k * np.clip(r - 0.55, 0, 1))[..., None].astype(np.float32)
    return _VIG[key]


def post(im, kind, fi=0):
    if not kind or kind == 'none':
        return im
    if kind == 'pixel':
        w, h = im.size
        small = im.resize((w // 5, h // 5), Image.BOX)
        small = ImageOps.posterize(small, 4)
        return small.resize((w, h), Image.NEAREST)
    a = np.asarray(im, np.float32) / 255
    if kind == 'film':
        lum = a.mean(axis=2, keepdims=True)
        a = a + (0.5 - lum) * np.array([-0.02, 0.0, 0.03]) * 2 + (lum - 0.5) * np.array([0.04, 0.01, -0.03])
        a = np.clip((a - 0.5) * 1.08 + 0.5, 0, 1) * _vignette(a.shape[0], a.shape[1], 0.35)
        g = _RNG.normal(0, 0.018, a.shape[:2])[..., None]
        a = a + g
    elif kind == 'brick':                                            # stop-motion table-top: rich plastic colour, a soft
        lum = a.mean(axis=2, keepdims=True)                          # vignette, and a lamp that is never quite steady
        a = lum + (a - lum) * 1.12
        a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1) * _vignette(a.shape[0], a.shape[1], 0.25)
        flick = ((int(fi) * 2654435761) % 1000) / 1000.0             # the same for both frames of a pose (fi = the pose)
        a = a * (1.0 + 0.024 * (flick - 0.5))                        # +-1.2% exposure, pose to pose
    elif kind == 'facet':
        lum = a.mean(axis=2, keepdims=True)
        a = lum + (a - lum) * 1.1
        a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1)
        im2 = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2, 60, 2))
        return im2
    elif kind == 'anime':
        lum = a.mean(axis=2, keepdims=True)
        a = lum + (a - lum) * 1.15
        a = np.clip((a - 0.5) * 1.05 + 0.52, 0, 1)
    elif kind == 'comic':
        q = np.round(a * 5) / 5                                      # flat colour bands
        g = np.asarray(im.convert('L').filter(ImageFilter.FIND_EDGES), np.float32) / 255
        ink = (g > 0.16)[..., None]
        h, w = a.shape[:2]
        yy, xx = np.mgrid[0:h, 0:w]
        cell = 9
        dots = (np.hypot((xx % cell) - cell / 2, (yy % cell) - cell / 2) < cell * 0.32)[..., None]
        lum = a.mean(axis=2, keepdims=True)
        shade = (lum < 0.42) & dots
        q = np.where(shade, q * 0.55, q)
        q = q * np.array([1.0, 0.98, 0.92]) + np.array([0.0, 0.0, 0.0])
        a = np.where(ink, 0.05, q)
        out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(out)
        m = max(10, w // 60)
        d.rectangle([0, 0, w - 1, h - 1], outline=(250, 246, 235), width=m)   # panel gutter
        d.rectangle([m, m, w - 1 - m, h - 1 - m], outline=(0, 0, 0), width=max(3, m // 3))
        return out
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def _wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def pill(d, xy, text, f, bg, fg, pad, anchor='l'):
    x, y = xy
    tw = d.textlength(text, font=f)
    if anchor == 'r':
        x -= tw + 2 * pad
    elif anchor == 'c':
        x -= (tw + 2 * pad) / 2
    d.rounded_rectangle([x, y, x + tw + 2 * pad, y + f.size + 1.4 * pad], radius=pad * 0.8, fill=tuple(bg))
    d.text((x + pad, y + 0.55 * pad), text, font=f, fill=tuple(fg))
    return x + tw + 2 * pad


def hook_title(im, text, style, fi, font, scale, fps=24):
    """The hook in words, top third, from frame 0 for 3 s (pops in over 3 frames)."""
    if not text or fi >= 3 * fps:
        return im
    d = ImageDraw.Draw(im)
    W, H = im.size
    k = min(1.0, 0.7 + 0.1 * fi)
    f = font(int(92 * scale * k))
    lines = _wrap(d, text, f, W * 0.84)
    lh = int(f.size * 1.18)
    pad = int(26 * scale)
    y = int(H * 0.16)
    bw = max(d.textlength(l, font=f) for l in lines) + 2 * pad
    d.rounded_rectangle([(W - bw) / 2, y - pad, (W + bw) / 2, y + lh * len(lines) + pad * 0.6], radius=int(18 * scale),
                        fill=tuple(style['bg']))
    for ln in lines:
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=tuple(style['fg']))
        y += lh
    return im


def name_tag(im, s, k, style, font, scale, fps=24):
    """'NAME|identifier' lower left for the shot's first 2.5 s; 'THEORY' as a red stamp top right for the whole shot."""
    tag = s.get('tag') or ''
    if not tag:
        return im
    d = ImageDraw.Draw(im)
    W, H = im.size
    if tag.strip().upper() == 'THEORY':
        pill(d, (W - int(40 * scale), int(H * 0.30)), 'THEORY', font(int(54 * scale)), (220, 30, 30), (255, 255, 255),
             int(16 * scale), anchor='r')
        return im
    if k < 3 or k > int(2.8 * fps):
        return im
    name, _, sub = tag.partition('|')
    x0, y0 = int(48 * scale), int(H * 0.585)
    slide = max(0, 6 - k) * int(30 * scale)
    pill(d, (x0 - slide, y0), name.strip(), font(int(58 * scale)), style['bg'], style['fg'], int(16 * scale))
    if sub.strip():
        pill(d, (x0 - slide, y0 + int(88 * scale)), sub.strip(), font(int(38 * scale), 700), (0, 0, 0), (255, 255, 255), int(12 * scale))
    return im


def captions(im, word_times, fi, cap, font, scale):
    """pop: one word; group: 3-word chunk with the spoken word lit; box: comic caption box with the chunk."""
    if not word_times:
        return im
    cur = next((i for i, (w, a, b) in enumerate(word_times) if a <= fi < b), None)
    if cur is None:
        return im
    d = ImageDraw.Draw(im)
    W, H = im.size
    up = (lambda t: t.upper()) if cap.get('upper') else (lambda t: t)
    base = int(H * cap.get('y', 0.73))
    size = int(cap.get('size', 96) * scale)
    col, hi, st = tuple(cap['color']), tuple(cap['hi']), tuple(cap['stroke'])
    mode = cap.get('mode', 'pop')
    if mode == 'pop':
        w, a, b = word_times[cur]
        age = fi - a
        f = font(int(size * (1.15 - 0.05 * min(age, 3))))
        t = up(w)
        d.text(((W - d.textlength(t, font=f)) / 2, base - f.size), t, font=f, fill=hi,
               stroke_width=max(2, int(9 * scale)), stroke_fill=st)
        return im
    n = 3 if mode == 'group' else 6
    c0 = cur - cur % n
    chunk = word_times[c0:c0 + n]
    f = font(size)
    if mode == 'group':
        words = [up(w) for w, _, _ in chunk]
        total = d.textlength(' '.join(words), font=f)
        if total > W * 0.92:                                         # three long words ran off both edges of the frame
            f = font(max(int(size * 0.55), int(size * W * 0.92 / total)))        # ("DOOMSDAY TRAILER, CAPTAIN"): shrink to fit
            total = d.textlength(' '.join(words), font=f)
        x = (W - total) / 2
        for i, w in enumerate(words):
            d.text((x, base - f.size), w, font=f, fill=hi if c0 + i == cur else col,
                   stroke_width=max(2, int(8 * scale)), stroke_fill=st)
            x += d.textlength(w + ' ', font=f)
        return im
    # box: comic narration box, words appear as they are said
    shown = ' '.join(up(w) for w, a, _ in chunk if a <= fi)
    lines = _wrap(d, shown, f, W * 0.74)
    pad = int(20 * scale)
    lh = int(f.size * 1.15)
    bw = max(d.textlength(l, font=f) for l in lines) + 2 * pad
    x0, y0 = (W - bw) / 2, base
    d.rectangle([x0 + 8 * scale, y0 + 8 * scale, x0 + bw + 8 * scale, y0 + lh * len(lines) + 2 * pad + 8 * scale], fill=(0, 0, 0))
    d.rectangle([x0, y0, x0 + bw, y0 + lh * len(lines) + 2 * pad], fill=(255, 236, 140), outline=(0, 0, 0), width=max(3, int(5 * scale)))
    y = y0 + pad
    for ln in lines:
        d.text((x0 + pad, y), ln, font=f, fill=(0, 0, 0))
        y += lh
    return im


def card(im, words_shown, style, font, scale):
    """A card in the look's colours (hookbox bg/fg), words appearing on the voice."""
    W, H = im.size
    im.paste(tuple(style['bg']), [0, 0, W, H])
    d = ImageDraw.Draw(im)
    f = font(int(120 * scale))
    lines = _wrap(d, words_shown.upper(), f, W * 0.82)
    lh = int(f.size * 1.12)
    y = H // 2 - lh * len(lines) // 2
    for ln in lines:
        d.text(((W - d.textlength(ln, font=f)) / 2, y), ln, font=f, fill=tuple(style['fg']))
        y += lh
    return im
