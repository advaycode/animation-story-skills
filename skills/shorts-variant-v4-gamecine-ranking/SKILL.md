---
name: shorts-variant-v4-gamecine-ranking
description: Make a vertical Short in the "Game-cinematic 3D (trailer quality, versus energy)" look told as a "Ranking / versus, 5 to 1". Rendered fully locally (Wan 2.2 on the 5060 Ti, Kokoro voice). Proven on the Doomsday v2 Short V04 "Who can actually beat Doctor Doom?". Use when the user asks for this variant/look/structure by name, or picks V04 as the style to continue a series in.
---

# Game-cinematic 3D (trailer quality, versus energy) × Ranking / versus, 5 to 1

**This variant is one of seven** in the Doomsday v2 test series, made so the user can compare looks and structures.
Use it with the shared rules in the `shorts-hooks-and-story` skill (hook rules, name tags, theory flags).
The approved baseline look is `shorts-style-blocky-toy`.

- **Proven Short:** `V04`. The film is `C:\AI\doomsday-gpu-job-v2\out\V04\`; a small copy is in `watch\V04.mp4` once rendered.
- **Script:** `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, the episode with `id="V04"`.
- **Test start frames:** `references/`.

## The story structure

Proven by: goyart.studio versus reels (117k-788k likes) + countdown lists; built for comment arguments.

1. 0-3 s: the most powerful clip of the villain, then 'So who can actually beat <X>? Number one will surprise you.' (opens the loop)
2. #5 to #2: a card ('#4 THE X-MEN'), the contender's best power (1 shot), why the villain still wins (1 shot)
3. #1: the twist pick that recasts the whole fight (closes the loop)
4. end: the one-line thesis, then 'Comment your number one.'

**Hook title on screen** (from frame 0 for 3 s): `WHO CAN BEAT DOOM?`. Write a new one per Short, ≤ 6 words, in different words from the spoken hook.

## The look (exact, from `authoring/looks.py` id `L4_gamecine`)

- **Figure words** (go in front of every character identity): "a heroic stylized CG game character,"
- **Still style:** "epic AAA game cinematic trailer still, Unreal Engine 5 render, stylized realism, detailed armour and cloth, dramatic rim light, volumetric smoke and sparks, high contrast, anamorphic lens flare, vertical composition"
- **Hero shot extra:** "hero shot, extreme detail, low angle, god rays"
- **Mood words:**
  - **day:** harsh daylight, dust in the air
  - **night:** night, cold blue key light, orange fires
  - **dark:** dark green and steel palette, emerald energy glow, heavy shadows
  - **epic:** storm clouds, golden lightning, debris in the air, slow-motion feel
  - **memory:** desaturated flashback grade
- **Clip tail:** "AAA game cinematic, powerful dynamic action, debris and sparks, smooth motion."
- **Extra negative:** "cartoon, toy, low poly, anime, flat colours". It is added to the shared negative in looks.py.
- **Stitch post filter:** `film` (job/look_fx.py).
- **Captions:** `{"mode": "pop", "color": [255, 255, 255], "hi": [255, 60, 60], "stroke": [0, 0, 0], "upper": true, "y": 0.74, "size": 104}`.
- **Name tag colours:** `{'bg': (200, 20, 30), 'fg': (255, 255, 255)}`. **Hook box and cards:** `{'bg': (200, 20, 30), 'fg': (255, 255, 255)}`.
- **Voice:** Kokoro `am_onyx` at speed 1.0. Doom's own lines (prefix `[DOOM]`) use bm_george at 0.9.
- **Cut grid:** 96 BPM = 15 frames a beat at 24 fps.
- **Models:**
  - Start frames: Wan 2.2 TI2V 5B, 704x1280, 20 steps, cfg 5, shift 8, uni_pc.
  - Clips: Wan 2.2 i2v 14B fp8 + lightx2v 4-step LoRAs, 576x1024, 16 fps, 4 steps split 2/2, cfg 1, shift 5.

## Make a new Short with this variant

1. Research the facts first. Mark each one CONFIRMED or THEORY.
2. Write the episode in `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, or in a copy of it for a new topic:
   - Add `look="L4_gamecine"`, `structure="ranking 5 to 1"` and a new `hook_title`.
   - Write the shots `S(beats, size, src, does, vo, cam, tag, sfx, music, mood)`, following the beat template above.
   - Add any new characters to CAST as (identity, pointer) and any new places to SETS. Identities are look-neutral.
3. Build: `python authoring\build_v2.py <ID>`. It must report 140-200 words and no WARN lines.
4. Look first (cheap): `python job\run_job.py stills --ep <ID>`. Check the start frames, and re-seed or rewrite any that are off.
5. Render: `python job\supervisor.py --eps <ID>`. Watch it with `python job\progress.py` in a terminal tab. Keep the GPU limits and the heat guard on.
6. Output: `out\<ID>\<ID>_<slug>.mp4` (1080x1920) and `watch\<ID>.mp4` (720p).

## The proven script (V04, 56 s, 12 clips, 135 words)

| # | beats | size | src | what we see | narration | tag |
|---|---|---|---|---|---|---|
| 1 | 3 | MS | hero | DOOM catches THOR's axe with one hand, golden lightning exploding around them on the BATTLEFIELD | Doctor Doom stopped Thor's axe like it was nothing. | DOCTOR DOOM|Robert Downey Jr. |
| 2 | 3 | CU | wan | DOOM turns his masked head toward camera in the CASTLE | So who can actually beat him? Number one will surprise you. |  |
| 3 | 2 | CARD | card | #5 SAM WILSON | Number five: Sam Wilson. |  |
| 4 | 3 | MS | wan | SAM flies in with his wings spread and throws his shield on the BATTLEFIELD | The new Captain America. A great leader with zero powers. | CAPTAIN AMERICA |
| 5 | 2 | MS | wan | the shield bounces harmlessly off DOOM's green force field | Doom wins that one. |  |
| 6 | 2 | CARD | card | #4 THE X-MEN | Number four: the X-Men. |  |
| 7 | 3 | MS | wan | CYCLOPS fires a massive red optic blast across the MANSION_RUINS | Cyclops can level a building. | CYCLOPS|X-Men |
| 8 | 3 | WS | wan | giant SENTINELs stomp through the smoke of the MANSION_RUINS | But Doom just woke up the Sentinels, robots made to hunt mutants. | SENTINELS |
| 9 | 2 | CARD | card | #3 THOR | Number three: Thor. |  |
| 10 | 3 | MS | wan | THOR rises into the air wrapped in golden lightning on the BATTLEFIELD | Brand new golden lightning. Fans think it's Odin's power. | THEORY |
| 11 | 2 | MS | wan | DOOM stops the crackling axe with one hand | And the trailer still shows Doom stopping it. |  |
| 12 | 2 | CARD | card | #2 REED RICHARDS | Number two: Reed Richards. |  |
| 13 | 3 | MS | wan | REED stretches his arm across a glowing control panel in the RETRO_CITY | The smartest man alive, and Doom's oldest rival. | MR. FANTASTIC|Reed Richards |
| 14 | 3 | MS | plate | REED and DOOM face each other across a table in the CASTLE | Every Doom story ends up as Reed versus Victor. |  |
| 15 | 2 | CARD | card | #1 FRANKLIN RICHARDS | Number one: Franklin Richards. |  |
| 16 | 3 | MS | wan | FRANKLIN stands small in a vast glowing room, reality bending around his raised hands | A four-year-old who can rewrite reality. | FRANKLIN|Reed and Sue's son |
| 17 | 3 | MS | wan | DOOM kneels beside FRANKLIN, offering his armoured hand | That's why Doom went to him first. |  |
| 18 | 3 | CU | hero | DOOM's glowing eyes behind the mask, green light | He doesn't need to beat the heroes. He needs the kid. Comment your number one. |  |
