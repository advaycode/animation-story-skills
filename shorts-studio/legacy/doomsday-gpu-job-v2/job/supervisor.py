"""Run every Style A episode end to end, unattended, and keep a live watch page.

    python job/supervisor.py                    every episode, in release order
    python job/supervisor.py --eps A01,A02      just these
    python job/supervisor.py --parallel-stitch  stitch an episode on the processor while the next one renders

What it does
    1. Starts ComfyUI once and keeps it up for the whole run (job/local.json says where it is).
    2. For each episode: preflight, voice, start frames, clips (job/run_job.py). A stage that fails is run again,
       up to --retries times; run_job keeps everything already made, so a retry only redoes what is missing.
    3. Then the stitch and the result zip, and a small preview copy for watching: watch/<EP>.mp4 (720x1280).
    4. All the while it writes watch/status.json (what is done, what is running, how far each stage is, the GPU)
       and watch/index.html shows it, with every finished episode playable. Serve the folder to watch it:
       python -m http.server 8765 --directory watch    then open http://127.0.0.1:8765
    5. A line "EPISODE_DONE <EP> <preview path>" is printed for each finished episode (a monitor can wait on it).

It never changes a film, a time or a prompt. If an episode ends NOT COMPLETE it says why and moves on.
"""
import argparse
import json
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(HERE))
import dd_comfy as cf                                             # noqa: E402

WATCH = PKG / 'watch'
PY = sys.executable
LOCK = threading.Lock()
STATE = {'started': time.strftime('%Y-%m-%d %H:%M'), 'episodes': {}, 'log': [], 'gpu': {}, 'now': ''}


def log(msg):
    line = time.strftime('%H:%M:%S ') + msg
    print(line, flush=True)
    with LOCK:
        STATE['log'] = (STATE['log'] + [line])[-60:]
    with open(WATCH / 'supervisor.log', 'a', encoding='utf-8') as f:
        f.write(line + '\n')


def film(ep):
    return json.loads((HERE / 'films' / ('%s.json' % ep)).read_text(encoding='utf-8'))


def progress(ep):
    F = film(ep)
    w = PKG / 'work' / ep
    stills = sum(1 for st in F['stills'] if (HERE / 'stills_override' / (st['id'] + '.png')).exists() or (w / 'stills' / (st['id'] + '.png')).exists())
    takes = sum(max(1, c.get('takes', 1)) for c in F['clips'])
    clips = len(list((w / 'clips').glob('*/take*/clip.json'))) if (w / 'clips').exists() else 0
    vo = len(list((w / 'vo').glob('*.wav'))) if (w / 'vo').exists() else 0
    lines = sum(1 for s in F['shots'] if (s.get('vo') or {}).get('text'))
    def safe(p):
        try:
            return json.loads(p.read_text(encoding='utf-8')).get('seconds', 0)
        except Exception:                                     # half-written by a run that was cut off
            return 0
    secs = [safe(p) for p in (w / 'clips').glob('*/take*/clip.json')] if (w / 'clips').exists() else []
    secs = [x for x in secs if x]
    return {'voice': [vo, lines], 'stills': [stills, len(F['stills'])], 'clips': [clips, takes],
            'sec_per_clip': round(sum(secs) / len(secs), 1) if secs else None, 'title': F['title'], 'release': F['release'],
            'duration_s': F['duration_s']}


def gpu():
    r = subprocess.run(['nvidia-smi', '--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu',
                        '--format=csv,noheader,nounits'], capture_output=True, text=True)
    try:
        u, mu, mt, t = [x.strip() for x in r.stdout.strip().split(',')]
        return {'util': int(u), 'mem_gb': round(int(mu) / 1024, 1), 'mem_total_gb': round(int(mt) / 1024, 1), 'temp': int(t)}
    except Exception:
        return {}


def write_status():
    with LOCK:
        for ep, e in STATE['episodes'].items():
            e.update(progress(ep))
        STATE['gpu'] = gpu()
        STATE['updated'] = time.strftime('%H:%M:%S')
        tmp = WATCH / 'status.json.tmp'
        tmp.write_text(json.dumps(STATE, indent=1), encoding='utf-8')
        tmp.replace(WATCH / 'status.json')


def heartbeat(stop):
    while not stop.is_set():
        try:
            write_status()
        except Exception as e:                                # never let the page kill the run
            print('status write failed:', e)
        stop.wait(15)


def comfy_up(local):
    c = cf.Comfy(local.get('url', 'http://127.0.0.1:8188'))
    if c.alive():
        log('ComfyUI is already running; using it')
        return None
    root = Path(local['comfy_dir'])
    main = root / 'ComfyUI' / 'main.py'
    args = [local['python'], '-s', str(main), '--port', '8188', '--disable-auto-launch', '--windows-standalone-build']
    log('starting ComfyUI')
    p = subprocess.Popen(args, cwd=str(root), stdout=open(WATCH / 'comfyui.log', 'ab'), stderr=subprocess.STDOUT)
    t0 = time.time()
    while not c.alive():
        if p.poll() is not None:
            sys.exit('ComfyUI stopped while starting: see watch/comfyui.log')
        if time.time() - t0 > 600:
            sys.exit('ComfyUI did not answer in 10 minutes: see watch/comfyui.log')
        time.sleep(3)
    log('ComfyUI is up after %d s' % (time.time() - t0))
    return p


def stage(ep, cmd, retries, extra=()):
    e = STATE['episodes'][ep]
    for attempt in range(1, retries + 2):
        with LOCK:
            e['stage'] = cmd + (' (try %d)' % attempt if attempt > 1 else '')
        STATE['now'] = '%s: %s' % (ep, e['stage'])
        log('%s %s%s' % (ep, cmd, ' (try %d)' % attempt if attempt > 1 else ''))
        r = subprocess.run([PY, '-X', 'utf8', str(HERE / 'run_job.py'), cmd, '--ep', ep, *extra],
                           stdout=open(PKG / 'work' / ep / ('%s.out' % cmd), 'a', encoding='utf-8'), stderr=subprocess.STDOUT, cwd=str(PKG))
        if r.returncode == 0:
            return True
        log('%s %s ended with code %d (see work/%s/%s.out)' % (ep, cmd, r.returncode, ep, cmd))
    return False


def preview(ep):
    out = PKG / 'out' / ep
    mp4 = next(iter(sorted(out.glob('%s_*.mp4' % ep))), None)
    if not mp4:
        return None
    dst = WATCH / ('%s.mp4' % ep)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', str(mp4), '-vf', 'scale=720:1280', '-c:v', 'libx264', '-crf', '26',
                    '-preset', 'fast', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', str(dst)], check=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '1', '-i', str(mp4), '-frames:v', '1', '-vf', 'scale=360:640', str(WATCH / ('%s.jpg' % ep))])
    sheet = out / 'storyboard_sheet.jpg'
    if sheet.exists():
        shutil.copy(sheet, WATCH / ('%s_storyboard.jpg' % ep))
    return dst


def finish(ep, retries):
    e = STATE['episodes'][ep]
    ok = stage(ep, 'stitch', retries) and stage(ep, 'sheet', 0) and stage(ep, 'pack', 0)
    rep_p = PKG / 'out' / ep / 'stitch_report.json'
    rep = json.loads(rep_p.read_text(encoding='utf-8')) if rep_p.exists() else {}
    pv = preview(ep) if ok else None
    with LOCK:
        e['stage'] = 'done' if ok else 'stitch failed'
        e['complete'] = bool(rep.get('complete'))
        e['not_final'] = rep.get('not_final', [])
        e['video'] = pv.name if pv else None
        e['finished'] = time.strftime('%H:%M')
    write_status()
    log('%s %s%s' % (ep, 'COMPLETE' if e['complete'] else 'NOT COMPLETE', '' if e['complete'] else ' (not final: %s)' % ', '.join(e['not_final']) or ''))
    if pv:
        print('EPISODE_DONE %s %s' % (ep, pv), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--eps', default='')
    ap.add_argument('--retries', type=int, default=2)
    ap.add_argument('--parallel-stitch', action='store_true')
    ap.add_argument('--profile', default='')
    a = ap.parse_args()
    WATCH.mkdir(exist_ok=True)
    shutil.copy(HERE / 'watch_page.html', WATCH / 'index.html')
    idx = json.loads((HERE / 'films' / 'index.json').read_text(encoding='utf-8'))['episodes']
    order = [e['id'] for e in sorted(idx, key=lambda e: e['release']) if e['style'] == 'A']
    eps = [x for x in (a.eps.split(',') if a.eps else order)]
    for ep in eps:
        (PKG / 'work' / ep).mkdir(parents=True, exist_ok=True)
        STATE['episodes'][ep] = {'stage': 'waiting', 'complete': False, 'video': None}
    local = json.loads((HERE / 'local.json').read_text(encoding='utf-8-sig'))
    stop = threading.Event()
    threading.Thread(target=heartbeat, args=(stop,), daemon=True).start()
    extra = ('--profile', a.profile) if a.profile else ()
    proc = comfy_up(local)
    stitches = []
    try:
        for ep in eps:
            t0 = time.time()
            rp = PKG / 'out' / ep / 'stitch_report.json'
            if rp.exists() and json.loads(rp.read_text(encoding='utf-8')).get('complete'):
                log('%s already COMPLETE, skipped' % ep)
                STATE['episodes'][ep].update(stage='done', complete=True, video='%s.mp4' % ep if (WATCH / ('%s.mp4' % ep)).exists() else None)
                continue
            if not (stage(ep, 'preflight', 1, extra) and stage(ep, 'voice', a.retries)):
                STATE['episodes'][ep]['stage'] = 'preflight/voice failed'; continue
            ok = stage(ep, 'stills', a.retries, extra) and stage(ep, 'clips', a.retries, extra)
            log('%s GPU stages %s in %.0f min' % (ep, 'done' if ok else 'FAILED', (time.time() - t0) / 60))
            if not ok:                                         # do not stitch a half-made episode; the next run resumes it
                STATE['episodes'][ep]['stage'] = 'clips failed (will resume next run)'
                continue
            if a.parallel_stitch:
                th = threading.Thread(target=finish, args=(ep, a.retries)); th.start(); stitches.append(th)
            else:
                finish(ep, a.retries)
        for th in stitches:
            th.join()
    finally:
        if proc and proc.poll() is None:
            proc.terminate()
            log('ComfyUI stopped')
        STATE['now'] = 'finished'
        write_status()
        stop.set()
    done = [ep for ep in eps if STATE['episodes'][ep].get('complete')]
    log('ALL DONE: %d of %d episodes COMPLETE (%s)' % (len(done), len(eps), ', '.join(done) or 'none'))
    print('ALL_DONE', flush=True)


if __name__ == '__main__':
    main()
