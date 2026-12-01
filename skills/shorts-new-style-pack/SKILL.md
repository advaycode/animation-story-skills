---
name: shorts-new-style-pack
description: How to build a new picture pack (kit) that copies a reference reel's animation style - analyse the reel, pick the engine (Blender, code, or image model + Wan), build the cast/sets/look, look-test until it matches, then plug it into the shared engine (voice, timing, music, finish, mix). Use when the user sends a new reference reel or asks for a new animation style or series look.
---

# Building a new style pack

A kit = **shared engine** (voice, timing, music, finish, mix, RUN scripts - never rebuilt) + **picture pack** (how frames are drawn - one per style). A new style costs only the picture pack, about a third of the first kit.

## 1. Analyse the reference (no guessing)
- Download (yt-dlp) into its own folder; contact sheet: `ffmpeg -i in.mp4 -vf "fps=1/1.5,scale=216:384,tile=8x4" sheet.jpg`.
- Style breakdown: reelmimic `analyze.py` (cuts, shot lengths, motion, BPM) -> report.json; transcript with faster-whisper; sound numbers with `audio_breakdown.py` (pace, pause, voice pitch, music floor).
- Write down: palette, materials, lighting, camera grammar, shot length, HUD/caption style, character construction, how faces/expressions work, what moves and on which frames (ones/twos).

## 2. Pick the engine (shorts-style-library has the full table)
| Reference was made with | Build the pack with | Match |
|---|---|---|
| 3D engine / toy / low-poly / soft toon | Blender scripts (like `blocky.py` + `stage.py`) | near exact |
| 2D vector, explainer + counters, pixel art, minimal metaphor | code: HTML/canvas or Python drawing per frame (lemo-opuscar styles, HyperFrames) | near exact |
| AI-illustrated stills + data cards | FLUX.2 klein / Z-Image stills + code overlays | close |
| anime, painterly, live action | image model start frames + Wan 2.2 i2v (ComfyUI) | good look, characters drift |

## 3. Build in this order, look-testing after each
1. **Look first, one hero frame.** Materials, light, fog, grade until a single still matches the reference side by side.
2. **One character**, then the character template (body, face system, accessories table) so new characters are data, not code.
3. **2-3 sets** that cover most stories (an interior, an exterior, an abstract/studio).
4. **Actions + cameras** as named, time-fractioned verbs (`point@0.4`, `push`, `orbit`) so story.json can drive them.
5. A **stage director** that builds a shot from JSON - this is what makes later videos zero-code.
6. Render a 3-4 shot test Short through the full RUN_SHORT pipeline before any series.
For code-drawn styles the same shape applies: a renderer that reads the same stage JSON and writes PNG frames to `work/frames/sNN/####.png`; everything downstream is unchanged.

## 4. Quality bar before handing back
- Contact sheet of every stage in the first episodes (`stage_test.py`); fix washed-out emission, backlit characters, cropped framing, empty frames.
- Same character looks identical in every shot; text never inside the 3D render (captions are code).
- One full Short reviewed at 100% size on a phone.

## 5. Record it
Add the style to `shorts-style-library` (name, engine, reference reels, what makes it work) and a section to `shorts-kit` for its cast/sets/actions.
