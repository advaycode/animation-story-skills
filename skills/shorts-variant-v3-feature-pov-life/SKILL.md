---
name: shorts-variant-v3-feature-pov-life
description: Make a vertical Short in the "Feature-film stylized 3D (rendered nicely)" look told as a "POV life story ('Life as X')". Rendered fully locally (Wan 2.2 on the 5060 Ti, Kokoro voice). Proven on the Doomsday v2 Short V03 "Life as Doctor Doom". Use when the user asks for this variant/look/structure by name, or picks V03 as the style to continue a series in.
---

# Feature-film stylized 3D (rendered nicely) × POV life story ('Life as X')

**This variant is one of seven** in the Doomsday v2 test series, made so the user can compare looks and structures.
Use it with the shared rules in the `shorts-hooks-and-story` skill (hook rules, name tags, theory flags).
The approved baseline look is `shorts-style-blocky-toy`.

- **Proven Short:** `V03`. The film is `C:\AI\doomsday-gpu-job-v2\out\V03\`; a small copy is in `watch\V03.mp4` once rendered.
- **Script:** `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, the episode with `id="V03"`.
- **Test start frames:** `references/`.

## The story structure

Proven by: pixelmovierecaps 'Life as Dr. Doom' (37k likes): second person, birth to now, one fact a line, dry jokes.

1. 0-4 s: 'You are <X>, and you're about to <the big present-day stake>.' (the hero frame, not a birth scene)
2. then: second person, chronological, one life fact per shot ('You're born in...', 'You lose...', 'You ignore him.')
3. a short punch line every 3-4 beats (2-4 words: 'You ignore him.' 'The machine explodes.')
4. midpoint: the name card (the moment they become who we know)
5. last third: where they are in the new movie, then 'Next: life as <next character>'

**Hook title on screen** (from frame 0 for 3 s): `LIFE AS DOCTOR DOOM`. Write a new one per Short, ≤ 6 words, in different words from the spoken hook.

## The look (exact, from `authoring/looks.py` id `L3_feature`)

- **Figure words** (go in front of every character identity): "a stylized 3D animated feature film character with expressive cartoon proportions,"
- **Still style:** "high-end stylized 3D animated feature film still, hand-sculpted expressive characters, soft subsurface skin, rich fabric and metal textures, cinematic lighting, shallow depth of field, vertical composition"
- **Hero shot extra:** "hero shot, intricate riveted iron and heavy cloth detail, god rays"
- **Mood words:**
  - **day:** warm sunlight, soft bounce light, vivid colour
  - **night:** moonlit blue night, warm candle and window light
  - **dark:** snowy night, deep green and charcoal, green magical glow, volumetric fog
  - **epic:** stormy sky, golden lightning, dramatic volumetric light
  - **memory:** warm golden storybook light, gentle vignette
- **Clip tail:** "Stylized 3D animated film, expressive acting, smooth cinematic motion."
- **Extra negative:** "low poly, blocky, flat shading, anime". It is added to the shared negative in looks.py.
- **Stitch post filter:** `film` (job/look_fx.py).
- **Captions:** `{"mode": "group", "color": [255, 255, 255], "hi": [140, 255, 150], "stroke": [0, 0, 0], "upper": false, "y": 0.74, "size": 80}`.
- **Name tag colours:** `{'bg': (20, 60, 36), 'fg': (255, 255, 255)}`. **Hook box and cards:** `{'bg': (0, 0, 0), 'fg': (140, 255, 150)}`.
- **Voice:** Kokoro `bm_george` at speed 0.97. Doom's own lines (prefix `[DOOM]`) use bm_george at 0.9.
- **Cut grid:** 80 BPM = 18 frames a beat at 24 fps.
- **Models:**
  - Start frames: Wan 2.2 TI2V 5B, 704x1280, 20 steps, cfg 5, shift 8, uni_pc.
  - Clips: Wan 2.2 i2v 14B fp8 + lightx2v 4-step LoRAs, 576x1024, 16 fps, 4 steps split 2/2, cfg 1, shift 5.

## Make a new Short with this variant

1. Research the facts first. Mark each one CONFIRMED or THEORY.
2. Write the episode in `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, or in a copy of it for a new topic:
   - Add `look="L3_feature"`, `structure="POV life story"` and a new `hook_title`.
   - Write the shots `S(beats, size, src, does, vo, cam, tag, sfx, music, mood)`, following the beat template above.
   - Add any new characters to CAST as (identity, pointer) and any new places to SETS. Identities are look-neutral.
3. Build: `python authoring\build_v2.py <ID>`. It must report 140-200 words and no WARN lines.
4. Look first (cheap): `python job\run_job.py stills --ep <ID>`. Check the start frames, and re-seed or rewrite any that are off.
5. Render: `python job\supervisor.py --eps <ID>`. Watch it with `python job\progress.py` in a terminal tab. Keep the GPU limits and the heat guard on.
6. Output: `out\<ID>\<ID>_<slug>.mp4` (1080x1920) and `watch\<ID>.mp4` (720p).

## The proven script (V03, 60 s, 14 clips, 146 words)

| # | beats | size | src | what we see | narration | tag |
|---|---|---|---|---|---|---|
| 1 | 3 | MCU | hero | DOOM sits on an iron throne in the CASTLE, green fire in braziers | You are Victor von Doom, and you're about to fight every hero in the multiverse. | DOCTOR DOOM|Robert Downey Jr. |
| 2 | 3 | WS | wan | VICTOR_KID walks through the snowy LATVERIA village holding his MOTHER's hand | You're born in Latveria, a tiny kingdom in the mountains. | LATVERIA |
| 3 | 2 | MS | wan | MOTHER makes green light dance above her palm while VICTOR_KID watches amazed | Your mother is a witch. |  |
| 4 | 3 | WS | plate | VICTOR_KID stands alone in the snow in the LATVERIA village, an empty doorway behind him | And you lose her when you're still a kid. |  |
| 5 | 3 | MS | wan | VICTOR_YOUNG reads a spellbook by candlelight surrounded by machine parts | So you teach yourself science and magic. |  |
| 6 | 4 | MS | wan | REED_YOUNG frowns at VICTOR_YOUNG's blueprint in the COLLEGE lab | At college, Reed Richards finds a mistake in your math. | REED RICHARDS|future Mr. Fantastic |
| 7 | 2 | CU | wan | VICTOR_YOUNG turns away coldly | You ignore him. |  |
| 8 | 2 | WS | wan | a copper machine in the COLLEGE lab overloads and explodes in a flash | The machine explodes. |  |
| 9 | 3 | CU | plate | VICTOR_YOUNG hides his face with his hands in the smoking lab, light behind him | It scars your face. You blame Reed. Forever. |  |
| 10 | 4 | MS | wan | in the MONASTERY forge, VICTOR_YOUNG lifts a glowing orange iron mask toward his face | You forge an iron mask, and put it on while it's still burning hot. |  |
| 11 | 3 | WS | wan | DOOM returns to the CASTLE_EXT as green banners unfurl and soldiers kneel | You go home and take the throne. |  |
| 12 | 2 | CARD | card | DOCTOR DOOM. | Doctor Doom. |  |
| 13 | 4 | MS | wan | DOOM kneels beside FRANKLIN in a quiet room of the RETRO_CITY, the boy's eyes glowing | Now Marvel brings you to the big screen. First stop: the Fantastic Four's son. | FRANKLIN RICHARDS |
| 14 | 3 | MCU | wan | FRANKLIN's small hands glow and the room bends like water | A boy who can rewrite reality. |  |
| 15 | 3 | EWS | wan | two Earths hang close in the CITY_SKY, cracking | Because the multiverse is dying. |  |
| 16 | 3 | WS | wan | DOOM raises his hand and SENTINELs rise on the BATTLEFIELD | And you plan to save it. Your way. |  |
| 17 | 3 | CU | hero | DOOM's eyes glow green behind the iron mask | The heroes call you a villain. You call it being the only one smart enough. |  |
| 18 | 3 | CARD | card | DOOMSDAY · DEC 18 | Next: life as Franklin Richards. |  |
