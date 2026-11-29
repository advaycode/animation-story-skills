"""Synthesized sound effects (numpy only, no samples). Each returns mono float array at SR."""
import numpy as np

SR = 44100


def _t(d):
    return np.arange(int(SR * d)) / SR


def _noise(d, seed=1):
    return np.random.default_rng(seed).uniform(-1, 1, int(SR * d))


def _lp(y, k):  # crude one-pole low-pass, k in 0..1 (lower = darker)
    out = np.empty_like(y)
    a = 0.0
    for i, v in enumerate(y):
        a += k * (v - a)
        out[i] = a
    return out


def thud():
    t = _t(0.35)
    return np.sin(2 * np.pi * (90 * np.exp(-t * 9) + 45) * t) * np.exp(-t * 11)


def pop():
    t = _t(0.12)
    return np.sin(2 * np.pi * (300 + 900 * t / 0.12) * t) * np.exp(-t * 30)


def ding():
    t = _t(1.0)
    return (np.sin(2 * np.pi * 1320 * t) + 0.5 * np.sin(2 * np.pi * 2640 * t)) * np.exp(-t * 4) * 0.7


def chime():
    t = _t(1.6)
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (2.2 + i)) for i, f in enumerate((523, 659, 784, 1046))) * 0.3


def whoosh():
    t = _t(0.45)
    env = np.sin(np.pi * t / 0.45) ** 2
    return _lp(_noise(0.45, 3), 0.18) * env * 1.6


def paper():
    t = _t(0.3)
    return _noise(0.3, 5) * (np.abs(np.sin(2 * np.pi * 23 * t)) ** 6) * np.exp(-t * 5) * 0.8


def creak():
    t = _t(0.7)
    f = 320 + 120 * np.sin(2 * np.pi * 2.2 * t)
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 * np.sin(np.pi * t / 0.7)


def sparkle():
    t = _t(0.9)
    y = np.zeros_like(t)
    for i, f in enumerate((1568, 2093, 2637, 3136, 3951)):
        s = int(i * 0.09 * SR)
        tt = t[: len(t) - s]
        y[s:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9) * 0.4
    return y


def steps():
    y = np.zeros(int(SR * 1.0))
    for i in range(4):
        s = int(i * 0.24 * SR)
        k = thud()[: int(SR * 0.12)] * 0.7
        y[s:s + len(k)] += k
    return y


def boom():
    t = _t(1.0)
    return (np.sin(2 * np.pi * (60 * np.exp(-t * 3) + 30) * t) + 0.4 * _lp(_noise(1.0, 7), 0.05)) * np.exp(-t * 4)


def whistle():
    t = _t(0.5)
    return np.sin(2 * np.pi * (2300 + 60 * np.sin(2 * np.pi * 28 * t)) * t) * np.minimum(1, t * 30) * np.exp(-t * 3) * 0.5


def bell():
    t = _t(1.8)
    return sum(np.sin(2 * np.pi * f * t) * a for f, a in ((440, 1), (880, 0.6), (1318, 0.35), (2217, 0.2))) * np.exp(-t * 2.2) * 0.4


def tick():
    t = _t(0.05)
    return np.sin(2 * np.pi * 2200 * t) * np.exp(-t * 90)


def gasp():
    t = _t(0.4)
    return _lp(_noise(0.4, 11), 0.5) * np.minimum(1, t * 12) * np.exp(-t * 6) * 0.9


def sting():  # two-note "dun-dun" for reveals
    t = _t(1.2)
    y = np.zeros_like(t)
    for s0, f in ((0.0, 196), (0.32, 147)):
        s = int(s0 * SR)
        tt = t[: len(t) - s]
        y[s:] += (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2 * tt) + 0.3 * np.sin(2 * np.pi * f * 3 * tt)) * np.exp(-tt * 3.5) * 0.4
    return y


def rattle():
    y = np.zeros(int(SR * 0.6))
    for i in range(9):
        s = int((i * 0.06 + 0.01 * (i % 3)) * SR)
        k = tick() * (1 - i / 12)
        y[s:s + len(k)] += k
    return y


SFX = {f.__name__: f for f in (thud, pop, ding, chime, whoosh, paper, creak, sparkle, steps, boom, whistle, bell, tick, gasp, sting, rattle)}
