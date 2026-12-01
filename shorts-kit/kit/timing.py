"""The voice sets the clock. Measures every line, finds each word's time (faster-whisper, local CPU) and writes
work/timing.json: shot start/length in frames, where the line sits inside the shot, and every word's global time
(for word-by-word captions). Cuts land on the voice, as the saved reels do (rule S5).

    python kit/timing.py shorts/K01_doom_right
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

short = Path(sys.argv[1]).resolve()
story = json.loads((short / 'story.json').read_text(encoding='utf-8'))
FPS = story['fps']
LEAD = story.get('lead', 0.06)   # the line starts this long after the cut (0.12 felt sluggish on D01-D10)
MIN_SHOT = 0.8
PAUSE = story.get('pause_scale', 0.6)   # pause_after x this: tight, reel-speed pacing by default
vo = short / 'work' / 'vo'


def clean(w):
    return re.sub(r"[^\w'\-]", '', w.lower())


def align(wav, text, model):
    """Word times for a known text: whisper's word stamps, mapped onto the script's own words (so spelling is ours)."""
    import librosa
    y, sr = librosa.load(str(wav), sr=16000)
    segs, _ = model.transcribe(y, language='en', word_timestamps=True, beam_size=5, initial_prompt=text)
    hw = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    sw = text.split()
    dur = len(y) / 16000
    if not hw:
        step = dur / len(sw)
        return [(w, i * step, (i + 1) * step) for i, w in enumerate(sw)]
    out, j = [], 0
    for i, w in enumerate(sw):
        best = None
        for k in range(j, min(len(hw), j + 4)):
            if clean(hw[k][0]) and (clean(hw[k][0]) in clean(w) or clean(w) in clean(hw[k][0])):
                best = k
                break
        if best is None:
            best = min(j, len(hw) - 1)
        out.append((w, hw[best][1], hw[best][2]))
        j = best + 1 if best >= j else j
    for i in range(1, len(out)):        # keep monotonic
        if out[i][1] < out[i - 1][1]:
            out[i] = (out[i][0], out[i - 1][2], max(out[i - 1][2] + 0.1, out[i][2]))
    return out


def main():
    model = None
    if story.get('voice', {}).get('engine') != 'none':
        from faster_whisper import WhisperModel
        model = WhisperModel('small.en', device='cpu', compute_type='int8')
    t = 0.0
    shots, words = [], []
    for sh in story['shots']:
        w, sr = sf.read(vo / f"{sh['id']}.wav")
        sec = len(w) / sr
        length = max(MIN_SHOT, LEAD + sec + sh.get('pause_after', 0.3) * PAUSE)
        frames = int(round(length * FPS))
        if story.get('voice', {}).get('engine') == 'none':            # wordless: words spread over the reading time
            sw = sh['line'].split() or ['']
            step = max(0.05, (sec - 0.6) / len(sw))
            al = [(w_, 0.2 + i * step, 0.2 + (i + 1) * step) for i, w_ in enumerate(sw)]
        else:
            al = align(vo / f"{sh['id']}.wav", sh['line'], model)
        for word, a, b in al:
            words.append(dict(w=word, t0=round(t + LEAD + a, 3), t1=round(t + LEAD + b, 3), shot=sh['id'],
                              accent=clean(word) in [clean(x) for x in sh.get('accent', '').split()]))
        shots.append(dict(id=sh['id'], start=round(t, 3), frames=frames, sec=round(frames / FPS, 3), vo_at=round(t + LEAD, 3), vo_sec=round(sec, 3)))
        t += frames / FPS
    need = story.get('min_sec', 0) - t                 # platform minimum (e.g. 61.5 s to be monetised): hold the last card longer
    if need > 0 and shots:
        extra = int(round(need * FPS)) + 1
        shots[-1]['frames'] += extra
        shots[-1]['sec'] = round(shots[-1]['frames'] / FPS, 3)
        t += extra / FPS
        print('  padded the last shot by %.1f s to reach the %.1f s minimum' % (extra / FPS, story['min_sec']))
    out = dict(fps=FPS, total_sec=round(t, 3), total_frames=sum(s['frames'] for s in shots), shots=shots, words=words)
    (short / 'work' / 'timing.json').write_text(json.dumps(out, indent=1), encoding='utf-8')
    print('TIMING %.1f s, %d frames, %d shots, %.2f words/s' % (t, out['total_frames'], len(shots), len(words) / t))


if __name__ == '__main__':
    main()
