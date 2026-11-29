#!/usr/bin/env python3
"""
story_factory.py: distinct story SHAPES for a batch of shorts (see docs/16_story_factory.md).

It never writes a story. It fixes, for each of N briefs, a recorded combination of spine devices
(archetype, structure, time/POV lens, character engine, turn, ending, optionally one of the author's
original devices), a seeded world (place, era, weather, prop, cast with wants and flaws), the beat
grid for the chosen length and a checklist, and guarantees that no two briefs are closer than
three slots apart or share a setting. The writer then fills each brief in (docs 14, 15).

    python story_factory.py --n 200 --seed 7 --length 45 --out stories/batch_01
    python story_factory.py --n 12 --genre horror --vertical --themes "debt,return" --out stories/test

Output: <out>/briefs.json and <out>/brief_<nnn>.md
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPINE = HERE.parent / "00_SPINE.md"

SLOT_SECTIONS = {
    "archetype": "Plot archetypes",
    "structure": "Narrative structures and forms",
    "lens": ("Time manipulation", "Point of view and narration"),
    "engine": "Character engines",
    "turn": "Tension, hooks and reveals",
    "ending": "Endings",
    "original": "Invented story devices (original)",
}

# endings that doc 05's selection table marks as fighting the archetype outright (kept small on
# purpose; "deliberate subversion" is allowed and flagged, "does not work" is avoided here)
ENDING_AVOID = {
    "Comedy of Errors": {"Downer Ending", "Pyrrhic Victory"},
    "Rags to Riches": {"Downer Ending"},
    "Rebirth": {"Downer Ending"},
    "Tragedy": {"Epilogue Montage"},
    "Howcatchem": {"Ambiguous Ending"},
    "Whydunit": {"Open Loop"},
}

PLACES = [
    "a 24-hour laundromat", "a lighthouse keeper's kitchen", "the back of a night bus", "a hospital vending alcove",
    "a flooded underground car park", "a school gym after prom", "a motorway service station at 3 a.m.",
    "a greenhouse in winter", "a pawn shop", "a rooftop water tank platform", "a ferry car deck", "a piano repair shop",
    "a cheap motel ice-machine corridor", "a village post office", "an orchard at harvest", "a dentist's waiting room",
    "a bowling alley lane 12", "a container-ship galley", "a radio station at sign-off", "a snowed-in petrol station",
    "a hotel laundry basement", "a chess club in a church hall", "a funfair at closing", "a mountain-hut bunk room",
    "a tailor's back room", "an airport chapel", "a fish market before dawn", "a drive-in cinema projection booth",
    "a library returns room", "a train-station lost property office", "a swimming pool after hours", "a planetarium",
    "a bakery at 4 a.m.", "a night pharmacy", "a tram depot", "a ski-lift bottom station", "a courthouse corridor",
    "an allotment shed", "a karaoke room", "a hospice garden", "a boxing gym", "a clock tower", "a canal lock-keeper's cottage",
    "a stable at foaling time", "a sleeper-train compartment", "a late-night diner counter", "a data centre aisle",
    "a theatre fly tower", "a seaside arcade", "a mortuary reception", "a locksmith's van", "a drowned village at low water",
]
ERAS = ["now", "now", "now", "1998", "1974", "1952", "2041", "1889", "the near future, unspecified", "1931"]
WEATHER = ["heatwave", "first snow", "steady rain", "fog", "a power cut", "wind that rattles the windows",
           "the last light of a long summer evening", "a thunderstorm that never breaks", "frost", "a dust-dry afternoon"]
PROPS = ["a house key with no house", "a wristwatch running eleven minutes fast", "a lottery ticket", "a child's shoe",
         "a cassette with one song", "a wedding ring in an envelope", "an inhaler", "a train timetable", "a bus pass",
         "a receipt for two coffees", "a jar of buttons", "a Polaroid with the faces cut out", "a dog's lead",
         "a hospital wristband", "a chess piece (the white queen)", "a hotel key card", "a birthday candle, unlit",
         "a repaired teacup", "a phone at 3% battery", "a library book forty years overdue", "a knitted hat",
         "a thermos", "a lighter that will not light", "a folded map with one route marked", "a violin bow", "a bell",
         "a jar of honey", "a passport with one stamp", "a plaster cast", "a snow globe", "a ticket stub", "a locket"]
ROLES = ["a night nurse", "a retired referee", "a lock-keeper", "a trainee undertaker", "a school caretaker",
         "a ferry deckhand", "a piano tuner", "a delivery rider", "a radio DJ", "a lifeguard", "a locksmith",
         "a florist", "a court usher", "a bus driver", "a baker", "a pharmacist", "a projectionist", "a tailor",
         "a tram mechanic", "a chess coach", "a pawnbroker", "a lighthouse keeper", "a translator", "a stable hand",
         "a boxer past it", "a bell-ringer", "a fishmonger", "a data-centre night tech", "a ski-lift operator",
         "a hospice gardener", "a cartographer", "a karaoke host", "a laundromat owner", "a planetarium guide"]
NAMES = ["Ada", "Tomas", "Priya", "Jun", "Nadia", "Ike", "Marisol", "Oren", "Wren", "Dev", "Hale", "Ines",
         "Kofi", "Lena", "Mats", "Noor", "Otto", "Rafa", "Sol", "Tess", "Uma", "Vik", "Yara", "Zev", "Beatriz",
         "Caspar", "Dagny", "Emil", "Farah", "Gus", "Hana", "Idris", "Joss", "Kit", "Luz", "Milo"]
WANTS = ["to be forgiven", "to leave before morning", "to be believed", "to keep the shop", "to find who sent it",
         "to say it once out loud", "to get the money back", "to be chosen", "to stop the clock", "to go home",
         "to be left alone", "to win one more time", "to return what was taken", "to not be the one who tells them",
         "to keep a promise nobody remembers", "to be seen doing the right thing", "to make it to the ferry",
         "to protect the younger one", "to prove it was not their fault", "to get the name right"]
FLAWS = ["pride", "cannot ask for help", "lies to be kind", "keeps score", "always leaves first", "needs to be right",
         "cannot say no", "hoards", "mistakes loyalty for love", "jokes at the wrong moment", "trusts paperwork over people",
         "never finishes", "is cruel when frightened", "forgives too fast", "bargains with everything",
         "waits for permission", "confuses silence with peace", "performs grief", "believes they are owed", "cannot sit still"]
TONES = {
    "drama": ["quiet", "grounded", "tender", "unsentimental", "patient"],
    "comedy": ["deadpan", "escalating", "warm", "absurd but logical", "brisk"],
    "horror": ["dread-first", "withholding", "domestic uncanny", "slow then sudden", "no gore"],
    "thriller": ["clock-driven", "procedural", "tight", "paranoid", "clean"],
    "romance": ["hopeful", "awkward", "generous", "small gestures", "earned"],
    "mystery": ["observational", "fair-play", "precise", "withholding one fact", "dry"],
}
SIGNATURES = [  # one visual/sound signature per story, rotated so neighbours never share one
    ("Color Arc", "10"), ("Slow Creep", "08"), ("Rembrandt Lighting", "09"), ("Silence Drop", "12"),
    ("Frame Within a Frame", "07"), ("Match Cut", "11"), ("Motivated Lighting", "09"), ("Leitmotif", "12"),
    ("Negative Space", "07"), ("Rack Focus / Focus Pull", "06"), ("Selective Desaturation", "10"), ("J-Cut", "11"),
    ("Short Siding", "07"), ("Whip Pan", "08"), ("Venetian Blind Shadows", "09"), ("Sound Bridge", "12"),
    ("Reflection Shot", "07"), ("Dolly Zoom / Vertigo Effect", "08"), ("Practical Lights", "09"), ("Freeze Frame", "11"),
    ("Echo Composition", "15"), ("Debt Lighting", "15"), ("Ghost Focus", "15"), ("Breath Frame", "15"),
]


def parse_spine() -> dict[str, list[dict]]:
    """section -> [{name, gloss, original}] from 00_SPINE.md."""
    out: dict[str, list[dict]] = {}
    section = ""
    for line in SPINE.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            section = re.sub(r"\s*\[\d+(?:, \d+)*\]\s*$", "", line[3:]).strip()
            out.setdefault(section, [])
        m = re.match(r"^- (.+?)( \(original\))?: (.+)$", line)
        if m and section:
            out[section].append({"name": m.group(1).strip(), "gloss": m.group(3).strip(), "original": bool(m.group(2))})
    return out


def options(spine: dict[str, list[dict]]) -> dict[str, list[dict]]:
    opts: dict[str, list[dict]] = {}
    for slot, secs in SLOT_SECTIONS.items():
        secs = (secs,) if isinstance(secs, str) else secs
        opts[slot] = [it for s in secs for it in spine.get(s, [])]
        if not opts[slot]:
            raise SystemExit(f"spine section(s) {secs} not found for slot {slot}")
    return opts


def beat_grid(length_s: float, bpm: int = 80) -> dict:
    beat = 60.0 / bpm
    beats = round(length_s / beat)
    frames = round(length_s * 24)
    phases = [("hook", 0.00, 0.067), ("set", 0.067, 0.233), ("turn 1", 0.233, 0.40), ("middle", 0.40, 0.60),
              ("turn 2", 0.60, 0.80), ("end", 0.80, 1.00)]
    rows = []
    for name, a, b in phases:
        b0, b1 = round(a * beats), round(b * beats)
        rows.append({"phase": name, "beats": [b0, b1], "seconds": [round(b0 * beat, 2), round(b1 * beat, 2)],
                     "frames": [round(b0 * beat * 24), round(b1 * beat * 24)]})
    return {"length_s": length_s, "bpm": bpm, "beat_s": round(beat, 4), "beats": beats, "frames": frames,
            "fps": 24, "midpoint_beat": beats // 2, "phases": rows}


def distance(a: dict, b: dict) -> int:
    return sum(1 for k in ("archetype", "structure", "lens", "engine", "turn", "ending") if a[k] != b[k])


def pick_balanced(rng: random.Random, opts: list[dict], used: Counter, cap: int, avoid: set[str] = frozenset()) -> dict:
    pool = [o for o in opts if used[o["name"]] < cap and o["name"] not in avoid]
    if not pool:
        pool = [o for o in opts if o["name"] not in avoid] or opts
    least = min(used[o["name"]] for o in pool)
    pool = [o for o in pool if used[o["name"]] <= least + 1]
    return rng.choice(pool)


def make_briefs(n: int, seed: int, length: float, genre: str | None, themes: list[str], vertical: bool,
                originals: float) -> list[dict]:
    rng = random.Random(seed)
    spine = parse_spine()
    opts = options(spine)
    used: dict[str, Counter] = {k: Counter() for k in opts}
    caps = {k: math.ceil(n / len(v)) + 1 for k, v in opts.items()}
    briefs: list[dict] = []
    settings_used: set[tuple] = set()
    genres = [genre] if genre else list(TONES)
    tries = 0
    while len(briefs) < n and tries < n * 400:
        tries += 1
        arche = pick_balanced(rng, opts["archetype"], used["archetype"], caps["archetype"])
        cand = {
            "archetype": arche["name"],
            "structure": pick_balanced(rng, opts["structure"], used["structure"], caps["structure"])["name"],
            "lens": pick_balanced(rng, opts["lens"], used["lens"], caps["lens"])["name"],
            "engine": pick_balanced(rng, opts["engine"], used["engine"], caps["engine"])["name"],
            "turn": pick_balanced(rng, opts["turn"], used["turn"], caps["turn"])["name"],
            "ending": pick_balanced(rng, opts["ending"], used["ending"], caps["ending"],
                                    avoid=ENDING_AVOID.get(arche["name"], set()))["name"],
        }
        if any(distance(cand, b) < 3 for b in briefs):
            continue
        place, era, weather, prop = rng.choice(PLACES), rng.choice(ERAS), rng.choice(WEATHER), rng.choice(PROPS)
        if (place, prop) in settings_used or any(b["world"]["place"] == place and b["world"]["era"] == era for b in briefs[-6:]):
            continue
        g = rng.choice(genres)
        cast_n = rng.choice([2, 2, 3])
        names = rng.sample(NAMES, cast_n)
        roles = rng.sample(ROLES, cast_n)
        wants = rng.sample(WANTS, cast_n)
        flaws = rng.sample(FLAWS, cast_n)
        if themes:
            wants[0] = f"{wants[0]} (theme: {rng.choice(themes)})"
        cast = [{"name": names[i], "role": roles[i], "want": wants[i], "flaw": flaws[i],
                 "part": ["protagonist", "the other", "the third"][i]} for i in range(cast_n)]
        original = None
        if rng.random() < originals:
            o = pick_balanced(rng, opts["original"], used["original"], caps["original"])
            original = {"name": o["name"], "gloss": o["gloss"]}
            used["original"][o["name"]] += 1
        sig = SIGNATURES[len(briefs) % len(SIGNATURES)]
        for k in ("archetype", "structure", "lens", "engine", "turn", "ending"):
            used[k][cand[k]] += 1
        settings_used.add((place, prop))
        gl = {k: next(o["gloss"] for o in opts[k] if o["name"] == cand[k]) for k in cand}
        briefs.append({
            "id": f"{len(briefs) + 1:03d}",
            **cand,
            "gloss": gl,
            "original_device": original,
            "signature": {"device": sig[0], "doc": sig[1]},
            "genre": g,
            "tone": rng.sample(TONES[g], 2),
            "world": {"place": place, "era": era, "weather": weather, "prop": prop},
            "cast": cast,
            "grid": beat_grid(length),
            "aspect": "9:16" if vertical else "16:9",
            "safe_zones": {"top": 0.12, "bottom": 0.25} if vertical else None,
            "shots_expected": [9, 14],
        })
    if len(briefs) < n:
        raise SystemExit(f"only {len(briefs)} distinct briefs found for n={n}; lower --n or change --seed")
    return briefs


def brief_md(b: dict) -> str:
    L = [f"# Brief {b['id']}: {b['archetype']} told as {b['structure']}", ""]
    L += [f"Genre {b['genre']}, tone {', '.join(b['tone'])}. Aspect {b['aspect']}. Length {b['grid']['length_s']} s "
          f"at {b['grid']['bpm']} bpm = {b['grid']['beats']} beats, {b['grid']['frames']} frames.", ""]
    L += ["## Shape", ""]
    for k in ("archetype", "structure", "lens", "engine", "turn", "ending"):
        L.append(f"- **{k}**: {b[k]}. {b['gloss'][k]}")
    if b["original_device"]:
        L.append(f"- **original device (the author's)**: {b['original_device']['name']}. {b['original_device']['gloss']}")
    L.append(f"- **visual signature**: {b['signature']['device']} (doc {b['signature']['doc']}), used at least three times")
    L += ["", "## World", "", f"- place: {b['world']['place']}", f"- era: {b['world']['era']}",
          f"- weather / condition: {b['world']['weather']}", f"- the prop that matters: {b['world']['prop']}", "", "## Cast", ""]
    for c in b["cast"]:
        L.append(f"- **{c['name']}**, {c['role']} ({c['part']}): wants {c['want']}; flaw: {c['flaw']}")
    L += ["", "## Grid", "", "| phase | beats | seconds | frames |", "|---|---|---|---|"]
    for p in b["grid"]["phases"]:
        L.append(f"| {p['phase']} | {p['beats'][0]} to {p['beats'][1]} | {p['seconds'][0]} to {p['seconds'][1]} | {p['frames'][0]} to {p['frames'][1]} |")
    L += ["", f"Midpoint shift at beat {b['grid']['midpoint_beat']}. Expected {b['shots_expected'][0]} to {b['shots_expected'][1]} shots.", ""]
    if b["safe_zones"]:
        L.append(f"Vertical: keep the top {int(b['safe_zones']['top']*100)}% and bottom {int(b['safe_zones']['bottom']*100)}% free of anything that must be read.")
        L.append("")
    L += ["## Write, in this order (docs 16, 15, 14)", "",
          "1. Logline (who wants what, what stands in the way, what it costs).",
          "2. Beat sheet on the grid, each line ending on the image.",
          "3. Shot list as film.json shots[] with size, camera, verb, action, live, does, device.",
          "4. Stills in Wan slot order with {character} and {style}.",
          "5. Clip prompts: action first, under 100 words, static camera.",
          "6. Look from LOOKS.md: style, clip_style, negative, grade.",
          "7. Sound as data on the grid.",
          "8. Self-check (doc 16 section 5).", ""]
    return "\n".join(L)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--length", type=float, default=45.0, help="seconds")
    ap.add_argument("--genre", choices=list(TONES), default=None)
    ap.add_argument("--themes", default="", help="comma list that biases the protagonist's want")
    ap.add_argument("--vertical", action="store_true")
    ap.add_argument("--originals", type=float, default=0.25, help="share of briefs carrying one of the author's original devices")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    themes = [t.strip() for t in a.themes.split(",") if t.strip()]
    briefs = make_briefs(a.n, a.seed, a.length, a.genre, themes, a.vertical, a.originals)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "briefs.json").write_text(json.dumps(briefs, indent=1, ensure_ascii=False), encoding="utf-8")
    for b in briefs:
        (out / f"brief_{b['id']}.md").write_text(brief_md(b), encoding="utf-8")
    c = {k: Counter(b[k] for b in briefs) for k in ("archetype", "structure", "ending")}
    print(f"{len(briefs)} briefs -> {out}")
    print("archetypes used:", len(c["archetype"]), "max per archetype:", max(c["archetype"].values()))
    print("structures used:", len(c["structure"]), "endings used:", len(c["ending"]))
    print("with an original device:", sum(1 for b in briefs if b["original_device"]))
    dmin = min(distance(x, y) for i, x in enumerate(briefs) for y in briefs[i + 1:]) if len(briefs) > 1 else None
    print("minimum slot distance between any two briefs:", dmin)


if __name__ == "__main__":
    main()
