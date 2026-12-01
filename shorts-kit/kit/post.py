"""Code layer, step 2: the finish every engine shares. Reads the rendered frames, adds the look (bloom, grade,
vignette, grain) and the on-screen grammar of the saved reels (persistent verdict meter, word-by-word captions with
an accent word, hook title, name tags, stamp, cards, cut flashes), and writes a silent video.

    python kit/post.py shorts/K01_doom_right            -> work/video.mp4
    python kit/post.py shorts/K01_doom_right --preview 30   (only every 30th frame, as stills, for checking)
"""
import argparse
import json
import math
import subprocess
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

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
GREEN, RED = (124, 255, 107), (255, 72, 60)
RED_WORDS = {'villain', 'wrong', 'crashing', 'incursion', 'two', 'fighting', 'catch', 'hunt', "four-year-old's"}


def font(name, size):
    return ImageFont.truetype(F + name, size)


CAP = font('ariblk.ttf', 74)
TITLE = font('ariblk.ttf', 104)
SMALL = font('seguibl.ttf', 34)
TAG = font('seguibl.ttf', 36)
STAMP = font('impact.ttf', 150)
CARD_S = font('seguibl.ttf', 52)
CARD_B = font('impact.ttf', 210)

shots = {s['id']: s for s in story['shots']}
HUD = dict(type='meter', left='VILLAIN', right='HERO', label='', unit='%')
HUD.update(story.get('hud', {}))

order = T['shots']


def shot_at(fi):
    acc = 0
    for s in order:
        if fi < acc + s['frames']:
            return s, fi - acc
        acc += s['frames']
    return order[-1], order[-1]['frames'] - 1


# ------------------------------------------------------------------ look
def look(img):
    f = img.astype(np.float32) / 255.0
    lum = f.max(axis=2, keepdims=True)
    bright = np.clip(f * np.clip((lum - 0.62) / 0.38, 0, 1), 0, 1)
    small = cv2.resize(bright, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b1 = cv2.GaussianBlur(small, (0, 0), 6)
    b2 = cv2.GaussianBlur(cv2.resize(small, (W // 16, H // 16), interpolation=cv2.INTER_AREA), (0, 0), 5)
    bloom = cv2.resize(b1, (W, H)) * 0.55 + cv2.resize(b2, (W, H)) * 0.45
    f = f + bloom * story.get('bloom', 0.9)                  # town series uses less (T01 read too bright)
    f = f / (1 + f * 0.12)                                   # soft shoulder
    g = f.mean(axis=2, keepdims=True)
    f = g + (f - g) * 1.12                                   # saturation
    f = 0.5 + (f - 0.5) * 1.06                               # contrast
    yy, xx = np.ogrid[:H, :W]
    v = 1 - 0.28 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)
    f = f * v[..., None]
    return np.clip(f * 255, 0, 255).astype(np.uint8)


GRAIN = [np.random.default_rng(i).normal(0, 3.2, (H // 2, W // 2, 1)).astype(np.float32) for i in range(6)]


def grain(img, fi):
    n = cv2.resize(GRAIN[fi % 6], (W, H))[..., None]
    return np.clip(img.astype(np.float32) + n, 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ overlays
def text_c(d, xy, s, fnt, fill=(255, 255, 255), stroke=8, sfill=(0, 0, 0), anchor='mm'):
    d.text(xy, s, font=fnt, fill=fill, stroke_width=stroke, stroke_fill=sfill, anchor=anchor)


def meter_value(fi):
    """Needle position: eases to each shot's verdict at the cut; wobbles on the open question."""
    s, local = shot_at(fi)
    idx = [o['id'] for o in order].index(s['id'])
    val = lambda k: shots[k].get('hud', shots[k].get('meter', 0))
    prev = val(order[idx - 1]['id']) if idx else val(s['id'])
    tgt = val(s['id'])
    u = min(1, local / 10)
    u = 1 - (1 - u) ** 3
    v = prev + (tgt - prev) * u
    if shots[s['id']].get('meter_wobble'):
        t = fi / FPS
        v += 0.55 * math.sin(t * 3.1) * math.sin(t * 1.3 + 0.5) * (1 if HUD['type'] == 'meter' else 12)
    return max(-1, min(1, v)) if HUD['type'] == 'meter' else v


def draw_meter(d, layer, fi, y=225, scale=1.0, alpha=1.0):
    w, h = int(700 * scale), int(30 * scale)
    x0, y0 = W // 2 - w // 2, y
    bar = Image.new('RGBA', (w, h))
    px = bar.load()
    for x in range(w):
        u = x / (w - 1)
        if u < 0.5:
            c = tuple(int(RED[i] + (200 - RED[i]) * (u / 0.5)) for i in range(3))
        else:
            c = tuple(int(200 + (GREEN[i] - 200) * ((u - 0.5) / 0.5)) for i in range(3))
        for yy in range(h):
            px[x, yy] = c + (int(235 * alpha),)
    mask = Image.new('L', (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, fill=255)
    layer.paste(bar, (x0, y0), mask)
    d.rounded_rectangle([x0 - 3, y0 - 3, x0 + w + 3, y0 + h + 3], radius=h // 2 + 3, outline=(0, 0, 0, int(255 * alpha)), width=5)
    v = meter_value(fi)
    nx = int(W / 2 + v * (w / 2 - h / 2))
    d.polygon([(nx - 20 * scale, y0 - 26 * scale), (nx + 20 * scale, y0 - 26 * scale), (nx, y0 + 4)], fill=(255, 255, 255, int(255 * alpha)),
              outline=(0, 0, 0, int(255 * alpha)), width=4)
    d.rounded_rectangle([nx - 6, y0 - 4, nx + 6, y0 + h + 4], radius=4, fill=(255, 255, 255, int(255 * alpha)), outline=(0, 0, 0, int(255 * alpha)), width=3)
    sf = font('seguibl.ttf', int(34 * scale))
    text_c(d, (x0 + 4, y0 + h + 30 * scale), 'VILLAIN', sf, RED + (int(255 * alpha),), 5, (0, 0, 0, int(255 * alpha)), 'lm')
    text_c(d, (x0 + w - 4, y0 + h + 30 * scale), 'HERO', sf, GREEN + (int(255 * alpha),), 5, (0, 0, 0, int(255 * alpha)), 'rm')


def draw_gauge(d, layer, fi, y=225):
    """Series HUD: a labelled bar that drains (e.g. MULTIVERSE 74%), red when low."""
    v = meter_value(fi)
    w, h = 640, 28
    x0 = W // 2 - w // 2 + 60
    u = max(0, min(1, v / 100))
    col = tuple(int(RED[i] + (GREEN[i] - RED[i]) * min(1, u * 1.4)) for i in range(3))
    text_c(d, (x0 - 18, y + h // 2), HUD.get('label', ''), font('seguibl.ttf', 34), (255, 255, 255, 255), 5, (0, 0, 0, 255), 'rm')
    d.rounded_rectangle([x0 - 3, y - 3, x0 + w + 3, y + h + 3], radius=h // 2 + 3, fill=(0, 0, 0, 170), outline=(0, 0, 0, 255), width=4)
    if u > 0.01:
        d.rounded_rectangle([x0, y, x0 + int(w * u), y + h], radius=h // 2, fill=col + (240,))
    text_c(d, (x0 + w - 6, y + h + 30), '%d%s' % (round(v), HUD.get('unit', '%')), font('ariblk.ttf', 40), col + (255,), 6, (0, 0, 0, 255), 'rm')


def draw_counter(d, layer, fi, y=210):
    v = meter_value(fi)
    text_c(d, (W // 2, y), '%s %d%s' % (HUD.get('label', ''), round(v), HUD.get('unit', '')), font('ariblk.ttf', 64), (255, 255, 255, 255), 9,
           (0, 0, 0, 255))


def draw_hud(d, layer, fi, last_card=False):
    t = HUD['type']
    if t == 'meter':
        draw_meter(d, layer, fi, y=1050 if last_card else 225, scale=1.3 if last_card else 1.0)
    elif t == 'gauge':
        draw_gauge(d, layer, fi, y=1050 if last_card else 225)
    elif t == 'counter':
        draw_counter(d, layer, fi, y=1050 if last_card else 210)


# ------------------------------------------------------------------ "bar" HUD (town series): one tinted top bar, no overlaps
BAR = story.get('hud_style', 'bar' if story.get('caption_mode') == 'word' else 'classic') == 'bar' and HUD['type'] == 'counter'
BAR_Y0, BAR_Y1 = 168, 296          # under the app's top UI, above the faces in most framings


def scrim(img, y0, y1, target=0.38, fade_up=60, fade_down=170):
    """Darken a horizontal band just enough for overlays to read; adapts to how bright that band is (no hard box)."""
    lum = float(img[y0:y1].mean()) / 255.0
    k = 0.10 + 0.55 * max(0.0, min(1.0, (lum - target) / (1 - target)))
    prof = np.zeros(H, np.float32)
    a, b = max(0, y0 - fade_up), min(H, y1 + fade_down)
    prof[y0:y1] = 1
    prof[a:y0] = np.linspace(0, 1, y0 - a, endpoint=False)
    prof[y1:b] = np.linspace(1, 0, b - y1)
    return (img.astype(np.float32) * (1 - k * prof)[:, None, None]).astype(np.uint8)


def scene_tint(img):
    """The scene's own colour under the bar (BGR in -> RGB out), darkened: the bar takes the colour of the sky/room behind it."""
    m = img[BAR_Y0:BAR_Y1].reshape(-1, 3).mean(axis=0)[::-1]
    g = m.mean()
    m = g + (m - g) * 1.25                      # keep its hue, a touch richer
    return tuple(int(max(0, min(255, c * 0.30))) for c in m)


def draw_topbar(layer, fi, tint):
    d = ImageDraw.Draw(layer)
    x0, x1 = 56, W - 56
    d.rounded_rectangle([x0, BAR_Y0, x1, BAR_Y1], radius=30, fill=tint + (150,),
                        outline=tuple(min(255, int(c * 2.4) + 30) for c in tint) + (90,), width=2)
    mid = (BAR_Y0 + BAR_Y1) // 2
    side_w = 0
    if story.get('series'):
        f = font('seguibl.ttf', 24)
        txt = story['series'].upper()
        d.text((x0 + 34, mid), txt, font=f, fill=(255, 255, 255, 210), anchor='lm')
        side_w = max(side_w, d.textlength(txt, font=f))
    if story.get('part'):
        f = font('seguibl.ttf', 26)
        txt = 'PART %d/%d' % (story['part'], story.get('parts', 10))
        tw = d.textlength(txt, font=f)
        cx1 = x1 - 26
        d.rounded_rectangle([cx1 - tw - 32, mid - 22, cx1, mid + 22], radius=22, fill=YELLOW + (235,))
        d.text((cx1 - 16, mid + 1), txt, font=f, fill=(24, 22, 18, 255), anchor='rm')
        side_w = max(side_w, tw + 32)
    # centre: small label over a big number that pops when it changes
    room = (x1 - x0) - 2 * (side_w + 60)
    lab = HUD.get('label', '').upper()
    size = 26
    lf = font('seguibl.ttf', size)
    while d.textlength(lab, font=lf) > room and size > 16:
        size -= 2
        lf = font('seguibl.ttf', size)
    d.text((W // 2, BAR_Y0 + 32), lab, font=lf, fill=(255, 255, 255, 220), anchor='mm')
    v, v0 = meter_value(fi), meter_value(max(0, fi - 6))
    pop = 1.18 if round(v) != round(v0) else 1.0
    num = '{:,}'.format(int(round(v))) + HUD.get('unit', '')
    nf = font('ariblk.ttf', int(58 * pop))
    d.text((W // 2, BAR_Y0 + 84), num, font=nf, fill=YELLOW + (255,), stroke_width=5, stroke_fill=(0, 0, 0, 200), anchor='mm')


def draw_part(d):
    if BAR or not story.get('part'):
        return
    txt = 'PART %d/%d' % (story['part'], story.get('parts', 10))
    tw = d.textlength(txt, font=SMALL)
    d.rounded_rectangle([W - tw - 110, 300, W - 70, 352], radius=12, fill=GREEN + (235,))
    d.text((W - 90, 326), txt, font=SMALL, fill=(10, 12, 14, 255), anchor='rm')
    if story.get('series'):
        text_c(d, (70, 326), story['series'], font('seguibl.ttf', 30), (255, 255, 255, 230), 5, (0, 0, 0, 230), 'lm')


def caption_groups():
    """Up to 3 words per group; a group ends early at punctuation."""
    groups, cur = [], []
    glue = {'the', 'a', 'an', 'is', 'to', 'of', 'and', 'doctor', "marvel's", 'one', 'only', 'two', 'whole', 'secret', "he's", 'for'}
    for w in T['words']:
        cur.append(w)
        soft = len(cur) >= 3 and w['w'].lower().strip('.,?!') in glue and len(cur) < 4
        if (len(cur) >= 3 and not soft) or w['w'][-1] in '.,?!' or (cur and w is T['words'][-1]):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    for i, g in enumerate(groups):
        nxt = groups[i + 1][0]['t0'] if i + 1 < len(groups) else g[-1]['t1'] + 0.6
        g_end = min(nxt, g[-1]['t1'] + 0.7)
        groups[i] = dict(words=g, t0=g[0]['t0'] - 0.05, t1=g_end)
    return groups


GROUPS = caption_groups()


YELLOW = (255, 222, 48)


def draw_word(layer, t, y=1180):
    """In This Town captions: ONE word at a time, big, white with a fat black outline, accent words in yellow; pops in."""
    ws = T['words']
    for i, w in enumerate(ws):
        end = ws[i + 1]['t0'] if i + 1 < len(ws) and ws[i + 1]['t0'] - w['t1'] < 0.5 else w['t1'] + 0.25
        if w['t0'] - 0.03 <= t < end:
            age = t - w['t0']
            sc = 0.8 + 0.2 * min(1, max(0, age) / 0.07)
            txt = w['w'].strip(',.;:"').lower() if story.get('caption_case', 'lower') == 'lower' else w['w'].strip(',.;:"').upper()
            size = int(92 * sc)
            fnt = font('seguibl.ttf', size)
            d = ImageDraw.Draw(layer)
            while d.textlength(txt, font=fnt) > W - 140 and size > 40:
                size -= 4
                fnt = font('seguibl.ttf', size)
            col = YELLOW if w['accent'] else (255, 255, 255)
            d.text((W / 2, y), txt, font=fnt, fill=col + (255,), stroke_width=12, stroke_fill=(0, 0, 0, 255), anchor='mm')
            return


def draw_caption(layer, t, y=1235):
    if story.get('caption_mode') == 'word':
        return draw_word(layer, t)
    for g in GROUPS:
        if g['t0'] <= t < g['t1']:
            age = t - g['t0']
            sc = 0.86 + 0.14 * min(1, age / 0.09)
            words = [w['w'].upper() for w in g['words']]
            fnt = font('ariblk.ttf', int(74 * sc))
            d = ImageDraw.Draw(layer)
            sizes = [d.textlength(w + ' ', font=fnt) for w in words]
            total = sum(sizes) - d.textlength(' ', font=fnt)
            if total > W - 120:
                fnt = font('ariblk.ttf', int(74 * sc * (W - 120) / total))
                sizes = [d.textlength(w + ' ', font=fnt) for w in words]
                total = sum(sizes) - d.textlength(' ', font=fnt)
            x = W / 2 - total / 2
            for w, sz, meta in zip(words, sizes, g['words']):
                spoken = t >= meta['t0'] - 0.02
                col = (RED if meta['w'].lower().strip('.,?!') in RED_WORDS else GREEN) if meta['accent'] else (255, 255, 255)
                if not spoken:
                    col = tuple(int(c * 0.82) for c in col)
                d.text((x, y), w, font=fnt, fill=col + (255,), stroke_width=9, stroke_fill=(0, 0, 0, 255), anchor='lm')
                x += sz
            return


def draw_tag(d, txt, age):
    if age > 1.9:
        return
    al = min(1, age / 0.12) * min(1, (1.9 - age) / 0.25)
    x0, y0 = 70, 380
    tw = d.textlength(txt, font=TAG)
    d.rounded_rectangle([x0, y0, x0 + tw + 56, y0 + 62], radius=14, fill=(10, 12, 14, int(200 * al)))
    d.rectangle([x0, y0, x0 + 10, y0 + 62], fill=GREEN + (int(255 * al),))
    d.text((x0 + 30, y0 + 31), txt, font=TAG, fill=(255, 255, 255, int(255 * al)), anchor='lm')


def stamp(layer, txt, age):
    if age < 0:
        return
    sc = max(1.0, 1.6 - age * 6)
    al = min(1, age / 0.06)
    im = Image.new('RGBA', (1000, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 990, 250], radius=18, outline=RED + (int(255 * al),), width=14)
    d.text((500, 132), txt, font=STAMP, fill=RED + (int(255 * al),), anchor='mm')
    im = im.resize((int(1000 * sc * 0.9), int(260 * sc * 0.9))).rotate(-8, expand=True)
    layer.alpha_composite(im, (W // 2 - im.width // 2, 760 - im.height // 2))


def card(layer, txt, age, show_meter_fi=None):
    top, big = txt.split('|')
    d = ImageDraw.Draw(layer)
    al = min(1, age / 0.15)
    sc = 1.0 + max(0, 0.25 - age) * 1.2
    text_c(d, (W // 2, 640), top, CARD_S, (255, 255, 255, int(255 * al)), 6, (0, 0, 0, int(255 * al)))
    size = int(210 * sc)
    fb = font('impact.ttf', size)
    while d.textlength(big, font=fb) > W - 140 and size > 40:      # fit the width, never clip
        size -= 6
        fb = font('impact.ttf', size)
    text_c(d, (W // 2, 820), big, fb, GREEN + (int(255 * al),), 12, (0, 0, 0, int(255 * al)))


def frame_path(s, local):
    d = FR / s['id']
    p = d / f'{local + 1:04d}.png'
    if not p.exists():
        cands = sorted(d.glob('*.png'))
        p = cands[min(local, len(cands) - 1)] if cands else None
    return p


def compose(fi):
    s, local = shot_at(fi)
    sh = shots[s['id']]
    t = fi / FPS
    age = local / FPS
    p = frame_path(s, local)
    img = cv2.imread(str(p)) if p else np.zeros((H, W, 3), np.uint8)
    if img.shape[1] != W:
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_LANCZOS4)
    img = look(img)
    if sh.get('card'):
        img = cv2.GaussianBlur(img, (0, 0), 9)
        img = (img.astype(np.float32) * 0.45).astype(np.uint8)
    img = grain(img, fi)
    last_card = bool(sh.get('card')) and s['id'] == order[-1]['id']
    use_bar = BAR and not last_card
    if use_bar:
        tint = scene_tint(img)
        img = scrim(img, BAR_Y0, BAR_Y1)
    base = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    # meter: slides in on the hook, then stays for the whole Short
    if use_bar:
        draw_topbar(layer, fi, tint)
    else:
        draw_hud(d, layer, fi, last_card=last_card)
    draw_part(d)
    ht = story.get('hook_title', 'WHAT IF DOOM|IS RIGHT?').split('|')
    if s['id'] == order[0]['id'] and age < story.get('hook_sec', 2.0):
        al = min(1, (story.get('hook_sec', 2.0) - age) / 0.3)
        slam = 1 + 0.5 * max(0.0, 1 - age / 0.15)         # the title SLAMS in on frame 1 (no fade-up)
        for k, line in enumerate(ht):
            size = int((120 if k == len(ht) - 1 else 96) * slam)
            fnt = font('ariblk.ttf', size)
            while d.textlength(line, font=fnt) > W - 120 and size > 40:
                size -= 6
                fnt = font('ariblk.ttf', size)
            text_c(d, (W // 2, 520 + k * 130), line, fnt, (GREEN if k == len(ht) - 1 else (255, 255, 255)) + (int(255 * al),), 11,
                   (0, 0, 0, int(255 * al)))
    if sh.get('tag'):
        draw_tag(d, sh['tag'], age)
    if sh.get('stamp'):
        st = s['vo_at'] - s['start'] + s['vo_sec'] * 0.75
        stamp(layer, sh['stamp'], age - st)
    if sh.get('card'):
        card(layer, sh['card'], age)
    draw_caption(layer, t)
    out = Image.alpha_composite(base, layer).convert('RGB')
    arr = cv2.cvtColor(np.asarray(out), cv2.COLOR_RGB2BGR)
    fl = sh.get('flash') or ('white' if s['id'] == order[0]['id'] else None) or ({'s02': 'green', 's12': 'red'}.get(s['id']) if 'flash' not in ''.join(json.dumps(x) for x in story['shots']) else None)
    if fl and local < 3:                                              # hit-cut flash
        flash = np.full_like(arr, {'green': (120, 255, 140), 'red': (60, 60, 255), 'white': (255, 255, 255), 'blue': (255, 160, 90)}[fl])
        arr = cv2.addWeighted(arr, 1 - 0.45 * (1 - local / 3), flash, 0.45 * (1 - local / 3), 0)
    return arr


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
