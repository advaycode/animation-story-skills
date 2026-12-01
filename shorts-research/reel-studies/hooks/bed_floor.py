# How loud is the bed under the voice? 100 ms frames: the quiet 10% of the film vs the typical (median) frame.
# A reel with no music drops 25-40 dB between words; a loud bed keeps the quiet frames near the voice.
import json, sys, numpy as np, librosa, subprocess, tempfile, os
def floor(path):
    w = os.path.join(tempfile.gettempdir(), "bf.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000", w], check=True)
    y, _ = librosa.load(w, sr=16000)
    fr = 20 * np.log10(librosa.feature.rms(y=y, frame_length=1600, hop_length=1600)[0] + 1e-9)
    fr = fr[fr > fr.max() - 80]
    return round(float(np.percentile(fr, 10) - np.median(fr)), 1)
for f in sys.argv[2:]:
    base = os.path.dirname(os.path.dirname(os.path.abspath(f))) if "audio/" in f.replace(chr(92), "/") else os.path.dirname(os.path.abspath(f))
    rows = [r for r in json.load(open(f, encoding="utf-8")) if ("ours" in f or (r.get("speech_share", 0) >= 0.75 and r.get("words_per_s", 0) >= 2.3))]
    v = [floor(r["file"] if os.path.isabs(r["file"]) or ":" in r["file"] else os.path.join(base, r["file"])) for r in rows]
    print(f, "quiet-10% minus median dB:", sorted(v), " median", float(np.median(v)))
