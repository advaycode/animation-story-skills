"""A stand-in ComfyUI for `run_job.py selftest`: the same HTTP surface the job uses, pictures made with PIL.

It checks each queued graph the way ComfyUI would (every node known, every required input present), then
"renders" a clip at the size the graph asked for: `length` frames of the uploaded start frame, as a locked-off
shot would be, with the three things a real clip does that the stitch has to cope with:
    something moves in front of the wall       a hand-sized shape crosses the upper half of the frame
    the whole picture breathes                 it slides up to two pixels and back
    the picture is not the start frame         a little noise on every frame
No GPU, no model.
"""
import io
import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np
from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
INFO = json.loads((HERE / 'object_info_verified.json').read_text(encoding='utf-8'))['nodes']
STATE = {'history': {}, 'files': {}, 'uploads': {}}


def png(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()


def from_start(start, w, h, i, n, seed):
    im = Image.open(io.BytesIO(start)).convert('RGB').resize((w, h), Image.BILINEAR)
    k = i / max(1, n - 1)
    im = ImageChops.offset(im, int(round(2 * np.sin(2 * np.pi * k))), int(round(1.5 * np.sin(4 * np.pi * k))))
    d = ImageDraw.Draw(im)
    x, y = w * (0.30 + 0.45 * k), h * (0.34 + 0.05 * np.sin(6 * k))
    d.ellipse([x - 0.035 * h, y - 0.05 * h, x + 0.035 * h, y + 0.05 * h], fill=(92, 64, 44))
    a = np.asarray(im, np.float32) + np.random.default_rng(seed * 1000 + i).normal(0, 2.0, (h, w, 3))
    return png(Image.fromarray(a.clip(0, 255).astype(np.uint8)))


def execute(graph):
    kinds = {n['class_type']: n for n in graph.values()}
    for n in graph.values():
        spec = INFO.get(n['class_type'])
        if spec is None:
            return None, 'unknown node ' + n['class_type']
        for k in spec['input'].get('required', {}):
            if k not in n['inputs']:
                return None, '%s is missing %s' % (n['class_type'], k)
    lat = kinds.get('Wan22ImageToVideoLatent') or kinds['WanImageToVideo']
    w, h, n = lat['inputs']['width'], lat['inputs']['height'], lat['inputs']['length']
    samp = kinds.get('KSampler') or kinds['KSamplerAdvanced']
    seed = samp['inputs'].get('seed', samp['inputs'].get('noise_seed', 0))
    prefix = kinds['SaveImage']['inputs']['filename_prefix']
    sub, stem = prefix.rsplit('/', 1) if '/' in prefix else ('', prefix)
    if 'LoadImage' in kinds:
        start = STATE['uploads'].get(kinds['LoadImage']['inputs']['image'])
        if start is None:
            return None, 'LoadImage: file was never uploaded'
    else:                                     # text to image (a start frame): a plain picture with its prompt written on it
        if n != 1:
            return None, 'a text-only graph is only sent for a single still (length 1)'
        text = next((g['inputs']['text'] for k, g in sorted(graph.items()) if g['class_type'] == 'CLIPTextEncode'), '')
        rng = np.random.default_rng(seed)
        top, bot = rng.integers(40, 200, 3), rng.integers(20, 120, 3)
        a = np.linspace(top, bot, h)[:, None, :].repeat(w, 1).astype(np.uint8)
        im = Image.fromarray(a)
        d = ImageDraw.Draw(im)
        for i, ln in enumerate([text[j:j + 40] for j in range(0, min(len(text), 400), 40)]):
            d.text((16, 16 + 14 * i), ln, fill=(255, 255, 255))
        d.rectangle([w * 0.35, h * 0.45, w * 0.65, h * 0.75], outline=(255, 220, 60), width=4)   # "a character"
        start = png(im)
    out = []
    for i in range(n):
        name = '%s_%05d_.png' % (stem, i + 1)
        STATE['files'][(sub, name)] = start if (n == 1 and 'LoadImage' not in kinds) else from_start(start, w, h, i, n, seed)
        out.append({'filename': name, 'subfolder': sub, 'type': 'output'})
    return out, None


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, kind='application/json', code=200):
        body = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body))); self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == '/system_stats':
            return self.send({'system': {'comfyui_version': 'fake', 'python_version': 'fake', 'ram_total': 32 * 2 ** 30},
                              'devices': [{'name': 'cuda:0 FAKE RTX 5060 Ti', 'type': 'cuda', 'vram_total': 16 * 2 ** 30}]})
        if u.path == '/object_info':
            return self.send(INFO)
        if u.path.startswith('/history/'):
            pid = u.path.rsplit('/', 1)[1]
            return self.send({pid: STATE['history'][pid]} if pid in STATE['history'] else {})
        if u.path == '/view':
            q = parse_qs(u.query)
            return self.send(STATE['files'][(q.get('subfolder', [''])[0], q['filename'][0])], 'image/png')
        self.send({'error': 'not found'}, code=404)

    def do_POST(self):
        body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        if self.path == '/upload/image':
            head, rest = body.split(b'\r\n\r\n', 1)
            name = head.decode('latin-1').split('filename="', 1)[1].split('"', 1)[0]
            STATE['uploads'][name] = rest.rsplit(b'\r\n--', 2)[0]             # the picture itself: up to the next part of the form
            return self.send({'name': name, 'subfolder': '', 'type': 'input'})
        if self.path == '/prompt':
            out, err = execute(json.loads(body)['prompt'])
            if err:
                return self.send({'error': {'message': err}, 'node_errors': {}}, code=400)
            pid = uuid.uuid4().hex
            STATE['history'][pid] = {'outputs': {'11': {'images': out}}, 'status': {'status_str': 'success', 'completed': True, 'messages': []}}
            return self.send({'prompt_id': pid})
        self.send({})


def start(port):
    srv = ThreadingHTTPServer(('127.0.0.1', port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv
