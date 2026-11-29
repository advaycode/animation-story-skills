"""What the reels taught us, in the form the episode writer and the pipeline use.

Studying a reel ends here: each lesson becomes a rule the writer reads before the next episode,
a setting changed inside safe bounds, or a small change to the scripts that can be put back.

  python scripts/learned.py                      the rules to follow now (the writer runs this in step 1)
  python scripts/learned.py add --area hook --rule "One sentence." --note "<breakdown note>" --creator <handle> [--views N]
  python scripts/learned.py back L003 --note "<note>" --creator <handle> [--views N]     the same lesson seen again
  python scripts/learned.py against L003 --note "<note>" [--views N]                     a reel that did the opposite
  python scripts/learned.py drop L003 "why"
  python scripts/learned.py set limits.max_total_s 75 --rule L003      a setting, inside the bounds below
  python scripts/learned.py backup scripts/sfx.py ... --rule L003      before editing scripts; prints a change id
  python scripts/learned.py keep C002 --test "what was run and what it showed"
  python scripts/learned.py restore C002                               put a setting or the files back
  python scripts/learned.py log                                        every rule and change

A rule starts as a trial (one reel is enough to use it) and becomes proven when three breakdowns
from at least two creators back it. Standard library only.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "config" / "learned.json"
CONFIG = ROOT / "config" / "config.json"
KEEP = ROOT / "research" / "reels" / "applied"
AREAS = ["hook", "story", "lines", "pacing", "camera", "sound", "caption", "posting"]
MAX_SHOWN = 8          # more than this and a small writer model starts dropping rules
MAX_RULE_CHARS = 220
PROVEN_NOTES, PROVEN_CREATORS = 3, 2

# Settings a lesson may move, and how far. Nothing else in config.json is touched from here:
# picture size, render quality and the look are the author's.
BOUNDS = {
    "limits.min_total_s": (20, 45, int),
    "limits.max_total_s": (45, 90, int),
    "limits.min_clips": (6, 9, int),
    "limits.max_clips": (9, 16, int),
    "limits.max_words_per_second_in_clip": (1.8, 3.0, float),
    "audio.music_gain_db": (-26, -12, float),
    "audio.caption_words_per_card": (1, 4, int),
}
DEFAULTS = {"limits.min_total_s": 25, "limits.max_total_s": 60, "limits.min_clips": 7, "limits.max_clips": 10}
EDITABLE = ("scripts", "config", "episodes/_template")


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def load():
    if STORE.exists():
        return json.loads(STORE.read_text(encoding="utf-8"))
    return {"rules": [], "changes": []}


def save(d):
    STORE.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def die(msg):
    sys.exit("ERROR: " + msg)


def rule_of(d, rid):
    for r in d["rules"]:
        if r["id"].lower() == rid.lower():
            return r
    die(f"no rule {rid}. Run `python scripts/learned.py log` to see the ids.")


def change_of(d, cid):
    for c in d["changes"]:
        if c["id"].lower() == cid.lower():
            return c
    die(f"no change {cid}. Run `python scripts/learned.py log` to see the ids.")


def next_id(items, letter):
    return "%s%03d" % (letter, 1 + max([int(i["id"][1:]) for i in items] or [0]))


def best_views(r):
    return max([e.get("views") or 0 for e in r["evidence"]] or [0])


def active(d):
    live = [r for r in d["rules"] if r["status"] in ("trial", "proven")]
    live.sort(key=lambda r: (r["status"] != "proven", -best_views(r), r["added"]), reverse=False)
    return live


def rendering():
    """True while Blender is running: a render reads the config and scripts, so nothing may change."""
    try:
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq blender.exe"], capture_output=True, text=True, timeout=20).stdout
    except Exception:
        return False
    return "blender.exe" in out.lower()


def get_setting(cfg, key):
    a, b = key.split(".")
    return cfg[a][b]


def show(d):
    live = active(d)
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    moved = [k for k, v in DEFAULTS.items() if get_setting(cfg, k) != v]
    if moved:
        L = cfg["limits"]
        print(f"Limits now (these replace the numbers written in the skill): {L['min_clips']}-{L['max_clips']} clips, "
              f"{L['min_total_s']}-{L['max_total_s']} seconds in total.\n")
    if not live:
        print("No rules learned from reels yet. Carry on with the skill's own rules.")
        return
    print("Rules learned from reels that did well. Follow every one, like the skill's own rules.")
    print("If a rule here cannot be met without a lint ERROR, the linter wins: say which rule in your report.\n")
    for n, r in enumerate(live[:MAX_SHOWN], 1):
        print(f"{n}. [{r['area']}] {r['rule']}")
    if len(live) > MAX_SHOWN:
        print(f"\n({len(live) - MAX_SHOWN} weaker trial rules are parked until one of these is dropped.)")


def add_evidence(r, note, creator, views):
    note = note.strip().strip("[]")
    note = note[:-3] if note.lower().endswith(".md") else note
    if any(e["note"] == note for e in r["evidence"]):
        return False
    r["evidence"].append({"note": note, "creator": (creator or "?").lstrip("@").lower(), "views": views})
    notes = {e["note"] for e in r["evidence"]}
    creators = {e["creator"] for e in r["evidence"]} - {"?"}
    if r["status"] == "trial" and len(notes) >= PROVEN_NOTES and len(creators) >= PROVEN_CREATORS:
        r["status"] = "proven"
        r["proven_on"] = now()[:10]
    return True


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    a = sub.add_parser("add")
    a.add_argument("--area", required=True, choices=AREAS)
    a.add_argument("--rule", required=True)
    a.add_argument("--note", required=True)
    a.add_argument("--creator", required=True)
    a.add_argument("--views", type=int)
    for name in ("back", "against"):
        b = sub.add_parser(name)
        b.add_argument("id")
        b.add_argument("--note", required=True)
        b.add_argument("--creator", default="?")
        b.add_argument("--views", type=int)
    dr = sub.add_parser("drop")
    dr.add_argument("id")
    dr.add_argument("why")
    s = sub.add_parser("set")
    s.add_argument("key")
    s.add_argument("value")
    s.add_argument("--rule", required=True)
    bk = sub.add_parser("backup")
    bk.add_argument("files", nargs="+")
    bk.add_argument("--rule", required=True)
    k = sub.add_parser("keep")
    k.add_argument("id")
    k.add_argument("--test", required=True)
    rs = sub.add_parser("restore")
    rs.add_argument("id")
    sub.add_parser("log")
    sub.add_parser("show")
    args = ap.parse_args()
    d = load()

    if args.cmd in (None, "show"):
        return show(d)

    if args.cmd == "add":
        text = " ".join(args.rule.split())
        if len(text) > MAX_RULE_CHARS:
            die(f"the rule is {len(text)} characters; keep it under {MAX_RULE_CHARS}: one plain sentence a writer can act on.")
        if not re.search(r"[.!]$", text):
            text += "."
        same = [r for r in d["rules"] if re.sub(r"\W+", " ", r["rule"]).lower().strip() == re.sub(r"\W+", " ", text).lower().strip()]
        if same:
            die(f"{same[0]['id']} already says this ({same[0]['status']}). Use `back {same[0]['id']} ...` to add this reel to it.")
        r = {"id": next_id(d["rules"], "L"), "area": args.area, "rule": text, "status": "trial", "added": now()[:10], "evidence": [], "against": []}
        add_evidence(r, args.note, args.creator, args.views)
        d["rules"].append(r)
        save(d)
        print(f"{r['id']} added as a trial rule. The writer sees it from the next episode on.")
        if len(active(d)) > MAX_SHOWN:
            print(f"NOTE: more than {MAX_SHOWN} rules are live, so the weakest trial rules are not shown to the writer. Drop or merge some.")
        return

    if args.cmd == "back":
        r = rule_of(d, args.id)
        if r["status"] == "dropped":
            die(f"{r['id']} was dropped ({r.get('dropped_why', '')}). Add a new rule if it has earned another try.")
        was = r["status"]
        if not add_evidence(r, args.note, args.creator, args.views):
            die("that note is already listed under this rule.")
        save(d)
        print(f"{r['id']}: {len(r['evidence'])} reels now back it." + (" It is now PROVEN: write it into PLAYBOOK.md." if was != r["status"] else ""))
        return

    if args.cmd == "against":
        r = rule_of(d, args.id)
        r.setdefault("against", []).append({"note": args.note.strip().strip("[]"), "views": args.views})
        save(d)
        worse = (args.views or 0) > best_views(r)
        print(f"{r['id']}: counter-example recorded." + (" It has more views than anything backing the rule: drop the rule unless there is a reason to keep it." if worse and r["status"] == "trial" else ""))
        return

    if args.cmd == "drop":
        r = rule_of(d, args.id)
        r["status"], r["dropped_why"], r["dropped_on"] = "dropped", " ".join(args.why.split()), now()[:10]
        save(d)
        print(f"{r['id']} dropped. The writer no longer sees it.")
        return

    if args.cmd == "set":
        if args.key not in BOUNDS:
            die(f"{args.key} cannot be changed from here. Allowed: {', '.join(BOUNDS)}.")
        rule_of(d, args.rule)
        lo, hi, kind = BOUNDS[args.key]
        try:
            val = kind(float(args.value))
        except ValueError:
            die("the value must be a number.")
        if not lo <= val <= hi:
            die(f"{args.key} may only move between {lo} and {hi}. A bigger change is the author's to make.")
        if rendering():
            die("Blender is running (a render is in progress). Change nothing now; try again on a later run.")
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        sec, name = args.key.split(".")
        old = cfg[sec][name]
        trial = dict(cfg["limits"], **({name: val} if sec == "limits" else {}))
        if trial["max_total_s"] - trial["min_total_s"] < 15:
            die("that leaves less than 15 s between the shortest and longest episode; move the other end first.")
        if trial["max_clips"] - trial["min_clips"] < 2:
            die("that leaves fewer than 2 clips between the fewest and the most; move the other end first.")
        if old == val:
            return print(f"{args.key} is already {val}.")
        cfg[sec][name] = val
        CONFIG.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
        c = {"id": next_id(d["changes"], "C"), "time": now(), "rule": args.rule.upper(), "kind": "setting", "key": args.key, "old": old, "new": val, "state": "applied"}
        d["changes"].append(c)
        save(d)
        print(f"{c['id']}: {args.key} {old} -> {val}. Now run the gate (README section 4); if it fails: python scripts/learned.py restore {c['id']}")
        return

    if args.cmd == "backup":
        rule_of(d, args.rule)
        if rendering():
            die("Blender is running (a render is in progress). Change nothing now; try again on a later run.")
        cid = next_id(d["changes"], "C")
        kept = []
        for f in args.files:
            p = (ROOT / f).resolve() if not Path(f).is_absolute() else Path(f).resolve()
            try:
                rel = p.relative_to(ROOT).as_posix()
            except ValueError:
                die(f"{f} is outside the FruitStories folder.")
            if not rel.startswith(EDITABLE):
                die(f"{rel}: only files under {', '.join(EDITABLE)} may be changed this way.")
            if rel.startswith("scripts/blender/clay_") or rel == "config/cast.json":
                die(f"{rel} is the clay look or the cast. That waits for the author's yes: write a proposal instead.")
            dest = KEEP / cid / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            if p.exists():
                shutil.copy2(p, dest)
                kept.append({"file": rel, "existed": True})
            else:
                kept.append({"file": rel, "existed": False})
        c = {"id": cid, "time": now(), "rule": args.rule.upper(), "kind": "code", "files": kept, "state": "open"}
        d["changes"].append(c)
        save(d)
        print(f"{cid}: {len(kept)} file(s) saved in research/reels/applied/{cid}/. Make the change, run the gate, then "
              f"`keep {cid} --test \"...\"` or `restore {cid}`.")
        return

    if args.cmd == "keep":
        c = change_of(d, args.id)
        if c["state"] != "open":
            die(f"{c['id']} is already {c['state']}.")
        c["state"], c["test"], c["kept_on"] = "applied", " ".join(args.test.split()), now()
        save(d)
        print(f"{c['id']} kept.")
        return

    if args.cmd == "restore":
        c = change_of(d, args.id)
        if c["state"] == "restored":
            die(f"{c['id']} was already put back.")
        if rendering():
            die("Blender is running (a render is in progress). Put it back on a later run.")
        if c["kind"] == "setting":
            cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
            sec, name = c["key"].split(".")
            cfg[sec][name] = c["old"]
            CONFIG.write_text(json.dumps(cfg, indent=2, ensure_ascii=False), encoding="utf-8")
        else:
            for f in c["files"]:
                live = ROOT / f["file"]
                if f["existed"]:
                    shutil.copy2(KEEP / c["id"] / f["file"], live)
                elif live.exists():
                    live.unlink()
        c["state"], c["restored_on"] = "restored", now()
        save(d)
        print(f"{c['id']} put back.")
        return

    if args.cmd == "log":
        for r in d["rules"]:
            ev = ", ".join(f"{e['note']} ({e['views'] if e.get('views') else 'views unknown'})" for e in r["evidence"])
            print(f"{r['id']} {r['status']:7} [{r['area']}] {r['rule']}\n      from: {ev}" + (f"\n      dropped: {r.get('dropped_why')}" if r["status"] == "dropped" else ""))
        for c in d["changes"]:
            what = f"{c['key']} {c['old']} -> {c['new']}" if c["kind"] == "setting" else ", ".join(f["file"] for f in c["files"])
            print(f"{c['id']} {c['state']:8} {c['time']} for {c['rule']}: {what}" + (f"\n      test: {c['test']}" if c.get("test") else ""))
        if not d["rules"] and not d["changes"]:
            print("Nothing learned or changed yet.")


if __name__ == "__main__":
    main()
