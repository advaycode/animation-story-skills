"""Cold-reader story review: can someone who has never seen the plan follow the story?

  python scripts/story_review.py episodes/<slug> --packet
      Writes work/review_packet.md: ONLY what a viewer gets (who is on screen, what they do, what
      they say), plus a short quiz. Give that file, and nothing else, to a fresh reviewer.
      The reviewer writes work/review_answers.json.

  python scripts/story_review.py episodes/<slug> --grade
      Compares the reviewer's quiz answers with the author's `answers` in episode.json.
      PASS only if the reviewer got every fact right and rated it clear. Writes work/review.json,
      which prepublish.py requires. On FAIL it prints what to fix.

The point: the author always thinks their own story is clear. A reader who only sees the script
and still names the hero, the wrongdoer, the proof and the ending shows that it IS clear.
"""
import hashlib, json, sys
from common import PLOTS, cast, ep_dir, plot_of

def outcomes_for(ep):
    """Endings the reader chooses from. A 'framed' story offers its four endings; every other plot
    offers one ending per story shape, so picking the right one shows the reader got the point."""
    plot = plot_of(ep)
    if plot == "framed":
        return PLOTS["framed"]["outcomes"]
    out = {"blamed_truth_came_out": "Someone was blamed unfairly and the truth came out"}
    for name, p in PLOTS.items():
        if name != "framed":
            out.update(p["outcomes"])
    return out


GESTURE_WORDS = {"point": "points an accusing finger", "hold_out": "holds it out to show it", "clutch": "clutches it to their chest", "raise": "raises it high", "hands_up": "throws hands up", "cover_mouth": "covers mouth",
                 "cross_arms": "crosses arms", "shrug": "shrugs", "slump": "slumps", "wave": "waves", "jump": "jumps", "tremble": "trembles", "lean_in": "leans in",
                 "shake_head": "shakes head", "nod": "nods", "turn_away": "turns away", "walk_in": "walks in", "walk_out": "walks out", "peek": "peeks", "idle": "stands"}


def story_hash(ep):
    core = [(c.get("speaker"), c.get("line"), c["beat"], [(s["who"], s.get("gesture"), s.get("holds")) for s in c["staging"]]) for c in ep["clips"]]
    return hashlib.md5(json.dumps([core, ep.get("answers")] + ([ep["plot"]] if ep.get("plot") else []), sort_keys=True).encode()).hexdigest()


def packet(folder, ep):
    K = cast()
    used = sorted({s["who"] for c in ep["clips"] for s in c["staging"]})
    props = sorted({s["holds"] for c in ep["clips"] for s in c["staging"] if s.get("holds")} | {p["prop"] for c in ep["clips"] for p in c.get("placed", [])})
    L = ["# Watch this short video script, then answer the quiz", "",
         "You are a viewer scrolling on your phone. You see each shot once, in order. You know nothing else about this story.", "",
         "Characters: " + ", ".join(f"{K[u]['name']} (a {K[u]['model']['shape']})" for u in used), ""]
    for i, c in enumerate(ep["clips"], 1):
        who = []
        for s in c["staging"]:
            t = K[s['who']]['name']
            if s.get("holds"):
                t += f", who is holding a {s['holds']},"
            t += " " + GESTURE_WORDS.get(s.get('gesture', 'idle'), 'stands')
            who.append(f"{t}, looking {s.get('emotion', 'neutral')}")
        placed = "".join(f" A {p['prop']} is in the scene." for p in c.get("placed", []))
        L.append(f"Shot {i}. Place: {c['location']}. " + "; ".join(who) + "." + placed)
        L.append(f"    {K[c['speaker']]['name']} says: \"{c['line']}\"" if c.get("line") else "    (nobody speaks)")
    names = [K[u]["name"] for u in used]
    P, OUTCOMES = PLOTS[plot_of(ep)], outcomes_for(ep)
    L += ["", "## Quiz", "", "Answer from the script only. Do not guess what the writer meant; if it is unclear, say so in `confusing`.",
          "Write your answers as JSON to the file path you were given, exactly in this shape:", "", "```json", json.dumps({
              "retell": "<the whole story in at most 2 short sentences>",
              "hero": f"<one of {names}: who the story wants you to root for>",
              "wrongdoer": f"<one of {names}: {P['other']}>",
              "proof": f"<one of {props}: {P['object']}>",
              "outcome": f"<one of {list(OUTCOMES)}>",
              "ending_feels_finished": "<true or false: does the last shot finish the story?>",
              "clarity": "<1-5: 5 = a 9-year-old would follow every shot, 1 = lost>",
              "hooked": "<1-5: honestly, would you keep watching to the end? 5 = the opening made me curious and the twist surprised me, 3 = fine but I saw it coming, 1 = boring>",
              "confusing": ["<shot number + what was unclear>", "..."],
              "fix": "<one concrete change that would make it easier to follow, or empty>",
          }, indent=1), "```", "", "Outcome meanings: " + "; ".join(f"{k} = {v}" for k, v in OUTCOMES.items())]
    out = folder / "work"
    out.mkdir(exist_ok=True)
    (out / "review_packet.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    (out / "review_answers.json").unlink(missing_ok=True)
    print(f"packet: {(out / 'review_packet.md').resolve()}\nreviewer writes: {(out / 'review_answers.json').resolve()}")


def grade(folder, ep):
    K = cast()
    f = folder / "work" / "review_answers.json"
    if not f.exists():
        sys.exit(f"FAIL: no reviewer answers at {f}. Run --packet and have a fresh reviewer answer it.")
    try:
        R = json.loads(f.read_text(encoding="utf-8"))
    except Exception as e:
        sys.exit(f"FAIL: review_answers.json is not valid JSON ({e})")
    A = ep["answers"]
    name = lambda cid: K[cid]["name"].lower()
    bad = []
    said = lambda key: str(R.get(key, "")).strip().lower()
    for key, label in (("hero", "who the hero is"), ("wrongdoer", "who did it")):
        if name(A[key]) not in said(key) and said(key) not in name(A[key]):
            bad.append(f"the reader got {label} wrong: said '{R.get(key)}', you meant '{K[A[key]]['name']}'. Make it obvious in the lines: name them, and have them state what they want or did")
    if A["proof"] not in said("proof"):
        bad.append(f"the reader did not spot the proof: said '{R.get('proof')}', you meant '{A['proof']}'. Show it in the twist and say its name aloud")
    # An ending where the wrongdoer says sorry WHILE handing the thing back is truthfully both
    # 'wrongdoer_says_sorry' and 'hero_gets_it_back'; a reader who picks either one understood it.
    last = ep["clips"][-1]
    both = (last.get("speaker") == A["wrongdoer"] and "sorry" in last.get("line", "").lower()
            and any(s["who"] == A["wrongdoer"] and s.get("holds") and s.get("gesture") == "hold_out" for s in last["staging"]))
    same = {"wrongdoer_says_sorry", "hero_gets_it_back"}
    if said("outcome") != A["outcome"] and not (both and {said("outcome"), A["outcome"]} == same):
        bad.append(f"the reader understood the ending as '{R.get('outcome')}', you meant '{A['outcome']}'. Make the last two lines state plainly what happened")
    if str(R.get("ending_feels_finished")).lower() not in ("true", "yes"):
        bad.append("the reader felt the ending was unfinished. The last line must close the story")
    try:
        clarity = int(float(R.get("clarity", 0)))
    except ValueError:
        clarity = 0
    if clarity < 4:
        bad.append(f"clarity rated {clarity}/5; need 4 or more")
    try:
        hooked = int(float(R.get("hooked", 0)))
    except ValueError:
        hooked = 0
    if hooked < 4 and ("hooked" in R or ep.get("plot")):  # episodes made before plots existed were not asked
        bad.append(f"interest rated {hooked}/5; need 4 or more. Make the opening raise a question and make the twist something the viewer did not expect")
    # Notes are advice for the writer. They fail the review only together with a low clarity score:
    # a reader who retells the story correctly and rates it 4+ has followed it, whatever they nitpick.
    conf = [c for c in R.get("confusing", []) if str(c).strip() and "..." not in str(c)]
    if len(conf) > 4:
        bad.append(f"{len(conf)} confusing shots: " + " | ".join(map(str, conf)))
    rec = {"hash": story_hash(ep), "pass": not bad, "clarity": clarity, "hooked": hooked, "retell": R.get("retell"), "problems": bad, "notes": conf, "reader_fix": R.get("fix")}
    (folder / "work" / "review.json").write_text(json.dumps(rec, indent=1, ensure_ascii=False), encoding="utf-8")
    if bad:
        print("REVIEW FAIL")
        for b in bad:
            print("-", b)
        if R.get("fix"):
            print("reader's suggestion:", R["fix"])
        print("\nRewrite the lines, run lint, then --packet again and use a NEW reviewer.")
        sys.exit(1)
    print(f"REVIEW PASS: clarity {clarity}/5, interest {hooked}/5. Reader's retell: {R.get('retell')}")
    for c in conf:
        print("  note:", c)


if __name__ == "__main__":
    folder, ep = ep_dir(sys.argv[1])
    (packet if "--packet" in sys.argv else grade)(folder, ep)
