# START HERE: Doomsday Shorts GPU job, version 2 (seven looks × seven story structures)

This job renders **seven test Shorts** (1080×1920, 24 fps, 55 to 65 s each) that get people ready for
*Avengers: Doomsday* (Dec 18, 2026). Each Short is made in a **different animation look** and told with a
**different story structure**. The point is to pick the best look and the best structure, then make the rest of
the series that way.

It is the same machine as version 1 (`doomsday-gpu-job-v1`, itself built like `habits-gpu-job-v4`): the same
numbered `.bat` files, ComfyUI, Wan 2.2 models and Kokoro voice. **If this machine ran v1 or the habits job, setup
downloads no models.**

## What changed from version 1, and why

**Version 1:** the "In this town" fables (A01–A07) rendered fine; the owner liked the look. But the stories were
rejected. Invented narrators (Priya, Marcus, Gus), a slow fable set-up, and "I could barely understand what was going on."

**Version 2 rewrites every story from scratch,** following what the top Doomsday/Marvel reels on Instagram do
(studied 2026-11-29, likes from 12k to 2.1M; see `docs\03_HOOKS_RESEARCH.md`):
- The first spoken line is the payoff ("Doctor Doom just woke up an army of giant robots."), and a **hook title is on screen from frame 0**.
- Real characters only. **Each one gets a name tag** the first time they appear ("DOCTOR DOOM · Robert Downey Jr.").
- One idea per line, with cause and effect said out loud ("which means", "so", "that's why"), at 2.9 words a second.
- A signpost question at each turn ("So what started it?"). Theories are called theories and get a red **THEORY** stamp.

**The stitch** (`job\look_fx.py`, new) finishes each look differently: the caption style, name tags, the hook
title, coloured cards, and a post filter (film grain and grade, faceted sharpening, anime colour, comic
ink/halftone/panel border, or pixel-art down-sampling).

## The seven Shorts

| ID | Look | Story structure | Hook (first spoken line) | Length | Start frames | Clips |
|---|---|---|---|---|---|---|
| V01 | **Blocky toy 3D** (v1's approved look, unchanged) | Fact stack, then speed-run | "Doctor Doom just woke up an army of giant robots." | 61 s | 18 | 17 (21 takes) |
| V02 | **Faceted low-poly** (polygons, higher finish) | Confusion fixer (trailer explained) | "If the Doomsday trailer confused you, here's what's actually going on." | 65 s | 17 | 16 (18 takes) |
| V03 | **Feature-film stylized 3D** ("rendered nicely") | POV life story: "Life as Doctor Doom" | "You are Victor von Doom, and you're about to fight every hero in the multiverse." | 60 s | 16 | 14 (18 takes) |
| V04 | **Game-cinematic 3D** (trailer quality) | Ranking, #5 to #1 | "Doctor Doom stopped Thor's axe like it was nothing." | 56 s | 13 | 12 (14 takes) |
| V05 | **2D anime** (cel-shaded) | Roll-call: every team | "Stopped watching Marvel after Endgame? Here's every team in Doomsday." | 55 s | 15 | 15 (16 takes) |
| V06 | **2D motion comic** (ink, halftone, panels) | Hot take: "What if Doom is right?" | "Doctor Doom might be the only one actually trying to save the multiverse." | 57 s | 13 | 13 (16 takes) |
| V07 | **Pixel art** (retro game) | Comedy speed-run: "all the homework" | "Doomsday has like fourteen movies of homework. Lock in." | 61 s | 14 | 12 |
| V08 | **Live-action film, 35mm** (partner's v3 look; the habits job's render words) | = V01's script | = V01 | 61 s | 18 | 17 |
| V09 | **Live-action film, anamorphic** teal/amber (partner's v3 look) | = V02's script | = V02 | 65 s | 17 | 16 |
| V10 | **LEGO stop-motion** (brickfilm, on twos; partner's add-on 2, which calls it V08) | Mystery in three clues | "In the Avengers: Doomsday trailer, Captain America fights Cyclops from the X-Men." | 67 s | 15 | 14 |

**V08 and V09** were added after V07 from the partner's version 3. They are V01 and V02 again, line for line, in the
two live-action looks. V01 and V02 keep their polygon looks, so both can be compared side by side. They have their
own ids, so their seeds differ from the partner's v3 V01/V02. To try any other Short live:
`python authoring\build_v2.py --live V03`.

**V10** is the partner's LEGO add-on (second pass), renamed from V08 because V08 here is the live-action Short.
It renders right after V09. To refine it, edit `L8_brick` in `authoring\looks.py` (the minifigure `cast`, `lead`,
`base`, `step`) or the V10 episode in `authoring\spec_v2.py`, then `python authoring\build_v2.py V10`. Start frames made
from an older prompt are remade on their own. A photo of real minifigures you own in
`job\stills_override\KF_V10_S13.png` (any shot id) always wins over the generated frame.

**Live action needs extra care:**
- Check that nobody looks like a real actor.
- Check it can't pass for footage of the actual movie; say "fan-made" when posting.

**Second takes are off.** Each clip is rendered once; the stitch always used take 1 anyway. Ask for more with
`--takes 2` on a shot that came out badly.

**The supervisor runs with `--parallel-stitch`:** a Short stitches on the processor while the next one renders.

`queue_after.ps1` waits for a running supervisor to finish, then renders `-Eps` (default V08,V09).

That is 132 clips in total (V01–V09), about **8.8 GPU hours** on an RTX 5060 Ti at a 150 W power cap. It was measured on this card:
- 16–20 s per start frame
- about 4 min per clip

**Every exact prompt, seed and line** is in `docs\02_SCREENPLAY_V0x.md`.

**What has been rendered already:** the job was paused at 10:12 on 2026-11-29. Two or three start frames of every
look had been rendered as a style test, plus 13 of V01's. They are in `docs\references\v2_test_frames\`; look at
them first. **Six of the seven looks came out right first time.**

**Faceted (V02)** needed a stronger prompt. It now reads as polished geometric polygon art, but it is the look to
watch most closely.

## What to do

| | Double-click | What happens | How long |
|---|---|---|---|
| 0 | `0_SELFTEST_NO_GPU.bat` (optional) | Checks the whole job with no graphics card: all 7 films and every graph, then V01 end to end against a stand-in ComfyUI. Ends `SELFTEST PASSED`. It passed on the writer's machine. | About 5 min |
| 1 | `1_SETUP_ONCE.bat` | Finds ComfyUI and the Wan 2.2 models. Installs Kokoro and fetches its two model files (about 340 MB). **Asks before every download.** | A minute, plus downloads |
| 2 | `2_LOOK_FIRST.bat --ep V01` (then V02 … V07) | The voice, then **every start frame** of that Short, then the whole film stitched with the start frames held still. Cheap, and the place to judge the look. | About 5–8 min a Short |
| 3 | Look at `out\V0x\storyboard_sheet.jpg` and the mp4 | Check: is every character the same person from shot to shot? Is the look consistent? Any text or logos in a frame? Is Doom masked, in dark green? Fix those first (see "If a picture comes out wrong"). | |
| 4 | `3_RENDER_ALL.bat --ep V01` (or `--ep all`) | Preflight, the clips, the final stitch, and `RESULT_doomsday_V01.zip`. Ends **COMPLETE** or **NOT COMPLETE** and names what is missing. | About 1–1.5 h a Short |
| 4b | Or all seven unattended: `python job\supervisor.py` | Runs V01→V07 end to end, keeps ComfyUI up, retries failed stages, and skips finished Shorts. Watch it with `python job\progress.py` (per-Short bars and an ETA). Small preview copies go to `watch\V0x.mp4`. | 7.5–10 h |
| 5 | Send back `out\RESULT_doomsday_V0x.zip` (one per Short) | | |

You can stop and re-run at any time: finished voice lines, start frames and clips are kept and skipped.

**On the owner's PC:**
- **GPU limits** stop it cutting out under load: `gpu_limits.ps1` caps the card at 150 W and 2400 MHz, re-applied at logon (undo with `-Undo`).
- **The heat guard** in `run_job.py` pauses at 78 °C until the card is back to 68 °C.
- **`keep_awake.ps1`** stops the PC sleeping while `supervisor.py` runs.

Use them on any machine that has had sudden power-offs.

## If a picture comes out wrong

Every start frame and clip is its own file, so one bad one is redone on its own.

| What you see | What to do |
|---|---|
| A start frame is wrong (wrong look, text or a logo, the wrong character) | Delete `work\V03\stills\KF_V03_S07.png` and give it a new seed in `work\V03\picks.json`: `{"seeds": {"KF_V03_S07": 12345}}`. Then `job\run_job.py stills --ep V03 --only V03_S07`. |
| The same character looks different between shots | Expected sometimes with text-made start frames. Re-seed until they match, or put a hand-made frame in `job\stills_override\KF_V03_S07.png`; it always wins. |
| A clip doesn't do the action | Make another take: `3_RENDER_ALL.bat --ep V03 --takes 2`. Pick one in `work\V03\picks.json` (`{"V03_S12": 2}`), then `4_STITCH_AGAIN.bat --ep V03`. |
| The look drifts during a clip (anime turns 3D, pixel art smears) | Try another take or a new clip seed. The stitch's post filter re-imposes the pixel and comic looks on every frame, so small drift is hidden. |
| The voice is a robot voice | Kokoro isn't installed; run `1_SETUP_ONCE.bat` again. |
| The card runs out of memory | A failed clip is retried, the third time smaller. If all fail: `--profile 5b`. |

**Never hand-edit `job\films\*.json`.** It is generated. To change a line, a shot, a look or a prompt, see `docs\04_REFINE_AND_SEND_BACK.md`.

## Where things are

| What | Where |
|---|---|
| The seven scripts (shots, lines, name tags, sound cues), the cast and set descriptions, and the fact list | `authoring\spec_v2.py` |
| The seven looks (prompts per mood, negatives, post filter, caption style, voice, tempo) | `authoring\looks.py` |
| Builds the frame-exact films from those two | `authoring\build_v2.py` |
| Look finishing in the stitch (captions, name tags, hook title, filters) | `job\look_fx.py` |
| Writes one reusable Claude skill per variant | `authoring\make_skills.py` |
| The skills themselves (install by copying into `%USERPROFILE%\.claude\skills\`) | `skills\` |
| Every prompt and seed, shot by shot | `docs\02_SCREENPLAY_V0x.md` |
| The hook and story research | `docs\03_HOOKS_RESEARCH.md` |
| Version 1's fable scripts (kept only because `build_v2.py` reuses `build.py`'s helpers) | `authoring\spec.py`, `authoring\build.py`, `authoring\BIBLE.md` |

## What an agent working on this machine may and may not do

**May:**
- run the `.bat` files and the `job\` commands
- edit `work\<EP>\picks.json`
- delete a start frame or clip to remake it
- put hand-made frames in `job\stills_override\`
- edit `authoring\spec_v2.py` and `authoring\looks.py`, then rebuild

**May not:**
- download models without asking
- use film footage, Marvel art, logos, music, or a real actor's photo as a start frame
- post anything anywhere
- upload the frames to any service
- state a rumour as fact in a script (theories are flagged; see the facts list at the top of `spec_v2.py`)

## Tested, and not

**Tested:**
- `SELFTEST PASSED` (V01 end to end against the stand-in ComfyUI; all 7 films tile; every graph matches ComfyUI's nodes)
- real start frames of all 7 looks on the RTX 5060 Ti
- the look finishing (captions, tags, hook titles, filters) on a sample frame for each look

**Not tested:**
- real Wan clips of the six new looks: does the anime stay 2D in motion, and does the pixel art hold?
- a full v2 stitch with real clips
- Kokoro on the new lines. Some may run long; `build_v2.py --vo auto` re-times shots to the real voice.
