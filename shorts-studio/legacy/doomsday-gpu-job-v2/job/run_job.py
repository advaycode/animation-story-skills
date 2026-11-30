"""The GPU job for the Doomsday Shorts: voice, start frames, Wan clips, then the stitch. One episode at a time.

    python job/run_job.py preflight --ep A01      is this machine ready? (spends no GPU time)
    python job/run_job.py look --ep A01           preflight, the voice, every start frame (a little GPU), then the whole
                                                  film with the start frames held still: look at it before the long render
    python job/run_job.py all --ep A01            everything: preflight, voice, start frames, clips, stitch, the zip to send back
    python job/run_job.py stills --ep A01 --only A01_S07     redo one start frame (delete it first, or give it a new seed)
    python job/run_job.py clips --ep A01 --only V01_S21      redo one clip           --takes 2  a second take of each
    python job/run_job.py voice --ep A01          only the narration
    python job/run_job.py stitch --ep A01         stitch again from whatever exists
    python job/run_job.py status --ep A01         what exists for each shot
    python job/run_job.py pack --ep A01           zip the result to send back
    python job/run_job.py selftest                no GPU: every film, every graph, then the whole job for A01 against a
                                                  fake ComfyUI, stitched and checked

--ep takes one id (A01..A07) or "all" (every Style A episode, in release order). Style B episodes (B01..B03) are
drawn in code and are not part of this job.

Options: --profile 14b|5b (default: the one setup fetched)   --draft (smaller, for a look-test)
         --takes N (at least N takes of every clip)   --url http://127.0.0.1:8188   --scale 0.5 (stitch smaller)

What the GPU makes, and what it does not
    start frames   Wan 2.2 TI2V 5B, one picture per shot from the film's still prompt (704x1280). A start frame
                   someone made by hand (the Blender blocky kit, a fixed-up picture) goes in job/stills_override/
                   under the same name and always wins.
    clips          Wan 2.2 i2v 14B with the 4-step LoRAs continues each start frame (576x1024, 16 fps). The clip
                   prompt always says "Static camera": the stitch makes every camera move.
    everything else  the voice (Kokoro, on the CPU), the cards, the captions, the camera moves, the grade and the sound
                   are made on the CPU by job/voice.py, job/stitch.py and job/score.py.

`all` ends with COMPLETE only when every clip is rendered and the voice is the real one. Anything less ends with
NOT COMPLETE and a non-zero exit, and names what is missing. Every stage is resumable: whatever is already on disk
is kept. Delete a start frame (work/<EP>/stills/<KF>.png) or a clip folder (work/<EP>/clips/<shot>/take1) to make it again.
"""
import argparse
import atexit
import hashlib
import json
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(HERE))
import dd_comfy as cf                                             # noqa: E402
import voice as vo                                                # noqa: E402

M = cf.MODELS
LOG = None
STYLE_A = None


def episodes(arg):
    idx = json.loads((HERE / 'films' / 'index.json').read_text(encoding='utf-8'))['episodes']
    a = [e['id'] for e in sorted(idx, key=lambda e: e['release']) if e['style'] == 'A']
    if arg == 'all':
        return a
    if arg not in [e['id'] for e in idx]:
        sys.exit('no episode %s (have: %s)' % (arg, ', '.join(e['id'] for e in idx)))
    if arg not in a:
        sys.exit('%s is a Style B (chibi 2D) episode: it is drawn in code, not rendered by this job.' % arg)
    return [arg]


HOT, COOL = 75, 65        # GPU core degrees C: pause at HOT until back to COOL (memory temp is not readable on GeForce, so the core limit is kept low)
FAN_HIGH = 90             # fan %: fans this close to full speed also mean "rest", to spare the bearings
THR = 'clocks_throttle_reasons.hw_thermal_slowdown,clocks_throttle_reasons.sw_thermal_slowdown'


def gpu_state():
    """(core C, fan %, thermal throttling?) or (None, None, False) if nvidia-smi can't be read."""
    try:
        r = subprocess.run(['nvidia-smi', '--query-gpu=temperature.gpu,fan.speed,' + THR, '--format=csv,noheader,nounits'],
                           capture_output=True, text=True, timeout=10)
        v = [x.strip() for x in r.stdout.strip().splitlines()[0].split(',')]
        fan = int(v[1]) if v[1].isdigit() else None
        return int(v[0]), fan, any(x == 'Active' for x in v[2:])
    except Exception:
        return None, None, False


def gpu_temp():
    return gpu_state()[0]


def cool_down():
    """Heat guard: before each picture or clip, rest while the card is hot, throttling or the fans are near full.
    Costs nothing when the card is healthy."""
    t, fan, thr = gpu_state()
    if t is None or (t < HOT and not thr and (fan is None or fan < FAN_HIGH)):
        return
    why = 'thermal throttling' if thr else ('fans at %d%%' % fan if t < HOT else '%d C' % t)
    log('    GPU %s: resting until it is back to %d C' % (why, COOL))
    t0 = time.time()
    while time.time() - t0 < 900:
        t, fan, thr = gpu_state()
        if t is None or (t <= COOL and not thr):
            break
        time.sleep(10)
    log('    GPU at %s C after %d s; carrying on' % (t, time.time() - t0))


def log(*a):
    line = ' '.join(str(x) for x in a)
    print(line, flush=True)
    if LOG:
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(time.strftime('%H:%M:%S ') + line + '\n')


class Job:
    def __init__(self, a, ep):
        global LOG
        self.a, self.ep = a, ep
        self.work = Path(a.work or (PKG / 'work' / ep)).resolve()
        self.out = Path(a.out or (PKG / 'out' / ep)).resolve()
        self.work.mkdir(parents=True, exist_ok=True)
        LOG = self.work / 'job.log'
        self.F = json.loads((HERE / 'films' / ('%s.json' % ep)).read_text(encoding='utf-8'))
        p = HERE / 'local.json'
        self.local = json.loads(p.read_text(encoding='utf-8-sig')) if p.exists() else {}
        a.profile = a.profile or self.local.get('model') or '14b'
        self.P = M['profiles'][a.profile]
        self.url = a.url or self.local.get('url') or 'http://127.0.0.1:8188'
        self.c = cf.Comfy(self.url)
        self.proc = None
        self.timings = []
        p = self.work / 'picks.json'
        self.picks = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
        self.shot = {s['id']: s for s in self.F['shots']}

    # -- ComfyUI (as in the habits job)
    def server(self):
        if self.c.alive():
            return
        root = self.local.get('comfy_dir')
        if not root:
            sys.exit('ComfyUI is not answering at %s and job/local.json does not say where it is installed.\n'
                     'Run 1_SETUP_ONCE.bat, or start ComfyUI yourself and run this again.' % self.url)
        root = Path(root)
        main = root / 'ComfyUI' / 'main.py' if (root / 'ComfyUI' / 'main.py').exists() else root / 'main.py'
        args = [self.local.get('python') or sys.executable, '-s', str(main), '--port', str(urlparse(self.url).port or 8188), '--disable-auto-launch']
        if (root / 'python_embeded').exists():
            args.append('--windows-standalone-build')
        log('starting ComfyUI:', ' '.join(args))
        self.proc = subprocess.Popen(args, cwd=str(root), stdout=open(self.work / 'comfyui.log', 'ab'), stderr=subprocess.STDOUT)
        atexit.register(self.stop)
        t0 = time.time()
        while not self.c.alive():
            if self.proc.poll() is not None:
                sys.exit('ComfyUI stopped while starting. Read work/%s/comfyui.log (an old Nvidia driver is the usual cause).' % self.ep)
            if time.time() - t0 > 600:
                sys.exit('ComfyUI did not answer within 10 minutes. Read work/%s/comfyui.log.' % self.ep)
            time.sleep(3)
        log('ComfyUI is up after %d s' % (time.time() - t0))

    def stop(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()

    def run(self, graph, label):
        bad = cf.check(graph, self.c.info())
        if bad:
            sys.exit('ComfyUI would reject "%s":\n  - %s' % (label, '\n  - '.join(bad)))
        t0, said = time.time(), [0]

        def tick(el):
            if el - said[0] >= 60:
                said[0] = el
                log('    ... %s, %d min' % (label, el // 60))
        try:
            entry = self.c.wait(self.c.queue(graph), tick=tick)
        except KeyboardInterrupt:
            self.c.interrupt()
            raise
        ims = sorted(self.c.images(entry), key=lambda im: im['filename'])
        if not ims:
            raise cf.ComfyError('"%s" finished without a picture' % label)
        return ims, time.time() - t0

    @staticmethod
    def sha(p):
        return hashlib.sha1(Path(p).read_bytes()).hexdigest()[:16]

    def only(self):
        return set(self.a.only.split(',')) if self.a.only else None

    # -- start frames (Wan 2.2 TI2V 5B, text to image, portrait)
    def still_size(self):
        w, h = M['profiles']['5b']['draft_size' if self.a.draft else 'size']
        return min(w, h), max(w, h)                          # portrait: 704x1280 (draft 544x960)

    def still_path(self, kf):
        o = HERE / 'stills_override' / (kf + '.png')
        return o if o.exists() else self.work / 'stills' / (kf + '.png')

    def still_graph(self, st, retry=0):
        w, h = self.still_size()
        seed = int(self.picks.get('seeds', {}).get(st['id'], st['wan5b']['seed'])) + 17 * retry
        neg = self.F['style_lock'].get('negative_still') or st['wan5b'].get('negative')
        g = cf.wan22_5b(st['prompt'], neg, w, h, 1, seed, 'doomsday/%s/%s' % (self.ep, st['id']),
                        steps=M['profiles']['5b']['draft_steps'] if self.a.draft else None)
        return g, {'seed': seed, 'size': [w, h], 'prompt': st['prompt'], 'negative': neg, 'draft': bool(self.a.draft)}

    def stills(self):
        only = self.only()
        todo = [st for st in self.F['stills'] if (not only or st['shot'] in only or st['id'] in only)]
        stale = 0
        for st in todo:                                       # v3: a start frame made from an older prompt (another look) is remade
            p, side = self.work / 'stills' / (st['id'] + '.png'), self.work / 'stills' / (st['id'] + '.json')
            if p.exists() and side.exists() and not (HERE / 'stills_override' / (st['id'] + '.png')).exists():
                try:
                    was = json.loads(side.read_text(encoding='utf-8')).get('prompt')
                except ValueError:
                    was = None
                if was and was != st['prompt']:
                    p.unlink(); side.unlink(); stale += 1     # its clips follow: they are keyed to the start frame's hash
        if stale:
            log('start frames: %d were made for an older prompt or look and will be made again' % stale)
        have = [st for st in todo if self.still_path(st['id']).exists()]
        todo = [st for st in todo if st not in have]
        log('start frames: %d to make, %d already here (%d made by hand in job/stills_override)' % (
            len(todo), len(have), sum(1 for st in self.F['stills'] if (HERE / 'stills_override' / (st['id'] + '.png')).exists())))
        d = self.work / 'stills'
        d.mkdir(parents=True, exist_ok=True)
        failed = []
        for st in todo:
            cool_down()
            for retry in (0, 1):
                try:
                    g, meta = self.still_graph(st, retry)
                    ims, sec = self.run(g, 'start frame %s' % st['id'])
                    self.c.fetch(ims[0], d / (st['id'] + '.png'))
                    meta.update(seconds=round(sec, 1))
                    (d / (st['id'] + '.json')).write_text(json.dumps(meta, indent=1), encoding='utf-8')
                    log('  %s  %.0f s' % (st['id'], sec))
                    break
                except cf.ComfyError as e:
                    log('  %s FAILED%s: %s' % (st['id'], ', trying once more' if not retry else '', e))
            else:
                failed.append(st['id'])
        return failed

    # -- clips (Wan 2.2 i2v 14B, or 5B on a small card)
    def clip_size(self, small=False):
        p = self.P
        w, h = p['draft_size'] if (self.a.draft or small) else p['size']
        return min(w, h), max(w, h)                          # portrait: 576x1024 (14B) or 704x1280 (5B)

    def length(self, s):
        return cf.clip_length(s['frames'], self.P['fps'], self.P['max_length'], self.F['clips'][0]['handle_frames'] if self.F['clips'] else 8)

    def clip_graph(self, cl, take, image, retry=0):
        s = self.shot[cl['shot']]
        w, h = self.clip_size(small=retry >= 2)
        length, head = self.length(s)
        seed = int(self.picks.get('seeds', {}).get(s['id'], cl['seed'])) + 1000 * (take - 1) + 17 * retry
        pre = 'doomsday/%s/%s_t%d/f' % (self.ep, s['id'], take)
        if self.a.profile == '14b':
            g = cf.wan22_14b(cl['prompt'], cl['negative'], w, h, length, seed, pre, image)
        else:
            g = cf.wan22_5b(cl['prompt'], cl['negative'], w, h, length, seed, pre, image, steps=self.P['draft_steps'] if self.a.draft else None)
        return g, {'fps': self.P['fps'], 'head': head, 'pre': cl['handle_frames'], 'length': length, 'size': [w, h], 'seed': seed,
                   'profile': self.a.profile, 'draft': bool(self.a.draft), 'prompt': cl['prompt'], 'negative': cl['negative'], 'still': cl['still']}

    def clip_jobs(self):
        only = self.only()
        out = []
        for cl in self.F['clips']:
            if only and cl['shot'] not in only:
                continue
            for t in range(1, max(self.a.takes or 0, cl.get('takes', 1)) + 1):
                out.append((cl, t))
        return out

    def clips(self):
        jobs = self.clip_jobs()

        def fresh(cl, t):                                     # same start frame, same shot length: keep it
            p = self.work / 'clips' / cl['shot'] / ('take%d' % t) / 'clip.json'
            sp = self.still_path(cl['still'])
            if not (p.exists() and sp.exists()):
                return False
            try:
                m = json.loads(p.read_text(encoding='utf-8'))
            except ValueError:                                # half-written by a run that was stopped: make it again
                return False
            return m.get('start_sha') == self.sha(sp) and m.get('shot_frames') == self.shot[cl['shot']]['frames']
        todo = [(cl, t) for cl, t in jobs if not fresh(cl, t)]
        left = sum(self.length(self.shot[cl['shot']])[0] for cl, _ in todo)
        w, h = self.clip_size()
        log('clips: %d to make (%d model frames at %dx%d), %d already here, profile %s%s' % (
            len(todo), left, w, h, len(jobs) - len(todo), self.a.profile, ', draft' if self.a.draft else ''))
        failed = []
        for cl, take in todo:
            cool_down()
            still = self.still_path(cl['still'])
            if not still.exists():
                log('  %s skipped: its start frame %s is not made yet (run the stills stage)' % (cl['shot'], cl['still'])); failed.append(cl['shot']); continue
            d = self.work / 'clips' / cl['shot'] / ('take%d' % take)
            ims = None
            for retry in (0, 1, 2):                            # a new seed, then a smaller size
                if d.exists():
                    for _ in range(10):                        # a sync tool or a viewer may hold a frame open for a moment
                        try:
                            shutil.rmtree(d)
                            break
                        except PermissionError:
                            time.sleep(3)
                    else:                                      # still held: set it aside and carry on
                        d.rename(d.with_name('%s_stale_%d' % (d.name, int(time.time()))))
                d.mkdir(parents=True)
                try:
                    g, meta = self.clip_graph(cl, take, self.c.upload(still, 'dd_%s.png' % cl['still']), retry)
                    ims, sec = self.run(g, 'clip %s take %d' % (cl['shot'], take))
                    for j, im in enumerate(ims):
                        self.c.fetch(im, d / ('%04d.png' % (j + 1)))
                    break
                except cf.ComfyError as e:
                    ims = None
                    log('  %s take %d FAILED%s: %s' % (cl['shot'], take, (', trying once more', ', trying once more at a smaller size', '')[retry], e))
            if ims is None:
                failed.append(cl['shot']); continue
            meta.update(count=len(ims), seconds=round(sec, 1), shot_frames=self.shot[cl['shot']]['frames'], start_sha=self.sha(still))
            (d / 'clip.json').write_text(json.dumps(meta, indent=2), encoding='utf-8')
            self.timings.append({'shot': cl['shot'], 'take': take, 'frames': len(ims), 'seconds': round(sec, 1)})
            (self.work / 'timings.json').write_text(json.dumps(self.timings, indent=2), encoding='utf-8')
            left -= meta['length']
            rate = sum(x['seconds'] for x in self.timings) / max(1, sum(x['frames'] for x in self.timings))
            log('  %s take %d  %d frames in %.1f min  (%.1f s a frame; about %.0f min of clips left)' % (
                cl['shot'], take, len(ims), sec / 60, rate, left * rate / 60))
        return failed

    # -- voice, stitch
    def voice(self, engine=None):
        rep = vo.render(self.F, self.work, engine)
        log('voice: %s, %d lines%s' % (rep['engine'], len(rep['lines']), '  (PLACEHOLDER voice: the film cannot be COMPLETE until Kokoro is installed)' if rep['placeholder'] else ''))
        for k in rep['too_long']:
            v = rep['lines'][k]
            log('  TOO LONG %s: the line takes %.2f s, the shot has %.2f s. It spills into the next shot; send work/%s/vo to the writer.' % (k, v['seconds'], v['room'], self.ep))
        return rep

    def stitch(self, cmd='render'):
        r = subprocess.run([sys.executable, str(HERE / 'stitch.py'), cmd, '--ep', self.ep, '--work', str(self.work), '--out', str(self.out),
                            '--scale', str(self.a.scale)])
        if r.returncode:
            sys.exit('the stitch failed (see above)')

    # -- checks
    def preflight(self):
        rep, bad = {'episode': self.ep, 'profile': self.a.profile, 'url': self.url}, []
        n = sum(1 for s in self.F['shots'])
        if self.F['shots'][-1]['f1'] != self.F['frames'] or any(a['f1'] != b['f0'] for a, b in zip(self.F['shots'], self.F['shots'][1:])):
            bad.append('job/films/%s.json: the shots do not tile the film (rebuild it with authoring/build.py)' % self.ep)
        self.server()
        st = self.c.stats()
        dev = (st.get('devices') or [{}])[0]
        vram = dev.get('vram_total', 0) / 2 ** 30
        rep.update(gpu=dev.get('name'), vram_gb=round(vram, 1), comfyui=st.get('system', {}).get('comfyui_version'))
        log('GPU: %s, %.1f GB   ComfyUI %s   %s: %d shots, %d start frames, %d clips' % (rep['gpu'], vram, rep['comfyui'], self.ep, n, len(self.F['stills']), len(self.F['clips'])))
        if 'cuda' not in str(dev.get('type', '')).lower() and 'cuda' not in str(dev.get('name', '')).lower():
            bad.append('ComfyUI is not on an Nvidia CUDA device (it reports "%s")' % dev.get('name'))
        if self.a.profile == '14b' and 0 < vram < 15:
            bad.append('profile 14b wants a 16 GB card; this one has %.0f GB. Use --profile 5b.' % vram)
        ram = st.get('system', {}).get('ram_total', 0) / 2 ** 30
        rep['ram_gb'] = round(ram, 1)
        if self.a.profile == '14b' and 0 < ram < 30:
            log('NOTE: %.0f GB of memory. Profile 14b swaps two 14 GB models; with under 32 GB it will run, slowly.' % ram)
        if self.F['stills']:
            bad += [p for p in cf.check(self.still_graph(self.F['stills'][0])[0], self.c.info()) if p not in bad]
        if self.F['clips']:
            bad += [p for p in cf.check(self.clip_graph(self.F['clips'][0], 1, 'x.png')[0], self.c.info()) if p not in bad]
        free = shutil.disk_usage(self.work).free / 2 ** 30
        rep['free_gb'] = round(free, 1)
        if free < 8:
            bad.append('only %.0f GB free where the frames go; 8 GB wanted' % free)
        r = subprocess.run([sys.executable, '-c', 'import sys; sys.path.insert(0, r"%s"); import stitch; stitch.ensure_ffmpeg(r"%s")' % (HERE, self.work)],
                           capture_output=True, text=True)
        if r.returncode:
            bad.append('the stitch cannot start: ' + (r.stderr.strip().splitlines() or ['?'])[-1])
        eng = vo.pick_engine(self.a.voice)
        rep['voice'] = eng
        if eng is None:
            bad.append('no voice engine: run 1_SETUP_ONCE.bat (it installs Kokoro)')
        elif eng != 'kokoro':
            log('NOTE: Kokoro is not installed; the narration will be the Windows PLACEHOLDER voice and the film cannot be COMPLETE.')
        rep.update(verdict='FAILED' if bad else 'PASSED', problems=bad)
        (self.work / 'preflight.json').write_text(json.dumps(rep, indent=2), encoding='utf-8')
        if bad:
            log('PREFLIGHT FAILED:\n  - ' + '\n  - '.join(bad))
            sys.exit(1)
        log('PREFLIGHT PASSED (%s, profile %s)' % (self.ep, self.a.profile))

    def status(self):
        for s in self.F['shots']:
            have = []
            if s.get('still'):
                p = self.still_path(s['still'])
                have.append(('start frame (by hand)' if 'override' in str(p) else 'start frame') if p.exists() else 'NO START FRAME')
            if s.get('clip'):
                takes = sorted(p.parent.name for p in (self.work / 'clips' / s['id']).glob('take*/clip.json'))
                have.append('clip: ' + ', '.join(takes) if takes else 'NO CLIP YET')
            if s['source'] == 'card':
                have.append('card, made by the stitch')
            if (s.get('vo') or {}).get('text'):
                have.append('voice' if (self.work / 'vo' / ('%s.wav' % s['id'])).exists() else 'NO VOICE')
            log('%-8s %5d-%-5d %s  %-5s %-6s %-7s %s' % (s['id'], s['f0'], s['f1'] - 1, s['tc_in'], s['size'], s['source'], s['camera']['op'], '; '.join(have)))

    def pack(self):
        home = PKG if self.out.parent == PKG / 'out' else self.out.parent        # the self-test keeps its zip in out_selftest
        dst = home / ('RESULT_doomsday_%s.zip' % self.ep)
        keep = [p for p in self.out.rglob('*') if p.is_file()]
        keep += [p for p in (self.work / n for n in ('preflight.json', 'timings.json', 'job.log', 'picks.json')) if p.exists()]
        keep += [self.work / 'vo' / 'report.json'] if (self.work / 'vo' / 'report.json').exists() else []
        keep += list((self.work / 'stills').glob('*.json')) if (self.work / 'stills').exists() else []
        keep += list((self.work / 'clips').glob('*/take*/clip.json')) if (self.work / 'clips').exists() else []
        if (self.work / 'clips').exists():
            for d in (self.work / 'clips').glob('*/take*'):
                fr = sorted(d.glob('[0-9]*.png'))
                keep += [fr[i] for i in sorted({0, len(fr) // 2, len(fr) - 1})] if fr else []
        if self.a.frames:
            keep += list((self.work / 'clips').glob('*/take*/*.png'))
        small = self.work / 'stills_small'                    # every start frame, small, so the takes can be judged without the GPU machine
        if (self.work / 'stills').exists():
            small.mkdir(exist_ok=True)
            from PIL import Image
            for p in (self.work / 'stills').glob('*.png'):
                q = small / (p.stem + '.jpg')
                if not q.exists():
                    Image.open(p).convert('RGB').resize((352, 640)).save(q, quality=85)
                keep.append(q)

        def name(p):
            for base in (PKG,):
                try:
                    return p.relative_to(base)
                except ValueError:
                    pass
            return Path(p.name)
        with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
            for p in sorted(set(keep)):
                z.write(p, name(p))
        log('packed %d files: %s (%.0f MB). Send this file back.' % (len(set(keep)), dst, dst.stat().st_size / 2 ** 20))


def selftest(a):
    """No GPU. 1) every film tiles its frames. 2) every start-frame and clip graph, both profiles, against the node
    list read from ComfyUI's source. 3) A01 end to end against a fake ComfyUI (draft size), a second take picked,
    the voice as a test tone, then a real stitch at quarter size, checked."""
    import fake_comfy
    ok = True
    info = json.loads((HERE / 'object_info_verified.json').read_text(encoding='utf-8'))['nodes']
    for ep in episodes('all'):
        F = json.loads((HERE / 'films' / ('%s.json' % ep)).read_text(encoding='utf-8'))
        tiles = F['shots'][0]['f0'] == 0 and F['shots'][-1]['f1'] == F['frames'] and all(x['f1'] == y['f0'] for x, y in zip(F['shots'], F['shots'][1:]))
        ok &= tiles
        n = 0
        for prof in ('14b', '5b'):
            b = argparse.Namespace(**vars(a)); b.profile, b.work, b.out = prof, str(PKG / 'work_selftest' / ep), str(PKG / 'out_selftest' / ep)
            j = Job(b, ep)
            for st in F['stills']:
                bad = cf.check(j.still_graph(st)[0], info); n += 1
                if bad:
                    ok = False; print('  GRAPH PROBLEM %s: %s' % (st['id'], bad))
            for cl in F['clips']:
                g, meta = j.clip_graph(cl, 1, 'x.png')
                s = j.shot[cl['shot']]
                fits = (meta['length'] - 1) % 4 == 0 and meta['length'] <= j.P['max_length']
                covers = meta['length'] - meta['head'] >= (s['frames'] + 2 * meta['pre']) * meta['fps'] / 24
                ok &= fits
                bad = cf.check(g, info); n += 1
                if bad:
                    ok = False; print('  GRAPH PROBLEM %s: %s' % (cl['id'], bad))
        print('%s  %4d frames, tiles: %s, %d graphs checked (both profiles)' % (ep, F['frames'], 'yes' if tiles else 'NO', n))
    ep = 'V01'
    for d in (PKG / 'work_selftest' / ep, PKG / 'out_selftest' / ep):
        if d.exists():
            shutil.rmtree(d)
    srv = fake_comfy.start(18189)
    try:
        b = argparse.Namespace(**vars(a)); b.profile, b.work, b.out, b.url, b.draft, b.only, b.takes = '14b', str(PKG / 'work_selftest' / ep), str(PKG / 'out_selftest' / ep), 'http://127.0.0.1:18189', True, '', 0
        j = Job(b, ep)
        j.preflight()
        j.voice('tone')
        ok &= not j.stills()
        ok &= not j.clips()
        b2 = argparse.Namespace(**vars(b)); b2.only, b2.takes = 'V01_S21', 2
        ok &= not Job(b2, ep).clips()                        # a second take of the reveal
        (Path(b.work) / 'picks.json').write_text(json.dumps({'V01_S21': 2}), encoding='utf-8')
        b.scale = 0.25
        j = Job(b, ep)
        j.stitch('sheet'); j.stitch(); j.status(); j.pack()
        rep = json.loads((Path(b.out) / 'stitch_report.json').read_text(encoding='utf-8'))
        pic_ok = not rep['not_final']
        ok &= rep['frames'] == j.F['frames'] and pic_ok and 'take2' in rep['sources']['V01_S21']
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(Path(b.out) / rep['file'])],
                                   capture_output=True, text=True).stdout.strip() or 0)
        ok &= abs(dur - j.F['frames'] / 24) < 0.1
        print('V01 stitched: %d frames, %.2f s of video, every picture final: %s, reveal from %s, voice "%s" (a placeholder, as a test should be)' % (
            rep['frames'], dur, pic_ok, rep['sources']['V01_S21'], rep['voice']))
    finally:
        srv.shutdown()
    print('SELFTEST', 'PASSED' if ok else 'FAILED')
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser(description='The Doomsday Shorts GPU job', epilog=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['preflight', 'voice', 'stills', 'clips', 'look', 'all', 'stitch', 'sheet', 'status', 'pack', 'selftest'])
    ap.add_argument('--ep', default='V01')
    ap.add_argument('--profile', choices=list(M['profiles']), default=None, help='default: the one setup fetched, else 14b')
    ap.add_argument('--takes', type=int, default=0)
    ap.add_argument('--only', default='')
    ap.add_argument('--draft', action='store_true', help='smaller, for a look-test')
    ap.add_argument('--voice', choices=['kokoro', 'sapi'], default=None, help='default: Kokoro if installed, else the placeholder')
    ap.add_argument('--frames', action='store_true', help='pack: include every clip frame (large)')
    ap.add_argument('--url', default='')
    ap.add_argument('--scale', type=float, default=1.0)
    ap.add_argument('--work', default='')
    ap.add_argument('--out', default='')
    a = ap.parse_args()
    if a.cmd == 'selftest':
        return selftest(a)
    code = 0
    for ep in episodes(a.ep):
        j = Job(a, ep)
        if a.cmd in ('stitch', 'sheet'):
            j.stitch('render' if a.cmd == 'stitch' else 'sheet'); continue
        if a.cmd == 'status':
            j.status(); continue
        if a.cmd == 'pack':
            j.pack(); continue
        if a.cmd == 'voice':
            j.voice(a.voice); continue
        if a.cmd == 'preflight':
            j.preflight(); continue
        if a.cmd == 'look':
            j.preflight(); j.voice(a.voice); j.stills(); j.stop(); j.stitch('sheet'); j.stitch()
            log('Look at out/%s/storyboard_sheet.jpg and the mp4 in out/%s before the long render. Where a shot says '
                'START FRAME, HELD, nothing moves yet: that is what the clips add.' % (ep, ep))
            continue
        j.server()
        if a.cmd == 'stills':
            code |= 1 if j.stills() else 0; continue
        if a.cmd == 'clips':
            code |= 1 if j.clips() else 0; continue
        t0 = time.time()                                       # all
        j.preflight()
        j.voice(a.voice)
        j.stills()
        j.clips()
        j.stop()
        j.stitch('sheet'); j.stitch(); j.pack()
        rep = json.loads((j.out / 'stitch_report.json').read_text(encoding='utf-8'))
        log('%s finished in %.0f min.' % (ep, (time.time() - t0) / 60))
        if rep['complete']:
            log('COMPLETE: every shot is a rendered clip, a plate or a card, and the voice is the real one.')
        else:
            why = []
            if rep['not_final']:
                why.append('still a held start frame or no picture: %s' % ', '.join(rep['not_final']))
            if rep['placeholder_voice']:
                why.append('the voice is the placeholder (install Kokoro: 1_SETUP_ONCE.bat)')
            log('NOT COMPLETE. %s. Run 3_RENDER_ALL.bat again to make only what is missing.' % '; '.join(why))
            code = 1
    sys.exit(code)


if __name__ == '__main__':
    main()
