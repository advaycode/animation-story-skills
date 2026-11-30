# Refining the v2 job, and sending it back

## Where each kind of change goes

| You want to change | Where | Then |
|---|---|---|
| **A picture** (start frame, clip, take, seed) | `work\<ID>\picks.json`, `job\stills_override\`, or delete the file and re-render | `4_STITCH_AGAIN.bat --ep <ID>` (or `3_RENDER_ALL.bat --ep <ID>` to render what is missing) |
| **A script** (a line, a shot, a name tag, the order, a sound cue, a camera move, a character or set description) | `authoring\spec_v2.py` | rebuild (below) |
| **A look** (still prompt per mood, hero words, clip words, negative, post filter, caption style, tag/card colours, voice, tempo) | `authoring\looks.py` | rebuild |
| **How a look is finished** (caption drawing, tags, hook title, the film/facet/anime/comic/pixel filters) | `job\look_fx.py` | `0_SELFTEST_NO_GPU.bat`, then `4_STITCH_AGAIN.bat` |
| **Wan settings and camera values** (shared with v1) | `authoring\build.py` (`WAN`, `WAN5B`, `CAM`) | rebuild |

**Never hand-edit** `job\films\*.json` or `docs\02_SCREENPLAY_*.md`. They are generated, and the next rebuild
overwrites them.

## Rebuilding after an edit

```
python authoring\build_v2.py                  every Short (also rewrites job\films\index.json)
python authoring\build_v2.py V03              one Short
python authoring\build_v2.py --vo auto        re-time every shot to its real Kokoro line (after the voice stage)
python authoring\make_screenplays_v2.py       the screenplays (every prompt and seed)
python authoring\make_skills.py               the Claude skills in %USERPROFILE%\.claude\skills (optional)
```

`build_v2.py` prints each Short's length, shots, clips, narration words and GPU estimate. It warns if:
- the narration is outside 140–200 words
- a start-frame prompt runs over 160 words

Shots only ever grow (by whole beats) to fit their line. It refuses to write a film whose shots don't tile.
Run `0_SELFTEST_NO_GPU.bat` after any change to `job\`, and it must still say `SELFTEST PASSED`.

## How a prompt is put together (so you know what to edit)

- **Start frame:** `<shot size>: <action with short pointers>. <Pointer> is <full identity>. ... Every character is drawn as <look figure>. Setting: <set>. <look hero words if hero>, <look base>, <look mood words>`
- **Clip:** `<action with short pointers>. <one clause of background motion for the set>. Static camera. <look clip words>`
- **Identities** in `CAST` are look-neutral (costume, hair, colours). The look adds how they're drawn. So one script can be re-rendered in any look by changing only `look=` on the episode.
- **Real actors:** no actor's likeness and no logos (negatives include "real celebrity likeness, logo, emblem, text"). Characters are recognised by costume colour, plus the name tag.

## What needs refining first (in this order)

1. **Render one Short end to end per look**, at least V01 and one 2D look (V05 or V06), before all seven.
   - The open question is motion: does Wan i2v keep anime and comic frames flat and 2D?
   - Does the pixel art survive motion? (The stitch re-pixelates every frame, which should hide small smears.)
2. **Character consistency.** Text-made start frames will drift: Doom's mask, Thor's armour, Sam's suit.
   - Re-seed the outliers.
   - If one look can't hold a character, a reference image fed to the start-frame stage (IP-Adapter), or a small character LoRA, is the next step. Say which looks need it.
3. **The live-action looks (V08, V09; from the partner's v3, not rendered before).** Check three things on the start frames: skin and cloth read as real (not waxy or CG), nobody looks like a real actor, and the two Shorts do not look like footage of the actual movie. If it comes out too clean or too CG, push the film words in `looks.py` `live()` (`base`, `moods`) and say what worked.
3a. **The LEGO look (V10; from the partner's add-on 2, where it is called V08).** On the first start frames, check:
    they are real minifigures (cylinder heads, C-shaped hands, short legs), not people in costumes; the sets are
    brick-built with studs; no logo or printed words. Then check the stop-motion feel in the film (`step` in
    `L8_brick`: 3 is choppier, 1 is smooth). Six V10 prompts run 180-233 words; if a group shot loses a character,
    split it or give the shot a hand-made frame in `job\stills_override\`.
3b. **The faceted look (V02).** It is the least sure. If it reads as "generic illustration" rather than polygons, push the facet words in `looks.py` `L2_faceted` (or try a low-poly LoRA) and say what worked.
4. **Group shots.** Shots with 4–6 named characters (V05 S08, V01 S12) have the longest prompts and the most risk. Split them into two shots, or make them `plate`s with a slow push, if Wan can't hold them.
5. **Voice timing.** After the voice stage, run `build_v2.py --vo auto`, so every shot fits its real line.
6. **The sound.** `job\score.py` is a plain synth. A real score (ACE-Step runs locally) at `work\<ID>\sound\music.wav` replaces it.

**Don't change without asking:**
- the meaning of any narration line
- the facts list at the top of `spec_v2.py` (CONFIRMED vs THEORY)
- the hook (first line plus hook title) of any Short
- the rules: no film footage, no Marvel logos or music, no real actor's likeness

## What to send back

Zip the whole `doomsday-gpu-job-v2` folder **without** these, as `doomsday-gpu-job-v3_<your initials>.zip`:
- `work\`, `out\`, `watch\`, `work_selftest\`, `out_selftest\`
- the files in `voice\`
- `job\local.json` and `job\local.bat`
- any model files

Include:

1. **Your changes**, rebuilt (`build_v2.py` and `make_screenplays_v2.py`) so `job\films\` and `docs\` match `authoring\`.
2. **`CHANGES.md`** (new, at the top of the folder): one line per change and why, grouped by file. Example: "looks.py L2_faceted: added 'triangulated mesh' — facets were invisible."
3. **`TEST_REPORT.md`** (new):
   - GPU, driver and ComfyUI version
   - seconds per start frame and per clip
   - for each look: how it holds in motion, and the best and worst shot (with seeds)
   - **your ranking of the seven looks and the seven structures**
   - what blocked you
4. **`RESULT_doomsday_V0x.zip`** for every Short you rendered, next to it.
5. **Anything new:**
   - hand-made start frames (in `job\stills_override\`)
   - ComfyUI workflows (`workflows\`)
   - any LoRA you used (its name and link, not the file)
