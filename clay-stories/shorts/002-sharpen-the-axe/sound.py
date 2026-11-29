"""The soundtrack of 002, laid on the timeline in short.json. Planned before the picture (PLAN.md).

Built from effects, like the "Original audio" reels: a thunk on every chop, a scrape on every
stroke of the stone, everything taken away before the payoff, three heavy cracks over a rising
swell, a boom when the tree lands, a held chord after. No tune. D minor, resolving to D major.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import soundkit as K  # noqa: E402


def build(spec, layout=None):
    T = spec["timeline"]
    tr = K.Track(spec["seconds"])
    quiet, boom = T["quiet"], T["boom"]

    # the room: a low D and A, up at the start, gone before the payoff
    tr.put(K.shaped(K.drone(quiet + 0.4), [(0, -40), (0.5, -16), (quiet - 0.5, -15), (quiet + 0.05, -60)]), 0.0)

    # the first four chops, both men together
    for i, t in enumerate(T["both"]):
        tr.put(K.thunk(1.0, seed=10 + i), t, -6.0)
        tr.put(K.thunk(1.0, seed=40 + i), t + 0.012, -9.0)
    # the one who never stops: closer together, and each a touch weaker than the last
    for i, t in enumerate(T["a_more"]):
        tr.put(K.thunk(1.0, seed=70 + i), t, -8.0 - 0.45 * i)
    # the one who sharpens: a soft scrape for each stroke
    for i, t in enumerate(T["strokes"]):
        tr.put(K.scrape(up=i % 2 == 0, seed=100 + i), t, -17.0)

    # everything stops. one small bright ring as the edge catches the light
    tr.put(K.ting(), T["glint"] + 0.08, -18.0)

    # three heavy blows, each louder, over a swell that keeps rising into the fall
    s0 = T["sharp"][1] - 0.1
    tr.put(K.shaped(K.swell(boom - s0, 55.0, 110.0), [(0, -30), (boom - s0 - 0.05, -9), (boom - s0, -30)]), s0)
    for i, t in enumerate(T["sharp"]):
        tr.put(K.thunk(1.0, seed=130 + i, sharp=True), t, -6.0 + 1.5 * i)
    f0, f1 = T["fall"]
    tr.put(K.creak(f1 - f0 + 0.05), f0, -9.0)

    # the tree lands: the loudest thing in the short by a long way
    tr.put(K.boom(), boom, 0.0)
    # breath out: a held D major chord, and the other man's axe hitting the ground
    tr.put(K.chord(spec["seconds"] - boom - 0.1, (50, 57, 62, 66), attack=0.6), boom + 0.25, -15.0)
    tr.put(K.thud(), T["a_drop"], -12.0)
    return tr.out()


if __name__ == "__main__":
    import json
    from render_bits import write_wav  # only when run by hand from shorts/
    spec = json.loads((Path(__file__).parent / "short.json").read_text(encoding="utf-8"))
    write_wav(Path(__file__).parent / "work" / "sound.wav", build(spec))
