"""ComfyUI over HTTP, and the WAN 2.2 graphs this job sends it (standard library only).

Two graphs, both the stock ComfyUI templates written out in API form:

    wan22_5b   Wan 2.2 TI2V 5B. No start image and length 1 gives a still; with a start image it is
               image-to-video. UNETLoader > ModelSamplingSD3 > KSampler, Wan22ImageToVideoLatent, wan2.2 VAE.
    wan22_14b  Wan 2.2 14B image-to-video, high-noise then low-noise model, each with its 4-step lightx2v
               LoRA, two KSamplerAdvanced passes split at step 2, WanImageToVideo, wan 2.1 VAE.

Frames are saved with SaveImage (the node least likely to change) and fetched back over HTTP, so the job does
not need to know where ComfyUI keeps its output folder.

Nothing here is trusted blind: check() compares every node, every input name and every option against what
the running server reports at /object_info and refuses to queue a graph the server would reject.
"""
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = json.loads((HERE / 'models.json').read_text(encoding='utf-8'))


class ComfyError(RuntimeError):
    pass


class Comfy:
    def __init__(self, url='http://127.0.0.1:8188'):
        self.url, self.client, self._info = url.rstrip('/'), uuid.uuid4().hex, None

    def _open(self, path, data=None, headers=None, timeout=60):
        req = urllib.request.Request(self.url + path, data=data, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            raise ComfyError('%s %s: %s' % (e.code, path, e.read().decode('utf-8', 'replace')[:3000]))

    def get(self, path, timeout=60):
        return json.loads(self._open(path, timeout=timeout))

    def post(self, path, obj):
        return json.loads(self._open(path, json.dumps(obj).encode(), {'Content-Type': 'application/json'}) or b'{}')

    def alive(self):
        try:
            self.get('/system_stats', timeout=4)
            return True
        except Exception:
            return False

    def stats(self):
        return self.get('/system_stats')

    def info(self):
        if self._info is None:
            self._info = self.get('/object_info', timeout=180)
        return self._info

    def upload(self, path, name):
        """Put a picture in ComfyUI's input folder under `name` (overwriting), for LoadImage."""
        b = uuid.uuid4().hex
        body = b''.join([
            ('--%s\r\nContent-Disposition: form-data; name="image"; filename="%s"\r\nContent-Type: image/png\r\n\r\n' % (b, name)).encode(),
            Path(path).read_bytes(),
            ('\r\n--%s\r\nContent-Disposition: form-data; name="overwrite"\r\n\r\ntrue\r\n--%s--\r\n' % (b, b)).encode()])
        r = json.loads(self._open('/upload/image', body, {'Content-Type': 'multipart/form-data; boundary=' + b}))
        return (r.get('subfolder') + '/' if r.get('subfolder') else '') + r['name']

    def queue(self, graph):
        return self.post('/prompt', {'prompt': graph, 'client_id': self.client})['prompt_id']

    def wait(self, pid, timeout=4 * 3600, tick=None):
        """Block until the prompt has finished; return its history entry. Raises on a failed run."""
        t0 = time.time()
        while True:
            h = self.get('/history/' + pid).get(pid)
            if h:
                st = h.get('status', {})
                if st.get('status_str') == 'error':
                    msgs = [m[1] for m in st.get('messages', []) if m and m[0] == 'execution_error']
                    raise ComfyError('ComfyUI could not run the graph: ' + json.dumps(msgs)[:3000])
                if st.get('completed', True):
                    return h
            if time.time() - t0 > timeout:
                self.interrupt()
                raise ComfyError('gave up after %d s' % timeout)
            if tick:
                tick(time.time() - t0)
            time.sleep(2)

    def images(self, entry):
        return [im for out in entry.get('outputs', {}).values() for im in out.get('images', [])]

    def fetch(self, im, dst):
        q = urllib.parse.urlencode({'filename': im['filename'], 'subfolder': im.get('subfolder', ''), 'type': im.get('type', 'output')})
        Path(dst).write_bytes(self._open('/view?' + q, timeout=300))

    def interrupt(self):
        try:
            self._open('/interrupt', b'{}', {'Content-Type': 'application/json'}, timeout=10)
        except Exception:
            pass


# ---------------------------------------------------------------- graphs
def node(kind, **inputs):
    return {'class_type': kind, 'inputs': inputs}


def name(key):
    return MODELS['files'][key]['name']


def wan22_5b(pos, neg, width, height, length, seed, prefix, image=None, steps=None):
    """Wan 2.2 TI2V 5B. length must be 4n+1; width and height multiples of 32."""
    p = MODELS['profiles']['5b']
    latent = dict(vae=['3', 0], width=width, height=height, length=length, batch_size=1)
    g = {
        '1': node('UNETLoader', unet_name=name('ti2v5b'), weight_dtype='default'),
        '2': node('CLIPLoader', clip_name=name('umt5'), type='wan', device='default'),
        '3': node('VAELoader', vae_name=name('vae22')),
        '4': node('ModelSamplingSD3', model=['1', 0], shift=p['shift']),
        '5': node('CLIPTextEncode', text=pos, clip=['2', 0]),
        '6': node('CLIPTextEncode', text=neg, clip=['2', 0]),
        '9': node('KSampler', model=['4', 0], seed=seed, steps=steps or p['steps'], cfg=p['cfg'], sampler_name=p['sampler'],
                  scheduler=p['scheduler'], positive=['5', 0], negative=['6', 0], latent_image=['8', 0], denoise=1.0),
        '10': node('VAEDecode', samples=['9', 0], vae=['3', 0]),
        '11': node('SaveImage', images=['10', 0], filename_prefix=prefix)}
    if image:
        g['7'] = node('LoadImage', image=image)
        latent['start_image'] = ['7', 0]
    g['8'] = node('Wan22ImageToVideoLatent', **latent)
    return g


def wan22_14b(pos, neg, width, height, length, seed, prefix, image):
    """Wan 2.2 14B image-to-video with the 4-step LoRAs. length 4n+1; width and height multiples of 16."""
    p = MODELS['profiles']['14b']
    common = dict(steps=p['steps'], cfg=p['cfg'], sampler_name=p['sampler'], scheduler=p['scheduler'], positive=['8', 0], negative=['8', 1])
    return {
        '1': node('UNETLoader', unet_name=name('i2v_hi'), weight_dtype='default'),
        '12': node('UNETLoader', unet_name=name('i2v_lo'), weight_dtype='default'),
        '13': node('LoraLoaderModelOnly', model=['1', 0], lora_name=name('lora_hi'), strength_model=1.0),
        '14': node('LoraLoaderModelOnly', model=['12', 0], lora_name=name('lora_lo'), strength_model=1.0),
        '4': node('ModelSamplingSD3', model=['13', 0], shift=p['shift']),
        '15': node('ModelSamplingSD3', model=['14', 0], shift=p['shift']),
        '2': node('CLIPLoader', clip_name=name('umt5'), type='wan', device='default'),
        '3': node('VAELoader', vae_name=name('vae21')),
        '5': node('CLIPTextEncode', text=pos, clip=['2', 0]),
        '6': node('CLIPTextEncode', text=neg, clip=['2', 0]),
        '7': node('LoadImage', image=image),
        '8': node('WanImageToVideo', positive=['5', 0], negative=['6', 0], vae=['3', 0], width=width, height=height, length=length,
                  batch_size=1, start_image=['7', 0]),
        '9': node('KSamplerAdvanced', model=['4', 0], add_noise='enable', noise_seed=seed, latent_image=['8', 2], start_at_step=0,
                  end_at_step=p['split'], return_with_leftover_noise='enable', **common),
        '16': node('KSamplerAdvanced', model=['15', 0], add_noise='disable', noise_seed=0, latent_image=['9', 0], start_at_step=p['split'],
                   end_at_step=10000, return_with_leftover_noise='disable', **common),
        '10': node('VAEDecode', samples=['16', 0], vae=['3', 0]),
        '11': node('SaveImage', images=['10', 0], filename_prefix=prefix)}


def options(spec):
    """The allowed values of a combo input, in either form ComfyUI has used; None for anything else."""
    if not isinstance(spec, (list, tuple)) or not spec:
        return None
    if isinstance(spec[0], (list, tuple)):
        return list(spec[0])
    if spec[0] == 'COMBO' and len(spec) > 1 and isinstance(spec[1], dict):
        return spec[1].get('options')
    return None


def check(graph, info):
    """Compare a graph with the server's own node list. Returns problems (empty = it will be accepted).
    An input the server does not know is dropped when it is one of ours that is optional there."""
    problems = []
    for nid, n in graph.items():
        kind = n['class_type']
        if kind not in info:
            problems.append('node "%s" does not exist on this ComfyUI (update ComfyUI)' % kind)
            continue
        req = info[kind]['input'].get('required', {})
        opt = info[kind]['input'].get('optional', {})
        for k in list(n['inputs']):
            if k not in req and k not in opt:
                del n['inputs'][k]                      # e.g. CLIPLoader.device on an older build
        for k in req:
            if k not in n['inputs']:
                problems.append('%s needs an input "%s" this job does not set' % (kind, k))
        for k, v in n['inputs'].items():
            if isinstance(v, list) or (kind, k) == ('LoadImage', 'image'):
                continue
            allowed = options(req.get(k) or opt.get(k))
            if allowed is not None and v not in allowed:
                where = {'unet_name': 'models/diffusion_models', 'clip_name': 'models/text_encoders', 'vae_name': 'models/vae',
                         'lora_name': 'models/loras'}.get(k)
                problems.append('%s.%s = "%s" is not available%s' % (kind, k, v, ' (file missing from %s)' % where if where else
                                                                      '; the server offers %s' % allowed[:12]))
    return problems


def clip_length(frames_24, fps, max_length, handle_24=8, head_s=0.25):
    """How many frames to ask the model for, and how many of the first to skip.

    A transition straddles its cut, so a clip is rendered past both ends of its shot: a pre-roll and a
    post-roll of `handle_24` film frames. In front of that goes a head that is thrown away (image-to-video
    starts frozen on the start image). The total is rounded up to 4n+1, which is what the model takes.
    """
    head = round(head_s * fps)
    need = head + (frames_24 + 2 * handle_24) * fps / 24.0
    n = 4 * int(-(-(need - 1) // 4)) + 1
    return min(n, max_length), head
