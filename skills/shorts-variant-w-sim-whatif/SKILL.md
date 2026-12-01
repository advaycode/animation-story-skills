---
name: shorts-variant-w-sim-whatif
description: Make a vertical "What if..." simulation Short in the SIM look (calm cinematic Blender world, faceless mannequin people, letter-spaced readout HUD, one serif caption line with a red key word, comment-vote end card) - the SIMULATED series. Rendered fully locally with the shorts kit (kit/sim.py + kit/sim_post.py). Use when the user asks for a what-if / simulation Short, the SIMULATED series, or episode W02+.
---

# SIMULATED: "What if..." simulation Shorts

## UPDATE 2026-11-30: wordless by default (measured)
- **The top sims have no narrator.** simulator_universe (27.5M), man_ia_c (19.7M), whatifimpact (13.2M) and simplysimulated (11.6M) tell the story in on-screen serif lines over a cinematic bed plus SFX (heartbeat, ticks, booms). Their music is as loud as speech would be.
- **Story settings:** `"voice": {"engine": "none"}`. Each shot's `line` is on-screen text, held for 1.4 + 0.32 s per word (or set `hold`). Use `"mix": {"bed_db": 0, "duck_db": 0, "fx_db": 7}`.
- **Pacing (user rule, faster than the references, which hold 20 s+):**
  - A new picture every 3-4 s.
  - Frame 1 is a flash-forward to the most spectacular image, with `hook_title` slam, white flash and boom.
  - Then "N minutes earlier."
- **Generator:** `series/simulated/make_series.py` (W01-W06). The `underwater` set and the `sub@x,y,z` fx were added.
- **Fact-check every line.** The comments will.


**Why:** in the 2026-11-30 TikTok study these made the biggest single videos (27.5M, 19.7M and 13.2M views). The full bible is `C:\AI\shorts-kit\series\simulated\BIBLE.md`: the format, the truth rule and the W01-W10 plan. Read it first, and read `shorts-hooks-and-story` for the hook rules.

## Make an episode
1. Create `C:\AI\shorts-kit\shorts\W0N_<slug>\story.json`. Copy `W01_no_gravity/story.json` and change only:
   - title
   - the shots
   - hud (label/type)
   - endcard (q, accent)
   - music caption
   - tags
2. Lint it: `.venv python kit\lint_story.py shorts\W0N_x\story.json`.
   - The hook must be 8 words or fewer.
   - No shot may have more than 16 words.
   - The "plain statements" warning is expected for this format.
3. Optional still check of every shot, low res: `blender -b --factory-startup -P kit/render_shot.py -- --scene sim --spec <abs json> --frames 72 --out <ABSOLUTE dir> --res 360x640 --samples 8 --still 60`. Always pass an **absolute** `--out` path.
4. Render: `powershell -File C:\AI\shorts-kit\RUN_SHORT.ps1 -Short W0N_x -NoPause -NoResume`, or `QUEUE_AFTER_BATCH.ps1 -Shorts W0N_x` while a batch runs. Run it in a Terminal tab, never as a background job Claude watches. The finished file is copied to OneDrive `Content Creation\renders`.

## story.json, SIM specifics
- **Story level:**
  - `"look": "sim ..."` routes the finish to `kit\sim_post.py`.
  - `"hud": {"type": "countdown"|"readout"|"none", "label": "...", "fmt": "{:.0f} BPM", "sub": "..."}`. Countdown ticks linearly from each shot's `hud` value to the next shot's value, so give seconds remaining per shot (10.0, 9.2, ... 0.0).
  - `"endcard": {"q": "What if ...?", "accent": "gravity", "ask": "What should we simulate next?"}`.
  - `"tags": "#whatif #simulation ..."` is used in the caption .txt.
  - `"series": "SIMULATED"`, `"part": N`, `"parts": 10`, `"min_sec": 61.5`.
- **Shot level:**
  - `line`, `instruct`, `accent`, `pause_after` work as in the main kit.
  - `"sim": {...}` is the 3D spec (below).
  - Extras: `"hud": value`, `"hud_sub"`, `"place": "Noon. Downtown."` (first shot), `"stamp": "+1 DAY"`, `"stat": "53 KM/H|YOUR SPEED WHEN YOU LAND"`, `"flash": "white"`.
  - The last shot is `"endcard": true` with no `sim`. It is drawn in black by `sim_post`.
- **sim spec** (full list in the `kit/sim.py` docstring):
  - **set:** city street park ocean ship_deck room hallway classroom stadium space orbit desert_road void
  - **time:** noon morning overcast dusk night storm blackout
  - **frame:** ecu close medium full street wide aerial top pov epic. `angle`: degrees around the subject; 180 is from the front.
  - **cam:** static push pull orbit crane tilt_up drift fly low_push handheld spin_down. `shake`: "0.1,0.5" (fractions of the shot).
  - **cast:** `{"who": "you", "at": [x, y], "z": 0, "outfit": "navy", "hair": "#2a2018", "turn": deg, "do": [...]}`. Crowd: `{"crowd": 20, "area": [w, d], "do": ["walk" | "float:3" | "fall" | "lie" | "look_up" | "panic"]}`.
  - **do verbs** (`@0.4` = start at 40% of the shot): idle walk[:x,y] run[:x,y] panic look_up fall faint float[:h] sink[:d] sit lie kneel point wave dance shiver cover_ears.
  - **giant:** `{"at": [0, 40], "height": 60, "outfit": "gold", "do": ["dance"], "shrink": 0.05}`. The camera scales itself.
  - **fx:** rain storm_rain snow dust embers bubbles lightning wave_wall debris lights_out@t collapse@t float_all@t.
  - **wire:** `true` turns the whole world into a glowing blue wireframe ("the simulation breaks").

## Keep the "you" consistent
Use the same navy-jacket "you" (outfit navy, hair #2a2018) in every episode. With the same readout style and end card, that makes it a show, not templated slop.
