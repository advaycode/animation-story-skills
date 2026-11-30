---
name: shorts-variant-v6-comic-hottake
description: Make a vertical Short in the "2D motion comic (ink, halftone, panels)" look told as a "Hot take ('What if the villain is right?')". Rendered fully locally (Wan 2.2 on the 5060 Ti, Kokoro voice). Proven on the Doomsday v2 Short V06 "What if Doctor Doom is right?". Use when the user asks for this variant/look/structure by name, or picks V06 as the style to continue a series in.
---

# 2D motion comic (ink, halftone, panels) × Hot take ('What if the villain is right?')

**This variant is one of seven** in the Doomsday v2 test series, made so the user can compare looks and structures.
Use it with the shared rules in the `shorts-hooks-and-story` skill (hook rules, name tags, theory flags).
The approved baseline look is `shorts-style-blocky-toy`.

- **Proven Short:** `V06`. The film is `C:\AI\doomsday-gpu-job-v2\out\V06\`; a small copy is in `watch\V06.mp4` once rendered.
- **Script:** `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, the episode with `id="V06"`.
- **Test start frames:** `references/`.

## The story structure

Proven by: gabezyro (12.5k likes) 'Dr. Doom is 100% in the right'; contrarian takes drive comments.

1. 0-3 s: the claim, stated as fact-shaped opinion ('<Villain> might be the only one trying to save...')
2. the problem, explained plainly (2-3 shots)
3. the heroes' plan vs the villain's plan (1 shot each)
4. the evidence: comics precedent, the next movie's title, their own line (3-4 shots, a card for the punch)
5. the counter-evidence: what makes them a villain anyway (2 shots)
6. end: 'So: villain, or <reframe>? Comment.'

**Hook title on screen** (from frame 0 for 3 s): `WHAT IF DOOM IS RIGHT?`. Write a new one per Short, ≤ 6 words, in different words from the spoken hook.

## The look (exact, from `authoring/looks.py` id `L6_comic`)

- **Figure words** (go in front of every character identity): "a comic book character drawn with bold black ink outlines,"
- **Still style:** "comic book panel illustration, bold black ink outlines, flat colours, halftone dot shading, dramatic comic composition, Jack Kirby energy, vertical composition"
- **Hero shot extra:** "splash page, highly detailed inking, dramatic foreshortening"
- **Mood words:**
  - **day:** bright primary colours
  - **night:** deep blue and purple night colours
  - **dark:** green and black palette, crackling green energy
  - **epic:** explosive energy bursts, Kirby crackle
  - **memory:** faded yellowed paper colours
- **Clip tail:** "Motion comic, subtle animated comic panel, gentle movement."
- **Extra negative:** "3d render, cgi, photorealistic, low poly, plastic, smooth gradients". It is added to the shared negative in looks.py.
- **Stitch post filter:** `comic` (job/look_fx.py).
- **Captions:** `{"mode": "box", "color": [0, 0, 0], "hi": [0, 0, 0], "stroke": [0, 0, 0], "upper": true, "y": 0.8, "size": 64}`.
- **Name tag colours:** `{'bg': (255, 230, 0), 'fg': (0, 0, 0)}`. **Hook box and cards:** `{'bg': (255, 230, 0), 'fg': (0, 0, 0)}`.
- **Voice:** Kokoro `bm_lewis` at speed 1.0. Doom's own lines (prefix `[DOOM]`) use bm_george at 0.9.
- **Cut grid:** 90 BPM = 16 frames a beat at 24 fps.
- **Models:**
  - Start frames: Wan 2.2 TI2V 5B, 704x1280, 20 steps, cfg 5, shift 8, uni_pc.
  - Clips: Wan 2.2 i2v 14B fp8 + lightx2v 4-step LoRAs, 576x1024, 16 fps, 4 steps split 2/2, cfg 1, shift 5.

## Make a new Short with this variant

1. Research the facts first. Mark each one CONFIRMED or THEORY.
2. Write the episode in `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, or in a copy of it for a new topic:
   - Add `look="L6_comic"`, `structure="hot take"` and a new `hook_title`.
   - Write the shots `S(beats, size, src, does, vo, cam, tag, sfx, music, mood)`, following the beat template above.
   - Add any new characters to CAST as (identity, pointer) and any new places to SETS. Identities are look-neutral.
3. Build: `python authoring\build_v2.py <ID>`. It must report 140-200 words and no WARN lines.
4. Look first (cheap): `python job\run_job.py stills --ep <ID>`. Check the start frames, and re-seed or rewrite any that are off.
5. Render: `python job\supervisor.py --eps <ID>`. Watch it with `python job\progress.py` in a terminal tab. Keep the GPU limits and the heat guard on.
6. Output: `out\<ID>\<ID>_<slug>.mp4` (1080x1920) and `watch\<ID>.mp4` (720p).

## The proven script (V06, 57 s, 13 clips, 140 words)

| # | beats | size | src | what we see | narration | tag |
|---|---|---|---|---|---|---|
| 1 | 3 | MCU | hero | DOOM stands on a balcony of the CASTLE_EXT, cloak blowing, looking at a cracked sky | Doctor Doom might be the only one actually trying to save the multiverse. | DOCTOR DOOM |
| 2 | 3 | EWS | wan | two Earths in SPACE grind together and crack | Here's the problem: universes are crashing into each other. |  |
| 3 | 3 | MS | wan | CLEA warns STRANGE, pointing at a torn glowing sky over the NYC | Doctor Strange was warned about it. It's called an incursion. | DOCTOR STRANGE + CLEA |
| 4 | 2 | WS | wan | both Earths explode in white light in SPACE | Every crash wipes out two worlds. |  |
| 5 | 3 | WS | wan | the heroes argue loudly with each other in the PORTALS plaza | The heroes' plan? They're still fighting each other. |  |
| 6 | 3 | MS | wan | DOOM studies a glowing map of many worlds in the CASTLE | Doom's plan? Take control, so it never happens again. |  |
| 7 | 2 | CARD | card | HE'S DONE IT BEFORE. | And in the comics, it works. |  |
| 8 | 4 | WS | wan | DOOM floats above a patchwork planet stitched from many worlds | When the multiverse died, Doom stitched the pieces into one world, and ruled it like a god. | SECRET WARS · 2015 comic |
| 9 | 3 | CARD | card | NEXT MOVIE: SECRET WARS | Marvel's very next Avengers movie? It's called Secret Wars. |  |
| 10 | 3 | MCU | wan | DOOM speaks, pointing at the heroes in the CASTLE | He says the heroes are living stolen lives. |  |
| 11 | 3 | MS | wan | STEVE dances with PEGGY in the DANCE_1940s room | Steve took a life in the past that wasn't his. | STEVE ROGERS |
| 12 | 3 | MS | wan | LOKI on his throne at the END_OF_TIME bends the glowing timelines | Loki rewrote time itself. | LOKI |
| 13 | 2 | CARD | card | TO DOOM, THAT'S THEFT. | To Doom, that's theft. |  |
| 14 | 3 | WS | wan | SENTINELs stomp through the MANSION_RUINS | But he's also waking robots built to hunt mutants... |  |
| 15 | 3 | MS | wan | DOOM holds out his hand to FRANKLIN, who looks up frightened | ...and going after a four-year-old's powers. | FRANKLIN RICHARDS |
| 16 | 3 | CU | hero | DOOM's mask, half in green light, half in shadow | So: villain, or the only adult in the room? Comment. |  |
