---
name: shorts-style-library
description: Map of the animation looks in the user's saved top-performing reels (blocky engine avatars, low-poly "what if" sim, soft toon 3D, 2D vector puppets with HUD, AI-illustrated stills with data cards, pixel-game life story, minimal metaphor) and which local engine makes each one (code via lemo-opuscar/HyperFrames, Blender, or image model + Wan 2.2). Use when choosing or upgrading a look for a Short, when asked to match/replicate a saved reel's style, or before writing a new looks.py entry.
---

# Shorts style library: pick the engine before the look

Study: `C:\Users\<user>\OneDrive\Desktop\Content Creation\research\SAVED_REELS_STYLES.md`. Reels and sheets are in `research/saved/`. Model options are in `reports/Local AI models for animated Shorts.md`.

## Rule 1: route each look to the engine that makes it

The top saved reels are built, not generated. Wan 2.2 invents every frame, so characters drift and text breaks.

| Look | Engine | Starting point |
|---|---|---|
| 2D vector puppets, stick figures, rubber-hose, motion comic | **code** | lemo-opuscar `stick-explainer`, `rubber-hose`, `midcentury-toon`, `scifi-toon`, `manga-panels`, `halftone-dossier` |
| Pixel game | **code** | lemo `pixel-rpg`, `hd-2d` + game HUD |
| Infographic cards, counters, HUD, captions, titles | **code** | HyperFrames / lemo `briefing-board`, `hardcore-info`, `countdown`, `caption-news` |
| Blocky / brick avatars, low-poly city | **Blender** (rigged kit) or lemo `brick-toy`, `lowpoly-island`, `memphis-diorama` | `animation-story-skills` clay pipeline |
| Soft toon 3D | Blender toon, or image model + Wan 14B | |
| Painterly / AI-illustrated, live action | **image model (FLUX.2 klein multi-ref) → Wan 2.2 i2v** | one character sheet, 2-3 refs every shot |

Wan is still the right tool for the last row and for organic motion (cloth, fire, crowds). Keep the character **identical** by never asking Wan to invent it: feed a start frame made from the same reference sheet.

## Rule 2: every look gets the shared grammar

- A persistent HUD or counter.
- One protagonist.
- Word-by-word captions with one accent word.
- Phone / UI inserts.
- Shots of 1.3-2.7 s.
- A series ending.

See the `shorts-hooks-and-story` skill.

## Rule 3: direct, don't describe

For every shot, name:
- the palette (3-4 colours) and the texture;
- the light source;
- the one moment and the exact second it hits;
- anticipation → release → settle;
- whether it is animated on ones or twos;
- where the eye goes;
- one camera move: push-in, pull back, crane, dolly zoom or orbit under 45°.

For Wan, write the prompt as Entity + Scene + Motion + Aesthetic + Style for text-to-video, and Motion + Camera only for image-to-video.

## Reference reels

| Look | Reels |
|---|---|
| Blocky avatars | deadframetales (781k) |
| Low-poly "what if" | weirdsecrett_ (71k) |
| Soft toon 3D | onetwistlater (1.03M) |
| 2D vector + HUD | ponderingyoutv (1.29M), 30daystofix (460k), codifiedclips (Doomsday) |
| AI stills + cards | saveo.house (997k) |
| Pixel life story | pixelmovierecaps "Life as Loki" (104k) |
| Minimal metaphor | moonshotmotion (345k) |

Their contact sheets are in `research/saved/sheets/<id>.jpg`.
