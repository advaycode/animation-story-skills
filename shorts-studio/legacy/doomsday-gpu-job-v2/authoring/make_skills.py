"""Write one Claude skill per v2 variant (look x story structure) into ~/.claude/skills/shorts-variant-*/.

    python authoring/make_skills.py
Each skill carries the look's exact prompts and stitch settings, the story structure as a beat template, the
Doomsday script that proved it (as a shot table), its test start frames, and how to make a new Short with it.
Re-run after changing looks.py or spec_v2.py so the skills stay true.
"""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PKG = ROOT.parent
sys.path.insert(0, str(ROOT))
import looks as LK      # noqa: E402
import spec_v2 as SP    # noqa: E402

SKILLS = Path.home() / ".claude" / "skills"

STRUCT = {
 "fact-stack speed-run": dict(
    name="Fact stack, then speed-run",
    proven="pixelmovierecaps (animated, 33k likes): three jaw-drop facts in 8 s, then 'homework is N movies, here it is in two minutes'",
    beats=["0-6 s: three true, surprising facts, one per shot, 6-9 words each (the most visual first)",
           "6-8 s: the promise card: 'N YEARS OF X. 60 SECONDS.'",
           "8-50 s: one fact per shot in story order, 4-10 words; name-tag each new character",
           "every ~10 s: an escalation (new team, twist, villain line)",
           "last 6 s: the date, plus the next part ('Follow for part two: ...')"]),
 "confusion fixer": dict(
    name="Confusion fixer (trailer explained)",
    proven="jenkz.p (174k likes): 'If you're confused after the trailer, here's roughly everything you need to know'",
    beats=["0-3 s: 'If <thing> confused you, here's what's actually going on.' over the most confusing image",
           "then: 'The trailer shows A' -> 'that's B' -> 'which means C' (one link per shot)",
           "a signpost card at each turn: 'SO WHAT STARTED IT?', 'NOW, WHERE DOES <VILLAIN> COME IN?'",
           "theories said as theories, with the THEORY stamp",
           "end: what the movie is probably about, the date, then 'Comment which team wins'"]),
 "POV life story": dict(
    name="POV life story ('Life as X')",
    proven="pixelmovierecaps 'Life as Dr. Doom' (37k likes): second person, birth to now, one fact a line, dry jokes",
    beats=["0-4 s: 'You are <X>, and you're about to <the big present-day stake>.' (the hero frame, not a birth scene)",
           "then: second person, chronological, one life fact per shot ('You're born in...', 'You lose...', 'You ignore him.')",
           "a short punch line every 3-4 beats (2-4 words: 'You ignore him.' 'The machine explodes.')",
           "midpoint: the name card (the moment they become who we know)",
           "last third: where they are in the new movie, then 'Next: life as <next character>'"]),
 "ranking 5 to 1": dict(
    name="Ranking / versus, 5 to 1",
    proven="goyart.studio versus reels (117k-788k likes) + countdown lists; built for comment arguments",
    beats=["0-3 s: the most powerful clip of the villain, then 'So who can actually beat <X>? Number one will surprise you.' (opens the loop)",
           "#5 to #2: a card ('#4 THE X-MEN'), the contender's best power (1 shot), why the villain still wins (1 shot)",
           "#1: the twist pick that recasts the whole fight (closes the loop)",
           "end: the one-line thesis, then 'Comment your number one.'"]),
 "roll-call guide": dict(
    name="Roll-call character guide",
    proven="vivicosmic (194k likes): 'Stopped watching Marvel after Endgame? Here's everything you need to know'",
    beats=["0-3 s: self-ID hook ('Stopped watching after <last thing they saw>?') over the whole cast lineup",
           "the villain first, with a name tag",
           "team by team: a card ('TEAM 2: THE NEW AVENGERS'), then one shot per member: name tag plus one power or one fact",
           "close: everyone together, 'N teams, one villain.', then 'Save this before <date>.'"]),
 "hot take": dict(
    name="Hot take ('What if the villain is right?')",
    proven="gabezyro (12.5k likes) 'Dr. Doom is 100% in the right'; contrarian takes drive comments",
    beats=["0-3 s: the claim, stated as fact-shaped opinion ('<Villain> might be the only one trying to save...')",
           "the problem, explained plainly (2-3 shots)",
           "the heroes' plan vs the villain's plan (1 shot each)",
           "the evidence: comics precedent, the next movie's title, their own line (3-4 shots, a card for the punch)",
           "the counter-evidence: what makes them a villain anyway (2 shots)",
           "end: 'So: villain, or <reframe>? Comment.'"]),
 "comedy speed-run": dict(
    name="Comedy speed-run ('all the homework in N seconds')",
    proven="d0wen (2.1M likes) 'eight movies in two minutes, lock in' + couchcanonyt fact-then-punch (1.2 s shots)",
    beats=["0-3 s: 'X has like N movies of homework. Lock in.'",
           "per movie or show: one fact plus a deadpan tag of 1-4 words ('Romantic.' 'Normal Tuesday.' 'Cool cool cool.')",
           "callbacks: plant a fact ('Remember that word.'), pay it off later",
           "end: 'Put it together:' plus a 3-part summary, then 'That's <X>. You're welcome.'"]),
}

SLUG = {"L1_blocky": "v1-blocky-factstack", "L2_faceted": "v2-faceted-trailer-explainer", "L3_feature": "v3-feature-pov-life",
        "L4_gamecine": "v4-gamecine-ranking", "L5_anime": "v5-anime-rollcall", "L6_comic": "v6-comic-hottake",
        "L7_pixel": "v7-pixel-speedrun",
        "L1_live": "v8-live35mm-factstack", "L2_live": "v9-liveanamorphic-trailer-explainer", "L8_brick": "v10-brick-three-clues"}
STRUCT["three clues"] = dict(
    name="Mystery in three clues",
    proven="not from a studied reel: written for V10 (the partner's V08) with the ten rules of shorts-hooks-and-story (hidden-detail and versus hooks)",
    beats=["0-5 s: a true, strange picture from the trailer, then the question it raises ('So who's the bad guy?')",
           "'Here are three clues.' Each clue is one confirmed fact, then one line of what it means",
           "after clue two: 'Now put those together', one quiet shot, then the theory, said as a theory and stamped THEORY",
           "clue three turns the question round (the real threat), with a confirmed line for it",
           "last 8 s: the answer to the opening question, the date, then a question that invites sides ('Comment your team')"])



def shot_table(ep):
    L = ["| # | beats | size | src | what we see | narration | tag |", "|---|---|---|---|---|---|---|"]
    for i, s in enumerate(ep["shots"], 1):
        L.append(f"| {i} | {s['beats']} | {s['size']} | {s['source']} | {s['does']} | {s['vo']} | {s.get('tag', '')} |")
    return "\n".join(L)


for ep in SP.EPISODES:
    lid = ep["look"]
    L = LK.LOOKS[lid]
    st = STRUCT[ep["structure"]]
    name = "shorts-variant-" + SLUG[lid]
    d = SKILLS / name
    (d / "references").mkdir(parents=True, exist_ok=True)
    film = json.loads((PKG / "job" / "films" / f"{ep['id']}.json").read_text(encoding="utf-8"))
    for p in sorted((PKG / "work" / ep["id"] / "stills").glob("*.png"))[:3]:
        shutil.copy(p, d / "references" / p.name)
    for p in sorted((PKG / "out" / ep["id"]).glob("storyboard_sheet.jpg")):
        shutil.copy(p, d / "references" / p.name)
    moods = "\n".join(f"  - **{k}:** {v}" for k, v in L["moods"].items())
    beats = "\n".join(f"{i}. {b}" for i, b in enumerate(st["beats"], 1))
    md = f"""---
name: {name}
description: Make a vertical Short in the "{L['title']}" look told as a "{st['name']}". Rendered fully locally (Wan 2.2 on the 5060 Ti, Kokoro voice). Proven on the Doomsday v2 Short {ep['id']} "{ep['title']}". Use when the user asks for this variant/look/structure by name, or picks {ep['id']} as the style to continue a series in.
---

# {L['title']} × {st['name']}

**This variant is one of seven** in the Doomsday v2 test series, made so the user can compare looks and structures.
Use it with the shared rules in the `shorts-hooks-and-story` skill (hook rules, name tags, theory flags).
The approved baseline look is `shorts-style-blocky-toy`.

- **Proven Short:** `{ep['id']}`. The film is `C:\\AI\\doomsday-gpu-job-v2\\out\\{ep['id']}\\`; a small copy is in `watch\\{ep['id']}.mp4` once rendered.
- **Script:** `C:\\AI\\doomsday-gpu-job-v2\\authoring\\spec_v2.py`, the episode with `id="{ep['id']}"`.
- **Test start frames:** `references/`.

## The story structure

Proven by: {st['proven']}.

{beats}

**Hook title on screen** (from frame 0 for 3 s): `{ep['hook_title']}`. Write a new one per Short, ≤ 6 words, in different words from the spoken hook.

## The look (exact, from `authoring/looks.py` id `{lid}`)

- **Figure words** (go in front of every character identity): "{L['figure']}"
- **Still style:** "{L['base']}"
- **Hero shot extra:** "{L['hero']}"
- **Mood words:**
{moods}
- **Clip tail:** "{L['clip']}"
- **Extra negative:** "{L['negative']}". It is added to the shared negative in looks.py.
- **Stitch post filter:** `{L['post']}` (job/look_fx.py).
- **Captions:** `{json.dumps(L['captions'])}`.
- **Name tag colours:** `{L['tag']}`. **Hook box and cards:** `{L['hookbox']}`.
- **Voice:** Kokoro `{L['voice']['kokoro']}` at speed {L['voice']['speed']}. Doom's own lines (prefix `[DOOM]`) use bm_george at 0.9.
- **Cut grid:** {L['bpm']} BPM = {int(24 * 60 / L['bpm'])} frames a beat at 24 fps.
- **Models:**
  - Start frames: Wan 2.2 TI2V 5B, 704x1280, 20 steps, cfg 5, shift 8, uni_pc.
  - Clips: Wan 2.2 i2v 14B fp8 + lightx2v 4-step LoRAs, 576x1024, 16 fps, 4 steps split 2/2, cfg 1, shift 5.

## Make a new Short with this variant

1. Research the facts first. Mark each one CONFIRMED or THEORY.
2. Write the episode in `C:\\AI\\doomsday-gpu-job-v2\\authoring\\spec_v2.py`, or in a copy of it for a new topic:
   - Add `look="{lid}"`, `structure="{ep['structure']}"` and a new `hook_title`.
   - Write the shots `S(beats, size, src, does, vo, cam, tag, sfx, music, mood)`, following the beat template above.
   - Add any new characters to CAST as (identity, pointer) and any new places to SETS. Identities are look-neutral.
3. Build: `python authoring\\build_v2.py <ID>`. It must report 140-200 words and no WARN lines.
4. Look first (cheap): `python job\\run_job.py stills --ep <ID>`. Check the start frames, and re-seed or rewrite any that are off.
5. Render: `python job\\supervisor.py --eps <ID>`. Watch it with `python job\\progress.py` in a terminal tab. Keep the GPU limits and the heat guard on.
6. Output: `out\\<ID>\\<ID>_<slug>.mp4` (1080x1920) and `watch\\<ID>.mp4` (720p).

## The proven script ({ep['id']}, {film['duration_s']:.0f} s, {film['budget']['clips']} clips, {film['budget']['narration_words']} words)

{shot_table(ep)}
"""
    (d / "SKILL.md").write_text(md, encoding="utf-8")
    print("wrote", d)
