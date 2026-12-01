"""Script + staging lint for a story.json. Flags the problems that made D01-D10 weaker than K01.

    python kit/lint_story.py shorts/D05_xmen_return/story.json
"""
import json
import math
import sys
from collections import Counter
from pathlib import Path


def report(story):
    shots = story['shots']
    warn = []
    stages = [s.get('stage') for s in shots]
    sets = [st['set'] for st in stages if st]
    # 1. visual monotony: one set for most of the video, or the same set + frame back to back
    for name, n in Counter(sets).items():
        if n > max(4, len(shots) * 0.35):
            warn.append(f'set "{name}" is used in {n}/{len(shots)} shots - viewers see the same room for most of the video')
    run = 1
    for a, b in zip(stages, stages[1:]):
        same = a and b and a['set'] == b['set'] and a.get('frame') == b.get('frame')
        run = run + 1 if same else 1
        if run == 3:
            warn.append(f'3 shots in a row with set "{a["set"]}" and frame "{a.get("frame")}" - change the shot size or the place')
    # 2. talking heads: K01 has a staged picture per line; a cast standing in a set with no fx/prop is a filler shot
    bare = sum(1 for st in stages if st and st.get('cast') and not st.get('fx') and st.get('frame') in ('close', 'medium'))
    if bare > len(shots) * 0.3:
        warn.append(f'{bare} shots are just characters standing in medium/close-up with no prop or effect - give each line an image')
    # 3. crowding: two people closer than the spacing guard will allow (it will move them, maybe out of the composition)
    for k, st in enumerate(stages, 1):
        if not st:
            continue
        cast = [c for c in st.get('cast', []) if c.get('scale', 1) <= 3]
        for i in range(len(cast)):
            for j in range(i + 1, len(cast)):
                a, b = cast[i]['at'], cast[j]['at']
                if math.hypot(a[0] - b[0], a[1] - b[1]) < 5.0:
                    warn.append(f'shot {k}: {cast[i]["who"]} and {cast[j]["who"]} are {math.hypot(a[0]-b[0], a[1]-b[1]):.1f} apart (min 5)')
        if st.get('frame') in ('close', 'ecu') and len(cast) > 1:
            warn.append(f'shot {k}: close-up with {len(cast)} people - use medium/full, or one person')
    # 4. script: a fact list reads flat. K01 argued ONE claim and kept answering "but why?"
    lines = [s['line'] for s in shots]
    flat = sum(1 for l in lines if l.rstrip().endswith('.') and '?' not in l and ' but ' not in l.lower() and ' so ' not in l.lower())
    if flat > len(lines) * 0.7:
        warn.append(f'{flat}/{len(lines)} lines are plain statements - add turns ("but", "so", questions, a reveal) so it argues, not lists')
    you = sum(1 for l in lines if ' you' in l.lower() or l.lower().startswith('you'))
    if you == 0:
        warn.append('the script never talks to the viewer ("you") - K01 does it in the hook and the payoff')
    # 5. hook: one big image + short line on frame 1 (user feedback 2026-11-30)
    s1 = shots[0]
    if len(s1['line'].split()) > 8:
        warn.append(f'hook line has {len(s1["line"].split())} words - 8 max, it must land in under ~1.8 s')
    st1 = s1.get('stage')
    if st1 and not st1.get('fx') and st1.get('frame') not in ('ecu',):
        warn.append('shot 1 is a stage with no fx - open on the biggest image of the video (bespoke scene, explosion, reveal)')
    # 6. motion: shots where nobody does anything but idle, with no fx and a static camera
    still = [k for k, st in enumerate(stages, 1) if st and st.get('cast') and not st.get('fx') and st.get('cam') == 'static'
             and all(set(c.get('do', ['idle'])) <= {'idle'} for c in st['cast'])]
    if still:
        warn.append(f'shots {still} have no action, no fx and a static camera - nothing moves')
    # 7. pace: words per shot (long lines = slow picture changes even with in-shot cuts)
    long = [k for k, l in enumerate(lines, 1) if len(l.split()) > 16]
    if long:
        warn.append(f'shots {long} have over 16 words - split them, one picture per idea')
    print(f'LINT {story.get("title", "")}: {len(warn)} warning(s)')
    for w in warn:
        print('  -', w)
    return warn


if __name__ == '__main__':
    report(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')))
