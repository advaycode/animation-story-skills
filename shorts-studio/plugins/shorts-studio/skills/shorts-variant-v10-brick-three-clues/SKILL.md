---
name: shorts-variant-v10-brick-three-clues
description: Make a vertical Short in the "LEGO stop-motion (brickfilm, shot on twos)" look told as a "Mystery in three clues". Rendered fully locally (Wan 2.2 on the 5060 Ti, Kokoro voice). Proven on the Doomsday v2 Short V10 "Why Captain America fights Cyclops". Use when the user asks for this variant/look/structure by name, or picks V10 as the style to continue a series in.
---

# LEGO stop-motion (brickfilm, shot on twos) × Mystery in three clues

**This variant is one of seven** in the Doomsday v2 test series, made so the user can compare looks and structures.
Use it with the shared rules in the `shorts-hooks-and-story` skill (hook rules, name tags, theory flags).
The approved baseline look is `shorts-style-blocky-toy`.

- **Proven Short:** `V10`. The film is `C:\AI\doomsday-gpu-job-v2\out\V10\`; a small copy is in `watch\V10.mp4` once rendered.
- **Script:** `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, the episode with `id="V10"`.
- **Test start frames:** `references/`.

## The story structure

Proven by: not from a studied reel: written for V10 (the partner's V08) with the ten rules of shorts-hooks-and-story (hidden-detail and versus hooks).

1. 0-5 s: a true, strange picture from the trailer, then the question it raises ('So who's the bad guy?')
2. 'Here are three clues.' Each clue is one confirmed fact, then one line of what it means
3. after clue two: 'Now put those together', one quiet shot, then the theory, said as a theory and stamped THEORY
4. clue three turns the question round (the real threat), with a confirmed line for it
5. last 8 s: the answer to the opening question, the date, then a question that invites sides ('Comment your team')

**Hook title on screen** (from frame 0 for 3 s): `WHY CAP FIGHTS CYCLOPS`. Write a new one per Short, ≤ 6 words, in different words from the spoken hook.

## The look (exact, from `authoring/looks.py` id `L8_brick`)

- **Figure words** (go in front of every character identity): "a LEGO minifigure,"
- **Still style:** "real LEGO toys, a set built from LEGO bricks with visible studs on a studded baseplate, glossy plastic, shallow depth of field, stop-motion brickfilm frame, vertical composition"
- **Hero shot extra:** "hero macro shot, extreme close detail, tiny scratches and reflections on the plastic, dramatic rim light"
- **Mood words:**
  - **day:** bright soft daylight from a window, clean primary colours
  - **night:** night scene lit by small warm practical lights, deep blue shadows
  - **dark:** dark set, deep green and charcoal bricks, green glow from translucent green bricks, strong rim light
  - **epic:** dramatic backlight, orange glow from translucent orange bricks, loose bricks and studs in the air, high contrast
  - **memory:** warm golden light, soft focus, gentle vignette
- **Clip tail:** "Stop-motion brickfilm animation of genuine LEGO minifigures and bricks, small jerky frame-by-frame movements, stiff plastic, nothing bends."
- **Extra negative:** "smooth fluid motion, motion blur". It is added to the shared negative in looks.py.
- **Stitch post filter:** `brick` (job/look_fx.py).
- **Captions:** `{"mode": "group", "color": [255, 255, 255], "hi": [255, 213, 0], "stroke": [16, 24, 48], "upper": true, "y": 0.73, "size": 88}`.
- **Name tag colours:** `{'bg': (218, 41, 28), 'fg': (255, 255, 255)}`. **Hook box and cards:** `{'bg': (255, 213, 0), 'fg': (16, 16, 16)}`.
- **Voice:** Kokoro `af_bella` at speed 1.05. Doom's own lines (prefix `[DOOM]`) use bm_george at 0.9.
- **Cut grid:** 96 BPM = 15 frames a beat at 24 fps.
- **Models:**
  - Start frames: Wan 2.2 TI2V 5B, 704x1280, 20 steps, cfg 5, shift 8, uni_pc.
  - Clips: Wan 2.2 i2v 14B fp8 + lightx2v 4-step LoRAs, 576x1024, 16 fps, 4 steps split 2/2, cfg 1, shift 5.

## Make a new Short with this variant

1. Research the facts first. Mark each one CONFIRMED or THEORY.
2. Write the episode in `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, or in a copy of it for a new topic:
   - Add `look="L8_brick"`, `structure="three clues"` and a new `hook_title`.
   - Write the shots `S(beats, size, src, does, vo, cam, tag, sfx, music, mood)`, following the beat template above.
   - Add any new characters to CAST as (identity, pointer) and any new places to SETS. Identities are look-neutral.
3. Build: `python authoring\build_v2.py <ID>`. It must report 140-200 words and no WARN lines.
4. Look first (cheap): `python job\run_job.py stills --ep <ID>`. Check the start frames, and re-seed or rewrite any that are off.
5. Render: `python job\supervisor.py --eps <ID>`. Watch it with `python job\progress.py` in a terminal tab. Keep the GPU limits and the heat guard on.
6. Output: `out\<ID>\<ID>_<slug>.mp4` (1080x1920) and `watch\<ID>.mp4` (720p).

## The proven script (V10, 67 s, 14 clips, 166 words)

| # | beats | size | src | what we see | narration | tag |
|---|---|---|---|---|---|---|
| 1 | 4 | MS | wan | CYCLOPS fires a red beam from his visor and SAM blocks it with his shield on the BATTLEFIELD, sparks burst | In the Avengers: Doomsday trailer, Captain America fights Cyclops from the X-Men. | CAPTAIN AMERICA|Sam Wilson |
| 2 | 3 | MCU | wan | CYCLOPS lowers his hand from his glowing red visor on the BATTLEFIELD | Heroes against heroes. So who's the bad guy? | CYCLOPS|leader of the X-Men |
| 3 | 2 | CARD | card | THREE CLUES. | Here are three clues. |  |
| 4 | 3 | EWS | wan | people on the street stare up at the CITY_SKY as the second Earth grows bigger | Clue one: there's a second Earth in the sky. |  |
| 5 | 3 | WS | wan | two Earths in SPACE drift slowly toward each other | That's an incursion: two universes crashing into each other. |  |
| 6 | 3 | WS | wan | two Earths in SPACE touch and both burst apart into thousands of loose plastic bricks | When they touch, both worlds are destroyed. |  |
| 7 | 3 | WS | wan | CHARLES, MAGNETO and CYCLOPS stand side by side in the MANSION_RUINS | Clue two: these X-Men come from a different universe. | X-MEN|Professor X, Magneto, Cyclops |
| 8 | 2 | MS | wan | SAM and THOR stand side by side in the NYC | The Avengers come from this one. | AVENGERS|Captain America and Thor |
| 9 | 3 | CARD | card | TWO EARTHS. TWO TEAMS. | Now put those together: two Earths, two teams. |  |
| 10 | 3 | WS | wan | two Earths in SPACE side by side: one cracks and crumbles into loose plastic bricks while the other stays whole | The theory: destroy one Earth first, and the other one survives. | THEORY |
| 11 | 3 | MS | wan | SAM and CYCLOPS stand face to face on the BATTLEFIELD, a glowing Earth in the sky behind each of them | So each team is fighting to save its own world. | THEORY |
| 12 | 3 | CARD | card | NOBODY IS THE BAD GUY? | If that's right, neither team is the bad guy. |  |
| 13 | 3 | WS | wan | DOOM walks slowly down the stairs of the CASTLE | So who is? Clue three: Doctor Doom. | DOCTOR DOOM|the villain |
| 14 | 4 | CU | wan | DOOM points slowly at the camera in the CASTLE | He says the heroes live stolen lives, and must give them back. |  |
| 15 | 3 | MCU | wan | DOOM raises one hand in the CASTLE; behind him the SENTINEL opens its glowing eyes | And he's waking an army of giant robots. | SENTINELS|giant robots |
| 16 | 4 | MS | wan | THOR stands between SAM and CYCLOPS on the BATTLEFIELD, holding one open hand out to each of them | That's why Thor asks the teams to put their differences aside. | THOR|God of Thunder |
| 17 | 3 | CARD | card | THE REAL FIGHT IS DOOM. | Because the real fight isn't hero against hero. |  |
| 18 | 2 | CU | hero | DOOM's mask in green light, eyes glowing | It's everyone against Doom. |  |
| 19 | 2 | CARD | card | DECEMBER 18 | Avengers: Doomsday, December eighteenth. |  |
| 20 | 3 | MS | plate | SAM and CYCLOPS stand face to face on the BATTLEFIELD | Would you save your world, or theirs? Comment. |  |
