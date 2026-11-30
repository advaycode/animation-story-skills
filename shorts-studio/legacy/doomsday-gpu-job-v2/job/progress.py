"""Progress of the whole render in the terminal: every episode, its stages, and the time left. Reads files only.

    python job/progress.py          refreshes every 15 s; Ctrl-C to close (the render keeps going)
    python job/progress.py --once   print once and exit
"""
import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
DEFAULT = {'still': 20.0, 'clip': 250.0, 'stitch': 4 * 60.0}   # seconds; replaced by what this run has measured


def films():
    idx = json.loads((HERE / 'films' / 'index.json').read_text(encoding='utf-8'))['episodes']
    return [e['id'] for e in sorted(idx, key=lambda e: e['release']) if e['style'] == 'A']


def jl(p):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except Exception:
        return None


def measured():
    st, cl, sti = [], [], []
    for ep in films():
        w = PKG / 'work' / ep
        st += [x['seconds'] for x in map(jl, (w / 'stills').glob('*.json')) if x and x.get('seconds')]
        cl += [(x['seconds'], x['length']) for x in map(jl, (w / 'clips').glob('*/take*/clip.json')) if x and x.get('seconds')]
        mp4 = sorted((PKG / 'out' / ep).glob('%s_*.mp4' % ep))
        clips = sorted((w / 'clips').glob('*/take*/clip.json'), key=lambda p: p.stat().st_mtime)
        if mp4 and clips and mp4[0].stat().st_mtime > clips[-1].stat().st_mtime:
            sti.append(mp4[0].stat().st_mtime - clips[-1].stat().st_mtime)
    per_still = sum(st) / len(st) if st else DEFAULT['still']
    per_frame = sum(s for s, _ in cl) / sum(n for _, n in cl) if cl else DEFAULT['clip'] / 77
    per_stitch = sum(sti) / len(sti) if sti else DEFAULT['stitch']
    return per_still, per_frame, per_stitch, len(st), len(cl)


def bar(a, b, w=14):
    k = int(round(w * a / b)) if b else w
    return '#' * k + '.' * (w - k)


def hm(s):
    s = int(max(0, s))
    return '%dh %02dm' % (s // 3600, s % 3600 // 60) if s >= 3600 else '%dm %02ds' % (s // 60, s % 60)


def report():
    status = jl(PKG / 'watch' / 'status.json') or {}
    per_still, per_frame, per_stitch, n_st, n_cl = measured()
    rows, left_total = [], 0.0
    now_ep = (status.get('now') or '').split(':')[0]
    for ep in films():
        F = jl(HERE / 'films' / ('%s.json' % ep))
        w = PKG / 'work' / ep
        st_done = sum(1 for s in F['stills'] if (w / 'stills' / (s['id'] + '.png')).exists() or (HERE / 'stills_override' / (s['id'] + '.png')).exists())
        done_takes = {(p.parent.parent.name, p.parent.name) for p in (w / 'clips').glob('*/take*/clip.json')}
        takes = [(c['shot'], 'take%d' % t, c['length']) for c in F['clips'] for t in range(1, c.get('takes', 1) + 1)]
        cl_done = sum(1 for s, t, _ in takes if (s, t) in done_takes)
        left_frames = sum(n for s, t, n in takes if (s, t) not in done_takes)
        rep = jl(PKG / 'out' / ep / 'stitch_report.json')
        mp4 = sorted((PKG / 'out' / ep).glob('%s_*.mp4' % ep))
        finished = bool(mp4 and rep and (rep.get('complete') or not left_frames))
        if not finished:
            rep = rep or {}
        e = (status.get('episodes') or {}).get(ep, {})
        stage = 'DONE' + ('' if rep.get('complete') else ' (not complete)') if finished else (e.get('stage') or 'waiting')
        left = 0 if finished else (len(F['stills']) - st_done) * per_still + left_frames * per_frame + per_stitch
        left_total += left
        done_at = datetime.fromtimestamp(mp4[0].stat().st_mtime).strftime('%H:%M') if finished else ''
        rows.append((ep, F['duration_s'], stage, st_done, len(F['stills']), cl_done, len(takes), left, done_at, ep == now_ep))
    started = status.get('started')
    try:
        t0 = datetime.strptime(started, '%Y-%m-%d %H:%M')
        elapsed = (datetime.now() - t0).total_seconds()
    except Exception:
        elapsed = 0
    g = status.get('gpu') or {}
    eta = datetime.fromtimestamp(time.time() + left_total).strftime('%a %H:%M')
    L = ['DOOMSDAY SHORTS - render progress   %s' % datetime.now().strftime('%H:%M:%S'), '',
         'Running for %s.  About %s left.  Whole run done around %s.' % (hm(elapsed), hm(left_total), eta),
         'Now: %s%s' % (status.get('now') or '-', ('   |  GPU %s%%, %s/%s GB, %s C' % (g.get('util'), g.get('mem_gb'), g.get('mem_total_gb'), g.get('temp'))) if g else ''),
         'Measured on this card: %.0f s per start frame, %.1f min per clip, stitch %s per episode%s' % (
             per_still, per_frame * 77 / 60, hm(per_stitch), '' if n_cl else ' (estimates until the first are done)'), '',
         '  EP    LEN   START FRAMES          CLIPS                  STAGE                    LEFT      DONE']
    for ep, dur, stage, a, b, c, d, left, done_at, cur in rows:
        L.append('%s %-4s %4.0fs  %s %3d/%-3d  %s %3d/%-3d  %-24s %-9s %s' % (
            '>' if cur else ' ', ep, dur, bar(a, b), a, b, bar(c, d), c, d, stage[:24], '-' if not left else hm(left), done_at))
    L += ['', 'Finished films: out\\<EP>\\<EP>_<name>.mp4  (small copies to watch: watch\\<EP>.mp4)', 'Ctrl-C closes this view; the render keeps going.']
    return '\n'.join(L)


def main():
    once = '--once' in sys.argv
    while True:
        text = report()
        if not once:
            os.system('cls' if os.name == 'nt' else 'clear')
        print(text, flush=True)
        if once:
            return
        time.sleep(15)


if __name__ == '__main__':
    main()
