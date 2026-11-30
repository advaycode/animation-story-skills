---
name: shorts-variant-v5-anime-rollcall
description: Make a vertical Short in the "2D anime (cel-shaded)" look told as a "Roll-call character guide". Rendered fully locally (Wan 2.2 on the 5060 Ti, Kokoro voice). Proven on the Doomsday v2 Short V05 "Stopped after Endgame? Every team in Doomsday". Use when the user asks for this variant/look/structure by name, or picks V05 as the style to continue a series in.
---

# 2D anime (cel-shaded) × Roll-call character guide

**This variant is one of seven** in the Doomsday v2 test series, made so the user can compare looks and structures.
Use it with the shared rules in the `shorts-hooks-and-story` skill (hook rules, name tags, theory flags).
The approved baseline look is `shorts-style-blocky-toy`.

- **Proven Short:** `V05`. The film is `C:\AI\doomsday-gpu-job-v2\out\V05\`; a small copy is in `watch\V05.mp4` once rendered.
- **Script:** `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, the episode with `id="V05"`.
- **Test start frames:** `references/`.

## The story structure

Proven by: vivicosmic (194k likes): 'Stopped watching Marvel after Endgame? Here's everything you need to know'.

1. 0-3 s: self-ID hook ('Stopped watching after <last thing they saw>?') over the whole cast lineup
2. the villain first, with a name tag
3. team by team: a card ('TEAM 2: THE NEW AVENGERS'), then one shot per member: name tag plus one power or one fact
4. close: everyone together, 'N teams, one villain.', then 'Save this before <date>.'

**Hook title on screen** (from frame 0 for 3 s): `STOPPED AFTER ENDGAME?`. Write a new one per Short, ≤ 6 words, in different words from the spoken hook.

## The look (exact, from `authoring/looks.py` id `L5_anime`)

- **Figure words** (go in front of every character identity): "an anime character drawn in clean cel-shaded 2D style,"
- **Still style:** "2D anime key visual, cel-shaded, clean bold line art, flat colours with crisp hard shadows, detailed painted anime background, dynamic composition, studio anime quality, vertical composition"
- **Hero shot extra:** "hero shot, detailed anime illustration, glowing eyes, dramatic lighting"
- **Mood words:**
  - **day:** bright blue sky, vivid colours
  - **night:** night city, neon glow, deep blue shadows
  - **dark:** dark green and black palette, glowing green magic, dramatic shadows
  - **epic:** speed lines, glowing energy, dramatic sky
  - **memory:** soft pastel watercolour flashback
- **Clip tail:** "2D anime animation, cel-shaded, smooth limited animation."
- **Extra negative:** "3d render, cgi, photorealistic, low poly, plastic". It is added to the shared negative in looks.py.
- **Stitch post filter:** `anime` (job/look_fx.py).
- **Captions:** `{"mode": "pop", "color": [255, 255, 255], "hi": [255, 255, 255], "stroke": [220, 30, 120], "upper": true, "y": 0.74, "size": 96}`.
- **Name tag colours:** `{'bg': (220, 30, 120), 'fg': (255, 255, 255)}`. **Hook box and cards:** `{'bg': (255, 255, 255), 'fg': (220, 30, 120)}`.
- **Voice:** Kokoro `af_heart` at speed 1.05. Doom's own lines (prefix `[DOOM]`) use bm_george at 0.9.
- **Cut grid:** 96 BPM = 15 frames a beat at 24 fps.
- **Models:**
  - Start frames: Wan 2.2 TI2V 5B, 704x1280, 20 steps, cfg 5, shift 8, uni_pc.
  - Clips: Wan 2.2 i2v 14B fp8 + lightx2v 4-step LoRAs, 576x1024, 16 fps, 4 steps split 2/2, cfg 1, shift 5.

## Make a new Short with this variant

1. Research the facts first. Mark each one CONFIRMED or THEORY.
2. Write the episode in `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, or in a copy of it for a new topic:
   - Add `look="L5_anime"`, `structure="roll-call guide"` and a new `hook_title`.
   - Write the shots `S(beats, size, src, does, vo, cam, tag, sfx, music, mood)`, following the beat template above.
   - Add any new characters to CAST as (identity, pointer) and any new places to SETS. Identities are look-neutral.
3. Build: `python authoring\build_v2.py <ID>`. It must report 140-200 words and no WARN lines.
4. Look first (cheap): `python job\run_job.py stills --ep <ID>`. Check the start frames, and re-seed or rewrite any that are off.
5. Render: `python job\supervisor.py --eps <ID>`. Watch it with `python job\progress.py` in a terminal tab. Keep the GPU limits and the heat guard on.
6. Output: `out\<ID>\<ID>_<slug>.mp4` (1080x1920) and `watch\<ID>.mp4` (720p).

## The proven script (V05, 55 s, 15 clips, 126 words)

| # | beats | size | src | what we see | narration | tag |
|---|---|---|---|---|---|---|
| 1 | 3 | WS | wan | a huge lineup of heroes stands facing DOOM across the BATTLEFIELD, wind blowing capes | Stopped watching Marvel after Endgame? Here's every team in Doomsday. |  |
| 2 | 3 | MCU | hero | DOOM in the CASTLE, green magic in one hand | The villain: Doctor Doom, a king, a genius and a sorcerer. | DOCTOR DOOM|Robert Downey Jr. |
| 3 | 2 | CARD | card | TEAM 1: THE AVENGERS | Team one: the Avengers. |  |
| 4 | 3 | MS | wan | SAM lands and raises his shield in the NYC | Sam Wilson is Captain America now. | CAPTAIN AMERICA|Sam Wilson |
| 5 | 3 | MS | wan | THOR walks hand in hand with LOVE, golden sparks around his free hand | Thor is back, now a dad to a girl named Love. | THOR + LOVE |
| 6 | 3 | MS | wan | STEVE stands in a doorway of the HOME, older and bearded | And the original Steve Rogers is back too. | STEVE ROGERS |
| 7 | 2 | CARD | card | TEAM 2: THE NEW AVENGERS | Team two: the New Avengers. |  |
| 8 | 4 | WS | wan | YELENA, BUCKY, RED_GUARDIAN, WALKER, GHOST and BOB stand together on a rooftop of the NYC | Former spies and screw-ups from Thunderbolts, now officially Avengers. | NEW AVENGERS|Yelena, Bucky, Bob... |
| 9 | 2 | CARD | card | TEAM 3: THE FANTASTIC FOUR | Team three: the Fantastic Four. |  |
| 10 | 3 | MS | wan | REED stretches his arm across the room in the RETRO_CITY | Reed stretches. | MR. FANTASTIC |
| 11 | 2 | MS | wan | SUE fades invisible behind a shimmering force field | Sue turns invisible. | INVISIBLE WOMAN |
| 12 | 2 | MS | wan | JOHNNY bursts into flames and flies upward | Johnny bursts into flames. | HUMAN TORCH |
| 13 | 2 | MS | wan | BEN cracks his rocky knuckles and grins | Ben is made of rock. | THE THING |
| 14 | 3 | MS | wan | FRANKLIN sits on the floor of the RETRO_CITY home, toys floating around him | They come from another universe, with their son Franklin. | FRANKLIN |
| 15 | 2 | CARD | card | TEAM 4: THE X-MEN | Team four: the X-Men. |  |
| 16 | 3 | WS | wan | CHARLES, MAGNETO and CYCLOPS together in the MANSION_RUINS | The original movie cast is back. | PROFESSOR X · MAGNETO · CYCLOPS |
| 17 | 3 | MS | wan | NIGHTCRAWLER teleports in a puff of blue smoke beside MYSTIQUE, BEAST and GAMBIT | Nightcrawler, Mystique, Beast and Gambit too. |  |
| 18 | 3 | MS | wan | LOKI on his throne at the END_OF_TIME holding glowing timelines | And Loki is holding every timeline together. | LOKI |
| 19 | 3 | WS | wan | all four teams step through blue smoke portals together in the PORTALS plaza | Four teams, one villain. |  |
| 20 | 3 | CARD | card | SAVE THIS FOR DEC 18 | Save this before December eighteenth. |  |
