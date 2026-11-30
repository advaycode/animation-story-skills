"""Write docs/02_SCREENPLAY_<EP>.md for every Style A film: the sequence, then every shot with the exact words the
models are asked for (start frame and clip), their seeds, the narration, the camera and the sound.

    python job/make_screenplay.py          (authoring/build.py runs it after rebuilding the films)
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
MADE_BY = {'wan': 'Wan continues its start frame (5B still -> 14B clip)', 'hero': 'Wan continues a detailed hero start frame',
           'plate': 'its start frame, held; the stitch moves the camera', 'card': 'the stitch: words on black'}


def sec(f):
    return '%.2f s' % (f / 24)


def write(ep):
    F = json.loads((HERE / 'films' / ('%s.json' % ep)).read_text(encoding='utf-8'))
    if F['style'] != 'A':
        return None
    st = {s['shot']: s for s in F['stills']}
    cl = {c['shot']: c for c in F['clips']}
    b = F['budget']
    L = ['# %s  %s: screenplay and shot list' % (F['id'], F['title']), '',
         'Generated from `job/films/%s.json` by `job/make_screenplay.py`. Do not edit by hand: change '
         '`authoring/spec.py` and rebuild.' % ep, '',
         '%d frames at 24 fps = %.3f s. %d BPM: one beat = %d frames. Every cut is on a beat. Releases %s.' % (
             F['frames'], F['frames'] / 24, F['tempo_bpm'], F['beat_frames'], F['release']), '',
         '**Hook:** %s' % F['hook_line'], '',
         '**Narrator:** %s, Kokoro voice `%s` at %s× speed. %s' % (F['narrator'], F['voice']['kokoro'], F['voice']['speed'],
             ('Second voices: ' + ', '.join('%s `%s`' % (k, v['kokoro']) for k, v in F.get('second_voices', {}).items())) if F.get('second_voices') else ''), '',
         '**GPU budget:** %d start frames (Wan 5B), %d clips (%d with a planned second take), %d model frames.' % (
             len(F['stills']), b['clips'], sum(1 for c in F['clips'] if c['takes'] > 1), b['model_frames']), '',
         '**Facts the film may claim (nothing else):**'] + ['- ' + f for f in F['facts']] + ['',
         '## The sequence', '',
         '| # | Shot | In | Out | Frames | Size | Made by | Camera | Narration |', '|---|---|---|---|---|---|---|---|---|']
    for s in F['shots']:
        L.append('| %d | %s | %s | %s | %d to %d | %s | %s | %s | %s |' % (
            s['n'], s['id'], sec(s['f0']), sec(s['f1']), s['f0'], s['f1'] - 1, s['size'], s['source'], s['camera']['op'],
            s['vo']['text'] or '(silence)'))
    L += ['', 'Camera ops (the stitch, on a 20% overscan, eased in and out): push_s 1.00 to 1.05, push_m to 1.10, push_f to 1.18; '
          'pull_* the reverse; static holds. A clip is never asked to move the camera.', '', '## Shot by shot', '']
    for s in F['shots']:
        L += ['### %s  (%s to %s, frames %d to %d, %d frames)' % (s['id'], sec(s['f0']), sec(s['f1']), s['f0'], s['f1'] - 1, s['frames']), '',
              s['does'], '',
              '- Size %s, look %s, camera %s (zoom %.2f to %.2f%s). Made by: %s.' % (
                  s['size'], s['look'], s['camera']['op'], s['camera']['zoom_from'], s['camera']['zoom_to'],
                  ', roll %.0f°' % s['camera']['roll_deg'] if s['camera']['roll_deg'] else '', MADE_BY[s['source']])]
        if s['vo']['text']:
            L.append('- Narration (%s): "%s"' % (s['vo']['speaker'], s['vo']['text']))
        snd = ', '.join('%s at frame %d' % (e['name'], e['frame']) for e in s['sound']['sfx'])
        if s['sound']['music'] or snd:
            L.append('- Sound: %s%s' % (('music ' + s['sound']['music'] + '; ') if s['sound']['music'] else '', snd or 'no effects'))
        if s['id'] in st:
            x = st[s['id']]
            L += ['- **Start frame** `%s` (%s, seed %d, 704x1280; a hand-made `job/stills_override/%s.png` replaces it):' % (
                x['id'], 'Wan 2.2 TI2V 5B' if x['source'] == 'wan5b' else 'Wan 2.2 TI2V 5B until the Blender kit exists', x['wan5b']['seed'], x['id']), '',
                  '  > ' + x['prompt'], '']
        if s['id'] in cl:
            c = cl[s['id']]
            L += ['- **Clip** `%s` (Wan 2.2 i2v 14B, 4-step, seed %d, %d model frames at 16 fps, %d take%s):' % (
                c['id'], c['seed'], c['length'], c['takes'], 's' if c['takes'] > 1 else ''), '',
                  '  > ' + c['prompt'], '']
        L.append('')
    dst = PKG / 'docs' / ('02_SCREENPLAY_%s.md' % ep)
    dst.write_text('\n'.join(L), encoding='utf-8')
    return dst


def main():
    idx = json.loads((HERE / 'films' / 'index.json').read_text(encoding='utf-8'))['episodes']
    for e in idx:
        p = write(e['id'])
        if p:
            print('wrote', p.relative_to(PKG))


if __name__ == '__main__':
    main()
