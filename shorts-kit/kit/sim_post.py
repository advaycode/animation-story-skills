"""Finish for the SIM look ("What if..." simulations). Same inputs as post.py (frames + timing.json), different grammar:
a quiet cinematic grade, ONE thin serif caption line with a red key word, a live instrument READOUT (label, value,
sub-line) top-left, time-jump stamps (+1 DAY), big stat cards, an opening place line, and the black end card that
asks the audience for the next "what if" (the series engine).

    python kit/sim_post.py shorts/W01_oxygen            -> work/video.mp4
    python kit/sim_post.py shorts/W01_oxygen --preview 24

story.json keys used:
  "hud": {"type": "readout" | "countdown" | "none", "label": "OXYGEN LEFT", "fmt": "{:.0f}%", "sub": "AND FALLING"}
         countdown: the per-shot value is seconds and ticks down in real time (shows 0:04.377)
  "endcard": {"q": "What if oxygen vanished for 5 seconds?", "accent": "oxygen", "ask": "What should we try next?"}
shot keys: "hud" (value), "hud_sub", "stamp" ("+1 DAY"), "place" ("Noon. Central Park, New York."), "stat" ("72%|OF X"),
           "endcard": true, "flash": "white", "accent" (handled by timing.json words)
"""
import argparse
import json
import math
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument('short')
ap.add_argument('--preview', type=int, default=0)
a = ap.parse_args()
short = Path(a.short).resolve()
story = json.loads((short / 'story.json').read_text(encoding='utf-8'))
T = json.loads((short / 'work' / 'timing.json').read_text(encoding='utf-8'))
FPS = T['fps']
W, H = story['size']
FR = short / 'work' / 'frames'
F = 'C:/Windows/Fonts/'
ACC = (246, 88, 68)          # a touch brighter than before so the key word still reads on grey fog
WHITE = (246, 244, 240)


def font(name, size):
    return ImageFont.truetype(F + name, size)


SERIF_I = 'georgiai.ttf'
SERIF = 'georgia.ttf'
SANS = 'seguisb.ttf'
shots = {s['id']: s for s in story['shots']}
order = T['shots']
HUD = dict(type='readout', label='', fmt='{:.0f}', sub='')
HUD.update(story.get('hud', {}))
END = story.get('endcard', {})


def shot_at(fi):
    acc = 0
    for s in order:
        if fi < acc + s['frames']:
            return s, fi - acc
        acc += s['frames']
    return order[-1], order[-1]['frames'] - 1


# ------------------------------------------------------------------ grade
_rng = np.random.default_rng(3)
GRAIN = [(_rng.standard_normal((H // 2, W // 2)) * 5).astype(np.float32) for _ in range(6)]


def grade(img, fi):
    f = img.astype(np.float32) / 255.0
    lum = f.max(axis=2, keepdims=True)
    bright = np.clip(f * np.clip((lum - 0.75) / 0.25, 0, 1), 0, 1)
    small = cv2.resize(bright, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    bloom = cv2.resize(cv2.GaussianBlur(small, (0, 0), 5), (W, H))
    f = f + bloom * 0.35
    g = f.mean(axis=2, keepdims=True)
    f = g + (f - g) * 0.86                                     # a little desaturated: calm, documentary
    shadow = np.clip(1 - g * 2.2, 0, 1)
    f = f + shadow * np.array([0.018, 0.010, -0.004], np.float32)   # cool teal shadows (BGR)
    f = 0.5 + (f - 0.5) * 1.04
    yy, xx = np.ogrid[:H, :W]
    v = 1 - 0.32 * (((xx - W / 2) / (W * 0.72)) ** 2 + ((yy - H / 2) / (H * 0.68)) ** 2)
    f = f * v[..., None]
    out = np.clip(f * 255, 0, 255)
    out += cv2.resize(GRAIN[fi % 6], (W, H))[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ text helpers
def spaced(d, xy, txt, fnt, fill, track=6, anchor='l'):
    """Letter-spaced small caps line (the readout labels)."""
    x, y = xy
    total = sum(d.textlength(c, font=fnt) + track for c in txt) - track
    if anchor == 'm':
        x -= total / 2
    elif anchor == 'r':
        x -= total
    for c in txt:
        d.text((x, y), c, font=fnt, fill=fill, anchor='lm')
        x += d.textlength(c, font=fnt) + track


def shadow_text(layer, xy, txt, fnt, fill, anchor='mm', blur=6, alpha=170):
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((xy[0] + 2, xy[1] + 3), txt, font=fnt, fill=(0, 0, 0, alpha), anchor=anchor)
    from PIL import ImageFilter
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    layer.alpha_composite(sh)
    ImageDraw.Draw(layer).text(xy, txt, font=fnt, fill=fill, anchor=anchor)


# ------------------------------------------------------------------ readout
def hud_value(fi):
    s, local = shot_at(fi)
    idx = [o['id'] for o in order].index(s['id'])
    val = lambda k: shots[k].get('hud')
    tgt = val(s['id'])
    prev = None
    for j in range(idx - 1, -1, -1):
        if val(order[j]['id']) is not None:
            prev = val(order[j]['id'])
            break
    if tgt is None:
        return prev
    if HUD['type'] == 'countdown':                       # tick linearly from this shot's value to the next shot's value
        nxt = None
        for o in order[idx + 1:]:
            if val(o['id']) is not None:
                nxt = val(o['id'])
                break
        if nxt is None:
            return max(0.0, tgt - local / FPS)
        return max(0.0, tgt + (nxt - tgt) * local / max(1, s['frames']))
    if prev is None:
        return tgt
    u = min(1, local / (FPS * 1.2))
    u = 1 - (1 - u) ** 3
    return prev + (tgt - prev) * u


def fmt_val(v):
    if HUD['type'] == 'countdown':                       # real clock format: 1:02:05 / 18:54.2 / 0:04.377
        if v >= 3600:
            return '%d:%02d:%02d' % (v // 3600, (v % 3600) // 60, v % 60)
        if v >= 60:
            return '%d:%04.1f' % (v // 60, v % 60)
        return '0:%06.3f' % v
    try:
        return HUD['fmt'].format(v)
    except Exception:
        return str(v)


def draw_readout(layer, fi, alpha=1.0):
    if HUD['type'] == 'none':
        return
    v = hud_value(fi)
    if v is None:
        return
    s, _ = shot_at(fi)
    d = ImageDraw.Draw(layer)
    x, y = 84, 250
    a = int(255 * alpha)
    spaced(d, (x, y), HUD.get('label', '').upper(), font(SANS, 24), (236, 234, 230, int(a * 0.85)), 5)
    shadow_text(layer, (x - 2, y + 58), fmt_val(v), font(SERIF, 76), WHITE + (a,), anchor='lm', blur=8, alpha=int(140 * alpha))
    sub = shots[s['id']].get('hud_sub', HUD.get('sub', ''))
    if sub:
        spaced(d, (x, y + 118), sub.upper(), font(SANS, 18), (220, 218, 214, int(a * 0.7)), 4)


# ------------------------------------------------------------------ captions: one serif line, sentence chunks
WORDLESS = story.get('voice', {}).get('engine') == 'none'


def caption_groups():
    if WORDLESS:                       # the top sims: the whole line is on-screen text for the length of its shot
        out = []
        for s in order:
            ws = [w for w in T['words'] if w['shot'] == s['id']]
            if ws and shots[s['id']].get('line') and not shots[s['id']].get('endcard'):
                out.append(dict(words=ws, t0=s['start'] + 0.15, t1=s['start'] + s['sec'] - 0.05))
        return out
    groups, cur = [], []
    for w in T['words']:
        cur.append(w)
        if len(cur) >= 7 or w['w'][-1] in '.,?!;:' or w is T['words'][-1]:
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    out = []
    for i, g in enumerate(groups):
        nxt = groups[i + 1][0]['t0'] if i + 1 < len(groups) else g[-1]['t1'] + 0.8
        out.append(dict(words=g, t0=g[0]['t0'] - 0.08, t1=min(nxt, g[-1]['t1'] + 0.9)))
    return out


GROUPS = caption_groups()


def draw_caption(layer, t, y=1360):
    for g in GROUPS:
        if g['t0'] <= t < g['t1']:
            al = min(1, (t - g['t0']) / 0.18) * min(1, (g['t1'] - t) / 0.15)
            words = [w['w'] for w in g['words']]
            size = 54
            fnt = font(SERIF_I, size)
            d = ImageDraw.Draw(layer)
            total = d.textlength(' '.join(words), font=fnt)
            if WORDLESS and total > W - 150:
                return draw_two_lines(layer, g, t, al, y)
            while total > W - 150 and size > 30:
                size -= 2
                fnt = font(SERIF_I, size)
                total = d.textlength(' '.join(words), font=fnt)
            x = W / 2 - total / 2
            sh = Image.new('RGBA', layer.size, (0, 0, 0, 0))
            sd = ImageDraw.Draw(sh)
            for w in words:
                sd.text((x + 2, y + 3), w, font=fnt, fill=(0, 0, 0, int(190 * al)), anchor='lm')
                x += d.textlength(w + ' ', font=fnt)
            from PIL import ImageFilter
            layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
            x = W / 2 - total / 2
            for w, meta in zip(words, g['words']):
                col = ACC if meta.get('accent') else WHITE
                d.text((x, y), w, font=fnt, fill=col + (int(255 * al),), anchor='lm')
                x += d.textlength(w + ' ', font=fnt)
            return


def draw_two_lines(layer, g, t, al, y):
    fnt = font(SERIF_I, 50)
    d = ImageDraw.Draw(layer)
    ws = g['words']
    best, cut = 1e9, 1
    for k in range(1, len(ws)):
        a = d.textlength(' '.join(w['w'] for w in ws[:k]), font=fnt)
        b = d.textlength(' '.join(w['w'] for w in ws[k:]), font=fnt)
        if max(a, b) < best:
            best, cut = max(a, b), k
    for li, part in enumerate((ws[:cut], ws[cut:])):
        total = d.textlength(' '.join(w['w'] for w in part), font=fnt)
        x = W / 2 - total / 2
        yy = y - 34 + li * 70
        for meta in part:
            shadow_text(layer, (x, yy), meta['w'], fnt, (ACC if meta.get('accent') else WHITE) + (int(255 * al),), anchor='lm', blur=6,
                        alpha=int(170 * al))
            x += d.textlength(meta['w'] + ' ', font=fnt)


# ------------------------------------------------------------------ stamps, place line, stat card, end card
def draw_stamp(layer, txt, age):
    if age > 2.6:
        return
    al = min(1, age / 0.2) * min(1, (2.6 - age) / 0.4)
    d = ImageDraw.Draw(layer)
    spaced(d, (W / 2, 560), txt.upper(), font(SERIF, 64), WHITE + (int(255 * al),), 10, 'm')
    d.line([(W / 2 - 60, 615), (W / 2 + 60, 615)], fill=ACC + (int(230 * al),), width=3)


def draw_place(layer, txt, age):
    if age > 3.2:
        return
    al = min(1, age / 0.4) * min(1, (3.2 - age) / 0.5)
    shadow_text(layer, (W / 2, 1500), txt, font(SERIF_I, 34), (236, 234, 230, int(230 * al)), blur=6, alpha=int(150 * al))


def draw_stat(layer, txt, age):
    big, small = (txt.split('|') + [''])[:2]
    al = min(1, age / 0.25)
    d = ImageDraw.Draw(layer)
    shadow_text(layer, (W / 2, 520), big, font(SERIF, 150), WHITE + (int(255 * al),), blur=10, alpha=int(160 * al))
    spaced(d, (W / 2, 640), small.upper(), font(SANS, 26), (236, 234, 230, int(220 * al)), 5, 'm')


def draw_endcard(layer, age):
    al = min(1, age / 0.35)
    d = ImageDraw.Draw(layer)
    q = END.get('q', story.get('title', ''))
    acc = END.get('accent', '').lower()
    words = q.split()
    lines, cur = [], []
    fnt = font(SERIF, 66)
    for w in words:
        if d.textlength(' '.join(cur + [w]), font=fnt) > W - 220 and cur:
            lines.append(cur)
            cur = []
        cur.append(w)
    lines.append(cur)
    y0 = 800 - (len(lines) - 1) * 44
    for i, ln in enumerate(lines):
        total = d.textlength(' '.join(ln), font=fnt)
        x = W / 2 - total / 2
        for w in ln:
            col = ACC if acc and acc in w.lower() else WHITE
            d.text((x, y0 + i * 88), w, font=fnt, fill=col + (int(255 * al),), anchor='lm')
            x += d.textlength(w + ' ', font=fnt)
    ask = END.get('ask', 'What should we simulate next?')
    al2 = min(1, max(0, age - 0.6) / 0.4)
    shadow_text(layer, (W / 2, y0 + len(lines) * 88 + 60), ask, font(SERIF_I, 38), (220, 218, 214, int(240 * al2)), blur=4, alpha=0)
    spaced(d, (W / 2, y0 + len(lines) * 88 + 130), 'TELL US IN THE COMMENTS', font(SANS, 24), ACC + (int(255 * al2),), 6, 'm')


def draw_hook(layer, age):
    """Frame-1 hook: the title SLAMS in (1.6x -> 1x in 0.15 s) over the biggest image, with the cut's white flash."""
    hs = story.get('hook_sec', 2.2)
    if age >= hs:
        return
    lines = story.get('hook_title', '').split('|')
    if not lines or not lines[0]:
        return
    al = min(1, (hs - age) / 0.3)
    slam = 1 + 0.6 * max(0.0, 1 - age / 0.15)
    d = ImageDraw.Draw(layer)
    y = 700 - (len(lines) - 1) * 70
    for k, ln in enumerate(lines):
        last = k == len(lines) - 1
        size = int((118 if last else 84) * slam)
        f = font('georgiab.ttf', size)
        while d.textlength(ln, font=f) > W - 110 and size > 40:
            size -= 4
            f = font('georgiab.ttf', size)
        shadow_text(layer, (W / 2, y + k * 150), ln, f, (ACC if last else WHITE) + (int(255 * al),), blur=12, alpha=int(200 * al))


def draw_part(d):
    if not story.get('part'):
        return
    # right-aligned on the readout's label row, so it can never run into the readout or off the edge
    spaced(d, (W - 84, 250), ('%s  %d/%d' % (story.get('series', ''), story['part'], story.get('parts', 10))).upper(),
           font(SANS, 20), (236, 234, 230, 190), 4, 'r')


def scrim(img, y0, y1, target=0.30, fade_up=90, fade_down=140, strength=0.65):
    """Soft, adaptive darkening behind overlays: none on dark shots, more on bright fog/sky, no visible box."""
    lum = float(img[max(y0, 200):y1].mean()) / 255.0
    k = strength * max(0.0, min(1.0, (lum - target) / (1 - target)))
    if k <= 0.01:
        return img
    prof = np.zeros(H, np.float32)
    a, b = max(0, y0 - fade_up), min(H, y1 + fade_down)
    prof[y0:y1] = 1
    prof[a:y0] = np.linspace(0, 1, y0 - a, endpoint=False)
    prof[y1:b] = np.linspace(1, 0, b - y1)
    return (img.astype(np.float32) * (1 - k * prof)[:, None, None]).astype(np.uint8)


# ------------------------------------------------------------------ compose
def frame_path(s, local):
    d = FR / s['id']
    p = d / f'{local + 1:04d}.png'
    if not p.exists():
        c = sorted(d.glob('*.png'))
        p = c[min(local, len(c) - 1)] if c else None
    return p


def compose(fi):
    s, local = shot_at(fi)
    sh = shots[s['id']]
    t, age = fi / FPS, local / FPS
    if sh.get('endcard'):
        img = np.full((H, W, 3), 8, np.uint8)
    else:
        p = frame_path(s, local)
        img = cv2.imread(str(p)) if p else np.zeros((H, W, 3), np.uint8)
        if img.shape[1] != W:
            img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4)
        img = grade(img, fi)
        if HUD['type'] != 'none':
            img = scrim(img, 0, 380, fade_up=0, fade_down=260, strength=0.45)   # readout: a soft top-down shade, no band
        img = scrim(img, 1290, 1440)                         # caption band (keeps the red key word readable on fog/sky)
        if sh.get('stat'):
            img = (cv2.GaussianBlur(img, (0, 0), 8).astype(np.float32) * 0.5).astype(np.uint8)
    base = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    if sh.get('endcard'):
        draw_endcard(layer, age)
    else:
        draw_readout(layer, fi)
        draw_part(d)
        if s['id'] == order[0]['id']:
            draw_hook(layer, age)
        if sh.get('place'):
            draw_place(layer, sh['place'], age)
        if sh.get('stamp'):
            draw_stamp(layer, sh['stamp'], age)
        if sh.get('stat'):
            draw_stat(layer, sh['stat'], age)
        draw_caption(layer, t)
    out = cv2.cvtColor(np.asarray(Image.alpha_composite(base, layer).convert('RGB')), cv2.COLOR_RGB2BGR)
    fl = sh.get('flash') or ('white' if s['id'] == order[0]['id'] else None)
    if fl and local < 4:
        col = {'white': (255, 255, 255), 'red': (60, 60, 230), 'black': (0, 0, 0)}.get(fl, (255, 255, 255))
        k = 0.7 * (1 - local / 4)
        out = cv2.addWeighted(out, 1 - k, np.full_like(out, col), k, 0)
    if local < 3 and s['id'] != order[0]['id'] and not fl:                 # soft dip on every cut
        out = (out.astype(np.float32) * (0.55 + 0.15 * local)).astype(np.uint8)
    return out


def main():
    n = T['total_frames']
    if a.preview:
        pv = short / 'work' / 'preview'
        pv.mkdir(parents=True, exist_ok=True)
        for fi in range(0, n, a.preview):
            cv2.imwrite(str(pv / f'{fi:05d}.jpg'), compose(fi), [cv2.IMWRITE_JPEG_QUALITY, 85])
        print('preview ->', pv)
        return
    out = short / 'work' / 'video.mp4'
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)],
                          stdin=subprocess.PIPE)
    for fi in range(n):
        ff.stdin.write(compose(fi).tobytes())
        if fi % 48 == 0:
            print(f'  post {fi}/{n}', flush=True)
    ff.stdin.close()
    ff.wait()
    print('POST DONE', out)


if __name__ == '__main__':
    main()
