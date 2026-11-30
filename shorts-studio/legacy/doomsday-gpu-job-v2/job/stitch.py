"""Stitch one Doomsday Short: every frame of the film, the captions, the sound, the finished mp4.

    python job/stitch.py render --ep A01 [--scale 0.5]      the film -> out/<EP>/<EP>_<slug>.mp4 + stitch_report.json
    python job/stitch.py sheet  --ep A01                     one tile per shot -> out/<EP>/storyboard_sheet.jpg

The order, every cut and every camera move are job/films/<EP>.json. Nothing here changes a time.

Each shot is filled from the best picture that exists for it:
    clip     a rendered Wan clip         work/<EP>/clips/<shot>/take<N>/0001.png ... (the take in picks.json, else take 1)
    still    its start frame, HELD       work/<EP>/stills/<KF>.png, or job/stills_override/<KF>.png when someone made a
                                         better one by hand (that always wins). A held start frame carries a slate
                                         "START FRAME, HELD" in the previz; in the final film it is NOT COMPLETE.
    card     words on black              made here: white, Montserrat Black, word by word on the voice
    missing  nothing yet                 a grey slate with the shot's description; NOT COMPLETE
`plate` shots are a still by design (the camera move is all their motion), so a plate with its still is final.

Per frame: the picture is laid on a canvas 20% larger than the film (the overscan), the shot's camera op is applied
(zoom from -> to and roll, eased in and out across the shot), it is cropped to 1080x1920 and graded for its look
(day, night, dark, memory). Explosions and snaps (the word "flash" in the shot) get two frames of white on the cut.
The captions are one word at a time, yellow, on the voice's own length (BIBLE section 3).

A clip is model frames at 16 fps (14B) or 24 fps (5B). It is brought to 24 fps with ffmpeg minterpolate, its head
(the frames where the model is still settling) is dropped, and the shot takes the frames after the pre-roll handle.
A clip shorter than its shot holds its last frame for the rest.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(HERE))
import score                                                     # noqa: E402
import look_fx                                                   # noqa: E402

FPS = 24
FONT = HERE / 'fonts' / 'Montserrat.ttf'
YELLOW, BLACK, WHITE = (255, 217, 59), (0, 0, 0), (255, 255, 255)


def ensure_ffmpeg(work):
    """ffmpeg on PATH, or the one imageio-ffmpeg carries, copied to work/bin so it can be found by name."""
    if shutil.which('ffmpeg'):
        return 'ffmpeg'
    try:
        import imageio_ffmpeg
        exe = Path(imageio_ffmpeg.get_ffmpeg_exe())
    except Exception:
        sys.exit('ffmpeg not found. Install it (winget install Gyan.FFmpeg) or: python -m pip install imageio-ffmpeg')
    b = Path(work) / 'bin'
    b.mkdir(parents=True, exist_ok=True)
    dst = b / ('ffmpeg.exe' if os.name == 'nt' else 'ffmpeg')
    if not dst.exists():
        shutil.copy(exe, dst)
    os.environ['PATH'] = str(b) + os.pathsep + os.environ['PATH']
    return 'ffmpeg'


def font(px, weight=900):
    f = ImageFont.truetype(str(FONT), px)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def ease(t):
    return 4 * t ** 3 if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def cover(im, W, H):
    w, h = im.size
    k = max(W / w, H / h)
    im = im.resize((max(W, round(w * k)), max(H, round(h * k))), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))


class Film:
    def __init__(self, ep, work, out, scale=1.0, previz=False):
        self.ep = ep
        self.F = json.loads((HERE / 'films' / ('%s.json' % ep)).read_text(encoding='utf-8'))
        if self.F['style'] != 'A':
            sys.exit('%s is a Style B (chibi 2D) episode: it is drawn in code, not stitched by this job.' % ep)
        self.work, self.out = Path(work), Path(out)
        self.out.mkdir(parents=True, exist_ok=True)
        self.scale, self.previz = scale, previz
        self.W = int(round(1080 * scale / 2)) * 2
        self.H = int(round(1920 * scale / 2)) * 2
        self.OS = float(self.F.get('overscan', 1.2))
        self.BW, self.BH = int(self.W * self.OS), int(self.H * self.OS)
        p = self.work / 'picks.json'
        self.picks = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
        p = self.work / 'vo' / 'report.json'
        self.vo = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {'lines': {}, 'placeholder': True, 'engine': None}
        self.cache = {}
        self.f_cap = font(int(96 * scale))
        self.f_card = font(int(120 * scale))
        self.f_slate = font(int(30 * scale), 600)
        self.used = {}

    # -- where a shot's picture comes from
    def still_path(self, s):
        kf = s.get('still')
        if not kf:
            return None
        for p in (HERE / 'stills_override' / (kf + '.png'), self.work / 'stills' / (kf + '.png')):
            if p.exists():
                return p
        return None

    def clip_dir(self, s):
        if not s.get('clip'):
            return None
        take = int(self.picks.get(s['id'], 1))
        d = self.work / 'clips' / s['id'] / ('take%d' % take)
        if not (d / 'clip.json').exists():
            alts = sorted((self.work / 'clips' / s['id']).glob('take*/clip.json'))
            d = alts[0].parent if alts else None
        return d

    def source(self, s):
        if s['source'] == 'card':
            return 'card'
        if s.get('clip') and self.clip_dir(s):
            return 'clip'
        if self.still_path(s):
            return 'still'
        return 'missing'

    def final(self, s):
        src = self.source(s)
        return src == 'card' or src == 'clip' or (src == 'still' and s['source'] == 'plate')

    # -- clip frames at 24 fps
    def clip_frames(self, s):
        if s['id'] in self.cache:
            return self.cache[s['id']]
        d = self.clip_dir(s)
        meta = json.loads((d / 'clip.json').read_text(encoding='utf-8'))
        fps = int(meta['fps'])
        src = sorted(d.glob('[0-9]*.png'))
        if fps != FPS:
            near = (self.F.get('look_style') or {}).get('retime') == 'nearest'   # stop-motion: real model frames only
            r = d / ('at24n' if near else 'at24')
            if not r.exists() or not any(r.glob('*.png')):
                r.mkdir(exist_ok=True)
                cmd = ['ffmpeg', '-y', '-v', 'error', '-framerate', str(fps), '-start_number', '1', '-i', str(d / '%04d.png'),
                       '-vf', 'minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:vsbmc=1', '-start_number', '1', str(r / '%05d.png')]
                if near or subprocess.run(cmd).returncode:
                    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(fps), '-start_number', '1', '-i', str(d / '%04d.png'),
                                    '-vf', 'fps=24', '-start_number', '1', str(r / '%05d.png')], check=True)
            src = sorted(r.glob('*.png'))
        head = int(round(meta.get('head', 0) * FPS / fps))
        pre = int(meta.get('pre', 0))
        use = src[head + pre:] or src[-1:]
        self.cache[s['id']] = use
        self.used[s['id']] = 'clip %s (%d frames at %d fps, head %d dropped, pre-roll %d)' % (d.name, len(src), fps, head, pre)
        return use

    def picture(self, s, k):
        """The shot's picture for its k-th frame, on the overscanned canvas."""
        src = self.source(s)
        if src == 'clip':
            fr = self.clip_frames(s)
            p = fr[min(k, len(fr) - 1)]
            return cover(Image.open(p).convert('RGB'), self.BW, self.BH)
        if src == 'still':
            key = ('still', s['id'])
            if key not in self.cache:
                self.cache[key] = cover(Image.open(self.still_path(s)).convert('RGB'), self.BW, self.BH)
                self.used[s['id']] = 'still ' + self.still_path(s).name
            return self.cache[key]
        if src == 'card':
            self.used[s['id']] = 'card'
            return Image.new('RGB', (self.BW, self.BH), BLACK)
        self.used[s['id']] = 'MISSING'
        im = Image.new('RGB', (self.BW, self.BH), (70, 74, 72))
        return im

    # -- camera, grade, overlays
    def camera(self, im, s, k):
        c = s['camera']
        n = max(1, s['frames'] - 1)
        e = ease(k / n)
        z = c['zoom_from'] + (c['zoom_to'] - c['zoom_from']) * e
        if c.get('roll_deg'):
            im = im.rotate(c['roll_deg'] * e, resample=Image.BICUBIC, expand=False)
        cw, ch = self.W / z, self.H / z
        x0, y0 = (self.BW - cw) / 2, (self.BH - ch) / 2
        return im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((self.W, self.H), Image.LANCZOS)

    def grade(self, im, look):
        if look == 'day' or look == 'night':
            return im
        a = np.asarray(im, np.float32) / 255
        if look == 'dark':
            a = np.clip((a - 0.04) * 1.12, 0, 1)
            a[..., 1] = np.clip(a[..., 1] * 1.06, 0, 1)
        elif look == 'memory':
            a = a * np.array([1.08, 1.0, 0.86]) + np.array([0.04, 0.02, 0])
            yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
            r = np.hypot((xx - a.shape[1] / 2) / (a.shape[1] / 2), (yy - a.shape[0] / 2) / (a.shape[0] / 2))
            a = a * (1 - 0.35 * np.clip(r - 0.5, 0, 1))[..., None]
        return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

    def word_times(self, s):
        """[(word, f0, f1)] for the shot's line, spread over the real voice length (or the plan without one)."""
        if s['source'] == 'card':
            words = (s.get('vo') or {}).get('text', '').split() or s['does'].split()
        else:
            words = (s.get('vo') or {}).get('text', '').split()
        if not words:
            return []
        line = self.vo['lines'].get(s['id'])
        secs = line['seconds'] if line else len(words) / 3.2
        a = s['f0'] + 4
        span = max(len(words) * 5, int(secs * FPS))
        w = np.array([len(x) + 2 for x in words], float)
        edges = a + np.concatenate([[0], np.cumsum(w / w.sum() * span)])
        return [(x, int(edges[i]), int(edges[i + 1])) for i, x in enumerate(words)]

    def captions(self, im, s, fi):
        d = ImageDraw.Draw(im)
        if s['source'] == 'card':
            shown = [w for w, a, b in self.word_times(s) if fi >= a] if self.word_times(s) else []
            if not shown and s['does']:
                shown = s['does'].split()[:1]
            text = ' '.join(shown).upper()
            lines, cur = [], ''
            for w in text.split():
                t = (cur + ' ' + w).strip()
                if d.textlength(t, font=self.f_card) > self.W * 0.82 and cur:
                    lines.append(cur); cur = w
                else:
                    cur = t
            lines.append(cur)
            lh = int(self.f_card.size * 1.12)
            y = self.H // 2 - lh * len(lines) // 2
            for ln in lines:
                d.text(((self.W - d.textlength(ln, font=self.f_card)) / 2, y), ln, font=self.f_card, fill=WHITE)
                y += lh
            return im
        for w, a, b in self.word_times(s):
            if a <= fi < b:
                age = fi - a
                k = 1.15 - 0.05 * min(age, 3)
                f = self.f_cap if abs(k - 1) < 1e-3 else font(int(96 * self.scale * k))
                tw = d.textlength(w, font=f)
                base = int(1400 * self.scale)
                d.text(((self.W - tw) / 2, base - f.size), w, font=f, fill=YELLOW,
                       stroke_width=max(2, int(9 * self.scale)), stroke_fill=BLACK)
                break
        return im

    def slate(self, im, s, src):
        if src == 'clip' or s['source'] in ('card',) or (src == 'still' and s['source'] == 'plate'):
            return im
        d = ImageDraw.Draw(im)
        msg = {'still': 'START FRAME, HELD: the clip adds the movement', 'missing': 'NO PICTURE YET'}[src]
        pad = int(14 * self.scale)
        box = [pad, pad, self.W - pad, pad + int(110 * self.scale)]
        d.rectangle(box, fill=(0, 0, 0))
        d.text((pad * 2, pad * 2), '%s  %s' % (s['id'], msg), font=self.f_slate, fill=YELLOW)
        d.text((pad * 2, pad * 2 + int(40 * self.scale)), s['does'][:90], font=self.f_slate, fill=WHITE)
        return im

    def frame(self, fi):
        s = next(x for x in self.F['shots'] if x['f0'] <= fi < x['f1'])
        k = fi - s['f0']
        src = self.source(s)
        LS = self.F.get('look_style')
        hold = max(1, int((LS or {}).get('step', 1)))            # stop-motion looks hold each pose this many frames ("on twos")
        kp = (k // hold) * hold                                   # the picture and the camera step; the words do not
        im = self.picture(s, kp)
        im = self.camera(im, s, kp) if src != 'card' else im.crop(((self.BW - self.W) // 2, (self.BH - self.H) // 2,
                                                                      (self.BW + self.W) // 2, (self.BH + self.H) // 2))
        im = self.grade(im, s.get('look', 'day'))
        if LS and src != 'card':
            im = look_fx.post(im, LS.get('post'), fi - (k - kp))
        if 'flash' in s['does'].lower() and k < 2:
            im = Image.blend(im, Image.new('RGB', im.size, WHITE), 0.9 if k == 0 else 0.5)
        if LS:
            if s['source'] == 'card':
                dw = s['does'].split()
                step = max(1.0, 0.5 * s['frames'] / max(1, len(dw)))
                im = look_fx.card(im, ' '.join(dw[:max(1, int(k / step) + 1)]), LS['hookbox'], font, self.scale)
            else:
                im = look_fx.captions(im, self.word_times(s), fi, LS['captions'], font, self.scale)
                im = look_fx.name_tag(im, s, k, LS['tag'], font, self.scale)
            im = look_fx.hook_title(im, self.F.get('hook_title'), LS['hookbox'], fi, font, self.scale)
        else:
            im = self.captions(im, s, fi)
        if self.previz or not self.final(s):
            im = self.slate(im, s, src)
        return im


def render(ep, work, out, scale):
    ensure_ffmpeg(work)
    fl = Film(ep, work, out, scale)
    F = fl.F
    snd = score.build(F, work, fl.vo)
    vid = fl.out / '_video.mp4'
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (fl.W, fl.H),
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', str(vid)],
                           stdin=subprocess.PIPE)
    for fi in range(F['frames']):
        enc.stdin.write(fl.frame(fi).tobytes())
        if fi % 240 == 0:
            print('  frame %d of %d' % (fi, F['frames']), flush=True)
    enc.stdin.close()
    if enc.wait():
        sys.exit('ffmpeg failed while encoding the pictures')
    dst = fl.out / ('%s_%s.mp4' % (ep, F['slug']))
    r = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(vid), '-i', str(snd), '-c:v', 'copy',
                        '-af', 'loudnorm=I=-14:TP=-1.0:LRA=11', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest', str(dst)])
    if r.returncode:
        sys.exit('ffmpeg failed while adding the sound')
    vid.unlink()
    not_final = [s['id'] for s in F['shots'] if not fl.final(s)]
    rep = {
        'episode': ep, 'title': F['title'], 'frames': F['frames'], 'fps': FPS, 'size': [fl.W, fl.H], 'file': dst.name,
        'complete': not not_final and not fl.vo.get('placeholder', True),
        'not_final': not_final, 'voice': fl.vo.get('engine'), 'placeholder_voice': fl.vo.get('placeholder', True),
        'voice_too_long': fl.vo.get('too_long', []),
        'cuts': [s['f0'] for s in F['shots'][1:]], 'sources': {s['id']: fl.used.get(s['id'], fl.source(s)) for s in F['shots']},
        'picks': fl.picks,
    }
    (fl.out / 'stitch_report.json').write_text(json.dumps(rep, indent=1), encoding='utf-8')
    print('wrote %s (%d frames). %s' % (dst, F['frames'], 'COMPLETE' if rep['complete'] else 'NOT COMPLETE: %s%s' % (
        ', '.join(not_final) or 'all pictures final', '; the voice is a placeholder' if rep['placeholder_voice'] else '')))
    return rep


def sheet(ep, work, out, scale):
    fl = Film(ep, work, out, min(scale, 0.35), previz=True)
    F = fl.F
    tiles = []
    for s in F['shots']:
        fi = (s['f0'] + s['f1']) // 2
        im = fl.frame(fi)
        lab = Image.new('RGB', (im.width, int(im.height * 0.16)), (16, 20, 18))
        d = ImageDraw.Draw(lab)
        f = font(max(12, int(im.width * 0.045)), 600)
        d.text((8, 6), '%s  %s  %s  %s' % (s['id'].split('_')[1], s['size'], s['source'], s['camera']['op']), font=f, fill=YELLOW)
        vo = (s.get('vo') or {}).get('text', '')
        d.text((8, 8 + f.size + 4), (vo or '(no line)')[:60], font=f, fill=WHITE)
        t = Image.new('RGB', (im.width, im.height + lab.height))
        t.paste(im, (0, 0)); t.paste(lab, (0, im.height))
        tiles.append(t)
    cols = 8
    tw, th = tiles[0].size
    rows = math.ceil(len(tiles) / cols)
    sh = Image.new('RGB', (cols * tw, rows * th), (10, 10, 10))
    for i, t in enumerate(tiles):
        sh.paste(t, ((i % cols) * tw, (i // cols) * th))
    dst = fl.out / 'storyboard_sheet.jpg'
    sh.save(dst, quality=88)
    print('wrote', dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['render', 'sheet'])
    ap.add_argument('--ep', default='A01')
    ap.add_argument('--work', default='')
    ap.add_argument('--out', default='')
    ap.add_argument('--scale', type=float, default=1.0)
    a = ap.parse_args()
    work = a.work or str(PKG / 'work' / a.ep)
    out = a.out or str(PKG / 'out' / a.ep)
    ensure_ffmpeg(work)
    (render if a.cmd == 'render' else sheet)(a.ep, work, out, a.scale)


if __name__ == '__main__':
    main()
