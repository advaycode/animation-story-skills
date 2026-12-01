"""The sound of the saved story reels (research/SAVED_REELS_STYLES.md, rules S1-S5):
  S1 one continuous bed per Short, lifting at the story turns, never switching per shot
  S2 the bed sits 16 dB under the voice while he talks and comes up to about -10 dB in the gaps (ours was -5)
  S4 calm mid-low narrator, cleaned up: high-pass, presence lift, gentle compression
  S5 sound effects land on the cuts and the meter changes; hard music drop-outs on the two 'snap' beats
Master: -14 LUFS integrated, -1 dBTP (ffmpeg loudnorm, two passes).

    python kit/mix.py shorts/K01_doom_right        -> work/mix.wav
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy import signal

short = Path(sys.argv[1]).resolve()
story = json.loads((short / 'story.json').read_text(encoding='utf-8'))
T = json.loads((short / 'work' / 'timing.json').read_text(encoding='utf-8'))
SR = 48000
N = int(T['total_sec'] * SR) + SR // 2
rng = np.random.default_rng(7)
shots = {s['id']: s for s in story['shots']}


def load(p):
    w, sr = sf.read(p, always_2d=True)
    w = w.mean(axis=1)
    if sr != SR:
        w = signal.resample_poly(w, SR, sr)
    return w.astype(np.float32)


def db(x):
    return 10 ** (x / 20)


def rms(x):
    return float(np.sqrt(np.mean(x ** 2) + 1e-12))


def biquad_peak(x, f0, gain_db, q=1.0):
    A = 10 ** (gain_db / 40)
    w0 = 2 * np.pi * f0 / SR
    al = np.sin(w0) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w0), 1 - al * A]
    a = [1 + al / A, -2 * np.cos(w0), 1 - al / A]
    return signal.lfilter(b, a, x).astype(np.float32)


def envelope(x, att=0.01, rel=0.25):
    a = np.abs(x)
    a = signal.lfilter([1], [1, -np.exp(-1 / (SR * 0.02))], a) * (1 - np.exp(-1 / (SR * 0.02)))
    out = np.zeros_like(a)
    ka, kr = np.exp(-1 / (SR * att)), np.exp(-1 / (SR * rel))
    e = 0.0
    step = 32
    for i in range(0, len(a), step):
        v = a[i]
        e = ka * e + (1 - ka) * v if v > e else kr ** step * e + (1 - kr ** step) * v
        out[i:i + step] = e
    return out


# ------------------------------------------------------------------ voice
voice = np.zeros(N, np.float32)
for s in T['shots']:
    w = load(short / 'work' / 'vo' / f"{s['id']}.wav")
    i = int(s['vo_at'] * SR)
    voice[i:i + len(w)] += w[:N - i]
b, a_ = signal.butter(2, 85 / (SR / 2), 'high')
voice = signal.lfilter(b, a_, voice).astype(np.float32)
voice = biquad_peak(voice, 3200, 2.5, 0.9)
voice = biquad_peak(voice, 220, 1.5, 0.8)                          # a little chest for the low narrator
env = envelope(voice, 0.005, 0.12)
thr = np.percentile(env[env > 1e-4], 70) if np.any(env > 1e-4) else 0.1
gain = np.where(env > thr, (thr / np.maximum(env, 1e-9)) ** (1 - 1 / 2.5), 1.0)  # 2.5:1 above the 70th percentile
voice = voice * gain.astype(np.float32)
talk = voice[np.abs(voice) > 1e-4]
vl = rms(talk) if len(talk) else 0.1
voice *= 0.12 / vl                                                 # voice speech RMS ~ -18 dBFS before master

# ------------------------------------------------------------------ music bed
bed = load(short / 'work' / 'music' / 'bed.wav')
if len(bed) < N:
    reps = int(np.ceil(N / len(bed)))
    bed = np.concatenate([bed] * reps)
bed = bed[:N]
MX = story.get('mix', {})          # per-series sound: In This Town keeps the bed ~7 dB under the voice; wordless sims are bed-led
bed *= (0.12 * db(MX.get('bed_db', -12))) / max(rms(bed), 1e-6)   # bed level re voice when nobody speaks
speech = envelope(voice, 0.02, 0.35)
sp = np.clip(speech / (np.percentile(speech[speech > 1e-4], 50) + 1e-9), 0, 1) if np.any(speech > 1e-4) else np.zeros(N)
duck_db = MX.get('duck_db', -6.0) * sp                                                # -10 -> -16 dB re voice while talking
auto_db = np.zeros(N, np.float32)
M = story['music']
starts = {s['id']: int(s['start'] * SR) for s in T['shots']}
ends = {s['id']: int((s['start'] + s['sec']) * SR) for s in T['shots']}
ids = [s['id'] for s in T['shots']]
for sid in [x for x in M.get('lifts', []) if x in starts]:                                     # +3 dB from that turn on, eased over 1 s
    i = starts[sid]
    ramp = np.clip((np.arange(N) - i) / SR, 0, 1)
    auto_db += 3.0 * ramp
cut = np.ones(N, np.float32)
for sid in [x for x in M.get('drop_out', []) if x in starts]:                        # hard drop-outs on the snap beats
    i, j = starts[sid], ends[sid]
    if sid == ids[-1]:
        cut[i:] = np.linspace(1, 0, N - i) ** 1.5
    else:
        cut[i:j] = 0.0
        k = min(N, j + int(0.6 * SR))
        cut[j:k] = np.linspace(0, 1, k - j)
fade = np.clip(np.arange(N) / (0.25 * SR), 0, 1)
bed = bed * db(duck_db + auto_db).astype(np.float32) * cut * fade


# ------------------------------------------------------------------ sound effects (synthesised, kept under the voice)
def t_(sec):
    return np.arange(int(sec * SR)) / SR


def noise(sec):
    return rng.standard_normal(int(sec * SR)).astype(np.float32)


def lp(x, f):
    b, a = signal.butter(2, min(f, SR / 2 - 100) / (SR / 2))
    return signal.lfilter(b, a, x).astype(np.float32)


def bp(x, lo, hi):
    b, a = signal.butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band')
    return signal.lfilter(b, a, x).astype(np.float32)


def sfx(name, at_i=0):
    if name in ('hit', 'hit_low', 'hit_soft'):
        t = t_(1.2)
        f = 55 if name != 'hit_soft' else 70
        body = np.sin(2 * np.pi * (f + 60 * np.exp(-t * 18)) * t) * np.exp(-t * (3.5 if name == 'hit_low' else 5))
        click = lp(noise(1.2), 3500) * np.exp(-t * 40) * 0.6
        g = 0.9 if name == 'hit' else (0.8 if name == 'hit_low' else 0.4)
        return (body + click) * g
    if name == 'whoosh':
        t = t_(0.7)
        x = noise(0.7)
        env = np.sin(np.pi * np.clip(t / 0.7, 0, 1)) ** 2
        return bp(x, 400, 2600) * env * 0.35
    if name == 'boom':
        t = t_(3.5)
        sub = np.sin(2 * np.pi * (38 + 40 * np.exp(-t * 4)) * t) * np.exp(-t * 1.1)
        rumble = lp(noise(3.5), 300) * np.exp(-t * 1.0) * 1.2
        crack = lp(noise(3.5), 6000) * np.exp(-t * 14) * 0.5
        return (sub + rumble + crack) * 0.9
    if name == 'rumble':
        t = t_(3.0)
        return lp(noise(3.0), 140) * np.sin(np.pi * t / 3.0) * 1.6
    if name == 'magic':
        t = t_(1.6)
        x = sum(np.sin(2 * np.pi * f * t + i) * np.exp(-((t - 0.15 * i) * 6) ** 2) for i, f in enumerate((880, 1175, 1480, 1760, 2350)))
        return (x * 0.12 + bp(noise(1.6), 3000, 9000) * np.exp(-t * 3) * 0.08).astype(np.float32)
    if name == 'ignite':
        t = t_(0.9)
        x = bp(noise(0.9), 300, 4000) * np.clip(t / 0.25, 0, 1) * np.exp(-np.clip(t - 0.25, 0, None) * 6)
        hum = np.sin(2 * np.pi * 110 * t) * np.clip((t - 0.2) / 0.1, 0, 1) * np.exp(-np.clip(t - 0.3, 0, None) * 3) * 0.3
        return (x * 0.4 + hum).astype(np.float32)
    if name == 'wind':
        t = t_(4.0)
        x = bp(noise(4.0), 300, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t)) * np.sin(np.pi * t / 4.0)
        return x * 0.22
    if name == 'crowd':
        t = t_(3.5)
        x = bp(noise(3.5), 250, 1800) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.3 * t + np.sin(t * 7))))
        return x * 0.16 * np.sin(np.pi * t / 3.5)
    if name in ('riser', 'swell'):
        sec = 1.6 if name == 'riser' else 2.4
        t = t_(sec)
        x = bp(noise(sec), 500, 6000) * (t / sec) ** 2.5
        tone = np.sin(2 * np.pi * (200 + 400 * (t / sec) ** 2) * t) * (t / sec) ** 3 * 0.15
        return (x * 0.35 + tone).astype(np.float32)
    if name == 'record_stop':
        i = at_i
        src = bed_raw[max(0, i - int(0.5 * SR)):i]
        if len(src) < 10:
            return np.zeros(10, np.float32)
        out = signal.resample(src, int(len(src) * 1.8)) * np.linspace(1, 0, int(len(src) * 1.8))
        return out.astype(np.float32) * 1.2
    if name == 'stomp':
        t = t_(1.4)
        thump = np.sin(2 * np.pi * (45 + 50 * np.exp(-t * 15)) * t) * np.exp(-t * 4)
        clank = bp(noise(1.4), 1500, 5000) * np.exp(-t * 18) * 0.4
        return (thump + clank) * 0.9
    if name in ('drone_in', 'drone_low'):
        sec = 3.0
        t = t_(sec)
        f = 73.4 if name == 'drone_in' else 55
        x = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t + 0.3) + 0.3 * np.sin(2 * np.pi * (f * 2 + 0.7) * t))
        return x * np.clip(t / 0.4, 0, 1) * np.clip((sec - t) / 1.0, 0, 1) * 0.18
    if name == 'heartbeat':                     # lub-dub, for the sims' tension beats
        t = t_(1.0)
        def thump(t0, f, g):
            u = np.clip(t - t0, 0, None)
            return np.sin(2 * np.pi * f * u) * np.exp(-u * 18) * (t >= t0) * g
        return ((thump(0.0, 52, 1.0) + thump(0.22, 46, 0.7)) * 1.1).astype(np.float32)
    if name == 'tick':
        t = t_(0.08)
        return (bp(noise(0.08), 2000, 7000) * np.exp(-t * 90) * 0.7).astype(np.float32)
    if name == 'pop':                           # comedic pop for town reveals
        t = t_(0.25)
        return (np.sin(2 * np.pi * (900 - 2400 * t) * t) * np.exp(-t * 28) * 0.5).astype(np.float32)
    if name == 'boing':
        t = t_(0.7)
        return (np.sin(2 * np.pi * (180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t * 3)) * t) * np.exp(-t * 4) * 0.45).astype(np.float32)
    if name in ('ding', 'cash'):
        t = t_(1.2)
        x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((1568, 3), (2093, 4), (3136, 6)))
        if name == 'cash':
            x = x + bp(noise(1.2), 3000, 9000) * np.exp(-t * 12) * 0.6
        return (x * 0.18).astype(np.float32)
    if name == 'cheer':
        t = t_(3.0)
        x = bp(noise(3.0), 300, 3500) * (0.7 + 0.3 * np.abs(np.sin(2 * np.pi * 4 * t))) * np.clip(t / 0.3, 0, 1) * np.clip((3 - t) / 1.2, 0, 1)
        return (x * 0.45).astype(np.float32)
    if name == 'swish':
        t = t_(0.45)
        return (bp(noise(0.45), 1200, 8000) * np.sin(np.pi * t / 0.45) ** 3 * 0.5).astype(np.float32)
    if name == 'splash':
        t = t_(1.5)
        return (bp(noise(1.5), 300, 5000) * np.exp(-t * 3) * 0.6).astype(np.float32)
    if name == 'alarm':
        t = t_(2.0)
        return (np.sign(np.sin(2 * np.pi * (880 if True else 0) * t)) * (np.sin(2 * np.pi * 2 * t) > 0) * 0.08).astype(np.float32)
    return np.zeros(10, np.float32)


bed_raw = load(short / 'work' / 'music' / 'bed.wav')
bed_raw = np.concatenate([bed_raw] * int(np.ceil(N / len(bed_raw))))[:N] * (0.12 * db(-12)) / max(rms(bed_raw), 1e-6)
fx = np.zeros(N, np.float32)
first = T['shots'][0]['id']
for s in T['shots']:
    specs = list(shots[s['id']].get('sfx', []))
    if s['id'] == first and not specs:
        specs = ['boom@0', 'whoosh@0']          # the hook hits on frame 1: picture flash + title slam + impact together
    elif story.get('cut_sfx', True) and not specs:
        specs = ['hit_soft@0']                  # a light tick on every cut keeps quick switches feeling intentional
    for spec in specs:
        name, at = (spec.split('@') + ['0'])[:2]
        i = int((s['start'] + float(at)) * SR)
        x = sfx(name, i)
        if i >= N:
            continue
        fx[i:i + len(x)] += x[:N - i] * 0.12 * db(MX.get('fx_db', 0))

mix = voice + bed + fx
pre = short / 'work' / 'premix.wav'
sf.write(pre, np.clip(mix, -1, 1).astype(np.float32), SR, subtype='FLOAT')
# two-pass loudnorm to -14 LUFS / -1 dBTP
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', str(pre), '-af', 'loudnorm=I=-14:TP=-1:LRA=9:print_format=json', '-f', 'null', '-'],
                   capture_output=True, text=True, errors='replace')
js = r.stderr[r.stderr.rfind('{'):r.stderr.rfind('}') + 1]
m = json.loads(js)
af = ('loudnorm=I=-14:TP=-1:LRA=9:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:'
      'measured_thresh={input_thresh}:offset={target_offset}:linear=true').format(**m)
out = short / 'work' / 'mix.wav'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(pre), '-af', af, '-ar', '48000', str(out)], check=True)
vr, br = rms(voice[np.abs(voice) > 1e-4]), rms(bed[bed != 0])
print('MIX DONE  in=%.1f LUFS  voice/bed %.1f dB  ->' % (float(m['input_i']), 20 * np.log10(vr / max(br, 1e-9))), out)
