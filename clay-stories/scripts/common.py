"""Shared helpers for the FruitStories pipeline (stdlib only)."""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BEATS = ["hook", "setup", "escalation", "twist", "reaction", "consequence", "payoff", "cliffhanger"]
MOODS = ["quirky", "tense", "sad", "none"]
SHOTS = ["wide", "medium", "close", "extreme_close", "low_wide"]
MOVES = ["static", "push_in", "pull_out", "orbit_left", "orbit_right", "tilt_up", "handheld"]
SLOTS = ["far_left", "left", "center", "right", "far_right"]
BG_SLOTS = ["bl", "bc", "br", "ml", "mr", "fl", "fr"]
TIMES = ["morning", "noon", "dusk", "night", "warm", "dim", "cold"]
LOOKS = ["other", "camera", "up", "down"]


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def cfg():
    return load(ROOT / "config" / "config.json")


def cast():
    c = load(ROOT / "config" / "cast.json")
    return {k: v for k, v in c.items() if not k.startswith("_")}


def words(s):
    return re.findall(r"[A-Za-z0-9']+", s or "")


def library():
    """Names the renderer implements, read from its data module so the linter cannot drift."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("fs_library", ROOT / "scripts" / "blender" / "library.py")
    L = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(L)
    return {"props": list(L.PROPS), "elements": list(L.ELEMENTS), "gestures": list(L.GESTURES), "emotions": list(L.EMOTIONS)}


def ep_dir(arg):
    """Accept an episode folder or its episode.json; return (folder, episode dict)."""
    p = Path(arg)
    if p.is_file():
        p = p.parent
    f = p / "episode.json"
    if not f.exists():
        sys.exit(f"ERROR: {f} not found")
    return p, load(f)


# ---- story shapes -------------------------------------------------------------------------
# Every episode declares "plot". The keys of `answers` stay the same for every plot
# (hero, wrongdoer, proof, outcome) but what they MEAN depends on the plot:
#   hero      = who we root for          wrongdoer = the other main character (see `other`)
#   proof     = the one object the story turns on (shown and named in the twist)
PLOTS = {
    "framed": {
        "pitch": "HERO is blamed for something WRONGDOER did. A helper finds PROOF and the truth comes out.",
        "other": "who really did the bad thing",
        "object": "the object that revealed the truth",
        "outcomes": {"wrongdoer_caught": "The wrongdoer is found out and stopped", "wrongdoer_says_sorry": "The wrongdoer admits it and says sorry",
                     "hero_gets_it_back": "The hero gets back what was lost", "hero_forgives": "The hero forgives the wrongdoer"},
    },
    "backfire": {
        "pitch": "SCHEMER sets a sneaky trick with an OBJECT to beat or cheat HERO. The trick goes wrong and hits the schemer instead.",
        "other": "who set the trick",
        "object": "the object the trick was done with",
        "outcomes": {"trick_backfires": "Someone's own trick hit them instead of the hero"},
    },
    "misjudged": {
        "pitch": "HERO is sure OTHER is up to something bad (sneaking, hiding an OBJECT). Hero follows and finds the other was secretly doing something kind.",
        "other": "who looked bad but was really being kind",
        "object": "the object that showed what they were really doing",
        "outcomes": {"misjudged_was_kind": "Someone who looked bad was secretly being kind"},
    },
    "test": {
        "pitch": "An elder secretly tests two others with an OBJECT (drops it, leaves it out). GREEDY one fails the test; honest HERO passes and is rewarded.",
        "other": "who failed the test by being greedy",
        "object": "the object used for the secret test",
        "outcomes": {"honest_one_rewarded": "A secret test showed who was honest, and they were rewarded"},
    },
    "underdog": {
        "pitch": "BOASTER mocks small HERO before a contest and is sure to win. Hero uses one humble OBJECT in a clever way and wins fairly.",
        "other": "who boasted and lost",
        "object": "the humble object the hero won with",
        "outcomes": {"underdog_wins": "The one nobody believed in won fairly"},
    },
}
ALL_OUTCOMES = {k: v for p in PLOTS.values() for k, v in p["outcomes"].items()}


def plot_of(ep):
    return ep.get("plot", "framed")
