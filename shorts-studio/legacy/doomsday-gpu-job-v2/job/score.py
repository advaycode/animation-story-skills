"""The sound of an episode: music cues, sound effects and the narration, mixed to one wav. All synthesised here.

    python job/score.py --ep A01            writes work/<EP>/sound/mix.wav (run_job.py and stitch.py call it)

The music follows each shot's `music` tag (BIBLE section 6), on the film's own beat grid:
    bed    music box + pizzicato, D minor leaning to F            build  low string ostinato, rising each bar
    sad    sparse piano                                         drone  low strings + sub, held
    swell  a riser across the shot into the next one           drop   THE REVEAL: drums, strings, choir, loudest
    hit    one orchestral hit, then silence (this shot only)    cut / none   silence (cut: this shot only)
A tag holds until the next tag. `cut`, `hit` and `swell` last only their own shot, then the earlier state returns.
Sound effects are `name@frame` events (film.json shots[].sound.sfx). Music is ducked 12 dB under the voice.
Loudness is finished by the stitch (ffmpeg loudnorm to -14 LUFS, true peak -1 dB).

Nothing is sampled or licensed. If a real score is made later (ACE-Step on the GPU, or a composer), put it at
work/<EP>/sound/music.wav: it is used instead of the synthesised music, at the same level.
"""
import argparse
import json
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
SR = 48000
FPS = 24
RNG = np.random.default_rng(7)


def t_(n):
    return np.arange(n) / SR


def env(n, a=0.005, r=0.3):
    t = t_(n)
    e = np.minimum(1.0, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def tone(f, dur, kind='sine', a=0.005, r=0.4, vib=0.0):
    n = int(dur * SR)
    t = t_(n)
    ph = 2 * np.pi * f * t + (vib * np.sin(2 * np.pi * 5.5 * t) if vib else 0)
    if kind == 'saw':
        x = 2 * ((f * t + (vib * np.sin(2 * np.pi * 5.5 * t) / (2 * np.pi) if vib else 0)) % 1) - 1
    elif kind == 'piano':
        x = np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    elif kind == 'box':
        x = np.sin(ph) + 0.25 * np.sin(4.2 * ph)
    else:
        x = np.sin(ph)
    return (x * env(n, a, r)).astype(np.float32)


def noise(dur):
    return RNG.standard_normal(int(dur * SR)).astype(np.float32)


def lp(x, cut):                                    # fast approximate low-pass: moving average sized to the cutoff
    k = max(1, int(SR / (cut * 2.2)))
    if k <= 1:
        return x
    c = np.cumsum(np.concatenate([[0], x]))
    y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1, np.float32)]).astype(np.float32)


def add(buf, x, at, gain=1.0):
    i = int(at)
    if i >= len(buf) or i + len(x) <= 0:
        return
    s = max(0, -i)
    e = min(len(x), len(buf) - i)
    buf[i + s:i + e] += gain * x[s:e]


NOTE = lambda m: 440.0 * 2 ** ((m - 69) / 12)                     # noqa: E731
DMIN = [62, 65, 69, 72, 74, 77, 81]                                # D4 F4 A4 C5 D5 F5 A5
CHORDS = [[50, 57, 62, 65], [46, 53, 58, 62], [48, 55, 60, 64], [45, 52, 57, 61]]   # Dm  Bb  C  A


# ------------------------------------------------------------------ music cues
def cue(kind, n, beat, bar0):
    """Render `n` samples of cue `kind`, starting at bar position bar0 (in beats)."""
    out = np.zeros(n, np.float32)
    b = beat * SR
    if kind == 'bed':
        k = 0
        while k * b / 2 < n:
            m = DMIN[(k * 3 + int(bar0 * 2)) % len(DMIN)] + 12
            add(out, tone(NOTE(m), 0.9, 'box', r=0.35), k * b / 2, 0.10)
            if k % 2 == 0:
                ch = CHORDS[int((bar0 + k / 2) // 4) % 4]
                add(out, tone(NOTE(ch[0] - 12), 0.4, 'sine', r=0.12), k * b / 2, 0.16)
            k += 1
    elif kind == 'build':
        k = 0
        while k * b / 2 < n:
            rise = int((bar0 + k / 2) // 4) % 4
            add(out, lp(tone(NOTE(38 + rise * 2 + (5 if k % 4 == 2 else 0)), 0.36, 'saw', r=0.2), 900), k * b / 2, 0.22)
            k += 1
    elif kind == 'sad':
        k = 0
        while k * 2 * b < n:
            ch = CHORDS[int((bar0 / 2 + k)) % 4]
            for j, m in enumerate(ch[1:]):
                add(out, tone(NOTE(m + 12), 2.4, 'piano', r=1.0), k * 2 * b + j * 0.05 * SR, 0.07)
            k += 1
    elif kind == 'drone':
        t = t_(n)
        x = (np.sin(2 * np.pi * NOTE(38) * t) + 0.6 * np.sin(2 * np.pi * NOTE(45) * t) + 0.4 * lp(np.sign(np.sin(2 * np.pi * NOTE(26) * t)), 200))
        out += (0.11 * x * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * t))).astype(np.float32)
    elif kind == 'swell':
        t = t_(n)
        x = lp(noise(n / SR), 4000) * 0.3 + np.sin(2 * np.pi * (200 + 500 * (t / max(t[-1], 1e-3)) ** 2) * t)
        out += (0.25 * x * (t / max(t[-1], 1e-3)) ** 2).astype(np.float32)
    elif kind == 'drop':
        k = 0
        while k * b < n:
            add(out, sfx('BOOM', 0.6), k * b, 0.55 if k % 2 == 0 else 0.35)
            ch = CHORDS[int((bar0 + k) // 2) % 4]
            for m in ch:
                add(out, lp(tone(NOTE(m), beat * 1.05, 'saw', a=0.05, r=2.0), 1800), k * b, 0.07)
                add(out, tone(NOTE(m + 12), beat * 1.05, 'sine', a=0.08, r=2.0, vib=0.6), k * b, 0.05)
            k += 1
    elif kind == 'hit':
        add(out, sfx('BOOM', 1.4), 0, 0.8)
        for m in CHORDS[0]:
            add(out, tone(NOTE(m), 1.6, 'saw', a=0.002, r=0.6), 0, 0.08)
    return out


# ------------------------------------------------------------------ sound effects by name
def sfx(name, dur=None):
    k = name.lower()
    if 'boom' in k:
        d = dur or 1.6
        t = t_(int(d * SR))
        x = np.sin(2 * np.pi * (90 * np.exp(-t * 3) + 32) * t) * np.exp(-t * 2.2) + 0.5 * lp(noise(d), 300) * np.exp(-t * 4)
        return (x * (0.6 if 'low' in k else 1.0)).astype(np.float32)
    if 'snap' in k:
        x = noise(0.08) * env(int(0.08 * SR), 0.0005, 0.015)
        return np.concatenate([x, tone(110 if 'deep' in k else 220, 0.3, r=0.1) * 0.5])
    if 'ring' in k and 'phone' in k:
        f = 700 if 'low' in k else 1200
        out = np.zeros(int(1.6 * SR), np.float32)
        for i in range(8):
            add(out, tone(f if i % 2 else f * 1.25, 0.09, r=0.06), i * 0.1 * SR, 0.4)
        return out
    if k == 'ring_cut':
        return tone(1200, 0.08, r=0.02) * 0.4
    if 'ringing' in k:
        return tone(3900, 2.5, a=0.05, r=1.2) * 0.12
    if any(w in k for w in ('click', 'tick', 'stamp', 'flash')):
        n = 3 if 'fast' in k else 1
        out = np.zeros(int(0.6 * SR), np.float32)
        for i in range(n):
            add(out, noise(0.012) * env(int(0.012 * SR), 0.0003, 0.004), i * 0.15 * SR, 0.6)
        return out[::-1].copy() if 'reverse' in k else out
    if any(w in k for w in ('bell', 'chime', 'ting', 'shimmer', 'sparkle', 'ping')):
        out = np.zeros(int(1.8 * SR), np.float32)
        for i, m in enumerate([84, 88, 91, 96] if 'chimes' in k or 'shimmer' in k else [88]):
            add(out, tone(NOTE(m), 1.4, 'box', r=0.6), i * 0.09 * SR, 0.2)
        return out
    if any(w in k for w in ('whoosh', 'portal', 'tear', 'slip', 'rip', 'swoosh')):
        d = 0.7
        t = t_(int(d * SR))
        x = lp(noise(d), 2500 if 'fire' not in k else 1200) * np.sin(np.pi * t / d) ** 2
        return x.astype(np.float32) * 0.5
    if any(w in k for w in ('wind', 'hiss', 'static', 'water', 'rumble', 'hum', 'magic')):
        d = dur or 3.0
        x = lp(noise(d), 300 if ('rumble' in k or 'dark' in k) else 1500)
        if 'hum' in k or 'magic' in k:
            t = t_(len(x)); x = 0.3 * x + np.sin(2 * np.pi * (110 + (40 * t if 'rise' in k else 0)) * t)
        fade = np.minimum(1, np.minimum(t_(len(x)), d - t_(len(x))) * 3)
        return (x * fade * 0.25).astype(np.float32)
    if any(w in k for w in ('thud', 'kneel', 'steps', 'clank', 'clang', 'gate', 'crack', 'crumble', 'debris', 'battle', 'glass', 'rattle')):
        out = np.zeros(int(1.2 * SR), np.float32)
        hits = 4 if any(w in k for w in ('steps', 'battle', 'debris', 'crumble')) else 1
        for i in range(hits):
            if 'clang' in k or 'clank' in k or 'gate' in k:
                x = sum(tone(f, 1.0, r=0.5) for f in (310, 487, 733)) * 0.3
            elif 'glass' in k or 'crack' in k:
                x = lp(noise(0.25), 6000) * env(int(0.25 * SR), 0.001, 0.05)
            else:
                x = tone(70, 0.25, r=0.08) + 0.3 * lp(noise(0.25), 500) * env(int(0.25 * SR), 0.001, 0.05)
            add(out, x, i * 0.22 * SR, 0.6)
        return out
    if any(w in k for w in ('spark', 'crackle', 'glitch', 'zap', 'beam', 'snikt')):
        d = 0.5
        x = noise(d) * (RNG.random(int(d * SR)) > 0.97) * 2 + (tone(900, d, 'saw', r=0.2) * 0.3 if ('zap' in k or 'beam' in k) else 0)
        return (x * 0.4).astype(np.float32)
    if any(w in k for w in ('pop', 'bubble', 'drip', 'bamf', 'sneeze', 'bark')):
        d = 0.25
        t = t_(int(d * SR))
        x = np.sin(2 * np.pi * (300 + 900 * t / d) * t) * env(len(t), 0.002, 0.06)
        if 'bark' in k or 'sneeze' in k:
            x = 0.6 * x + 0.4 * lp(noise(d), 1500) * env(len(t), 0.002, 0.06)
        return x.astype(np.float32) * 0.5
    if 'applause' in k:
        out = np.zeros(int(2.5 * SR), np.float32)
        for _ in range(140):
            add(out, noise(0.01) * env(int(0.01 * SR), 0.0003, 0.003), RNG.random() * 2.3 * SR, 0.25)
        return out
    if 'alarm' in k:
        out = np.zeros(int(2.0 * SR), np.float32)
        for i in range(4):
            add(out, tone(880 if i % 2 else 660, 0.25, 'saw', r=0.2) * 0.2, i * 0.5 * SR)
        return out
    if 'creak' in k:
        t = t_(int(0.8 * SR))
        return (0.2 * np.sign(np.sin(2 * np.pi * (60 + 30 * np.sin(2 * np.pi * 3 * t)) * t)) * np.sin(np.pi * t / 0.8)).astype(np.float32)
    if 'birds' in k:
        out = np.zeros(int(3 * SR), np.float32)
        for i in range(5):
            add(out, tone(2600 + 400 * RNG.random(), 0.08, r=0.04), (0.3 + i * 0.5 + RNG.random() * 0.2) * SR, 0.08)
        return out
    return tone(600, 0.15, r=0.05) * 0.2                      # unknown name: a soft blip, so the event is still heard


# ------------------------------------------------------------------ the mix
def read(path):
    with wave.open(str(path)) as w:
        n, sr, ch, sw = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
        a = np.frombuffer(w.readframes(n), '<i2').astype(np.float32).reshape(-1, ch).mean(1) / 32768
    if sr != SR:
        a = np.interp(np.linspace(0, len(a) - 1, int(len(a) * SR / sr)), np.arange(len(a)), a).astype(np.float32)
    return a


def reverb(x, wet=0.25):
    out = x.copy()
    for d, g in ((0.031, 0.5), (0.047, 0.4), (0.071, 0.33), (0.113, 0.25), (0.17, 0.18), (0.26, 0.12)):
        k = int(d * SR)
        out[k:] += wet * g * x[:-k]
    return out


def music_states(film):
    """Per shot: which cue plays."""
    states, held = [], 'none'
    for s in film['shots']:
        tag = (s.get('sound') or {}).get('music', '') or ''
        if tag in ('cut', 'hit', 'swell'):
            states.append(tag if tag != 'cut' else 'none')
        else:
            if tag:
                held = tag
            states.append(held)
    return states


def build(film, work, vo_report=None):
    work = Path(work)
    snd = work / 'sound'
    snd.mkdir(parents=True, exist_ok=True)
    N = int(film['frames'] / FPS * SR) + SR
    music = np.zeros(N, np.float32)
    beat = 60.0 / film['tempo_bpm']
    ext = snd / 'music.wav'
    if ext.exists():
        m = read(ext)[:N]
        music[:len(m)] += m
    else:
        states = music_states(film)
        for s, st in zip(film['shots'], states):
            if st == 'none':
                continue
            a, b = int(s['f0'] / FPS * SR), int(s['f1'] / FPS * SR)
            music[a:b] += cue(st, b - a, beat, s['f0'] / FPS / beat)[:b - a]
        music = lp(music, 7000)
    fx = np.zeros(N, np.float32)
    for s in film['shots']:
        for e in (s.get('sound') or {}).get('sfx', []):
            add(fx, sfx(e['name']), e['frame'] / FPS * SR, 0.7)
    vox = np.zeros(N, np.float32)
    for s in film['shots']:
        p = work / 'vo' / ('%s.wav' % s['id'])
        if p.exists():
            v = read(p)
            if s.get('source') == 'card' or s.get('look') == 'dark':
                v = reverb(v, 0.25 if s.get('source') == 'card' else 0.12)
            add(vox, v, (s['f0'] + 4) / FPS * SR, 1.0)
    env_v = lp(np.abs(vox), 8) > 0.01                     # where the voice speaks
    duck = 1 - 0.75 * lp(env_v.astype(np.float32), 6)      # about -12 dB under the voice
    mix = 0.9 * vox + music * duck + fx
    mix = mix[:int(film['frames'] / FPS * SR)]
    peak = np.max(np.abs(mix)) or 1
    mix = mix / peak * 0.89
    dst = snd / 'mix.wav'
    with wave.open(str(dst), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ep', default='A01')
    ap.add_argument('--work', default='')
    a = ap.parse_args()
    film = json.loads((HERE / 'films' / ('%s.json' % a.ep)).read_text(encoding='utf-8'))
    print(build(film, a.work or (PKG / 'work' / a.ep)))


if __name__ == '__main__':
    main()
