"""Measure the sound of a Short: loudness, voice vs music, speaking pace, pauses, pitch.

    python audio_breakdown.py <video_or_wav> [<more> ...] [--json out.json]

No stem separation is needed: faster-whisper gives every word's start and end, so
  - "speech" windows are where words are, "gaps" are the spaces between words (>= 0.25 s)
  - the music bed is measured in the gaps; voice-over-music = speech level - gap level
The same method is run on our own Shorts, so the numbers compare like for like.
"""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
import librosa
from faster_whisper import WhisperModel

SR = 16000
_model = None


def wav16(src):
    out = Path(tempfile.gettempdir()) / ("ab_%d.wav" % abs(hash(str(src))))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ac", "1", "-ar", str(SR), str(out)], check=True)
    return out


def lufs(src):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True)
    t = r.stderr[r.stderr.rfind("Summary:"):]
    get = lambda key: float(t.split(key)[1].split()[0]) if key in t else None
    return dict(lufs_i=get("I:"), lra=get("LRA:"), true_peak=get("Peak:"))


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-9) if len(x) else None


def analyze(src):
    global _model
    _model = _model or WhisperModel("small.en", device="cpu", compute_type="int8")
    w = wav16(src)
    y, _ = librosa.load(str(w), sr=SR, mono=True)
    dur = len(y) / SR
    segs, _ = _model.transcribe(y.astype(np.float32), word_timestamps=True, vad_filter=False)
    words = [(x.start, x.end, x.word.strip()) for s in segs for x in (s.words or [])]
    words = [x for x in words if x[1] > x[0]]
    res = dict(file=str(src), duration_s=round(dur, 1), **lufs(src))
    if len(words) < 5:
        res["note"] = "almost no speech (music-only or text-only reel)"
        res["music_only_db"] = round(db(y), 1)
        return res
    sp = np.zeros(len(y), bool)
    for a, b, _ in words:
        sp[int(a * SR):int(b * SR)] = True
    gaps = [(b0, a1) for (_, b0, _), (a1, _, _) in zip(words, words[1:]) if a1 - b0 >= 0.25]
    gmask = np.zeros(len(y), bool)
    for a, b in gaps:
        gmask[int((a + 0.05) * SR):int((b - 0.05) * SR)] = True       # keep clear of word tails
    first, last = words[0][0], words[-1][1]
    talk = last - first
    speech_db, gap_db = db(y[sp]), db(y[gmask]) if gmask.any() else None
    # short-term level of the voice: 100 ms frames inside words
    fr = librosa.feature.rms(y=y, frame_length=1600, hop_length=1600)[0]
    fr_db = 20 * np.log10(fr + 1e-9)
    idx = np.arange(len(fr)) * 1600
    vframes = fr_db[sp[np.minimum(idx + 800, len(y) - 1)]]
    # pitch over the words only
    f0, vflag, _ = librosa.pyin(y, fmin=60, fmax=400, sr=SR, frame_length=1024, hop_length=320)
    t0 = np.arange(len(f0)) * 320
    keep = vflag & sp[np.minimum(t0, len(y) - 1)] & ~np.isnan(f0)
    f = f0[keep]
    semis = 12 * np.log2(f / np.median(f)) if len(f) else np.array([0])
    gl = np.array([b - a for a, b in gaps]) if gaps else np.array([0.0])
    res.update(
        words=len(words), words_per_s=round(len(words) / talk, 2),
        first_word_at_s=round(first, 2), words_in_first_3s=sum(1 for a, _, _ in words if a < 3),
        speech_share=round(sp.sum() / len(y), 2),
        pauses_per_min=round(len(gaps) / talk * 60, 1), pause_median_s=round(float(np.median(gl)), 2),
        pause_longest_s=round(float(gl.max()), 2), pause_share=round(float(gl.sum()) / talk, 2),
        speech_db=round(speech_db, 1), gap_db=round(gap_db, 1) if gap_db is not None else None,
        voice_over_bed_db=round(speech_db - gap_db, 1) if gap_db is not None else None,
        voice_level_spread_db=round(float(np.percentile(vframes, 90) - np.percentile(vframes, 10)), 1),
        pitch_median_hz=round(float(np.median(f)), 0) if len(f) else None,
        pitch_range_semitones=round(float(np.percentile(semis, 90) - np.percentile(semis, 10)), 1),
        transcript_start=" ".join(x[2] for x in words[:18]))
    return res


if __name__ == "__main__":
    args = sys.argv[1:]
    out = None
    if "--json" in args:
        i = args.index("--json"); out = args[i + 1]; del args[i:i + 2]
    rows = []
    for a in args:
        try:
            r = analyze(a)
        except Exception as e:
            r = dict(file=a, error=str(e))
        rows.append(r)
        print(json.dumps(r, ensure_ascii=False, default=float), flush=True)
    if out:
        Path(out).write_text(json.dumps(rows, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
