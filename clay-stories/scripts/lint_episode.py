"""Gate an episode.json against the format rules and the renderer's library.

Usage: python scripts/lint_episode.py episodes/<slug>
Exit 0 = PASS (warnings allowed). Exit 1 = FAIL: fix every ERROR line and rerun.
Each message says exactly what to change. `python scripts/lint_episode.py --library` lists every
prop, set piece, gesture, emotion, sound and cast id you may use.
"""
import math, re, sys
from common import BEATS, BG_SLOTS, LOOKS, MOODS, MOVES, PLOTS, SHOTS, SLOTS, TIMES, cast, cfg, ep_dir, library, plot_of, words
import sfx as sfxlib

BANNED = {
    "tung": "third-party meme character", "sahur": "third-party meme character", "patapim": "third-party meme character",
    "motu": "third-party cartoon", "patlu": "third-party cartoon", "spongebob": "third-party cartoon",
    "love island": "third-party franchise", "sexy": "sexualised content", "seductive": "sexualised content",
    "slaps": "violence", "punches": "violence", "blood": "gore", "gun": "weapon", "knife": "weapon", "kill": "violence",
}
REQ_EP = ["series", "part", "title", "logline", "moral", "twist", "answers", "locations", "clips"]
REQ_CLIP = ["beat", "location", "shot", "staging", "music"]
SPEAK_SECS = lambda w: 0.85 + w * 0.3  # rough clip length for a line of w words


def show_library():
    L, K = library(), cast()
    print("cast ids   :", ", ".join(f"{k} ({v['name']})" for k, v in K.items()))
    print("gestures   :", ", ".join(L["gestures"]))
    print("emotions   :", ", ".join(L["emotions"]))
    print("props      :", ", ".join(L["props"]))
    print("set pieces :", ", ".join(L["elements"]))
    print("set slots  :", ", ".join(BG_SLOTS), "(b=back m=middle f=front, l/c/r)")
    print("times      :", ", ".join(TIMES))
    print("shots      :", ", ".join(SHOTS))
    print("moves      :", ", ".join(MOVES))
    print("positions  :", ", ".join(SLOTS))
    print("sfx        :", ", ".join(sfxlib.SFX))
    print("music      :", ", ".join(MOODS))


def main():
    if "--library" in sys.argv:
        return show_library()
    folder, ep = ep_dir(sys.argv[1] if len(sys.argv) > 1 else ".")
    C, K, L = cfg(), cast(), library()
    Lim = C["limits"]
    err, warn = [], []
    for k in REQ_EP:
        if k not in ep:
            err.append(f"episode: missing field '{k}'")
    if err:
        return report(err, warn)

    for lid, loc in ep["locations"].items():
        if not isinstance(loc, dict) or loc.get("kind") not in ("indoor", "outdoor"):
            err.append(f"location '{lid}': must be an object with kind 'indoor' or 'outdoor'")
            continue
        if loc.get("time") not in TIMES:
            err.append(f"location '{lid}': time must be one of {TIMES}")
        els = loc.get("elements", [])
        if not 3 <= len(els) <= 8:
            err.append(f"location '{lid}': has {len(els)} set pieces; use 3-8")
        used = []
        for e in els:
            m = re.fullmatch(r"(\w+)@(\w+)(:#[0-9a-fA-F]{6})?", e)
            if not m:
                err.append(f"location '{lid}': '{e}' must look like name@slot or name@slot:#rrggbb")
            elif m.group(1) not in L["elements"]:
                err.append(f"location '{lid}': set piece '{m.group(1)}' does not exist. Run --library for the list")
            elif m.group(2) not in BG_SLOTS:
                err.append(f"location '{lid}': slot '{m.group(2)}' not in {BG_SLOTS}")
            elif m.group(1) not in ("moon", "sun", "cloud", "bunting", "hanging_lamp", "hanging_onions", "rug"):
                used.append(m.group(2))
        dup = {s for s in used if used.count(s) > 1}
        if dup:
            err.append(f"location '{lid}': two ground pieces share slot {sorted(dup)}; give each its own slot")
        for k in ("ground", "wall"):
            if k in loc and not re.fullmatch(r"#[0-9a-fA-F]{6}", loc[k]):
                err.append(f"location '{lid}': {k} must be a colour like #c9b79a")

    clips = ep["clips"]
    n = len(clips)
    if not Lim["min_clips"] <= n <= Lim["max_clips"]:
        err.append(f"episode: {n} clips; need {Lim['min_clips']}-{Lim['max_clips']}")
    t = ep["title"]
    if not re.search(r",\s+(But|Then)\s+\S+", t):
        err.append("title: must be '<Who> <does what>, But <reversal>' or '..., Then <reversal>'")
    if not 8 <= len(words(t)) <= 16:
        err.append(f"title: {len(words(t))} words; need 8-16")
    if C.get("render", {}).get("cast") == "people":  # the cast are clay people: nobody is a fruit any more
        for where, text in [("title", t), ("logline", ep.get("logline", ""))] + [(f"clip {i}", c.get("line") or "") for i, c in enumerate(clips, 1)]:
            said = sorted({w.lower() for w in re.findall(r"\b(?:fruits?|veg|vegetables?|figs?|lemons?|mango(?:es)?|radish(?:es)?|coconuts?|pears?|chil+i(?:es)?|onions?)\b", text, flags=re.I)})
            if said:
                warn.append(f"{where}: says {said}. The cast are clay people, so nobody is a fruit or a vegetable. Keep the word only if it is a thing in the story (a lemon pie)")

    total, spoken, speakers, locs_used, durs = 0.0, 0, set(), [], []
    blob = " ".join([t, ep["logline"], ep["moral"]])
    for i, c in enumerate(clips, 1):
        tag = f"clip {i}"
        miss = [k for k in REQ_CLIP if k not in c]
        if miss:
            err.append(f"{tag}: missing {miss}")
            continue
        blob += " " + str(c.get("line", ""))
        for field, allowed in (("beat", BEATS), ("music", MOODS), ("shot", SHOTS)):
            if c[field] not in allowed:
                err.append(f"{tag}: {field} '{c[field]}' not in {allowed}")
        if c.get("move", "static") not in MOVES:
            err.append(f"{tag}: move '{c.get('move')}' not in {MOVES}")
        if c["location"] not in ep["locations"]:
            err.append(f"{tag}: location '{c['location']}' is not a key of episode.locations")
        st = c["staging"]
        if not 1 <= len(st) <= Lim["max_visible_characters"]:
            err.append(f"{tag}: {len(st)} characters on screen; need 1-{Lim['max_visible_characters']}")
        whos, ats = [s.get("who") for s in st], [s.get("at") for s in st]
        for s in st:
            w = s.get("who")
            if w not in K:
                err.append(f"{tag}: who '{w}' is not a cast id ({sorted(K)})")
            if s.get("at") not in SLOTS:
                err.append(f"{tag}: at '{s.get('at')}' not in {SLOTS}")
            if s.get("gesture", "idle") not in L["gestures"]:
                err.append(f"{tag}: gesture '{s.get('gesture')}' does not exist. Options: {L['gestures']}")
            if s.get("emotion", "neutral") not in L["emotions"]:
                err.append(f"{tag}: emotion '{s.get('emotion')}' does not exist. Options: {L['emotions']}")
            if "emotion" not in s:
                warn.append(f"{tag}: {w} has no emotion; faces default to neutral")
            if s.get("holds") and s["holds"] not in L["props"]:
                err.append(f"{tag}: holds '{s['holds']}' is not a prop. Options: {L['props']}")
            if s.get("look", "other") not in LOOKS:
                err.append(f"{tag}: look '{s.get('look')}' not in {LOOKS}")
            if s.get("gesture") in ("hold_out", "raise", "clutch") and not s.get("holds") and s.get("gesture") != "clutch":
                warn.append(f"{tag}: {w} uses '{s['gesture']}' with empty hands; add holds or use another gesture")
        if len(set(whos)) != len(whos):
            err.append(f"{tag}: the same character appears twice")
        if len(set(ats)) != len(ats):
            err.append(f"{tag}: two characters share one position; give each a different 'at'")
        if len(st) == 2 and set(ats) != {"left", "right"}:
            warn.append(f"{tag}: two characters read best at 'left' and 'right'")
        if len(st) == 1 and ats[0] != "center":
            warn.append(f"{tag}: a single character reads best at 'center'")
        if len(st) == 3 and c["shot"] not in ("wide", "low_wide"):
            err.append(f"{tag}: three characters need shot 'wide' or 'low_wide'")
        if c["shot"] in ("close", "extreme_close") and c.get("focus") not in whos:
            err.append(f"{tag}: shot '{c['shot']}' needs 'focus' set to one of {whos}")
        if c.get("focus") and c["focus"] not in whos + ["all"]:
            err.append(f"{tag}: focus '{c['focus']}' is not on screen")
        for pl in c.get("placed", []):
            if pl.get("prop") not in L["props"]:
                err.append(f"{tag}: placed prop '{pl.get('prop')}' is not a prop. Options: {L['props']}")
            if pl.get("at") not in SLOTS:
                err.append(f"{tag}: placed prop needs 'at' in {SLOTS}")
            elif pl["at"] in ats:
                err.append(f"{tag}: placed prop at '{pl['at']}' is hidden behind a character; use a free position")
            elif pl["at"] == "center" and len(st) == 2:
                warn.append(f"{tag}: a prop placed at 'center' sits between the two faces and can cover one; use 'far_left' or 'far_right'")
        for s in c.get("sfx", []):
            m = re.fullmatch(r"(\w+)@(\d+(\.\d+)?)", s)
            if not m or m.group(1) not in sfxlib.SFX:
                err.append(f"{tag}: sfx '{s}' must be name@seconds with name in {list(sfxlib.SFX)}")
        line, spk = c.get("line", ""), c.get("speaker")
        if bool(line) != bool(spk):
            err.append(f"{tag}: 'speaker' and 'line' must both be present or both absent")
        if spk and line:
            if spk not in whos:
                err.append(f"{tag}: speaker '{spk}' must be on screen in staging")
            speakers.add(spk)
            w = len(words(line))
            if not 2 <= w <= 10:
                err.append(f"{tag}: line is {w} words; keep it 2-10. Split a long line across two clips")
            if line.strip()[-1] not in ".!?":
                err.append(f"{tag}: line must be a complete sentence ending in . ! or ? (no trailing-off, no cut-off lines)")
            if line.count(",") > 1 or ";" in line or " - " in line:
                warn.append(f"{tag}: line has several clauses; say one idea per line")
            long_w = [x for x in words(line) if len(x) > 9 and x.lower() not in {k["name"].split()[-1].lower() for k in K.values()}]
            if long_w:
                warn.append(f"{tag}: hard word(s) {long_w}; use short everyday words a 9-year-old knows")
            own = K.get(spk, {}).get("name", "~").split()[-1]
            if re.search(rf"\b{re.escape(own)}\b", line):
                err.append(f"{tag}: {spk} says their own name '{own}'. Characters say I/me; only OTHERS say the name")
            if '"' in line:
                err.append(f"{tag}: remove double quotes from the line")
            spoken += w
            d = SPEAK_SECS(w)
        else:
            d = float(c.get("duration", 3))
            if not 1.5 <= d <= 5:
                err.append(f"{tag}: silent clip duration {d}; use 1.5-5 seconds")
        durs.append(d)
        total += d
        locs_used.append(c["location"])
    if err:
        return report(err, warn)

    if not Lim["min_total_s"] <= total <= Lim["max_total_s"]:
        err.append(f"episode: estimated {total:.0f}s; need {Lim['min_total_s']}-{Lim['max_total_s']}s. "
                   + ("Add clips or lines" if total < Lim["min_total_s"] else "Cut clips"))
    if len(speakers) > Lim["max_speaking_characters"]:
        err.append(f"episode: {len(speakers)} speaking characters; max {Lim['max_speaking_characters']}")

    first, last, beats = clips[0], clips[-1], [c["beat"] for c in clips]
    if first["beat"] != "hook":
        err.append("clip 1: beat must be 'hook'")
    if not first.get("line"):
        err.append("clip 1: the hook needs a spoken line that states the threat or dilemma")
    elif len(words(first["line"])) > 9:
        err.append("clip 1: hook line must be 9 words or fewer")
    if "twist" not in beats:
        err.append("episode: needs one clip with beat 'twist'")
    else:
        ti = beats.index("twist")
        start = sum(durs[:ti]) / total
        if not 0.35 <= start <= 0.85:
            err.append(f"twist starts at {start:.0%} of runtime; move it to 35-85%")
        tc = clips[ti]
        if not (any(s.get("holds") for s in tc["staging"]) or tc.get("placed")):
            err.append(f"clip {ti + 1}: the twist must SHOW the proof: give a character 'holds' or add a 'placed' prop")
        if ti and clips[ti - 1]["music"] == tc["music"]:
            err.append(f"clip {ti + 1}: twist music must differ from the clip before it")
    if "setup" not in beats:
        err.append("episode: needs a 'setup' clip right after the hook")
    if "escalation" not in beats:
        err.append("episode: needs at least one 'escalation' clip")
    # endings: the story must FINISH. Viewers found cliffhangers and cut-off lines hard to follow.
    if last["beat"] != "payoff":
        err.append("last clip: beat must be 'payoff'. The story has to finish in this video: no cliffhangers")
    if not last.get("line"):
        err.append("last clip: needs a final spoken line that says how it ended")
    elif words(last["line"])[-1].lower() in {"the", "a", "an", "to", "of", "and", "but", "so", "or", "with", "that", "who", "for", "in", "on", "my", "your"}:
        err.append("last clip: the final line stops mid-sentence. End it properly")
    if not any(not c.get("line") for c in clips):
        warn.append("no silent clip: let one reveal or reaction play with no line")

    # easy to follow: few characters, the proof is named aloud, and the plot facts are declared
    cast_used = sorted({s["who"] for c in clips for s in c["staging"]})
    if len(cast_used) > 3:
        err.append(f"episode uses {len(cast_used)} characters {cast_used}; use at most 3 (hero, wrongdoer, one helper)")
    A = ep.get("answers", {})
    plot = plot_of(ep)
    if plot not in PLOTS:
        err.append(f"episode: plot '{plot}' must be one of {list(PLOTS)}")
        return report(err, warn)
    OUT = list(PLOTS[plot]["outcomes"])
    if A.get("hero") not in cast_used or A.get("wrongdoer") not in cast_used or A.get("hero") == A.get("wrongdoer"):
        err.append(f"answers: 'hero' and 'wrongdoer' must be two different cast ids used in the episode {cast_used}")
    if A.get("proof") not in L["props"]:
        err.append("answers: 'proof' must be the one prop the story turns on (" + PLOTS[plot]["object"] + ")")
    if A.get("outcome") not in OUT:
        err.append(f"answers: for plot '{plot}' the 'outcome' must be one of {OUT}")
    if "twist" in beats and A.get("proof") in L["props"]:
        tc = clips[beats.index("twist")]
        shown = [s.get("holds") for s in tc["staging"]] + [p.get("prop") for p in tc.get("placed", [])]
        if A["proof"] not in shown:
            err.append(f"twist clip: the proof '{A['proof']}' must be held or placed in the twist clip")
        if A["proof"] not in tc.get("line", "").lower():
            err.append(f"twist clip: say the word '{A['proof']}' in the twist line so viewers know what was found")
        # plant the proof: viewers must have SEEN it with the wrongdoer before it is "found"
        ti2 = beats.index("twist")
        planted = any(s.get("who") == A.get("wrongdoer") and s.get("holds") == A["proof"] for c in clips[:ti2] for s in c["staging"])
        seen = any(s.get("holds") == A["proof"] for c in clips[:ti2] for s in c["staging"]) or any(p.get("prop") == A["proof"] for c in clips[:ti2] for p in c.get("placed", []))
        if plot != "framed":
            if not seen:
                err.append(f"plant the object: the '{A['proof']}' must be seen (held or placed) in a clip BEFORE the twist, so the twist pays off something viewers already saw")
        elif not planted:
            err.append(f"plant the proof: in clip 1 (or another clip before the twist) the wrongdoer '{A.get('wrongdoer')}' must be "
                       f"holding the '{A['proof']}' (\"holds\": \"{A['proof']}\"), so viewers already know whose it is when it is found")
    for i in range(1, n - 1):  # A, B, A: one shot somewhere else and straight back is disorienting
        if locs_used[i] != locs_used[i - 1] and locs_used[i + 1] == locs_used[i - 1]:
            err.append(f"clip {i + 1}: jumps to '{locs_used[i]}' for one shot and straight back to '{locs_used[i - 1]}'. Stay in one place until the story moves on")
    if n > 1 and locs_used[1] != locs_used[0]:
        err.append("clip 2 (setup) must be in the same place as clip 1: it is the hero's answer to the accusation")
    if plot == "framed":
        if A.get("hero") in cast_used and clips[1]["beat"] == "setup" and clips[1].get("speaker") != A.get("hero"):
            err.append("clip 2 (setup): the hero must speak here, so viewers know whose side to take")
    elif A.get("hero") in cast_used and A["hero"] not in (clips[0].get("speaker"), clips[1].get("speaker")):
        err.append("the hero must speak in clip 1 or clip 2, so viewers know who to root for")
    if plot != "framed" and A.get("wrongdoer") in cast_used and not any(c.get("speaker") == A["wrongdoer"] for c in clips[:3]):
        err.append("the other main character (answers.wrongdoer) must speak in the first three clips")
    if A.get("wrongdoer") in K and A.get("hero") in K:
        hook = first.get("line", "").lower()
        if not any(K[x]["name"].split()[-1].lower() in hook for x in (A["hero"], A["wrongdoer"])):
            warn.append("clip 1: say the hero's or wrongdoer's name in the hook line")

    if len(set(locs_used)) < 3:
        err.append(f"only {len(set(locs_used))} locations used; need at least 3")
    run = 1
    for a, b in zip(locs_used, locs_used[1:]):
        run = run + 1 if a == b else 1
        if run > 3:
            err.append("more than 3 clips in a row in one location; move the story")
            break
    for i in range(1, n):  # consecutive identical framing looks like a jump cut
        a, b = clips[i - 1], clips[i]
        if a["location"] == b["location"] and a["shot"] == b["shot"] and a.get("focus") == b.get("focus"):
            warn.append(f"clip {i + 1}: same place and same shot as clip {i}; change the shot or the focus")
    gest = [s.get("gesture", "idle") for c in clips for s in c["staging"]]
    if gest.count("idle") > len(gest) * 0.4:
        warn.append("over 40% of characters are 'idle'; give listeners a reaction gesture")
    if len({c["music"] for c in clips}) < 2:
        warn.append("music never changes mood")

    said = " ".join(c.get("line", "") for c in clips).lower()
    for s in speakers:
        nm = K[s]["name"].split()[-1].lower()
        if nm not in said:
            warn.append(f"nobody says the name '{K[s]['name']}'; add it to a line addressed to them")
    low = blob.lower()
    for term, why in BANNED.items():
        if re.search(rf"\b{re.escape(term)}\b", low):
            err.append(f"banned term '{term}' ({why}); remove it")
    import os
    if not err and not folder.name.startswith("_") and not os.environ.get("FS_NO_VARIETY"):  # every video must differ from the recent ones
        import variety
        ve, vw = variety.check(folder, ep)
        err += ve
        warn += vw
    report(err, warn, total, n, spoken / total)


def report(err, warn, total=None, n=None, rate=None):
    for w in warn:
        print("WARN ", w)
    for e in err:
        print("ERROR", e)
    if err:
        print(f"\nFAIL: {len(err)} error(s). Fix them in episode.json and rerun.")
        sys.exit(1)
    print(f"\nPASS: {n} clips, about {total:.0f}s, {rate:.1f} words/s, {len(warn)} warning(s).")


if __name__ == "__main__":
    main()
