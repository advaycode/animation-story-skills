"""Full word-timed transcripts for the saved reels: python transcribe.py dl/*.mp4  -> tx/<id>.txt"""
import sys, subprocess, tempfile
from pathlib import Path
import numpy as np, librosa
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8")
Path("tx").mkdir(exist_ok=True)
for src in sys.argv[1:]:
    out = Path("tx") / (Path(src).stem + ".txt")
    if out.exists(): continue
    w = Path(tempfile.gettempdir()) / "tx16.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", str(w)], check=True)
    y, _ = librosa.load(str(w), sr=16000)
    segs, _ = m.transcribe(y.astype(np.float32), vad_filter=False)
    out.write_text("\n".join("[%6.1f] %s" % (s.start, s.text.strip()) for s in segs), encoding="utf-8")
    print("done", src, flush=True)
