# Shorts Studio

A complete, fully local pipeline for animated vertical Shorts (YouTube Shorts / Reels / TikTok), packaged as a
**Claude Code plugin** (the skills) plus the **kit** (the code that renders) and a **setup script**.

Proven on: K01 "What if Doctor Doom is right?" and the 10-part DOOMSDAY FILES series.

## What's inside
| Folder | What |
|---|---|
| `plugins/shorts-studio/skills/` | The skills Claude learns from: `shorts-studio` (start here), `shorts-kit`, `shorts-series`, `shorts-hooks-and-story`, `shorts-style-library`, `shorts-new-style-pack`, `shorts-partner-handoff` |
| `kit/` | The renderer: `RUN_SHORT.ps1`, `RUN_BATCH.ps1`, `kit/*.py` (voice, timing, music, Blender scene builder + stage director + character library, finish, mix), `shorts/` (story files), `series/` (series generators) |
| `setup/SETUP.ps1` | One-time machine setup (Python envs, ~15 GB of local models, config.json) |
| `research/` | The research the skills are based on (saved-reel style + sound study, local model report, Doomsday research) |

## Install (each person, once)
1. Unzip anywhere (not inside OneDrive for the kit; setup copies it to `C:\AI\shorts-kit`).
2. Machine (only the person who renders): `powershell -NoProfile -ExecutionPolicy Bypass -File setup\SETUP.ps1 -InstallMissing`
   Needs an NVIDIA GPU (16 GB VRAM recommended), Windows 11, ~40 GB disk.
3. Skills in Claude Code (both people): in Claude Code run
   ```
   /plugin marketplace add <path to this unzipped folder>
   /plugin install shorts-studio@shorts-studio-market
   ```
   Then ask Claude anything like "make a new Short with the kit" or "how does the shorts pipeline work" and the skills load themselves. You can also call them by name, e.g. "use the shorts-series skill".

## Daily use
- Render one Short: `powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\shorts-kit\RUN_SHORT.ps1 -Short <ID> -NoPause -NoResume`
- Render a series overnight: `powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\shorts-kit\RUN_BATCH.ps1 -Pattern 'D*'`
- Finished files: `C:\AI\shorts-kit\out\<ID>.mp4` + `<ID>.txt` (caption and hashtags)

## Who does what
- **Writer**: topics, story.json files, review, posting (`shorts-hooks-and-story`, `shorts-series`).
- **Renderer / kit builder**: new characters, sets, scenes and whole new style packs, renders, returns videos (`shorts-kit`, `shorts-new-style-pack`).
- Exchange format and zip naming: `shorts-partner-handoff`.

## Updating
The kit owner runs `kit\BUILD_PACKAGE.ps1` after changes to rebuild this folder and its zip; the other person replaces their copy
and runs `/plugin marketplace update shorts-studio-market`.
