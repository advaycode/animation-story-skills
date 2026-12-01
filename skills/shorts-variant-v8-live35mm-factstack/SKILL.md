---
name: shorts-variant-v8-live35mm-factstack
description: Make a vertical Short in the "Live-action film, 35mm (the habits job's render look)" look told as a "Fact stack, then speed-run". Rendered fully locally (Wan 2.2 on the 5060 Ti, Kokoro voice). Proven on the Doomsday v2 Short V08 "Doomsday in 60 seconds (35mm live action)". Use when the user asks for this variant/look/structure by name, or picks V08 as the style to continue a series in.
---

# Live-action film, 35mm (the habits job's render look) × Fact stack, then speed-run

**This variant is one of seven** in the Doomsday v2 test series, made so the user can compare looks and structures.
Use it with the shared rules in the `shorts-hooks-and-story` skill (hook rules, name tags, theory flags).
The approved baseline look is `shorts-style-blocky-toy`.

- **Proven Short:** `V08`. The film is `C:\AI\doomsday-gpu-job-v2\out\V08\`; a small copy is in `watch\V08.mp4` once rendered.
- **Script:** `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, the episode with `id="V08"`.
- **Test start frames:** `references/`.

## The story structure

Proven by: pixelmovierecaps (animated, 33k likes): three jaw-drop facts in 8 s, then 'homework is N movies, here it is in two minutes'.

1. 0-6 s: three true, surprising facts, one per shot, 6-9 words each (the most visual first)
2. 6-8 s: the promise card: 'N YEARS OF X. 60 SECONDS.'
3. 8-50 s: one fact per shot in story order, 4-10 words; name-tag each new character
4. every ~10 s: an escalation (new team, twist, villain line)
5. last 6 s: the date, plus the next part ('Follow for part two: ...')

**Hook title on screen** (from frame 0 for 3 s): `DOOMSDAY IN 60 SECONDS`. Write a new one per Short, ≤ 6 words, in different words from the spoken hook.

## The look (exact, from `authoring/looks.py` id `L1_live`)

- **Figure words** (go in front of every character identity): "a real person filmed in live action,"
- **Still style:** "photorealistic live-action film still, real actors, natural skin texture, real cloth and metal, shallow depth of field, 35mm film look, fine grain, cinematic, vertical composition"
- **Hero shot extra:** "hero shot, extreme costume detail, riveted iron and heavy woven cloth, dramatic rim light, volumetric light"
- **Mood words:**
  - **day:** soft natural daylight, gentle contrast, true-to-life colour
  - **night:** night, cool moonlight and warm practical lamps, low-key lighting, deep shadows
  - **dark:** low-key lighting, deep shadows, dark green and charcoal palette, green practical glow and green rim light, haze in the air
  - **epic:** stormy dramatic sky, warm firelight and cool rim light, dust and embers in the air, high contrast
  - **memory:** warm golden-hour light, soft focus, faded film colour, gentle vignette
- **Clip tail:** "Realistic live-action film footage, natural motion, shallow depth of field, 35mm film look, fine grain, cinematic."
- **Extra negative:** "". It is added to the shared negative in looks.py.
- **Stitch post filter:** `film` (job/look_fx.py).
- **Captions:** `{"mode": "pop", "color": [255, 217, 59], "hi": [255, 217, 59], "stroke": [0, 0, 0], "upper": false, "y": 0.73, "size": 96}`.
- **Name tag colours:** `{'bg': (255, 217, 59), 'fg': (0, 0, 0)}`. **Hook box and cards:** `{'bg': (0, 0, 0), 'fg': (255, 255, 255)}`.
- **Voice:** Kokoro `am_michael` at speed 1.05. Doom's own lines (prefix `[DOOM]`) use bm_george at 0.9.
- **Cut grid:** 96 BPM = 15 frames a beat at 24 fps.
- **Models:**
  - Start frames: Wan 2.2 TI2V 5B, 704x1280, 20 steps, cfg 5, shift 8, uni_pc.
  - Clips: Wan 2.2 i2v 14B fp8 + lightx2v 4-step LoRAs, 576x1024, 16 fps, 4 steps split 2/2, cfg 1, shift 5.

## Make a new Short with this variant

1. Research the facts first. Mark each one CONFIRMED or THEORY.
2. Write the episode in `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, or in a copy of it for a new topic:
   - Add `look="L1_live"`, `structure="fact-stack speed-run"` and a new `hook_title`.
   - Write the shots `S(beats, size, src, does, vo, cam, tag, sfx, music, mood)`, following the beat template above.
   - Add any new characters to CAST as (identity, pointer) and any new places to SETS. Identities are look-neutral.
3. Build: `python authoring\build_v2.py <ID>`. It must report 140-200 words and no WARN lines.
4. Look first (cheap): `python job\run_job.py stills --ep <ID>`. Check the start frames, and re-seed or rewrite any that are off.
5. Render: `python job\supervisor.py --eps <ID>`. Watch it with `python job\progress.py` in a terminal tab. Keep the GPU limits and the heat guard on.
6. Output: `out\<ID>\<ID>_<slug>.mp4` (1080x1920) and `watch\<ID>.mp4` (720p).

## The proven script (V08, 61 s, 17 clips, 148 words)

| # | beats | size | src | what we see | narration | tag |
|---|---|---|---|---|---|---|
| 1 | 3 | MCU | wan | DOOM raises one hand in the CASTLE; behind him a SENTINEL's eyes light up | Doctor Doom just woke up an army of giant robots. | DOCTOR DOOM|Robert Downey Jr. |
| 2 | 3 | MS | wan | DOOM catches THOR's axe mid-swing with one bare hand on the BATTLEFIELD, sparks burst | He stopped Thor's axe like it was nothing. | THOR |
| 3 | 3 | MS | wan | STEVE laughs with PEGGY and their SON at a table in the HOME | And Captain America is back... with a family. | STEVE ROGERS|the original Cap |
| 4 | 3 | CARD | card | 6 YEARS OF MARVEL. 60 SECONDS. | Here's everything you need, in sixty seconds. |  |
| 5 | 3 | EWS | wan | people on the street stare up at the CITY_SKY as the second Earth grows bigger | First: the multiverse is breaking. |  |
| 6 | 3 | WS | wan | two Earths in SPACE touch and both shatter in a huge white flash | When two universes touch, both explode. |  |
| 7 | 2 | CARD | card | INCURSION | Marvel calls it an incursion. |  |
| 8 | 4 | MS | wan | LOKI sits at the END_OF_TIME holding glowing green timelines together with both hands | Loki is holding every timeline together at the end of time. | LOKI|God of Stories |
| 9 | 2 | MCU | wan | LOKI strains as the glowing threads fray and snap | It's not enough. |  |
| 10 | 3 | WS | wan | DOOM walks slowly down the stairs of the CASTLE | Enter Victor von Doom: king, genius, sorcerer. |  |
| 11 | 3 | CU | plate | close on DOOM's iron mask, green light in the eye slits | Played by Robert Downey Jr. Yes, Iron Man. |  |
| 12 | 3 | MS | wan | REED, SUE, JOHNNY and BEN stand together in the RETRO_CITY | He's the Fantastic Four's greatest enemy. | FANTASTIC FOUR|from another universe |
| 13 | 4 | MS | wan | DOOM kneels beside FRANKLIN in a quiet room, the boy's eyes glowing | And he's already found their son, Franklin, a kid who can rewrite reality. | FRANKLIN RICHARDS |
| 14 | 2 | WS | wan | CHARLES, CYCLOPS and MAGNETO stand side by side in the MANSION_RUINS | So every team is coming. The X-Men. | X-MEN|the original movie cast |
| 15 | 2 | MS | wan | YELENA, BUCKY and RED_GUARDIAN walk forward together in the NYC | The New Avengers. | NEW AVENGERS|the Thunderbolts |
| 16 | 2 | MS | wan | SAM raises his shield in the NYC | Sam Wilson's Avengers. | CAPTAIN AMERICA|Sam Wilson |
| 17 | 3 | MS | wan | THOR summons crackling golden lightning around his body on the BATTLEFIELD | And Thor, with brand new golden lightning. |  |
| 18 | 3 | CU | wan | DOOM points slowly at the camera in the CASTLE | Doom says the heroes are living stolen lives. |  |
| 19 | 2 | CARD | card | AND HE WANTS THEM BACK. | And he wants them back. |  |
| 20 | 4 | WS | wan | all the heroes charge across the BATTLEFIELD toward a line of SENTINELs | December eighteenth, every universe fights for its life. |  |
| 21 | 3 | CU | hero | DOOM's mask in green light, eyes glowing | Follow for part two: who can actually beat him. |  |
