"""Keep every video different from the ones before it.

  python scripts/variety.py
      Prints tonight's ASSIGNMENT: which hero, wrongdoer and helper to use, which proofs,
      outcome, opening and set pieces are fresh, and what the recent episodes already did.
      Give this to the writer before they plan a story.

  The linter imports check() from here, so an episode that repeats a recent one fails lint.

History = every folder in episodes/ with an episode.json, newest first, except _template and
_archive. Nothing is random: the choice rotates through whatever was used longest ago.
"""
import re, sys
from common import PLOTS, ROOT, cast, library, load, plot_of

OUTCOMES = ["wrongdoer_caught", "wrongdoer_says_sorry", "hero_gets_it_back", "hero_forgives"]
OPENINGS = {
    "accusation": "the wrongdoer points and blames the hero (\"Fenn, you stole it!\")",
    "loss": "the hero discovers something is gone or broken and cries out",
    "demand": "the wrongdoer orders the hero to pay, leave or hand something over",
    "question": "the wrongdoer asks the hero a sharp question in front of the helper",
}
LOOKBACK = 6


def facts(ep):
    A = ep.get("answers", {})
    used = sorted({s["who"] for c in ep["clips"] for s in c["staging"]})
    helper = next((u for u in used if u not in (A.get("hero"), A.get("wrongdoer"))), None)
    els = sorted({re.split("[@:]", e)[0] for loc in ep["locations"].values() for e in loc.get("elements", [])})
    first = ep["clips"][0]
    hook = (first.get("line") or "").lower()
    if first.get("speaker") == A.get("hero"):
        opening = "loss"
    elif hook.rstrip().endswith("?"):
        opening = "question"
    elif re.search(r"\b(pay|give|get out|go away|leave|hand)\b", hook):
        opening = "demand"
    else:
        opening = "accusation"
    return {"plot": plot_of(ep), "title": ep.get("title", ""), "hero": A.get("hero"), "wrongdoer": A.get("wrongdoer"), "helper": helper,
            "proof": A.get("proof"), "outcome": A.get("outcome"), "opening": opening, "places": sorted(ep["locations"]),
            "times": sorted({l.get("time") for l in ep["locations"].values()}), "elements": els,
            "props": sorted({s["holds"] for c in ep["clips"] for s in c["staging"] if s.get("holds")}
                            | {p["prop"] for c in ep["clips"] for p in c.get("placed", [])})}


def history(exclude=None):
    out = []
    for f in (ROOT / "episodes").glob("*/episode.json"):
        if f.parent.name.startswith("_") or (exclude and f.parent.resolve() == exclude.resolve()):
            continue
        try:
            out.append((f.stat().st_mtime, f.parent.name, facts(load(f))))
        except Exception:
            continue
    return [(slug, fx) for _, slug, fx in sorted(out, reverse=True)][:LOOKBACK]


def check(folder, ep):
    """Return (errors, warnings) comparing this episode with the recent ones."""
    err, warn = [], []
    me, H = facts(ep), history(folder)
    K = cast()
    nm = lambda c: K[c]["name"] if c in K else c
    for i, (slug, h) in enumerate(H):
        if (me["hero"], me["wrongdoer"]) == (h["hero"], h["wrongdoer"]):
            err.append(f"variety: '{slug}' already had {nm(h['wrongdoer'])} wronging {nm(h['hero'])}. Use a different hero or wrongdoer")
        if i < 4 and me["proof"] == h["proof"]:
            err.append(f"variety: the proof '{me['proof']}' was already used in '{slug}'. Pick a different prop as the proof")
        if i < 3 and set(me["places"]) == set(h["places"]):
            err.append(f"variety: same three places as '{slug}' {h['places']}. Set the story somewhere else")
        if i < 3 and len(set(me["places"]) & set(h["places"])) == 2:
            warn.append(f"variety: two of the three places repeat '{slug}'; change at least one more")
        if i < 2 and len(me["elements"]) and len(set(me["elements"]) & set(h["elements"])) > 0.7 * len(me["elements"]):
            warn.append(f"variety: the sets reuse most set pieces from '{slug}'; swap some for pieces it did not use")
    if H and me["plot"] == H[0][1]["plot"]:
        fresh = [p for p in PLOTS if p not in [h["plot"] for _, h in H[:3]]]
        err.append(f"variety: the last video ('{H[0][0]}') was also a '{me['plot']}' story. Use a different plot" + (f": {', '.join(fresh)}" if fresh else ""))
    if H:
        slug, h = H[0]
        if me["hero"] == h["hero"]:
            err.append(f"variety: {nm(me['hero'])} was the hero of the last video ('{slug}'). Choose another hero")
        if me["wrongdoer"] == h["wrongdoer"]:
            err.append(f"variety: {nm(me['wrongdoer'])} was the wrongdoer of the last video ('{slug}'). Choose another wrongdoer")
        if me["outcome"] == h["outcome"]:
            err.append(f"variety: the last video ('{slug}') also ended with '{me['outcome']}'. Choose a different outcome")
        if me["plot"] == "framed" and me["opening"] == h["opening"]:
            warn.append(f"variety: the last video also opened with a {me['opening']}; open another way ({', '.join(o for o in OPENINGS if o != me['opening'])})")
    return err, warn


def lru(options, used_lists):
    """Options ordered by how long ago they were used (never used first)."""
    def age(o):
        for i, u in enumerate(used_lists):
            if o in u:
                return i
        return 99
    return sorted(options, key=lambda o: (-age(o), options.index(o)))


def assignment():
    K, L, H = cast(), library(), history()
    ids = list(K)
    hero = lru(ids, [[h["hero"]] for _, h in H])[0]
    wrong = [c for c in lru(ids, [[h["wrongdoer"]] for _, h in H]) if c != hero][0]
    helper = [c for c in lru(ids, [[h["helper"]] for _, h in H]) if c not in (hero, wrong)][0]
    proofs = lru(L["props"], [h["props"] for _, h in H])[:8]
    plot = lru(list(PLOTS), [[h["plot"]] for _, h in H])[0]
    outcome = lru(list(PLOTS[plot]["outcomes"]), [[h["outcome"]] for _, h in H])[0]
    opening = lru(list(OPENINGS), [[h["opening"]] for _, h in H])[0]
    fresh = lru(L["elements"], [h["elements"] for _, h in H])[:14]
    print("ASSIGNMENT FOR THE NEXT VIDEO (follow it; the linter rejects repeats)")
    print(f"  plot      : {plot}: {PLOTS[plot]['pitch']}")
    print(f"  hero      : {hero} ({K[hero]['name']})")
    print(f"  wrongdoer : {wrong} ({K[wrong]['name']}) = {PLOTS[plot]['other']}")
    print(f"  third     : {helper} ({K[helper]['name']})")
    print(f"  outcome   : {outcome}")
    if plot == "framed":
        print(f"  opening   : {opening}: {OPENINGS[opening]}")
    print(f"  proof     : ({PLOTS[plot]['object']}) choose one of: {', '.join(proofs)}")
    print(f"  sets      : build the three places mostly from: {', '.join(fresh)}")
    print("  Give the three places new ids and a new mix of times of day, and a new thing to fight over.")
    if H:
        print("\nALREADY DONE (do not repeat any of these):")
        for slug, h in H:
            print(f"  - {slug}: [{h['plot']}] {K.get(h['wrongdoer'], {}).get('name', h['wrongdoer'])} vs {K.get(h['hero'], {}).get('name', h['hero'])}, "
                  f"helper {K.get(h['helper'], {}).get('name', h['helper'])}, proof {h['proof']}, {h['outcome']}, "
                  f"opened with a {h['opening']}, places {', '.join(h['places'])}")
            print(f"      \"{h['title']}\"")


if __name__ == "__main__":
    assignment() if len(sys.argv) < 2 else print("\n".join(sum(check(*__import__("common").ep_dir(sys.argv[1])), [])) or "variety OK")
