---
name: shorts-variant-v9-liveanamorphic-trailer-explainer
description: Make a vertical Short in the "Live-action film, anamorphic trailer grade" look told as a "Confusion fixer (trailer explained)". Rendered fully locally (Wan 2.2 on the 5060 Ti, Kokoro voice). Proven on the Doomsday v2 Short V09 "The Doomsday trailer, explained (anamorphic live action)". Use when the user asks for this variant/look/structure by name, or picks V09 as the style to continue a series in.
---

# Live-action film, anamorphic trailer grade × Confusion fixer (trailer explained)

**This variant is one of seven** in the Doomsday v2 test series, made so the user can compare looks and structures.
Use it with the shared rules in the `shorts-hooks-and-story` skill (hook rules, name tags, theory flags).
The approved baseline look is `shorts-style-blocky-toy`.

- **Proven Short:** `V09`. The film is `C:\AI\doomsday-gpu-job-v2\out\V09\`; a small copy is in `watch\V09.mp4` once rendered.
- **Script:** `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, the episode with `id="V09"`.
- **Test start frames:** `references/`.

## The story structure

Proven by: jenkz.p (174k likes): 'If you're confused after the trailer, here's roughly everything you need to know'.

1. 0-3 s: 'If <thing> confused you, here's what's actually going on.' over the most confusing image
2. then: 'The trailer shows A' -> 'that's B' -> 'which means C' (one link per shot)
3. a signpost card at each turn: 'SO WHAT STARTED IT?', 'NOW, WHERE DOES <VILLAIN> COME IN?'
4. theories said as theories, with the THEORY stamp
5. end: what the movie is probably about, the date, then 'Comment which team wins'

**Hook title on screen** (from frame 0 for 3 s): `THE TRAILER, EXPLAINED`. Write a new one per Short, ≤ 6 words, in different words from the spoken hook.

## The look (exact, from `authoring/looks.py` id `L2_live`)

- **Figure words** (go in front of every character identity): "a real person filmed in live action,"
- **Still style:** "photorealistic live-action film still, real actors, natural skin texture, real cloth and metal, shallow depth of field, anamorphic lens look, teal and amber colour grade, fine grain, cinematic, vertical composition"
- **Hero shot extra:** "hero shot, extreme costume detail, riveted iron and heavy woven cloth, dramatic rim light, volumetric light"
- **Mood words:**
  - **day:** soft natural daylight, gentle contrast, true-to-life colour
  - **night:** night, cool moonlight and warm practical lamps, low-key lighting, deep shadows
  - **dark:** low-key lighting, deep shadows, dark green and charcoal palette, green practical glow and green rim light, haze in the air
  - **epic:** stormy dramatic sky, warm firelight and cool rim light, dust and embers in the air, high contrast
  - **memory:** warm golden-hour light, soft focus, faded film colour, gentle vignette
- **Clip tail:** "Realistic live-action film footage, natural motion, shallow depth of field, anamorphic lens look, teal and amber colour grade, fine grain, cinematic."
- **Extra negative:** "". It is added to the shared negative in looks.py.
- **Stitch post filter:** `film` (job/look_fx.py).
- **Captions:** `{"mode": "group", "color": [255, 255, 255], "hi": [64, 224, 208], "stroke": [10, 14, 30], "upper": true, "y": 0.72, "size": 84}`.
- **Name tag colours:** `{'bg': (64, 224, 208), 'fg': (8, 12, 28)}`. **Hook box and cards:** `{'bg': (8, 12, 28), 'fg': (255, 255, 255)}`.
- **Voice:** Kokoro `am_adam` at speed 1.02. Doom's own lines (prefix `[DOOM]`) use bm_george at 0.9.
- **Cut grid:** 90 BPM = 16 frames a beat at 24 fps.
- **Models:**
  - Start frames: Wan 2.2 TI2V 5B, 704x1280, 20 steps, cfg 5, shift 8, uni_pc.
  - Clips: Wan 2.2 i2v 14B fp8 + lightx2v 4-step LoRAs, 576x1024, 16 fps, 4 steps split 2/2, cfg 1, shift 5.

## Make a new Short with this variant

1. Research the facts first. Mark each one CONFIRMED or THEORY.
2. Write the episode in `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, or in a copy of it for a new topic:
   - Add `look="L2_live"`, `structure="confusion fixer"` and a new `hook_title`.
   - Write the shots `S(beats, size, src, does, vo, cam, tag, sfx, music, mood)`, following the beat template above.
   - Add any new characters to CAST as (identity, pointer) and any new places to SETS. Identities are look-neutral.
3. Build: `python authoring\build_v2.py <ID>`. It must report 140-200 words and no WARN lines.
4. Look first (cheap): `python job\run_job.py stills --ep <ID>`. Check the start frames, and re-seed or rewrite any that are off.
5. Render: `python job\supervisor.py --eps <ID>`. Watch it with `python job\progress.py` in a terminal tab. Keep the GPU limits and the heat guard on.
6. Output: `out\<ID>\<ID>_<slug>.mp4` (1080x1920) and `watch\<ID>.mp4` (720p).

## The proven script (V09, 65 s, 16 clips, 164 words)

| # | beats | size | src | what we see | narration | tag |
|---|---|---|---|---|---|---|
| 1 | 3 | EWS | wan | a second giant Earth fills the night sky over the CITY_SKY, cars stopped, people staring up | If the Doomsday trailer confused you, here's what's actually going on. |  |
| 2 | 3 | MS | wan | SAM stands at a tall window looking up at the second Earth in the CITY_SKY | The trailer shows Captain America watching a second Earth in the sky. | CAPTAIN AMERICA|Sam Wilson |
| 3 | 3 | WS | wan | two Earths in SPACE slowly grind together, cracks of light spreading | That's an incursion: two universes colliding. |  |
| 4 | 2 | WS | wan | both Earths in SPACE explode in white light | When they touch, both worlds die. |  |
| 5 | 3 | EWS | wan | more pairs of Earths drift together across SPACE, one after another | And it keeps happening, world after world. |  |
| 6 | 2 | CARD | card | SO WHAT STARTED IT? | So what started it? |  |
| 7 | 3 | MS | wan | STEVE slow-dances with PEGGY in the DANCE_1940s room | In Endgame, Steve went back in time to stay with Peggy. | STEVE ROGERS |
| 8 | 3 | MS | wan | STEVE, PEGGY and their SON eat breakfast together in the HOME | The trailer shows them years later, with a son. |  |
| 9 | 3 | CU | plate | the SON smiling at the breakfast table in the HOME | Fans think that choice broke the timeline. | THEORY |
| 10 | 2 | CARD | card | NOW, WHERE DOES DOOM COME IN? | Now, where does Doom come in? |  |
| 11 | 3 | WS | wan | DOOM descends the stairs of the CASTLE flanked by the WITCHES | Doom doesn't want his world to die either. | DOCTOR DOOM|Robert Downey Jr. |
| 12 | 4 | MCU | wan | DOOM speaks, raising one armoured hand in the CASTLE | He tells the heroes they're living stolen lives, and they have to give them back. |  |
| 13 | 3 | WS | wan | a row of SENTINELs rises out of the ground on the BATTLEFIELD, eyes igniting | Then he wakes the Sentinels, giant robots built to hunt mutants. | SENTINELS |
| 14 | 3 | MS | wan | CYCLOPS fires a huge red optic blast in the MANSION_RUINS | Which is how the X-Men get dragged in. | CYCLOPS|X-Men |
| 15 | 3 | MS | wan | SAM blocks a red optic blast from CYCLOPS with his round shield on the BATTLEFIELD | And yes, Captain America and Cyclops fight first. |  |
| 16 | 3 | MS | wan | DOOM stops THOR's axe in mid-air with one hand, golden lightning splashing off | Even Thor can't touch him. | THOR |
| 17 | 3 | MS | wan | THOR speaks to a crowd of heroes in the PORTALS plaza | So Thor asks every team to put their differences aside. |  |
| 18 | 3 | WS | wan | heroes step out of glowing blue smoke portals one by one in the PORTALS plaza | Avengers, X-Men and the Fantastic Four, on one side. |  |
| 19 | 2 | CARD | card | DECEMBER 18 | Doomsday, December eighteenth. |  |
| 20 | 3 | CU | hero | DOOM looks down, green light on the iron mask | Comment which team you think wins. |  |
