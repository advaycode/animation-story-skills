"""Building blocks for a short's own soundtrack: impacts, scrapes, swells, booms, held chords.

The reels the author sent mostly carry "Original audio": a soundtrack built from effects placed on the
action, quiet before the payoff and loud on it. These are the pieces for doing the same here, made
from scratch with numpy (nothing sampled, nothing downloaded). A short's sound.py lays them on a
timeline with Track.put().
"""
import numpy as np

SR = 44100


def _t(d):
    return np.arange(int(SR * d)) / SR


def _noise(d, seed):
    return np.random.default_rng(seed).standard_normal(int(SR * d))


def _lp(y, hz):
    """One-pole low-pass, run twice for a steeper slope."""
    from scipy.signal import lfilter
    a = 1 - np.exp(-2 * np.pi * hz / SR)
    for _ in range(2):
        y = lfilter([a], [1, a - 1], y)
    return y


def _hp(y, hz):
    return y - _lp(y, hz)


def _bp(y, lo, hi):
    return _hp(_lp(y, hi), lo)


def _env(d, attack, decay):
    t = _t(d)
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / decay)


def _norm(y, peak=1.0):
    m = np.max(np.abs(y)) or 1.0
    return y / m * peak


def thunk(strength=1.0, seed=1, sharp=False):
    """An axe biting wood: a low thump, a woody knock and a click. sharp=True adds the crack of a
    clean cut and a longer, deeper thump."""
    d = 0.5 if sharp else 0.3
    t = _t(d)
    r = np.random.default_rng(seed)
    f = 150 * (1 + 0.06 * (r.random() - 0.5))
    knock = np.sin(2 * np.pi * (f * 1.6 * np.exp(-t * 30) + f) * t) * np.exp(-t / 0.045)
    thump = np.sin(2 * np.pi * (70 * np.exp(-t * 12) + (42 if sharp else 55)) * t) * np.exp(-t / (0.16 if sharp else 0.07))
    click = _bp(_noise(d, seed), 700, 3200) * _env(d, 0.001, 0.018)
    y = 0.8 * knock + (1.2 if sharp else 0.6) * thump + 0.5 * click
    if sharp:
        y += 0.9 * _bp(_noise(d, seed + 7), 1200, 6500) * _env(d, 0.0005, 0.03)
    return _norm(y) * strength


def scrape(up=True, seed=1):
    """A whetstone along a blade: a soft band of hiss whose pitch slides."""
    d = 0.22
    n = _noise(d, seed)
    t = _t(d)
    sweep = np.linspace(0.0, 1.0, len(t)) if up else np.linspace(1.0, 0.0, len(t))
    lo, hi = _bp(n, 2500, 5000), _bp(n, 4500, 9000)
    y = lo * (1 - sweep) + hi * sweep
    return _norm(y * np.sin(np.pi * t / d) ** 1.5) * 0.9


def ting(seed=1):
    """A small bright ring, as light catches a sharp edge."""
    d = 0.9
    t = _t(d)
    y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / dec) for f, a, dec in ((2637, 1.0, 0.22), (3951, 0.5, 0.16), (5274, 0.25, 0.1)))
    return _norm(y * np.minimum(1, t / 0.002))


def swell(d, f0=73.4, f1=146.8, seed=3):
    """A rising swell: low tone and wind climbing in pitch and level, to be cut off by a boom."""
    t = _t(d)
    u = t / d
    ph = 2 * np.pi * np.cumsum(f0 * (f1 / f0) ** u) / SR
    tone = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)
    wind = _bp(_noise(d, seed), 200, 1800) * (0.3 + 0.7 * u)
    return _norm((tone * 0.8 + wind * 0.6) * u ** 2.2)


def creak(d, seed=5):
    """Wood giving way: a groan that sinks in pitch, with cracks coming faster and faster."""
    t = _t(d)
    u = t / d
    f = 95 - 35 * u
    ph = 2 * np.pi * np.cumsum(f) / SR
    groan = np.sign(np.sin(ph)) * 0.5 + np.sin(ph)
    groan = _lp(groan, 900) * (0.4 + 0.6 * np.sin(2 * np.pi * 9 * t) ** 2) * (0.3 + 0.7 * u)
    y = groan * 0.7
    r = np.random.default_rng(seed)
    at = 0.0
    while at < d - 0.05:
        k = _bp(_noise(0.05, int(r.integers(1, 9999))), 900, 6000) * _env(0.05, 0.0005, 0.012)
        i = int(at * SR)
        y[i:i + len(k)] += k[: len(y) - i] * (0.5 + 0.9 * at / d)
        at += max(0.035, 0.22 * (1 - at / d) ** 1.5 * (0.6 + 0.8 * r.random()))
    return _norm(y)


def boom(seed=9):
    """Something heavy landing: a deep drop in pitch, a long rumble, a slap of air."""
    d = 2.2
    t = _t(d)
    ph = 2 * np.pi * np.cumsum(34 + 62 * np.exp(-t * 7)) / SR
    sub = np.sin(ph) * np.exp(-t / 0.55)
    rumble = _lp(_noise(d, seed), 160) * np.exp(-t / 0.7) * 2.5
    slap = _bp(_noise(d, seed + 1), 150, 2500) * _env(d, 0.001, 0.09)
    rustle = _bp(_noise(d, seed + 2), 2500, 9000) * np.exp(-((t - 0.25) / 0.3) ** 2) * 0.25
    return _norm(np.tanh(1.6 * (sub * 1.2 + rumble * 0.6)) + slap * 0.8 + rustle)


def thud(seed=2):
    d = 0.35
    t = _t(d)
    return _norm(np.sin(2 * np.pi * (60 * np.exp(-t * 10) + 48) * t) * np.exp(-t / 0.09) + 0.3 * _bp(_noise(d, seed), 200, 1500) * _env(d, 0.001, 0.03))


def drone(d, notes=(38, 45), seed=4):
    """A low held sound with slow movement: the room tone of a serious short. Notes are MIDI numbers."""
    t = _t(d)
    y = np.zeros(len(t))
    for i, m in enumerate(notes):
        f = 440 * 2 ** ((m - 69) / 12)
        wob = 1 + 0.004 * np.sin(2 * np.pi * (0.17 + 0.05 * i) * t + i)
        ph = 2 * np.pi * np.cumsum(f * wob) / SR
        y += (np.sin(ph) + 0.35 * np.sin(2 * ph + 0.3) + 0.12 * np.sin(3 * ph)) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * t + i * 2))
    y += _bp(_noise(d, seed), 150, 900) * 0.12
    return _norm(y)


def chord(d, notes=(50, 57, 62, 66), attack=0.5):
    """A held chord that swells in and dies away: the breath out after the payoff."""
    t = _t(d)
    y = np.zeros(len(t))
    for i, m in enumerate(notes):
        f = 440 * 2 ** ((m - 69) / 12)
        for det in (-0.25, 0.25):
            ph = 2 * np.pi * (f * (1 + det / 100)) * t + i
            y += np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph)
    return _norm(_lp(y, 2400) * np.minimum(1, t / attack) * np.exp(-np.maximum(0, t - attack) / (d * 0.45)))


class Track:
    """A timeline of sound. put(sound, at, gain_db) mixes a piece in; fade(a, b, to_db) rides the level."""

    def __init__(self, seconds):
        self.n = int(seconds * SR)
        self.y = np.zeros(self.n + SR * 3)

    def put(self, y, at, db=0.0):
        s = int(max(0.0, at) * SR)
        y = y[: len(self.y) - s]
        self.y[s:s + len(y)] += y * 10 ** (db / 20)

    def out(self, peak=0.95, fade_out=0.4):
        y = self.y[: self.n].copy()
        f = int(fade_out * SR)
        y[-f:] *= np.linspace(1, 0, f)
        m = np.max(np.abs(y)) or 1.0
        return y / m * peak if m > peak else y


def shaped(y, points):
    """Ride a sound's level through (seconds, dB) points, straight lines between them."""
    t = np.arange(len(y)) / SR
    ts, ds = zip(*points)
    return y * 10 ** (np.interp(t, ts, ds) / 20)
