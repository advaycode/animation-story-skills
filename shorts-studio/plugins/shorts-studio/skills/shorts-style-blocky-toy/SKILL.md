---
name: shorts-style-blocky-toy
description: The "blocky toy 3D" animation look that was proven on the Doomsday A01-A07 render (cube-head toy characters, low-poly toy town, Wan 2.2 local render on a 5060 Ti). Use when a short should be rendered in that look, when asked for "the polygon / blocky / toy style", or as the baseline to compare a new look against. Look only - it carries no story rules; pair it with a story skill (shorts-hooks-and-story, or a shorts-variant-* skill).
---

# Blocky toy 3D: the baseline look

The user approved this look on 2026-11-29 ("the animation style and rendering came out really good") and asked for it
to be kept as the fixed reference before any tweaks. Do not edit the numbers below to "improve" them: make a new
style skill instead, and keep this one as the control.

The user rejected the stories it was used with (invented townsfolk narrators, slow fable hooks).
So use the look, but not the A01 story pattern.

See `references/A01_storyboard_sheet.jpg` (all 38 shots) and the four sample start frames in `references/`.

## Prompts (verbatim, from `references/style_lock.json`)

Each start frame (still) prompt is built as `"<Frame words>: <full character description>. <set> <LOOK[look]>"`.

| look   | text |
|--------|------|
| day    | stylized low-poly 3D toy-town render, blocky toy characters with cube heads and simple painted faces, smooth matte plastic, soft warm global illumination, pastel colours, shallow depth of field, clean vertical composition |
| night  | stylized low-poly 3D toy-town render at night, blocky toy characters with cube heads and simple painted faces, matte plastic, cool blue moonlight and warm window glow, soft shadows, shallow depth of field, vertical composition |
| dark   | stylized 3D render, dark winter night, snow, deep green and charcoal palette, strong green rim light and volumetric green glow, high contrast, cinematic, shallow depth of field, vertical composition |
| memory | stylized low-poly 3D toy render, warm golden memory light, soft focus, gentle vignette, blocky toy characters with simple painted faces, vertical composition |
| hero (added for villain reveals) | detailed stylized 3D character render, game-cinematic quality, heavy cloth and riveted metal, dramatic rim lighting, volumetric light, vertical composition |

- **Character descriptions:** each starts with "a blocky toy <man/woman/boy> with a cube head, <hair block>, <one outfit colour>, <one prop>". Keep the description identical in every shot. Iconic costume colours with no logos or emblems keep the characters recognisable.
- **Clip prompt:** `"<Action, using a short pointer such as 'the man in red-and-gold armour'>. <one clause of background motion>. Static camera. <CLIP_TAIL[look]>"`, under 100 words.
- **CLIP_TAIL:**
  - day: "Low-poly toy-town 3D animation, soft light, smooth motion."
  - night: "... at night, soft moonlight, smooth motion."
  - dark: "Stylized 3D animation, snowy night, green glow, cinematic, smooth motion."
- **Negative (clips):** photorealistic, realistic human skin, pores, realistic human face, uncanny, deformed, extra limbs, extra fingers, bad anatomy, blurry, low quality, jpeg artifacts, watermark, logo, emblem, text, letters, subtitles, flickering, morphing, melting, camera movement, zoom, pan
- **Negative (stills):** the same list without "camera movement, zoom, pan", plus "collage, border, frame, split screen".

## Render settings (local, ComfyUI portable at C:\AI\ComfyUI_windows_portable)

- **Start frames:** Wan 2.2 TI2V 5B fp16, 704x1280, 20 steps, cfg 5, shift 8, uni_pc/simple, one seed per shot derived from (episode, shot). About 20 s each.
- **Clips:** Wan 2.2 i2v 14B fp8 high+low with the lightx2v 4-step LoRAs, 576x1024, 16 fps, 4 steps split 2/2, cfg 1, shift 5, euler/simple. Length must satisfy (n-1)%4==0 and be at most 81. About 3-4 min per 77-frame clip at 150 W.
- **Takes:** two takes for CU/MCU/ECU shots, one for the rest. The first 0.25 s of every clip is thrown away (the model is still settling).
- **Stitch:** done by `scripts/stitch_reference.py`, the copy of the job's stitch.py.
  - Each picture goes on a 1.2x overscan canvas, then the camera op is applied: push/pull at s/m/f speeds, roll, or static.
  - Clips go from 16 to 24 fps with ffmpeg minterpolate (mci/aobmc), and the film is output at 1080x1920.
  - Grade: day/night are left untouched; "dark" gets contrast plus a little more green; "memory" is warm with a vignette.
  - Captions: Montserrat Black, one word at a time, yellow #FFD93B with a black outline, lower third.
  - Cards: white all-caps text on black. A 2-frame white flash on SNAP/BOOM.
  - Music: a numpy synth score. Loudness: loudnorm to -14 LUFS.
- **Voice:** Kokoro-82M (kokoro-onnx, CPU), narrator bm_george at speed 0.95, second voice am_adam. Card lines are 6% slower.
- **Timing:** 80 BPM, 1 beat = 18 frames at 24 fps. Shots are 2-5 beats, extended automatically so the line fits at 3.2 words/s.

## Where the working code lives

- The whole runnable job is `C:\AI\doomsday-gpu-job-v1`: run_job.py, supervisor.py, progress.py, the heat guard, and the GPU power cap from gpu_limits.ps1.
- `scripts/build_reference.py` is the authoring build that turns spec.py into frame-exact film JSON. It holds the STYLE_A, HERO_A, CLIP_TAIL and NEG_A constants above.
- To render a new short in this look: write its spec with style "A", run `authoring/build.py`, then `job/supervisor.py --eps <ID>`.

## Known weaknesses (fix in a new style skill, not here)

- Start frames come from text, so a character drifts a little between shots (hair blocks, outfit shades). Fixes: a character sheet with IP-Adapter, or a fixed reference image fed to i2v.
- The camera is mostly a static or zoom move from the stitch, not a real camera move.
- "Straight polygons": the user wants a higher-finish look next. See the shorts-variant-* skills.
- Hero shots switch to a detailed render, which is a visible style jump. It worked for one reveal; don't overuse it.
