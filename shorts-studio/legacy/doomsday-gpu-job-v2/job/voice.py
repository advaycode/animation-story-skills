"""The narration: one wav per shot that has a line, in work/<EP>/vo/<shot id>.wav.

    python job/voice.py --ep A01                 (run_job.py calls this; it is a stage of its own)

Engines, best first:
    kokoro   Kokoro-82M through kokoro-onnx, on the CPU, offline. The voice, speed and second voices are the
             film's own (film.voice, film.second_voices). Needs  pip install kokoro-onnx soundfile  and the two
             model files in voice/ (setup offers to fetch them): kokoro-v1.0.onnx, voices-v1.0.bin.
    sapi     Windows' own speech voice. Only so the film can be looked at before Kokoro is installed: every line
             is marked PLACEHOLDER, and a film with a placeholder voice is never COMPLETE.
    tone     the self-test only: a hum the length the line would take.

Writes work/<EP>/vo/report.json: for every line its engine, its seconds, and whether it fits its shot. A line
longer than its shot spills into the next shot by up to half a second (an L-cut); more than that is a problem
for the writer, not the GPU machine: the fix is `python authoring/build.py <EP> --vo work/<EP>/vo` on the
writer's side, which lengthens the shot to fit, and a new film file.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
SR = 24000
FPS = 24
LEAD = 4                       # the line starts 4 frames into its shot


def kokoro_files():
    d = Path(os.environ.get('KOKORO_DIR') or (PKG / 'voice'))
    m, v = d / 'kokoro-v1.0.onnx', d / 'voices-v1.0.bin'
    return (m, v) if m.exists() and v.exists() else None


def engine_available(name):
    if name == 'kokoro':
        try:
            import kokoro_onnx  # noqa: F401
        except Exception:
            return False
        return kokoro_files() is not None
    if name == 'sapi':
        return os.name == 'nt'
    return name == 'tone'


def pick_engine(want=None):
    for e in ([want] if want else ['kokoro', 'sapi']):
        if engine_available(e):
            return e
    return None


def write_wav(path, x, sr=SR):
    x = np.clip(np.asarray(x, np.float32), -1, 1)
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype('<i2').tobytes())


def read_wav(path):
    with wave.open(str(path)) as w:
        n, sr, ch, sw = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
        a = np.frombuffer(w.readframes(n), {1: np.int8, 2: '<i2', 4: '<i4'}[sw]).astype(np.float32)
    a = a.reshape(-1, ch).mean(1) / (2 ** (8 * sw - 1))
    return a, sr


def trim(x, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    return x[max(0, idx[0] - 240): idx[-1] + 960] if len(idx) else x


class Speaker:
    def __init__(self, engine):
        self.engine, self.k = engine, None
        if engine == 'kokoro':
            from kokoro_onnx import Kokoro
            m, v = kokoro_files()
            self.k = Kokoro(str(m), str(v))

    def say(self, text, voice, dst):
        if self.engine == 'kokoro':
            x, sr = self.k.create(text, voice=voice.get('kokoro', 'am_michael'), speed=float(voice.get('speed', 1.0)), lang='en-us')
            x = np.asarray(x, np.float32)
            if sr != SR:
                x = np.interp(np.linspace(0, len(x) - 1, int(len(x) * SR / sr)), np.arange(len(x)), x).astype(np.float32)
            write_wav(dst, trim(x) * 0.95)
        elif self.engine == 'sapi':
            tmp = Path(str(dst) + '.sapi.wav')
            rate = int(round((float(voice.get('speed', 1.0)) - 1.0) * 10))
            ps = ('Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
                  '$s.Rate = %d; $s.SetOutputToWaveFile(\'%s\'); $s.Speak(\'%s\'); $s.Dispose()'
                  % (max(-10, min(10, rate)), str(tmp).replace("'", "''"), text.replace("'", "''")))
            r = subprocess.run(['powershell', '-NoProfile', '-Command', ps], capture_output=True, text=True)
            if r.returncode or not tmp.exists():
                raise RuntimeError('Windows speech failed: ' + (r.stderr or '').strip()[-300:])
            x, sr = read_wav(tmp)
            tmp.unlink()
            x = np.interp(np.linspace(0, len(x) - 1, int(len(x) * SR / sr)), np.arange(len(x)), x).astype(np.float32)
            write_wav(dst, trim(x) * 0.9)
        else:                                  # tone: the length the line would take at 3.2 words a second
            secs = max(0.4, len(text.split()) / 3.2)
            t = np.arange(int(secs * SR)) / SR
            x = 0.2 * np.sin(2 * np.pi * 180 * t) * np.minimum(1, np.minimum(t, secs - t) * 20)
            write_wav(dst, x)


def render(film, work, engine=None, force=False):
    """Make every line that is missing (or all, with force). Returns the report dict."""
    vo = Path(work) / 'vo'
    vo.mkdir(parents=True, exist_ok=True)
    eng = pick_engine(engine)
    if eng is None:
        raise SystemExit('No voice engine: install Kokoro (1_SETUP_ONCE.bat offers it), or run on Windows for the placeholder voice.')
    sp = None
    rep = {'engine': eng, 'placeholder': eng != 'kokoro', 'lines': {}}
    shots = film['shots']
    for i, s in enumerate(shots):
        line = (s.get('vo') or {}).get('text', '')
        if not line:
            continue
        who = s['vo'].get('speaker', '')
        voice = film.get('second_voices', {}).get(who) or film.get('voice') or {}
        if s.get('source') == 'card':                 # the reveal lines: the same voice, a little slower
            voice = dict(voice, speed=round(float(voice.get('speed', 1.0)) * 0.94, 3))
        dst = vo / ('%s.wav' % s['id'])
        meta = vo / ('%s.json' % s['id'])
        same = meta.exists() and json.loads(meta.read_text(encoding='utf-8')) == {'text': line, 'voice': voice, 'engine': eng}
        if force or not dst.exists() or not same:
            sp = sp or Speaker(eng)
            sp.say(line, voice, dst)
            meta.write_text(json.dumps({'text': line, 'voice': voice, 'engine': eng}), encoding='utf-8')
        x, sr = read_wav(dst)
        secs = len(x) / sr
        room = (s['f1'] - s['f0'] - LEAD) / FPS
        nxt = (shots[i + 1]['f1'] - shots[i + 1]['f0']) / FPS if i + 1 < len(shots) else 0
        over = round(secs - room, 3)
        rep['lines'][s['id']] = {'text': line, 'speaker': who, 'seconds': round(secs, 3), 'room': round(room, 3),
                                 'fits': over <= 0, 'spill': max(0.0, over), 'too_long': over > min(0.5, nxt * 0.5)}
    rep['too_long'] = [k for k, v in rep['lines'].items() if v['too_long']]
    (vo / 'report.json').write_text(json.dumps(rep, indent=1), encoding='utf-8')
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--ep', default='A01')
    ap.add_argument('--work', default='')
    ap.add_argument('--engine', choices=['kokoro', 'sapi', 'tone'], default=None)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    film = json.loads((HERE / 'films' / ('%s.json' % a.ep)).read_text(encoding='utf-8'))
    rep = render(film, a.work or (PKG / 'work' / a.ep), a.engine, a.force)
    print('voice: %s, %d lines%s' % (rep['engine'], len(rep['lines']), ' (PLACEHOLDER: install Kokoro for the real voice)' if rep['placeholder'] else ''))
    for k in rep['too_long']:
        v = rep['lines'][k]
        print('  TOO LONG %s: %.2f s for %.2f s of shot. Send work/%s/vo back to the writer (authoring/build.py --vo).' % (k, v['seconds'], v['room'], a.ep))


if __name__ == '__main__':
    main()
