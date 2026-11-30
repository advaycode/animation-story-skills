---
name: shorts-studio
description: Entry point for the local Shorts studio - how the whole pipeline works (story.json -> local voice, music, Blender/code picture, finish, mix -> finished vertical video), who does what between the writer and the renderer, and which skill to load next. Use at the start of any Shorts/Reels/TikTok production task, when asked "how does the pipeline work", when setting up a new machine, or when handing work between partners.
---

# Shorts studio: the map

One idea runs everything: **the heavy work is building a kit once; every video after that is just a script file.**

```
story.json  ->  RUN_SHORT.ps1  ->  out\<ID>.mp4  +  out\<ID>.txt (caption + hashtags)
(writer)        (renderer's PC, 100% local)
```

## The 8 steps of RUN_SHORT.ps1 (each skips finished work, so re-running resumes)

| # | Step | Tool | Runs on | Output |
|---|---|---|---|---|
| 1 | Faces, bubbles | `kit/faces.py` (Pillow) | CPU | kit/tex/*.png |
| 2 | Narration, per-line delivery notes | `kit/tts.py` Qwen3-TTS 1.7B "Aiden" (Kokoro fallback) | GPU | work/vo/sNN.wav |
| 3 | Timing: the voice sets every cut; word times; >= `min_sec` guaranteed | `kit/timing.py` faster-whisper | CPU | work/timing.json |
| 4 | One continuous music bed | `kit/music.py` ACE-Step 1.5 | GPU | work/music/bed.wav |
| 5 | Picture: every shot built and rendered from script | Blender 5.3 Eevee: `kit/blocky.py`, `kit/cast.py`, `kit/stage.py`, `kit/scenes.py`, `kit/render_shot.py` | GPU | work/frames/sNN/####.png |
| 6 | Finish: bloom/grade/grain + HUD, PART chip, word captions, tags, stamps, cards, flashes | `kit/post.py` (OpenCV + Pillow) | CPU | work/video.mp4 |
| 7 | Mix: voice cleanup, ducked bed (-12 dB gaps / ~-18 under voice), lifts, drop-outs, SFX, -14 LUFS / -1 dBTP | `kit/mix.py` | CPU | work/mix.wav |
| 8 | Export + caption file | ffmpeg | CPU | out/ |

`RUN_BATCH.ps1 -Pattern 'D*'` renders a whole series queue overnight (about 25-30 min per 60 s Short on an RTX 5060 Ti).

## Roles (two people, two Claudes)
- **Writer** (story side): picks topics, writes `story.json` files with the hook/story rules, reviews finished videos, posts. Skills: `shorts-hooks-and-story`, `shorts-series`.
- **Renderer / kit builder** (frames side): builds and extends kits (new characters, sets, scenes, whole new styles), runs the renders, returns videos. Skills: `shorts-kit`, `shorts-new-style-pack`, `shorts-style-library`.
- Hand-off protocol: `shorts-partner-handoff`.

## Which skill next
| Task | Load |
|---|---|
| Write or fix a script / hook | `shorts-hooks-and-story` |
| Plan a multi-part series, cliffhangers, posting | `shorts-series` |
| Write story.json, use the stage director, add a character/set/scene, debug a render | `shorts-kit` |
| Copy a new reference reel's look (new kit) | `shorts-new-style-pack` + `shorts-style-library` |
| Send work to / receive work from the partner | `shorts-partner-handoff` |

## Machine setup (once)
`setup\SETUP.ps1` in the package: checks Blender 5.3 + ffmpeg + python.org Python 3.13, builds the two Python environments (kit tools, audio models), downloads Qwen3-TTS + ACE-Step weights (~15 GB), writes `config.json`. Windows Smart App Control blocks uv-downloaded Pythons, so always build venvs from the python.org 3.13 (`py -3.13 -m venv`).
