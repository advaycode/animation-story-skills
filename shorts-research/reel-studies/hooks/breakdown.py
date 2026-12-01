"""Download reels, run ReelMimic analyze.py on each, and transcribe with timestamps (faster-whisper, local).

    .venv/Scripts/python research/hooks/breakdown.py CODE [CODE ...]
Writes research/hooks/<CODE>/{source.mp4, report.json, sheet_*.jpg, transcript.txt}
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PY = sys.executable
ANALYZE = ROOT / 'repos' / 'edenfunf_reelmimic' / '.claude' / 'skills' / 'video-clone' / 'scripts' / 'analyze.py'
_model = None


def transcribe(mp4, dst):
    global _model
    import librosa
    from faster_whisper import WhisperModel
    if _model is None:
        _model = WhisperModel('small.en', device='cpu', compute_type='int8')
    wav = mp4.with_suffix('.16k.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(mp4), '-ac', '1', '-ar', '16000', str(wav)], check=True)
    y, _ = librosa.load(str(wav), sr=16000, mono=True)
    segs, _ = _model.transcribe(y, word_timestamps=False, vad_filter=True)
    lines = ['[%5.1f-%5.1f] %s' % (s.start, s.end, s.text.strip()) for s in segs]
    dst.write_text('\n'.join(lines), encoding='utf-8')


for code in sys.argv[1:]:
    d = HERE / code
    d.mkdir(exist_ok=True)
    mp4 = d / 'dl.mp4'
    try:
        if not mp4.exists():
            subprocess.run([PY, '-m', 'yt_dlp', '-q', '-f', 'mp4/best', '-o', str(mp4), 'https://www.instagram.com/p/%s/' % code], check=True)
        if not (d / 'report.json').exists():
            subprocess.run([PY, str(ANALYZE), str(mp4), '--out', str(d)], stdout=open(d / 'analyze.log', 'w'), stderr=subprocess.STDOUT)
        if not (d / 'transcript.txt').exists():
            transcribe(mp4, d / 'transcript.txt')
        print('done', code, flush=True)
    except Exception as e:
        print('FAILED', code, e, flush=True)
