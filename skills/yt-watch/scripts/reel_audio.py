"""Listen to a reel's sound as carefully as reel mode looks at its picture.

  python reel_audio.py <cache folder or media file> [--events 8.0:rock_breaks,5.6:quits]

Reads the audio (audio.* or the video's own track), and shots.json / transcript.txt when they are in
the folder. Writes, beside the media:

  audio.md   tempo and beat clarity, key, sections (where the track changes and how), the biggest
             rise and fall, silences, a half-second level table, every cut measured against the beat,
             and the loud hits that are not on the beat (usually sound effects)
  audio.png  one picture to read: spectrogram with the beats, sections, cuts and events drawn on it,
             the bass / mid / high levels, and the onset strength

Claude cannot hear. This turns the sound into numbers and a picture that show what a listener
would notice: where it builds, where it drops, where it goes quiet, and whether the edit is cut
to it. It does not name the track; get that from the post itself.
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path

import numpy as np

HOP, NFFT, SR = 512, 2048, 22050
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
MAJOR = np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88])
MINOR = np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17])


def ts(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def load(media):
    import soundfile as sf
    with tempfile.TemporaryDirectory() as d:
        wav = Path(d) / "a.wav"
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(media), "-vn", "-ac", "1", "-ar", str(SR), str(wav)],
                           capture_output=True, text=True)
        if r.returncode or not wav.exists():
            return None
        y, sr = sf.read(str(wav), dtype="float32")
    return y if len(y) > SR // 2 else None


def find_media(target):
    p = Path(target)
    if p.is_file():
        return p, p.parent
    for name in ("audio.m4a", "audio.mp3", "audio.webm", "audio.opus", "audio.wav"):
        if (p / name).exists():
            return p / name, p
    vids = sorted(p.glob("video.*"))
    return (vids[0] if vids else None), p


def db(x, ref):
    return 10 * np.log10(np.maximum(x, 1e-12) / max(ref, 1e-12))


def tempo_beats(oenv, fps):
    """Tempo from the autocorrelation of the onset strength (60 to 200 BPM, leaning to 120), then
    beats by dynamic programming (Ellis 2007): the beat train that hits the strongest onsets while
    keeping an even spacing."""
    x = np.maximum(oenv - np.mean(oenv), 0.0)
    n = len(x)
    if n < 8 or not x.any():
        return 120.0, np.array([], dtype=int)
    ac = np.correlate(x, x, mode="full")[n - 1:]
    lags = np.arange(1, min(n, int(fps * 60 / 55)))
    bpm = 60.0 * fps / lags
    ok = (bpm >= 60) & (bpm <= 200)
    if not ok.any():
        return 120.0, np.array([], dtype=int)
    score = ac[lags] * np.exp(-0.5 * (np.log2(bpm / 120.0) / 0.9) ** 2)
    score[~ok] = -np.inf
    lag = int(lags[int(np.argmax(score))])
    period = lag
    local = x / (np.std(x) + 1e-9)
    win = np.arange(-2 * period, -max(1, period // 2) + 1)
    txwt = -100.0 * np.log(-win / period) ** 2
    cum, back = local.copy(), -np.ones(n, dtype=int)
    for i in range(n):
        j = i + win
        v = j >= 0
        if v.any():
            sc = txwt[v] + cum[j[v]]
            b = int(np.argmax(sc))
            cum[i] = sc[b] + local[i]
            back[i] = j[v][b]
    i = int(np.argmax(cum[-period:])) + n - period
    beats = [i]
    while back[i] >= 0:
        i = int(back[i])
        beats.append(i)
    beats = np.array(beats[::-1], dtype=int)
    if len(beats) > 3:  # the measured spacing is a better tempo than the lag, which is a whole number of frames
        return 60.0 * fps / float(np.median(np.diff(beats))), beats
    return 60.0 * fps / lag, beats


def novelty_peaks(F, k, min_gap):
    """Where the sound changes character: peaks of a checkerboard kernel slid along the
    self-similarity of the features (Foote 2000). Returns up to k column indexes."""
    n = F.shape[1]
    if n < 24 or k < 1:
        return []
    U = F / (np.linalg.norm(F, axis=0, keepdims=True) + 1e-9)
    sim = U.T @ U
    half = min(16, n // 4)
    g = np.outer(np.hanning(2 * half), np.hanning(2 * half))
    sign = np.ones((2 * half, 2 * half))
    sign[:half, half:] = -1
    sign[half:, :half] = -1
    ker = g * sign
    nov = np.zeros(n)
    for i in range(half, n - half):
        nov[i] = np.sum(sim[i - half:i + half, i - half:i + half] * ker)
    from scipy.signal import find_peaks
    pk, pr = find_peaks(nov, distance=max(1, min_gap), height=float(np.mean(nov) + 0.3 * np.std(nov)))
    if not len(pk):
        return []
    order = np.argsort(-pr["peak_heights"])[:k]
    return sorted(int(pk[i]) for i in order)


def analyse(target, events=None, write=True):
    """Returns a dict of findings (and writes audio.md / audio.png into the folder)."""
    import librosa
    media, folder = find_media(target)
    if media is None:
        return None
    y = load(media)
    if y is None:
        return None
    dur = len(y) / SR
    S = np.abs(librosa.stft(y, n_fft=NFFT, hop_length=HOP)) ** 2
    freqs = librosa.fft_frequencies(sr=SR, n_fft=NFFT)
    times = librosa.frames_to_time(np.arange(S.shape[1]), sr=SR, hop_length=HOP)
    fps = SR / HOP
    band = {"low": S[freqs < 150].sum(0), "mid": S[(freqs >= 150) & (freqs < 2000)].sum(0), "high": S[freqs >= 2000].sum(0)}
    total = S.sum(0)
    ref = float(np.percentile(total, 99))

    def smooth(v, secs):
        n = max(1, int(secs * fps))
        return np.convolve(v, np.ones(n) / n, mode="same")

    lvl = db(smooth(total, 0.5), ref)
    lowl = db(smooth(band["low"], 0.5), ref)
    quiet_floor = -35.0

    # ---- pulse
    oenv = librosa.onset.onset_strength(S=librosa.power_to_db(librosa.feature.melspectrogram(S=S, sr=SR), ref=np.max), sr=SR, hop_length=HOP)
    tempo, beat_f = tempo_beats(oenv, fps)  # our own tracker: librosa's crashes on this machine (numba)
    beats = librosa.frames_to_time(beat_f, sr=SR, hop_length=HOP)
    on_beat = float(np.mean(oenv[beat_f])) if len(beat_f) else 0.0
    clarity = on_beat / (float(np.mean(oenv)) + 1e-9)  # >2: a clear, steady beat; about 1: none
    ibi = np.diff(beats)
    steady = float(np.std(ibi) / np.mean(ibi)) if len(ibi) > 2 else 1.0
    has_beat = clarity >= 1.6 and len(beats) >= 6 and steady < 0.2
    from scipy.signal import find_peaks
    pk, _ = find_peaks(oenv, height=float(np.mean(oenv) + 0.5 * np.std(oenv)), distance=max(1, int(0.07 * fps)))
    onsets = librosa.frames_to_time(pk, sr=SR, hop_length=HOP)
    on_str = oenv[pk] if len(pk) else np.array([])

    # ---- key
    chroma = librosa.feature.chroma_stft(S=S, sr=SR, n_fft=NFFT, hop_length=HOP).mean(1)
    best = max(((np.corrcoef(np.roll(prof, k), chroma)[0, 1], k, name) for k in range(12) for prof, name in ((MAJOR, "major"), (MINOR, "minor"))), key=lambda z: z[0])
    key = f"{NOTES[best[1]]} {best[2]}"

    # ---- sections: where the sound itself changes
    mf = librosa.feature.mfcc(S=librosa.power_to_db(librosa.feature.melspectrogram(S=S, sr=SR)), n_mfcc=13)
    feat = np.vstack([mf, librosa.feature.chroma_stft(S=S, sr=SR), db(smooth(total, 0.3), ref)[None, :] / 6.0])
    step = max(1, int(0.25 * fps))
    F = np.stack([feat[:, i:i + step].mean(1) for i in range(0, feat.shape[1] - step + 1, step)], axis=1)
    F = (F - F.mean(1, keepdims=True)) / (F.std(1, keepdims=True) + 1e-9)
    k = int(np.clip(round(dur / 6.0), 2, 9))
    bounds = [0.0] + [round(float(i * step / fps), 2) for i in novelty_peaks(F, k - 1, min_gap=int(2.0 / 0.25))]
    words = read_words(folder)
    sections = []
    cen = librosa.feature.spectral_centroid(S=np.sqrt(S), sr=SR)[0]
    for a, b in zip(bounds, bounds[1:] + [dur]):
        m = (times >= a) & (times < b)
        if not m.any():
            continue
        n_on = int(np.sum((onsets >= a) & (onsets < b)))
        sections.append(dict(start=a, end=b, level=float(np.mean(lvl[m])), low=float(np.mean(lowl[m])), bright=float(np.mean(cen[m])),
                             onsets_per_s=n_on / max(0.1, b - a), voice=sum(1 for t, _ in words if a <= t < b)))
    top = max((s["level"] for s in sections), default=0.0)
    for i, s in enumerate(sections):
        prev = sections[i - 1] if i else None
        tag = "full" if s["level"] >= top - 2.5 else "low" if s["level"] <= top - 9 else "medium"
        if s["level"] < quiet_floor:
            tag = "near silence"
        if prev:
            d, dl = s["level"] - prev["level"], s["low"] - prev["low"]
            if d >= 4 or dl >= 6:
                tag += ", comes in harder" + (" (bass enters)" if dl >= 6 else "")
            elif d <= -4 or dl <= -6:
                tag += ", pulled back" + (" (bass drops out)" if dl <= -6 else "")
        s["what"] = tag

    # ---- the moments a listener would notice: the biggest rise and fall, and silences
    w = int(1.0 * fps)
    jump = np.array([np.mean(lvl[i:i + w]) - np.mean(lvl[i - w:i]) for i in range(w, len(lvl) - w)]) if len(lvl) > 3 * w else np.array([0.0])
    ljump = np.array([np.mean(lowl[i:i + w]) - np.mean(lowl[i - w:i]) for i in range(w, len(lowl) - w)]) if len(lowl) > 3 * w else np.array([0.0])
    rise_t, rise = float(times[int(np.argmax(jump)) + w]), float(np.max(jump))
    fall_t, fall = float(times[int(np.argmin(jump)) + w]), float(np.min(jump))
    bass_t, bass = float(times[int(np.argmax(ljump)) + w]), float(np.max(ljump))
    silent, start = [], None
    for t, v in zip(times, lvl):
        if v < quiet_floor and start is None:
            start = t
        elif v >= quiet_floor and start is not None:
            if t - start >= 0.3:
                silent.append((float(start), float(t)))
            start = None
    if start is not None and dur - start >= 0.3:
        silent.append((float(start), dur))

    # ---- the picture against the beat
    cuts = read_cuts(folder)
    marks = [(t, f"cut to shot {n}") for t, n in cuts] + [(t, name) for t, name in (events or [])]
    period = 60.0 / tempo if tempo else 0.0
    sync = []
    for t, name in sorted(marks):
        nb = float(beats[np.argmin(np.abs(beats - t))]) if len(beats) else None
        no = float(onsets[np.argmin(np.abs(onsets - t))]) if len(onsets) else None
        sync.append(dict(t=t, what=name, beat_off=(t - nb) if nb is not None else None, onset_off=(t - no) if no is not None else None))
    offs = np.array([abs(s["beat_off"]) for s in sync if s["beat_off"] is not None])
    chance = period / 4 if period else None  # how far from a beat a random moment lands, on average
    on_grid = float(np.mean(offs <= 0.085)) if len(offs) else None
    chance_share = min(1.0, 0.17 / period) if period else None

    # ---- loud hits that are not on a beat: usually sound effects
    hits = []
    if len(onsets):
        thr = float(np.percentile(on_str, 85))
        for t, sv in zip(onsets, on_str):
            if sv >= thr and (not len(beats) or np.min(np.abs(beats - t)) > 0.12 or not has_beat):
                hits.append((float(t), float(sv / (np.median(on_str) + 1e-9))))
        hits = sorted(hits, key=lambda h: -h[1])[:12]
        hits.sort()

    # ---- the strongest hits of all, in order: drums, impacts and effects alike
    strongest = []
    if len(onsets):
        med = float(np.median(on_str)) + 1e-9
        top_i = np.argsort(-on_str)[:24]
        strongest = sorted((float(onsets[i]), float(on_str[i] / med)) for i in top_i)
    gaps = np.diff(onsets) if len(onsets) > 1 else np.array([])
    longest_gap = (float(onsets[int(np.argmax(gaps))]), float(np.max(gaps))) if len(gaps) else None

    motion = motion_curve(folder)
    with_picture = hits_against_motion(strongest, motion)
    moves = sound_with_movement(times, oenv, motion, dur)

    res = dict(folder=str(folder), duration=dur, tempo=tempo, strongest=strongest, longest_gap=longest_gap, with_picture=with_picture, moves=moves, has_beat=bool(has_beat), clarity=clarity, steady=steady, beats=[float(b) for b in beats], key=key,
               key_fit=float(best[0]), sections=sections, rise=(rise_t, rise), fall=(fall_t, fall), bass_in=(bass_t, bass), silences=silent, sync=sync,
               sync_mean=float(np.mean(offs)) if len(offs) else None, sync_chance=chance, on_grid=on_grid, chance_share=chance_share, hits=hits,
               level_range=float(np.percentile(lvl, 95) - np.percentile(lvl, 5)), words=len(words))
    if write:
        (folder / "audio.md").write_text(report(res, times, lvl, lowl), encoding="utf-8")
        try:
            picture(folder / "audio.png", S, times, band, total, ref, oenv, res, cuts, events or [], words)
            res["picture"] = str(folder / "audio.png")
        except Exception as e:  # the numbers are still useful without the picture
            res["picture_error"] = str(e)
        try:
            res["hit_sheet"] = hit_sheet(folder, res, folder / "audio_hits.jpg")
        except Exception as e:
            res["hit_sheet_error"] = str(e)
        res["report"] = str(folder / "audio.md")
    return res


def motion_curve(folder):
    """How much the picture changes from one frame to the next, over time (ffmpeg's scene score)."""
    vids = sorted(folder.glob("video.*"))
    if not vids:
        return None
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(vids[0]), "-vf", "scale=160:-2,select='gte(scene,0)',metadata=print:file=-", "-an", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    t, out = None, []
    for line in r.stdout.splitlines():
        m = re.search(r"pts_time:([\d.]+)", line)
        if m:
            t = float(m.group(1))
        m = re.search(r"scene_score=([\d.]+)", line)
        if m and t is not None:
            out.append((t, float(m.group(1))))
    if len(out) < 10:
        return None
    return np.array([a for a, _ in out]), np.array([b for _, b in out])


def hits_against_motion(strongest, motion):
    """For each strong hit in the sound: does the picture jump at the same moment?"""
    if not motion or not strongest:
        return None
    mt, mv = motion
    base = float(np.median(mv)) + 1e-6
    rows = []
    for t, k in strongest:
        m = (mt >= t - 0.12) & (mt <= t + 0.12)
        rows.append((t, k, (float(mv[m].max()) if m.any() else 0.0) / base))
    return dict(rows=rows)


def sound_with_movement(times, oenv, motion, dur):
    """Do the hits in the sound and the movement in the picture rise and fall together?
    Correlates the two curves (30 times a second, allowing 0.1 s either way) and compares the
    result with what the same curves give when one is slid to a wrong time. Returns the
    correlation, how many standard deviations it stands above chance, and the same per third."""
    if not motion:
        return None
    mt, mv = motion
    grid = np.arange(0, dur, 1 / 30)
    a = np.interp(grid, times[: len(oenv)], oenv[: len(times)])
    b = np.interp(grid, mt, mv)

    def flat(v):
        n = 45
        pad = np.pad(v, n, mode="edge")
        slow = np.array([np.median(pad[i:i + 2 * n + 1]) for i in range(len(v))])
        v = np.maximum(v - slow, 0)
        return (v - v.mean()) / (v.std() + 1e-9)

    a, b = flat(a), flat(b)

    def best(x, y):
        return max(float(np.mean(x[max(0, s):len(x) + min(0, s)] * y[max(0, -s):len(y) + min(0, -s)])) for s in range(-3, 4)) if len(x) > 20 else 0.0

    r = best(a, b)
    rng = np.random.default_rng(3)
    null = [best(a, np.roll(b, int(s))) for s in rng.integers(30, max(31, len(b) - 30), 60)]
    z = (r - float(np.mean(null))) / (float(np.std(null)) + 1e-9)
    parts = []
    for k in range(3):
        i0, i1 = len(a) * k // 3, len(a) * (k + 1) // 3
        parts.append(best(a[i0:i1], b[i0:i1]))
    return dict(r=r, z=z, thirds=parts)


def hit_sheet(folder, res, path, max_hits=18):
    """One picture of what is on screen at the moments the sound does something: each change of
    section, the biggest rise, the bass coming in, and the strongest hits. Reading this is the
    nearest thing to watching with the sound on."""
    from PIL import Image, ImageDraw, ImageFont
    vids = sorted(folder.glob("video.*"))
    if not vids:
        return None
    marks = [(s["start"], "SOUND CHANGES: " + s["what"]) for s in res["sections"][1:]]
    marks += [(res["rise"][0], f"BIGGEST RISE +{res['rise'][1]:.0f} dB"), (res["bass_in"][0], f"BASS IN +{res['bass_in'][1]:.0f} dB"),
              (res["fall"][0], f"BIGGEST FALL {res['fall'][1]:.0f} dB")]
    strong = sorted(res["strongest"], key=lambda h: -h[1])[:max_hits]
    marks += [(t, f"hit x{k:.1f}") for t, k in strong]
    marks = sorted((max(0.0, min(res["duration"] - 0.05, t)), label) for t, label in marks)
    tiles = []
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/consolab.ttf", 15)
    except Exception:
        font = ImageFont.load_default()
    with tempfile.TemporaryDirectory() as d:
        for i, (t, label) in enumerate(marks):
            f = Path(d) / f"{i:03d}.jpg"
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{t:.3f}", "-i", str(vids[0]), "-frames:v", "1", "-vf", "scale=216:-2", str(f)],
                           capture_output=True)
            if not f.exists():
                continue
            im = Image.open(f).convert("RGB")
            dr = ImageDraw.Draw(im)
            big = label.isupper() or label.startswith(("SOUND", "BIGGEST", "BASS"))
            text = f"{ts(t)} {label}"
            lines = [text[:26], text[26:52]] if len(text) > 26 else [text]
            dr.rectangle([0, 0, im.width, 18 * len(lines) + 4], fill=(170, 30, 30) if big else (0, 0, 0))
            for j, ln in enumerate(lines):
                dr.text((3, 2 + 18 * j), ln, fill=(255, 255, 255), font=font)
            tiles.append(im)
    if not tiles:
        return None
    cols = 8
    rows = (len(tiles) + cols - 1) // cols
    w, h = tiles[0].size
    sheet = Image.new("RGB", (w * cols, h * rows), (24, 24, 24))
    for i, im in enumerate(tiles):
        sheet.paste(im, ((i % cols) * w, (i // cols) * h))
    sheet.save(path, quality=88)
    return str(path)


def read_cuts(folder):
    f = folder / "shots.json"
    if not f.exists():
        return []
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return []
    shots = d.get("shots", d) if isinstance(d, dict) else d
    return [(float(s["start"]), s.get("n", i + 1)) for i, s in enumerate(shots) if isinstance(s, dict) and float(s.get("start", 0)) > 0.05]


def read_words(folder):
    """(time, text) for each transcript line. Singing counts: it shows where there is a voice."""
    f = folder / "transcript.txt"
    out = []
    if f.exists():
        for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
            m = re.match(r"\[(\d+):(\d+(?:\.\d+)?)\]\s*(.+)", line.strip())
            if m and len(m.group(3)) > 1:
                out.append((int(m.group(1)) * 60 + float(m.group(2)), m.group(3)))
    return out


def report(r, times, lvl, lowl):
    L = ["# Sound", ""]
    beat = (f"{r['tempo']:.0f} BPM, a clear steady beat (clarity {r['clarity']:.1f}; one bar of four = {240 / r['tempo']:.2f} s)" if r["has_beat"]
            else f"no steady beat found (best guess {r['tempo']:.0f} BPM, clarity {r['clarity']:.1f}): free-time music, ambience or effects")
    L += [f"- **Length:** {r['duration']:.1f} s", f"- **Pulse:** {beat}",
          f"- **Key:** {r['key']} (fit {r['key_fit']:.2f}; under about 0.6 it is a guess). Major tends to read bright or playful, minor serious or sad.",
          f"- **How much the level moves:** {r['level_range']:.0f} dB between the quiet and loud parts (under 4 = flat, over 10 = big swings)",
          f"- **Voice:** {'words or singing heard in ' + str(r['words']) + ' transcript lines' if r['words'] else 'none heard'}",
          f"- **Biggest rise:** +{r['rise'][1]:.1f} dB at {ts(r['rise'][0])}   **Biggest fall:** {r['fall'][1]:.1f} dB at {ts(r['fall'][0])}   **Bass comes in hardest:** +{r['bass_in'][1]:.1f} dB at {ts(r['bass_in'][0])}",
          "- **Silences:** " + (", ".join(f"{ts(a)} to {ts(b)}" for a, b in r["silences"]) or "none"), ""]
    L += ["## Sections (where the sound itself changes)", "", "| from | to | s | level dB | bass dB | brightness Hz | hits per s | voice lines | what it is |", "|---|---|---|---|---|---|---|---|---|"]
    for s in r["sections"]:
        L.append(f"| {ts(s['start'])} | {ts(s['end'])} | {s['end'] - s['start']:.1f} | {s['level']:.1f} | {s['low']:.1f} | {s['bright']:.0f} | {s['onsets_per_s']:.1f} | {s['voice']} | {s['what']} |")
    L += ["", "## The picture against the beat", ""]
    if r["sync"] and r["has_beat"]:
        L += [f"Cuts and events land on average **{r['sync_mean'] * 1000:.0f} ms** from the nearest beat (a random moment would be about {r['sync_chance'] * 1000:.0f} ms away). "
              f"**{r['on_grid'] * 100:.0f}%** are within 85 ms of a beat (chance: {r['chance_share'] * 100:.0f}%). "
              + ("The edit is cut to the music." if r["on_grid"] >= max(0.6, r["chance_share"] + 0.25) else "Some of it is cut to the music." if r["on_grid"] >= r["chance_share"] + 0.12 else "The edit does not follow the beat."), ""]
    elif r["sync"]:
        L += ["No steady beat to measure against; the nearest loud hit is given instead.", ""]
    if r["sync"]:
        L += ["| at | what | from nearest beat | from nearest loud hit |", "|---|---|---|---|"]
        for s in r["sync"]:
            b = f"{s['beat_off'] * 1000:+.0f} ms" if s["beat_off"] is not None and r["has_beat"] else "-"
            o = f"{s['onset_off'] * 1000:+.0f} ms" if s["onset_off"] is not None else "-"
            L.append(f"| {ts(s['t'])} | {s['what']} | {b} | {o} |")
    else:
        L += ["No cuts or events were given to measure."]
    L += ["", "## The strongest hits, in order (drums, impacts and effects alike; x = times the usual hit)", ""]
    L += [", ".join(f"{ts(t)} (x{k:.1f})" for t, k in r["strongest"]) or "none", ""]
    if r.get("longest_gap"):
        L += [f"Longest stretch with no hit at all: {r['longest_gap'][1]:.1f} s from {ts(r['longest_gap'][0])}.", ""]
    wp, mv = r.get("with_picture"), r.get("moves")
    if mv:
        verdict = ("**yes, clearly**" if mv["z"] >= 4 else "**partly**" if mv["z"] >= 2.5 else "**not by this rough test**")
        L += [f"Do the hits and the amount of movement in the picture rise and fall together? {verdict} (correlation {mv['r']:.2f}, {mv['z']:.1f} standard deviations above chance; "
              f"by thirds: {mv['thirds'][0]:.2f}, {mv['thirds'][1]:.2f}, {mv['thirds'][2]:.2f}). This test only sees how much the frame changes, so it misses a blow landing inside a continuous swing. "
              "**Look at `audio_hits.jpg`: it shows the frame at each strong hit and at each change in the sound.** Hits that speed up or slow down with the action are effects; "
              "hits at an even spacing whatever happens are a drum pattern.", ""]
    if wp:
        L += ["| hit at | strength | picture change at that moment (x the usual for this video) |", "|---|---|---|"]
        L += [f"| {ts(t)} | x{k:.1f} | x{q:.1f} |" for t, k, q in wp["rows"]]
        L += [""]
    else:
        L += ["Compare these times with what moves in the picture: if each one matches an action (a blow, a step, a pop), the sound is effects laid on the action. "
              "If they come at an even spacing whatever the picture does, it is a drum pattern.", ""]
    L += ["## Loud hits that are not on a beat (usually sound effects)", ""]
    L += [", ".join(f"{ts(t)} (x{k:.1f})" for t, k in r["hits"]) or "none stand out", ""]
    L += ["## Level every half second (dB below the loudest moment: all of it / bass only)", ""]
    row = []
    for t in np.arange(0, r["duration"], 0.5):
        i = int(np.argmin(np.abs(times - t)))
        row.append(f"{ts(t)} {lvl[i]:.0f}/{lowl[i]:.0f}")
    for i in range(0, len(row), 8):
        L.append("  ".join(row[i:i + 8]))
    return "\n".join(L) + "\n"


def picture(path, S, times, band, total, ref, oenv, r, cuts, events, words):
    import librosa, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(3, 1, figsize=(16, 9.5), sharex=True, gridspec_kw=dict(height_ratios=[2.2, 1.3, 1.0]))
    mel = librosa.power_to_db(librosa.feature.melspectrogram(S=S, sr=SR, n_mels=96, fmax=8000), ref=np.max)
    ax[0].imshow(mel, origin="lower", aspect="auto", extent=[0, times[-1], 0, 96], cmap="magma", vmin=-70, vmax=0)
    ax[0].set_ylabel("low  <- pitch ->  high")
    ax[0].set_yticks([])
    for b in r["beats"] if r["has_beat"] else []:
        ax[0].plot([b, b], [92, 96], color="white", lw=1)
    for s in r["sections"]:
        ax[0].axvline(s["start"], color="cyan", lw=1.2, ls="--")
        ax[0].text(s["start"] + 0.05, 86, s["what"], color="cyan", fontsize=8, va="top")
    for t, n in cuts:
        for a in ax:
            a.axvline(t, color="red", lw=0.8, alpha=0.75)
    for t, name in events:
        for a in ax:
            a.axvline(t, color="yellow", lw=1.6)
        ax[0].text(t + 0.05, 6, name, color="yellow", fontsize=9, rotation=90, va="bottom")
    n = max(1, int(0.3 * SR / HOP))
    sm = lambda v: np.convolve(v, np.ones(n) / n, mode="same")
    for name, col in (("low", "#d62728"), ("mid", "#2ca02c"), ("high", "#1f77b4")):
        ax[1].plot(times, db(sm(band[name]), ref), color=col, lw=1.3, label={"low": "bass (under 150 Hz)", "mid": "middle", "high": "top (over 2 kHz)"}[name])
    ax[1].plot(times, db(sm(total), ref), color="black", lw=1.6, label="all of it")
    ax[1].set_ylim(-50, 3); ax[1].set_ylabel("level, dB"); ax[1].legend(loc="lower right", ncol=4, fontsize=8); ax[1].grid(alpha=0.3)
    ax[2].plot(times[: len(oenv)], oenv[: len(times)], color="#444", lw=0.9)
    ax[2].set_ylabel("hits (onset strength)")
    for t, tx in words:
        ax[2].text(t, ax[2].get_ylim()[1] * 0.92, "v", color="#b000b0", fontsize=8, ha="center")
    ax[2].set_xlabel("seconds   red = cuts in the picture, yellow = named events, cyan = the sound changes, white ticks = beats, v = voice")
    ax[2].set_xlim(0, times[-1])
    ax[2].set_xticks(np.arange(0, times[-1] + 0.01, 1.0 if times[-1] <= 30 else 2.0 if times[-1] <= 70 else 5.0))
    fig.suptitle(f"{Path(r['folder']).name}: {r['tempo']:.0f} BPM {'(clear beat)' if r['has_beat'] else '(no steady beat)'}, {r['key']}, level range {r['level_range']:.0f} dB", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    ev = []
    if "--events" in a:
        for item in a[a.index("--events") + 1].split(","):
            t, _, name = item.partition(":")
            ev.append((float(t), name.replace("_", " ") or "event"))
    r = analyse(a[0], ev)
    if r is None:
        sys.exit("no audio found or it could not be read")
    sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps({k: r[k] for k in ("duration", "tempo", "has_beat", "clarity", "key", "level_range", "rise", "fall", "bass_in", "silences", "sync_mean", "sync_chance",
                                        "on_grid", "chance_share", "report") if k in r} | {"picture": r.get("picture"), "sections": len(r["sections"])}, indent=1))


if __name__ == "__main__":
    main()
