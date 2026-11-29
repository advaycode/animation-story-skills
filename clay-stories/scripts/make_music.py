"""Synthesize an original music bed (no samples, no third-party tracks).

Moods (measured targets from the crawl: beds sat around 112-136 BPM, mid-heavy, melody-led):
  quirky - 120 BPM pizzicato + marimba bounce, major key
  tense  - 120 BPM low minor pulse with sparse high ticks
  sad    - 60 BPM soft minor arpeggio
  none   - silence
Usage: python scripts/make_music.py out.wav quirky:12 tense:8 sad:6 [--seed 7]
Mood changes land on bar lines where possible and are crossfaded.
"""
import sys, wave
import numpy as np

SR = 44100
BEAT = 0.5  # 120 BPM


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def tone(m, dur, kind):
    t = np.arange(int(SR * dur)) / SR
    f = hz(m)
    if kind == "pluck":   # pizzicato string: bright attack, quick decay
        y = sum(np.sin(2 * np.pi * f * h * t) / h for h in (1, 2, 3, 4)) * np.exp(-t * 9)
    elif kind == "mallet":  # marimba: fundamental + 4th harmonic that dies fast
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 6) + 0.4 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 30)
    elif kind == "bass":
        y = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t * 5)
    elif kind == "pad":
        y = (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t)) * np.minimum(1, t * 4) * np.exp(-t * 1.2)
    else:  # tick
        y = np.sin(2 * np.pi * f * t) * np.exp(-t * 40)
    a = min(len(y), int(SR * 0.004))
    y[:a] *= np.linspace(0, 1, a)
    return y


def put(buf, y, at, gain):
    i = int(at * SR)
    if i >= len(buf):
        return
    y = y[: len(buf) - i]
    buf[i:i + len(y)] += y * gain


def render(mood, secs, rng):
    buf = np.zeros(int(SR * secs) + SR)
    if mood == "none":
        return buf[: int(SR * secs)]
    bars = int(secs / (BEAT * 4)) + 1
    if mood == "quirky":
        prog = [(60, [64, 67, 72]), (57, [60, 64, 69]), (53, [57, 60, 65]), (55, [59, 62, 67])]  # C Am F G
        scale = [72, 74, 76, 79, 81, 84]
        for b in range(bars):
            root, chord = prog[b % 4]
            t0 = b * 4 * BEAT
            for k in range(4):
                put(buf, tone(root - 12 if k % 2 == 0 else root - 5, 0.4, "bass"), t0 + k * BEAT, 0.5)
                for n in chord:  # off-beat pizzicato stabs
                    put(buf, tone(n, 0.25, "pluck"), t0 + k * BEAT + BEAT / 2, 0.16)
            for k in range(8):  # hopping marimba line, with rests
                if rng.random() < 0.62:
                    put(buf, tone(int(rng.choice(scale)), 0.3, "mallet"), t0 + k * BEAT / 2 + (0.03 if k % 2 else 0), 0.3)
    elif mood == "tense":
        for b in range(bars):
            t0 = b * 4 * BEAT
            root = [45, 45, 44, 43][b % 4]
            for k in range(8):
                put(buf, tone(root, 0.22, "bass"), t0 + k * BEAT / 2, 0.55 if k % 2 == 0 else 0.3)
            put(buf, tone(root + 24, 2.0, "pad"), t0, 0.12)
            for k in (3, 6):
                if rng.random() < 0.7:
                    put(buf, tone(int(rng.choice([81, 87, 88])), 0.1, "tick"), t0 + k * BEAT / 2, 0.2)
    elif mood == "sad":
        prog = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]  # Am F C G
        for b in range(bars):
            t0 = b * 4 * BEAT
            ch = prog[b % 4]
            put(buf, tone(ch[0] - 12, 2.0, "pad"), t0, 0.3)
            for k in range(4):  # one note per beat at half-time feel
                put(buf, tone(ch[k % 4] + (12 if k == 3 else 0), 1.2, "mallet"), t0 + k * BEAT, 0.3)
    return buf[: int(SR * secs)]


def build(segments, seed=7):
    rng = np.random.default_rng(seed)
    out = np.zeros(int(SR * sum(s for _, s in segments)))
    at, xf = 0, int(SR * 0.25)
    for mood, secs in segments:
        y = render(mood, secs + 0.25, rng)
        y[:xf] *= np.linspace(0, 1, xf)
        y[-xf:] *= np.linspace(1, 0, xf)
        y = y[: len(out) - at]
        out[at:at + len(y)] += y
        at += int(SR * secs)
    peak = np.max(np.abs(out)) or 1
    return out / peak * 0.8


def write(path, y):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def merge(segments):
    m = []
    for mood, secs in segments:
        if m and m[-1][0] == mood:
            m[-1][1] += secs
        else:
            m.append([mood, secs])
    return [(a, b) for a, b in m]


if __name__ == "__main__":
    a = sys.argv[1:]
    seed = int(a[a.index("--seed") + 1]) if "--seed" in a else 7
    segs = [(x.split(":")[0], float(x.split(":")[1])) for x in a[1:] if ":" in x]
    write(a[0], build(merge(segs), seed))
    print(f"OK: {a[0]} {sum(s for _, s in segs):.1f}s")
