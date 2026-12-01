---
name: shorts-variant-v7-pixel-speedrun
description: Make a vertical Short in the "Pixel art (retro game)" look told as a "Comedy speed-run ('all the homework in N seconds')". Rendered fully locally (Wan 2.2 on the 5060 Ti, Kokoro voice). Proven on the Doomsday v2 Short V07 "All your Doomsday homework in 75 seconds". Use when the user asks for this variant/look/structure by name, or picks V07 as the style to continue a series in.
---

# Pixel art (retro game) × Comedy speed-run ('all the homework in N seconds')

**This variant is one of seven** in the Doomsday v2 test series, made so the user can compare looks and structures.
Use it with the shared rules in the `shorts-hooks-and-story` skill (hook rules, name tags, theory flags).
The approved baseline look is `shorts-style-blocky-toy`.

- **Proven Short:** `V07`. The film is `C:\AI\doomsday-gpu-job-v2\out\V07\`; a small copy is in `watch\V07.mp4` once rendered.
- **Script:** `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, the episode with `id="V07"`.
- **Test start frames:** `references/`.

## The story structure

Proven by: d0wen (2.1M likes) 'eight movies in two minutes, lock in' + couchcanonyt fact-then-punch (1.2 s shots).

1. 0-3 s: 'X has like N movies of homework. Lock in.'
2. per movie or show: one fact plus a deadpan tag of 1-4 words ('Romantic.' 'Normal Tuesday.' 'Cool cool cool.')
3. callbacks: plant a fact ('Remember that word.'), pay it off later
4. end: 'Put it together:' plus a 3-part summary, then 'That's <X>. You're welcome.'

**Hook title on screen** (from frame 0 for 3 s): `ALL THE HOMEWORK. 75 SECONDS.`. Write a new one per Short, ≤ 6 words, in different words from the spoken hook.

## The look (exact, from `authoring/looks.py` id `L7_pixel`)

- **Figure words** (go in front of every character identity): "a 16-bit pixel art sprite character,"
- **Still style:** "16-bit pixel art scene, retro video game style, crisp pixels, limited colour palette, detailed pixel background, vertical composition"
- **Hero shot extra:** "detailed pixel art boss sprite, big and imposing"
- **Mood words:**
  - **day:** bright sunny palette
  - **night:** night palette, glowing windows
  - **dark:** dark green and black palette, glowing green pixels
  - **epic:** explosions, pixel lightning
  - **memory:** sepia palette
- **Clip tail:** "Pixel art game animation, simple sprite motion."
- **Extra negative:** "3d render, cgi, photorealistic, smooth gradients, blurry, HUD, user interface, score counter, game text". It is added to the shared negative in looks.py.
- **Stitch post filter:** `pixel` (job/look_fx.py).
- **Captions:** `{"mode": "pop", "color": [120, 255, 120], "hi": [120, 255, 120], "stroke": [0, 0, 0], "upper": true, "y": 0.74, "size": 88}`.
- **Name tag colours:** `{'bg': (0, 0, 0), 'fg': (120, 255, 120)}`. **Hook box and cards:** `{'bg': (0, 0, 0), 'fg': (255, 255, 255)}`.
- **Voice:** Kokoro `am_puck` at speed 1.08. Doom's own lines (prefix `[DOOM]`) use bm_george at 0.9.
- **Cut grid:** 96 BPM = 15 frames a beat at 24 fps.
- **Models:**
  - Start frames: Wan 2.2 TI2V 5B, 704x1280, 20 steps, cfg 5, shift 8, uni_pc.
  - Clips: Wan 2.2 i2v 14B fp8 + lightx2v 4-step LoRAs, 576x1024, 16 fps, 4 steps split 2/2, cfg 1, shift 5.

## Make a new Short with this variant

1. Research the facts first. Mark each one CONFIRMED or THEORY.
2. Write the episode in `C:\AI\doomsday-gpu-job-v2\authoring\spec_v2.py`, or in a copy of it for a new topic:
   - Add `look="L7_pixel"`, `structure="comedy speed-run"` and a new `hook_title`.
   - Write the shots `S(beats, size, src, does, vo, cam, tag, sfx, music, mood)`, following the beat template above.
   - Add any new characters to CAST as (identity, pointer) and any new places to SETS. Identities are look-neutral.
3. Build: `python authoring\build_v2.py <ID>`. It must report 140-200 words and no WARN lines.
4. Look first (cheap): `python job\run_job.py stills --ep <ID>`. Check the start frames, and re-seed or rewrite any that are off.
5. Render: `python job\supervisor.py --eps <ID>`. Watch it with `python job\progress.py` in a terminal tab. Keep the GPU limits and the heat guard on.
6. Output: `out\<ID>\<ID>_<slug>.mp4` (1080x1920) and `watch\<ID>.mp4` (720p).

## The proven script (V07, 61 s, 12 clips, 156 words)

| # | beats | size | src | what we see | narration | tag |
|---|---|---|---|---|---|---|
| 1 | 3 | MS | wan | a huge stack of glowing movie tapes towers over a tiny STEVE in the STUDIO | Doomsday has like fourteen movies of homework. Lock in. |  |
| 2 | 3 | MS | wan | STEVE slow-dances with PEGGY in the DANCE_1940s room, hearts floating | Endgame: Steve goes back in time to live with Peggy. Romantic. | STEVE ROGERS |
| 3 | 2 | MCU | plate | a crack of light splits the wall behind STEVE and PEGGY | Also, maybe, broke the universe. | THEORY |
| 4 | 3 | MS | wan | LOKI grabs a glowing blue cube and vanishes in a flash in the NYC | Loki steals the Tesseract, gets arrested by literal time cops. | LOKI |
| 5 | 4 | MS | wan | LOKI sits alone on a throne at the END_OF_TIME holding glowing green timelines | He ends up holding every timeline together. Forever. Alone. Normal Tuesday. |  |
| 6 | 3 | MS | wan | CLEA grabs STRANGE by the cape and points at a torn sky over the NYC | Doctor Strange learns universes can crash into each other. Remember that. | DOCTOR STRANGE |
| 7 | 3 | MS | wan | THOR carries LOVE on his shoulders, both laughing | Thor adopts a kid named Love. Wholesome. Hold that thought. | THOR + LOVE |
| 8 | 4 | WS | wan | YELENA, BUCKY and RED_GUARDIAN pose awkwardly as cameras flash in the NYC | A team of misfits saves New York and gets renamed the New Avengers. Nobody asked them. | NEW AVENGERS |
| 9 | 3 | MS | wan | REED, SUE, JOHNNY and BEN wave from a retro rocket in the RETRO_CITY | The Fantastic Four live in a whole other universe. | FANTASTIC FOUR |
| 10 | 3 | MS | wan | SUE holds baby FRANKLIN, whose eyes glow and toys float | They have a baby, Franklin. The baby can warp reality. Cool cool cool. | FRANKLIN |
| 11 | 3 | MS | wan | DOOM looms in the doorway beside FRANKLIN in the RETRO_CITY home | Then Doom shows up next to the baby. Not cool. | DOCTOR DOOM |
| 12 | 3 | WS | wan | CHARLES, MAGNETO and CYCLOPS walk out of smoke in the MANSION_RUINS | Oh, and the old X-Men from the 2000s movies are back. | X-MEN |
| 13 | 3 | CU | plate | close on DOOM's mask | Doom is played by Robert Downey Jr. Yes. Iron Man. | Robert Downey Jr. |
| 14 | 4 | WS | wan | two Earths crash in the CITY_SKY while DOOM reaches toward a glowing FRANKLIN | Put it together: universes crashing, a kid who can fix reality, and Doom wants him. |  |
| 15 | 3 | CARD | card | THAT'S DOOMSDAY. DEC 18. | That's Doomsday. You're welcome. |  |
