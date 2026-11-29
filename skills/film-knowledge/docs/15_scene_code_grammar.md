# 15. Scene code grammar: how a film device becomes a render job

Read this before writing any job. It is the contract between the knowledge in `docs/01` to `docs/13`
and the code that actually makes frames on the 5060 Ti. The habits block (an earlier PSA job, v2 of
2026-11-24, then v3 and v4) is the reference implementation; its files are quoted here by name.
The pattern generalises to any short: a `film.json` that decides everything, a GPU stage that makes
only the pictures a diffusion model is good at, and a stitch that owns every frame.

## 1. The division of labour

**The video model is a performer, not a camera operator and not an editor.** Wan 2.2 i2v, given a
good start frame and a sentence of action, produces convincing people, hands, faces, cloth, liquid,
smoke, fire, steam, breath, hair, light on skin, small animals, weather. It is unreliable at camera
moves, at holding many small details still (a wall of photographs shimmers), at text, at numbers on
a display, at anything that must land on an exact frame, and at anything that must match another
shot exactly.

**The stitch is the director of photography for moves, the editor, the compositor and the sound
department.** In code (`job/stitch.py`, built on `mograph/`) it owns: shot order and cut frames,
every camera move (push, pull, pan, tilt, roll, handheld, dolly zoom) applied to oversized frames or
3D plates, every transition, every object that must move on a known frame (the falling prints),
light dying, the long-exposure trance, colour, titles if any, and the whole soundtrack.

So the rule for every device in the spine: **decide which side does it.** The deep docs give the
answer per device; the tables in section 4 summarise it.

## 2. The one sheet: `film.json`

Everything reads this file and nothing else decides order, timing or content. Fields as used in
v2 (`tools/film_v2_backup.json`), v3 and v4 (`habits-gpu-job*/job/film.json`):

```
id, title, version, source            provenance: what previz or brief fixed the order
fps 24, size [1920,1080], duration_ms, frames   the finished film; frames = duration * fps exactly
pulse_ms 500 / beat grid              the rhythmic unit; v4 used 80 bpm = 750 ms = 18 frames
character                             one sentence, reused by every still prompt as {character}
style                                 the LOOK for stills (T2V): light source, colour temperature,
                                      key/contrast, lens, film stock, mood. Appended as {style}.
clip_style                            the shorter look string appended to every clip prompt
negative                              the style lock (see doc 14): quality words + everything the
                                      look must never contain + "camera movement, zoom, pan"
camera {fov, ease}                    the virtual camera used by the stitch for plates and pushes
wall / props / assets                 anything built or rendered as a set piece with its own
                                      prompts and geometry (v2: 28 tiles; v3: 50; v4: 139 real prints)
stills [ {id KF_*, seed, prompt} ]    the start frame of every shot, T2V (5B) or a real photo
shots  [ ... ]                        the shot list, below
falls / events                        things the stitch moves on exact frames
transitions [ {at_ms, kind, frames, ..., why} ]   one per cut, straddling it
light {dim_from_ms, dim_to_ms, floor} global light arc applied in the stitch
audio {notes, heartbeat, drone, sfx}  the score as data (v4: score.py, a music-box phrase)
handle_frames 8, fade_in_frames 12    every clip rendered 8 frames past both ends
retime "mci"                          16 fps clips brought to 24 by motion interpolation
cuts [frames]                         (v3+) the cut frames, asserted by the stitch
```

A shot:

```
{
 "id": "S4A", "scene": 4, "name": "Habit 3: smoking",
 "in_ms": 10000, "out_ms": 12000,            or f0/f1 in frames (v3+); the stitch refuses gaps/overlaps
 "size": "MS",                              shot size, the spine's words (ECU CU MCU MS MWS WS EWS)
 "camera": "locked, slow shutter",          what the stitch does with the frame; the model is told "static"
 "verb": "exhale",                          the ONE action (PRINCIPLES 13: one place, one action)
 "action": "...",                           the beat in plain words, for humans and the storyboard
 "live": "...",                             how a crew would shoot it; keeps the prompt honest
 "does": "...",                             (v4) the action the clip must show, leads the prompt
 "source": "wan" | "plate" | "still" | "board",   what fills the shot; board = stand-in only
 "trance": 0.55,                            0..1, the long-exposure smear mixed in by the stitch
 "clip": {"still": "KF_S4A", "seed": 205, "prompt": "..."},   the i2v request
 "plate": {"kind": "wall_pan" | "wall_wide" | "board", ...},  3D plate parameters when source=plate
 "push": {"zoom": 1.05, "cx": 0.5, "cy": 0.45},  the slow drift that keeps the shot arriving
 "device": ["Dutch angle", "Slow creep"]    NEW: name the spine devices used, so the choice is reviewable
}
```

Writing rule: `size`, `camera`, `verb`, `action`, `live` are written first, by hand, for the whole
film, before any prompt. The prompt is derived from them (doc 14, section 3). The storyboard
(`make_storyboard.py`) and the screenplay are generated from the same JSON so they cannot drift.

## 3. Time: the beat grid and the frame contract

- Pick a tempo before anything else. 80 bpm gives a 0.75 s beat (18 frames at 24 fps); 120 bpm
  gives 0.5 s (12 frames). Every `in_ms`/`out_ms` sits on a beat or a half-beat. The score is built
  on the same grid, so cuts and notes agree without tuning.
- A shot is 2 to 4 beats in a fast short, 4 to 8 in a slow one. A reaction insert can be 1 beat.
  Below 12 frames a cut is felt, not read; use that only for the stutter devices.
- Clips are rendered longer than their shot: a 0.25 s head that is thrown away (the model's first
  frames settle), then `handle_frames` before and after, so transitions can straddle the cut. The
  stitch takes the middle by frame count, never by trimming files.
- `frames = duration_ms * fps / 1000` must be an integer and the shots must tile it exactly. The
  stitch asserts this and refuses to run otherwise (v3 START_HERE: "15 shots add up to exactly 432
  frames with no gap and no overlap").
- 16 fps model clips (14B profile) become 24 fps by `ffmpeg minterpolate` (`retime: "mci"`). Fast
  hands and smoke tolerate it; a whip pan does not, so whip pans are stitched, never rendered.
- WAN clip lengths must satisfy `(length - 1) % 4 == 0` (the VAE's temporal stride). Common
  lengths: 33, 49, 61, 65, 81 model frames; 81 at 16 fps is about 5 s, 121 at 24 fps (5B) is 5 s.
  At 24 fps output a 61-frame 16 fps clip covers 3.8 s, enough for a 3 s shot plus handles.

## 4. The device to code map

### 4.1 Shot size, angle, composition (docs 06, 07)

All of it lives in the **still prompt** (T2V with the 5B model, or the real photograph) and in
the `size`/`camera` fields. Use the Wan vocabulary words exactly (doc 14 section 2): shot size
first, then angle, then composition, then light, then the subject and what it does, then
`{style}`. Vertical 9:16 is made by rendering 704x1280 (5B) or 576x1024 (14B) and composing with
the top 12% and bottom 25% kept clear of anything that must be seen (captions and UI live there).

The clip prompt never restates the composition: it inherits it from the start frame (Runway and
Wan both say so; restating the image reduces motion).

### 4.2 Camera movement (doc 08)

| Spine device | Side | How |
|---|---|---|
| Locked off | model | "Static camera." in the clip; `push.zoom` 1.02 to 1.05 in the stitch so the shot still arrives |
| Slow creep / push in | stitch | `push` {zoom 1.03 to 1.10, cx, cy}, quintic ease across the whole shot; render the clip at 1.1x the output size so no edge shows |
| Dolly out / pull out | stitch | `transition kind: pull` (v2 `t_pull`: the plate camera pulls back across 16 frames) or a reversed push |
| Pan / tilt | stitch | pan over an oversized frame or a 3D plate (`plate.kind wall_pan`, `from`/`to` in plate units, `hold`); tilt with `t_tilt` (vertical blur = `vblur`, the smear follows the travel) |
| Whip pan | stitch | the speed-blurred swipe from STILL_MOTION.md (10 frames, quintic, blur proportional to speed, whoosh 0.10 s early); a hidden cut lives inside it |
| Dolly zoom | stitch | needs a subject matte (GrabCut from a polygon, as `author4.py`) and a background plate: scale the plate 1.0 to 1.35 while the subject holds size, 36 to 48 frames |
| Tracking / trucking | model (risky) or stitch | model only with a strong moving subject and "the camera follows alongside"; otherwise a lateral slide over an oversized plate (parallax: foreground layer moves 1.6x the background) |
| Crane / pedestal | stitch on a 3D plate | `scene3d.py` camera path; the model is never asked |
| Arc / orbit | model (risky) | works on a single centred subject with "the camera slowly circles"; cap at a quarter turn; otherwise skip |
| Handheld | stitch | seeded 2-axis noise, low-passed (cutoff about 1.5 Hz), amplitude 4 to 10 px at 1080p, plus 0.3 degrees of roll noise; render with 3% overscan |
| Roll / barrel roll | stitch | rotate with expand + crop; overscan 1/cos(theta) |
| Snorricam | model (risky) | the frame says "the background sways while the face stays fixed"; usually faked as handheld on a locked face shot |
| Crash zoom | stitch | 6 to 8 frame push with zoom 1.0 to 1.6, ease-in cubic, no blur, hard stop |
| Reveal move | stitch | pan/tilt from an obstruction on an oversized plate into the subject |
| Hyperlapse / time-lapse | model | "time-lapse, clouds race, shadows sweep" works on landscapes; never on people |
| Bullet time / motion control | neither | out of scope for this pipeline; say so instead of trying |

Overscan rule: any stitched move needs the source frame larger than the output by the largest
excursion of the move plus 2%. A 1.05 push needs 5%; a pan across half a frame needs 50%, which
means a plate, not a clip.

### 4.3 Lens (doc 06)

Lens words go in `style` and the still prompt: "35mm film look", "shallow depth of field", "long
lens", "anamorphic widescreen, oval bokeh", "fisheye". They cannot be changed inside a clip. Rack
focus is a stitch op: two renders of the still (sharp subject, sharp background) or one still and
a depth-matte blur, crossfaded over 10 to 16 frames (`t_focus` in v2 did this across a cut).
Halation, grain, vignette, flare: PIL/ffmpeg passes in the stitch (`psa_look.py`), applied to every
frame so model clips and plates match. Grain last, after the grade, 1.5 to 3% at 1080p.

### 4.4 Lighting (doc 09)

The look lives in `style` ("Warm 2700K tungsten lamplight only, low-key, deep shadows") and is
locked by the negative ("daylight, white light, cheerful, oversaturated"). Within a shot the model
keeps the light it was given. Light that must change on cue is a stitch op: `light` dims the whole
frame by a `light_map` (a pool of light falling to `floor` in the corners), `dim_from_ms` to
`dim_to_ms` with an ease. Strobing/flicker: a per-frame gain curve in the stitch, never asked of
the model (it flickers on its own when asked, badly). Motivated practicals: put the lamp, screen or
window in the still prompt so the model has a source to honour. Debt Lighting (original): a per-shot
`light.gain` multiplier that steps down 4% per lie, written into film.json so it is auditable.

### 4.5 Colour (doc 10)

A grade is a stitch pass, data in film.json (`grade: {lift, gamma, gain, saturation, tint, lut}`),
applied to all frames after compositing so clips and plates match. Colour-coded timelines and the
Colour Arc and Fracture Grade (original): per-shot `grade` overrides interpolated across the film.
Selective desaturation needs a matte (GrabCut polygon as in v4) and a `keep_colour` region.
Never ask the model for a grade word that fights the still ("teal and orange" on a tungsten still
gives mud); grade in the stitch.

### 4.6 Editing (doc 11)

- Cuts are frames in `cuts` and are hard by default. The v2 rule, kept since: every cut is a
  designed move with a `why`. The six v2 transition kinds: `pull` (camera pulls back on the plate),
  `dive` (zoom through into a point of the frame), `focus` (focus pull across the cut), `tilt`
  (vertical smear follows the move), `fall` (a falling print wipes the frame), `drift` (long-exposure
  dissolve). Plus the swipe from STILL_MOTION.md. New transition kinds are added as `t_<kind>()`
  functions and registered in `TRANSITIONS`; they take (stitch, frameA, frameB, k, params).
- Match cut / graphic match: choose the two stills so the shapes align (`cx, cy` of the subject
  within 3% of frame), then a hard cut or a 4-frame dissolve. The stitch can report the centroid of
  the subject matte in both frames to check.
- J-cut / L-cut: `audio` events carry `at_ms` independent of the picture cut; a sound that leads
  the cut is a J-cut (start it 6 to 12 frames before `cut`), a sound that trails is an L-cut.
- Jump cut: two takes of the same still with different seeds, cut 12 to 18 frames apart. Stutter:
  3 to 5 cuts of 2 to 3 frames each between a take and the same take offset.
- Freeze frame: hold one clip frame for N frames, `push.zoom` 1.0 (no drift), optional grain only.
- Speed ramp / slow motion: `retime` per shot (`"speed": 0.5` renders the clip at 16 fps and
  interpolates 3x; `"speed": 2.0` drops frames); never ask the model for slow motion unless the
  still is a liquid or smoke shot where it holds up.
- Cutting on action: the cut frame sits in the middle of the `verb`, so the clip's `does` must
  start the action before `in_ms` (use the head frames) and finish after `out_ms`.
- 180 degree rule and eyelines are decided in the stills: write `facing: "left"|"right"` on each
  shot and let the self-test flag two consecutive singles that face the same way.

### 4.7 Sound (doc 12)

The score is data. v2: `notes` (sine partials on the grid), `heartbeat` (rate and gain ramp),
`drone` (swell to a cut). v4 `score.py`: a music-box phrase that loses notes as prints fall, paper
sounds per print, no drone. Diegetic sounds are placed per event with `at_ms` and a seeded pan.
Silence Drop: a `mute` event with a 3-frame fade and a `hold_ms`. Sound bridge: an event whose
`at_ms` is before the cut and whose `until_ms` is after. Leitmotif: a named phrase in `audio.motifs`
referenced by events. Everything ends in `finish.py` at minus 16 LUFS. Royalty-free only; original
phrases preferred because then no form is needed.

### 4.8 Story devices (docs 01 to 05)

Story devices are shot-list patterns, so they live in the order and content of `shots`, in
`stills`, and in `events`:

| Device | In the shot list |
|---|---|
| Cold open | S0 is the hook beat, no title, 2 to 3 beats, cut on action into S1 |
| Chekhov's gun | an `insert` shot of the object in the first third; the same still id reused in the last third with a different `does` |
| Planting and payoff | a `plants: [{id, shot, pays_in}]` list in film.json that the self-test checks for unpaid plants |
| Ticking clock / Countdown in Objects (original) | a `clock` asset with states per shot (candle height, battery %) composited by the stitch, never rendered by the model |
| Hitchcock's bomb | a `cutaway` shot of the threat early, then ordinary action; the stitch can show the threat in a frame-within-frame |
| Dramatic irony | a POV still the character cannot see, cut before the reaction |
| Rashomon | the same `scene` number rendered from two stills with the same `verb` and contradicting `does` |
| Time loop | repeated `scene` ids with a `loop` counter; the stitch reuses the same clip with a changing grade |
| Reverse chronology | `shots` written forward, a `play_order` list reversed; the self-test checks both tile the frames |
| Full circle / Echo Composition (original) | first and last stills share `cx, cy, size, camera`; the last removes one listed element |
| Gravity Character (original) | no still ever contains the character; every shot's `push.cx` drifts toward their empty place |
| Mirror Interval (original) | shot list of the second half generated from the first with roles swapped; the self-test diffs the two halves |
| Inherited Frame (original) | on a death event, the next shot copies `size, camera, push` from the dead character's signature shot |

## 5. The 5060 Ti budget

Proven on the borrowed 16 GB RTX 5060 Ti (v2 render, 2026-11-24, his words: "render and image
pixelation quality wise this is wonderful"):

| Setting | 14B profile (default) | 5B profile (fallback) |
|---|---|---|
| models | wan2.2 i2v high + low noise 14B fp8 scaled, lightx2v 4-step LoRAs (high and low), wan 2.1 VAE, umt5 fp8 | wan2.2 ti2v 5B fp16, wan 2.2 VAE, umt5 fp8 |
| steps / cfg / shift | 4 (split 2 and 2) / 1.0 / 5.0, euler, simple | 20 / 5.0 / 8.0, uni_pc, simple (draft 14 steps) |
| fps | 16, then minterpolate to 24 | 24 native |
| size | 1024x576 default, 832x480 draft, 1280x720 hq (tight) | 1280x704 (720p is 1280x704 for 5B) |
| max model frames per clip | 81 | 121 |
| memory | two 14 GB models swap on the card; under 32 GB system RAM it runs slowly | fits 8 GB cards |
| whole v2/v3 job | 402 to 403 model frames of clips at 1024x576 | |

Rules of thumb: write shots so the total of model frames stays near 400 per 18 s of film (about
22 model frames per finished second); the job times the first clip and prints the forecast. Stills
are cheap (5B, one frame). Plates and falls cost nothing on the GPU. Second takes (`--only S2b
--takes 2`) are how a bad clip is fixed; never edit times to hide one. The stitch runs on the
laptop CPU in about half an hour for 18 s at full size.

## 6. The job folder contract

What a job hands to the GPU machine (and to any agent running it), from `START_HERE.md`:

1. Numbered `.bat` files: setup once (finds the first job's ComfyUI and models, asks before any
   download), look first (stills, plates, a stitched first cut from stills), render all, stitch
   again. Each is resumable; finished pictures are kept and skipped.
2. Three sheets to judge before the long render: a storyboard sheet (one frame per shot, numbered),
   a cuts sheet (3 frames before and 5 after every cut), and a per-shot composite check
   (v3 `wall_behind_actor.jpg`). The judging tests are written in the README in plain words.
3. `picks.json` for seeds, takes and fallbacks. Prompts may be reworded; times never.
4. A `stitch_report.json` with `complete`, `cuts_landed`, `stray_jumps`, fall counts, drift.
   COMPLETE means every frame is a rendered picture; a stand-in anywhere means NOT COMPLETE.
5. A no-GPU self-test that validates every graph against ComfyUI's node definitions and runs the
   whole job against a fake ComfyUI, then stitches and checks cuts on their frames.
6. A "for an AI agent" section listing what it may and may not do.

Gotchas carried forward: no job module may be named `comfy.py` (ComfyUI's embedded Python has its
own); ffmpeg 9 has no `-vsync` (use `-fps_mode passthrough`); Python here needs `C:/` paths; Bash
heredocs mangle backslashes (write scripts with the Write tool); a previz without rendered frames
reads as "the job forgot the action", so every held frame carries a slate naming the action the GPU
will render.

## 7. Checklist before packing a job

- [ ] Every shot has `size, camera, verb, action, live, does, source, device`.
- [ ] Shots tile `frames` exactly; every cut has a transition with a `why`.
- [ ] Every clip prompt leads with the action, is under 100 words, says "static camera", and does
      not restate the still (doc 14).
- [ ] Every camera move is a stitch op with the overscan it needs.
- [ ] Every device named in `device` is in the spine and executable on its side.
- [ ] Plants have payoffs; the 180 rule holds across singles; the beat grid is one tempo.
- [ ] Model frames total is within budget; second takes are planned for hands and faces.
- [ ] Sound is data on the grid; silence and bridges are events; finish at minus 16 LUFS.
- [ ] Self-test passes with no GPU; the three sheets exist; START_HERE says what to judge.
