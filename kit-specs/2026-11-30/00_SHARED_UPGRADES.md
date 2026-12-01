# 00: Shared engine upgrades (build first)

These fix the owner's three complaints (audio and script, rudimentary visuals, flat story) once, in the shared kit, so TOWN, SIM and every new kit inherit them.

**The rules:**
- Everything is additive to `story.json`. Old stories must still render.
- New keys get sensible defaults.
- Every number below is a starting value. Tune it against the reference reels in `refs/` by watching on a phone.

Sources are in `research/*.md`.

---

## A. Story engine: from "list of examples" to "chain of causes"

### A1. The beat sheet every narrated episode must follow (60-95 s)
This combines the storytelling research with the measured structure of goopie.yt's "no one has ever stepped outside" (`refs/transcripts/DgOiLtgt3zV.txt`), which is the model script.

| Time | Beat | What it must do | goopie example |
|---|---|---|---|
| 0-2 s | **HOOK** | The rule or impossible image, **shown and said at once**. It starts "at 70 out of 100": the story is already underway. 5-10 spoken words; 8 or more words inside the first 3 s (all top reels measured 8-9). | "In this town, nobody has ever been outside." |
| 2-12 s | **WORLD** | 3-4 *specific, concrete, funny* facts about the rule. Numbers and names, never generic. Each one is a visible gag. | "144 floors, one staircase, one window." "He's carrying a couch to floor 90. He left on Monday." "The elevator has been *coming soon* for 200 years." |
| 12-20 s | **ME** | The hero by name and their place in the rule. | "My name is Eli. I was born on floor 60." |
| ~20-35 s | **THE LAW** | The rule's dark side or price. The status quo nobody questions. | "The air out there kills you in ten seconds. Nobody asks questions." |
| ~35-45 s | **INCITING ODDITY** | **"But..."**: one small impossible thing breaks the pattern. | "But last month, something fell down the staircase... It was green. And it was alive." |
| 45-75 s | **INVESTIGATE / ESCALATE** | **"So..." / "Therefore..."**: the hero acts, and each action causes the next. Rule of three, and each step is bigger. | watches the window → the cloud repeats every 40 min → climbs at night → a door: "Do not open. Ever. We mean it." |
| 75-90 s | **TWIST** | The rule is revealed as bigger or stranger than we thought. It recontextualises the hook. | "The sun had a cable. And the sky had stairs." |
| last 5-10 s | **LOOP / CLIFFHANGER + ASK** | The last line rhymes with the first line, or points to Part N+1, plus a question that is easy to answer in a comment. | "In this town, nobody has ever been outside... if somebody knocks under your floor tonight, please open." |

**Peaks:** the "modern arc" from `DgVpHzexl3t` says don't build to one climax. Stack peaks:
- a dopamine spike every 5-7 s (a gag, a reveal or a number);
- a re-hook line at about 15 s and about 30 s ("But then...").

### A2. Writing rules (enforce in `kit/lint_story.py`; warnings, or errors where marked)
1. **No "and then" (error).** Each beat line must start with, or imply, *but / so / therefore / because / until*. The linter flags lines starting "And", "Then" or "Also" after line 3.
2. **Specificity.** At least 1 concrete number, name or object per 2 lines. Flag lines with none of: a digit, a capitalised name, a cast name or a prop.
3. **Show what you say.** Every line has one visible action (see C) that *is* the line's meaning. The linter errors if a shot has no `acts` and no camera move.
4. **Short lines.** 3-12 words; the median top reel is 6-8. Split anything longer into two shots.
5. **Deadpan gag pattern.** A setup line, then a short flat punch line (2-5 words), then a beat of silence (`pause_after: 0.4-0.6`), then a sting or SFX. Example: "She has never seen floor 99." / "Too many stairs."
6. **Callbacks.** At least one detail from the WORLD beat must pay off later (the elevator, the poster of grass).
7. **End ask.** Not "follow for more" but a *choice* or a *dare*: "Comment the floor you'd live on." The owner's rule is one clear CTA in the last 3 s.
8. **Hook.** 8 words or fewer on screen, the strongest image on frame 1, plus white flash and title slam (already in post).
9. **Length.** 61-95 s narrated (TikTok Creator Rewards needs over 60 s); 40-75 s for wordless kits.

### A3. Story metadata to add to `story.json`
```json
"beats": [ {"name":"HOOK","shots":[0]}, {"name":"WORLD","shots":[1,2,3,4]}, ... ],
"callbacks": [ {"setup_shot":3, "payoff_shot":14} ],
"ask": "Comment the floor you'd live on"
```
The linter checks that the beats are in order, the timing windows (from timing.py output) are met, and every callback has a payoff.

---

## B. Voice and script delivery (audio complaint, part 1)

### B1. Per-line performance, not one instruct for the whole episode
Today `tts.py` uses one `instruct` for the whole episode. Change it to **one TTS call per line**, each with its own direction.

```json
{"line":"Too many stairs.", "speaker":"me", "instruct":"deadpan, flat, slightly tired, short", "pause_before":0.15, "pause_after":0.5}
```
- **Qwen3-TTS** (already installed) takes plain-language direction per call. Keep a small vocabulary so it stays consistent:
  `excited, deadpan, whisper, scared, shouting, crying, smug, panting, sarcastic, amazed, sad, determined`
- **Pauses are inserted as real silence in the concat step,** never left to punctuation. Defaults:
  - 0.12 s between lines in a run;
  - 0.35 s at a sentence that ends a beat;
  - 0.5 s after a punch line, during which the **music ducks a further 6 dB or cuts**.
- **Pace targets (measured):**
  - narrated story: **3.0-3.2 words/s** (goopie 3.13, saveo 3.16, our town kid 3.0);
  - emotional or reveal lines: 2.2-2.6;
  - the first 3 s: 8 words or more.

  If a generated line comes out more than 15% slower than target, time-stretch it up to 1.12× with `rubberband` or `atempo`. Beyond that, re-generate it.
- **Takes:**
  1. Generate 2 takes for every line marked `"important": true` (hooks, punches, twists).
  2. Choose with a cheap score: prefer the take whose duration is closest to target and whose pitch range is wider (librosa pyin).
  3. Then check pronunciation by transcribing with faster-whisper; the word error rate must be 0.

### B2. Character voices and dialogue
- Today everything is one narrator. TOWN, PALS and YOU DECIDE need **2-4 distinct voices**: the hero narrator, a rival, a parent, the police, and "Bill"-style sidekicks.
- **Plan:** use **Qwen3-TTS VoiceDesign** once per character to design a voice from a text description, then save a 10-15 s reference wav to `kit/voices/<series>/<character>.wav`. All of that character's lines then use voice cloning from that reference, which keeps them consistent across episodes.
- **Optional, for intense emotion lines** (screams, sobbing): IndexTTS2 with an emotion reference clip. Its licence is bilibili's own, so check it before monetising (`audio.md`).
- **Story key:**
  ```json
  "voices": {"me":{"design":"bright 12-year-old boy, energetic, slight rasp"}, "brock":{"design":"older teen bully, nasal, smug"}}
  ```
  Per shot, `"speaker":"brock"`. Narrator lines and in-scene dialogue can interleave.
- **Lip-sync** follows the speaker (see D2).

### B3. Non-verbal vocals (laughs, gasps, panting, creature sounds)
- **Laughs, gasps and sighs:** generate them as their own short TTS calls with instruct ("a short surprised gasp", "out-of-breath laugh"). Cache them per character in `kit/voices/<series>/nv/<character>_<kind>_<n>.wav`, then reuse and jitter them (±1 semitone, ±10% speed).
- **Huss and panting chant:** loop one breath sample with ±0.5 st pitch and ±30 ms timing jitter, synced to the stomp or rep animation.
- **Creature gibberish** (PALS): text → `gibberify`-style pronounceable nonsense → Qwen3 voice → pitch +4 to +7 st → formant-preserving shift. Or the Animalese method (random syllable samples). Babies, ducks and elephants need: **coo, giggle, whimper, wail, huff, trumpet, quack-laugh**. Library them per character.

---

## C. Acting engine: motion that matches the script (the visuals complaint)

**Problem:** the cast plays canned loops (`walk`, `wave`, `panic`) that run for the whole shot, regardless of the words.
**Fix:** a timed action track per shot, aligned to word timestamps.

### C1. Clip library
1. Rename the blocky rig's bones to the **Mixamo naming convention** (`mixamorig:Hips`, ...) so any Mixamo clip retargets with no per-clip work.
2. Download about 80-120 Mixamo clips as FBX, without skin, at 30 fps:
   - **Locomotion:** walk, run, sneak, tiptoe, jog, sprint, stop, turn180, jump, fall, getup, climb ladder, climb stairs, swim.
   - **Gestures:** point, wave, clap, shrug, facepalm, thumbs up, fist pump, head shake, nod, cross arms, scratch head, count on fingers.
   - **Emotions:** cheer, celebrate dance, cry, sulk, laugh, scared, shocked step back, angry stomp, defeated kneel, faint.
   - **Sport:** dribble, shoot, dunk, kick, header, punch combo, block, push-up, squat, lift, run with ball.
   - **Work:** carry box, push heavy, pull rope, type, phone call, eat, drink, sleep, sit, stand up, lie down.
   - **Interaction:** handshake, high five, hug, give/take item, push, trip.
3. Retarget them with the free GPL Blender extension "Retarget" (KBS-DEV, supports Blender 5) or a short script. Bake them into **`kit/anim/clips.blend`** as Actions named `verb` or `verb_variant`.
4. **Licensing:**
   - Mixamo is royalty-free in finished video. Don't redistribute the raw FBX in public repos; keep `clips.blend` in the private repo or in OneDrive.
   - CMU mocap (cgspeed BVH) is a fallback for extra motions.
   - Text-to-motion models (HY-Motion via the ComfyUI-HY-Motion1 node, NVIDIA Kimodo) are **offline fallbacks only.** Generate once, retarget, and save into `clips.blend`. Check the licence before each is used in monetised output (`animation.md`).

### C2. The action track: new per-shot key `acts`
```json
"acts": [
  {"who":"me",   "do":"climb_stairs", "at":"climbed",  "loop":true},
  {"who":"me",   "do":"look_up",      "at":"top",      "face":"amazed"},
  {"who":"brock","do":"laugh",        "at":0.4,        "face":"smug"},
  {"who":"crowd","do":"cheer",        "at":"boom"}
]
```
- **`at`** is a word in the shot's line, matched against timing.py's word timestamps, or seconds from shot start. **The clip's key pose lands 2-4 frames before the word** (animators lead the sound).
- **Layering:** clips go on the NLA.
  - An **always-on idle layer** sits under everything: breathing, a weight shift, and a blink every 2-5 s.
  - Action strips blend in and out over 4-6 frames.
  - Loop clips run until the next act.
- **Procedural polish, applied automatically:**
  - **Anticipation:** a 3-frame counter-move before each big action.
  - **Overshoot:** 8% past the end pose, settling over 6 frames.
  - **Squash and stretch** on the head for jumps and landings.
  - **Secondary motion:** springs on hair, capes and antennae.
  - **Crowd variety:** a random start-frame offset and ±10% speed per crowd member, so they never move in sync.
- **Verb mapping:**
  - A default dictionary `kit/anim/verbs.json` maps narration verbs to clips ("dribbled" → `dribble`, "laughed" → `laugh`, "climbed" → `climb_stairs`).
  - The series generator can auto-fill `acts` from the line's verbs, and the writer overrides where needed.
  - The linter warns when a line has an action verb with no matching act.
- **Reaction cutaways:**
  - After any line containing a loud or surprising word, flagged `"react":true` or caught by the linter's list ("boom", "exploded", "screamed", "$100,000"), insert a 0.6-0.9 s close-up of a bystander reacting (shocked, laughing).
  - The cutaway uses its own camera and steals no narration time.

### C3. Props that interact
- Props parent to the hand bone during the act (`"hold":"ball"`). A ball has a dribble path, a shot arc, and a bounce on contact.
- **New prop types:**
  - phone (shows a screen texture)
  - sign held up
  - money stack (cash bundles fly out)
  - trophy
  - bag
  - food plate
  - couch (carried by two people)
  - scoreboard with live numbers
- **Physics for chaos beats:** rigid-body throws, falls and collapses, cached per shot (`"physics": [{"obj":"car","impulse":[0,8,4],"at":"flipped"}]`).

---

## D. Faces: the biggest visible upgrade

Every reference reel that feels alive has changing faces. noahsblockworld's blocky heads have **eyebrows, eye shapes and mouth shapes** that change per line: angry brows at "I was different", the open-mouthed "O" of shock. goopie uses huge close-ups of the face with wide eyes.

### D1. A texture-swap face atlas
- **Atlas:** each face is one material whose texture is an atlas, 4×4 or 8×8 cells of 256 px.
  - **Expressions:** neutral, happy, big grin, laugh, sad, crying, angry, smug, scared, shocked, determined, sleepy, wink, disgusted, love, dizzy.
  - **Eyes**, as their own layer or row: open, half, closed (for the blink), wide.
  - **Mouths**, as their own layer: the Rhubarb visemes **A B C D E F G H X**.
- An integer custom property drives the UV offset (`face_expr`, `face_mouth`, `face_eyes`), keyed with constant interpolation.
- Generate the atlas procedurally from `kit/faces.py`, which already draws faces with Pillow, so every cast member gets the full set for free.

### D2. Lip-sync
- Run **Rhubarb Lip Sync** (MIT, a CLI) on each line wav.
- It outputs timed visemes; key them onto `face_mouth` for the shot's `speaker`.
- When the speaker is off-screen narration, use the "talking-head close-up rule" below, or don't animate.

### D3. Expression track
Per shot: `"face":{"me":"determined"}`, or per act as in C2. Defaults come from the line's `instruct` emotion (excited → big grin, scared → scared). Also:
- Blinks are automatic.
- Eyes **look at** the current speaker or the action (an aim constraint to a target empty).

---

## E. Camera grammar: motion in every shot, and the right shot for each line

- **Shot sizes** cycle with intent, not at random:
  - **ECU face** for emotions and punches (goopie leans on these);
  - **MCU** for dialogue;
  - **WIDE** for world facts;
  - **POV** (first-person, hands in frame) for discoveries;
  - **TOP-DOWN** for crowds and maps;
  - **LOW HERO** for the win.
- **Default mapping by beat:**
  - HOOK = the most spectacular wide or POV, with a fast push-in;
  - WORLD = a different wide or medium per fact;
  - ME = MCU, then ECU;
  - TWIST = a slow push-in to ECU, then a reveal wide.
- **Moves:** every shot has one move (push-in, pull-out, truck, orbit, crane, handheld drift). Never static for longer than 0.8 s.
- **Impact kit:** on `"hit":true` words, all of these together:
  - a 4-frame camera shake (decay 0.85);
  - a 2-frame hit-stop (frozen pose);
  - a 1-frame white or inverted impact frame;
  - an SFX hit;
  - a caption pop.
- **Transitions:**
  - whip pan with directional blur (0.2 s) when the location changes;
  - match cut on the action when it doesn't;
  - the existing white flash on frame 1.
- **Cut rate:** narrated kits 2.1-2.7 s per shot (goopie 2.3, noahs 2.7, TikTok median 2.1). Never let a single shot exceed 4 s without a camera move change inside it.
- **Speed ramps** for sport and action beats: 1.0 → 0.3 → 1.0 around the hit word.
- **Motion blur on** (Eevee, shutter 0.5) for anything fast.

---

## F. Set richness (the "rudimentary" look)

Measured from the reference sheets:
- **goopie's interiors:** bunting, a chalkboard with the rule written on it, hanging plants, fairy lights, signs ("ELEVATOR: COMING SOON", "DO NOT OPEN. EVER. WE MEAN IT."), floor-number plaques over heads, a vault door.
- **noahs:** a "TOWN CUP / WINNER GETS $100,000" poster, a dense stadium crowd, scoreboards, houses with depth.

**Rules:**
1. **At least 12 dressing props in frame for every set,** chosen from a set-dressing library: bunting, posters, plants, lamps, crates, benches, trash cans, cones, bikes, cars, fences, trees, street lights, shop awnings, windows with lit interiors.
2. **Every episode gets 2-4 in-world signs written from the script** (the signs.py textures already exist). Use them for jokes, not only labels.
3. **Floating labels above heads** (numbers, names, counters) when the rule is numeric (goopie: 60, 100).
4. **Depth:** a foreground element (out-of-focus prop or crowd shoulder), a midground subject and a background with atmospheric fog. Depth of field on by default (f/2.8 equivalent on MCU and ECU).
5. **Lighting per beat:**
   - the WORLD beat in warm daylight;
   - the LAW or mystery beat darker, with cooler fill;
   - the TWIST beat with a strong colour change: green outside light, red alarm, night.
6. **Crowds:** at least 60 instanced extras in stadium and square shots, with variety from C2.

---

## G. Kinetic captions

These replace one-word captions for narrated kits. Keep the current `caption_mode` values working and add `"chunk"`.
- **Chunks of 2-4 words** (noahs style), centred at about 62% of frame height, safe from the UI.
- **Font:** a heavy rounded sans; white fill, an 8-10 px dark stroke and a soft drop shadow.
- **One accent word per chunk:** yellow #FFD23F or orange #FF8A1F. Picked by the writer (`"accent":"word"`) or automatically: the number, the name, or the verb from the act.
- **Pop-in:** scale 0.85 → 1.05 → 1.0 over 5 frames on each chunk. The accent word gets an extra bounce.
- **On `hit` words:** a big single-word slam (1.6× scale, a slight rotation of ±4°, a shake).
- **Numbers count up** when they first appear ($100,000 rolls up over 0.4 s).

### G2. On-screen cards and HUD must blend in and never overlap (owner feedback, 30 Nov)
The owner said the cards and counters at the top "look odd" and "sometimes overlap". In the finished T04 and W04 renders:
- **Town:**
  - The counter was white text floating on the sky.
  - "IN THIS TOWN" was tiny and loose.
  - A neon-green PART pill matched nothing else in the frame.
  - All three sat over heads and clouds with no backing.
- **Sim:**
  - The countdown printed "0:1134.247" instead of 18:54.
  - The SIMULATED label could collide with the readout.
  - The red key word vanished on light fog.

**Fixed in the current kit on 30 Nov** (keep these behaviours, and extend them to every new kit):
- `kit/post.py`, the "bar" HUD style:
  - It is the default when `caption_mode` is `word`, and can be set with `story.hud_style: "bar" | "classic"`.
  - **One rounded top bar** (y 168-296) holds the series name (left), the counter (centre: a small label over a big yellow number that pops when it changes) and a yellow PART chip (right).
  - The bar's **fill colour is sampled from the scene behind it** and darkened, so it takes on the colour of the sky or room.
  - An **adaptive scrim** darkens the band only as much as the scene's brightness needs.
  - The layout is measured, so the label shrinks before it can touch the side items.
- `kit/sim_post.py`:
  - The countdown uses real clock formats (1:02:05, 18:54.2, then 0:04.377 for the last minute).
  - The series/part label is right-aligned on the readout's row.
  - A soft top-down shade sits behind the readout, and an adaptive scrim behind the caption band; neither shows on dark shots.
  - The accent red is slightly brighter.

**Rules for all kits (put them in a shared `kit/overlay.py`):**
1. **Layout from a slot map, never free positions.** Each overlay type owns a slot:
   - `top_bar` y 168-296
   - `top_left_readout`
   - `centre_card`
   - `caption` y 1150-1460
   - `end_card`

   Two overlays may share a frame only if their slots don't intersect. Use a debug render (`--preview --slots`) that draws the slot boxes.
2. **Measure everything.** Shrink the text to fit its slot, then wrap it. Never let text run past the 60 px side margins.
3. **Colour comes from the scene.**
   - Panels take a darkened tint of the pixels behind them (scene colour × 0.3, alpha 0.55-0.6).
   - Accents come from **one palette per series**: town yellow #FFDE30, sim red #F65844, decide orange #F26B1D.
   - Never introduce a colour that isn't in the series palette (the old neon green).
4. **Contrast is guaranteed, not hoped for.**
   - Compute the band's luminance and apply a soft scrim (gradient, no hard edges) until text contrast is at least 4.5:1.
   - On dark shots, apply nothing.
5. **Keep out of faces.** Optional but recommended: Blender can export a per-frame mask of character heads (an object-index pass). If a head intersects a slot, move the overlay to its alternate slot, or nudge the camera framing down in the stage spec.
6. **Motion matches the cut.** Overlays ease in over 4-6 frames and numbers roll. Cards slide in with a small overshoot, never a hard pop-on (except the frame-1 slam).
7. **QA:** `00` §I gets two new checks: an overlay-overlap check (slot intersections) and a contrast check (luminance behind the text).

---

## H. Audio engine (audio complaint, part 2)

### H1. Sound design is automatic, from the action track
Add `kit/sfx/`, a library of CC0 and commercial-safe sounds:
- **Freesound CC0** and **Sonniss GDC bundles,** both commercial use, no attribution needed.
- Keep a `LICENSES.md` per folder.
- **Do not use** TangoFlux, Stable Audio Open 1.0 or BBC sounds: they are non-commercial.

**Auto-spotting rules** (`kit/sfx_spot.py`, run after timing and before mix):

| Trigger | SFX |
|---|---|
| every cut | soft whoosh, −18 dB; a heavier whoosh on a whip pan |
| act `jump`, `land`, `fall` | jump cartoon boing / land thud / fall whistle + thud |
| act `dribble` | ball bounce on each contact frame |
| act `kick`, `punch`, `shoot`, `dunk`, or `hit:true` | impact, layered: a low thump plus a crack |
| caption number count-up | cash register or tick per step |
| crowd act `cheer`, `laugh`, `gasp` | a crowd bed of that type |
| footsteps (walk or run acts) | footsteps per contact frame, matched to the surface (grass, wood, tile) |
| a TWIST beat starts | riser for 1.5 s, then a sub-drop on the reveal |
| a punch line plus `pause_after` | a record scratch or music stop, then a comic sting |
| door, phone, money | foley from the library |

- **Ambience per set:** town birds, school hallway, stadium roar, underground hum, ocean. Run it at −28 dB under everything.
- **Optional:** HunyuanVideo-Foley as a rough first ambience pass on the rendered video (about 16 GB, or 8 GB with offload). Hand-placed library sounds still win on the key beats.

### H2. Music that follows the story
- **Cues per beat, not one bed:** ACE-Step generates 2-3 cues per episode from the story's `music` captions, keyed to beats.
  - Example: HOOK + WORLD = bouncy; LAW = tense, low; ESCALATE = driving; TWIST = a big swell or phonk drop; END = the hook theme reprised.
  - Crossfade over 0.5 s on the beat boundary, aligned to the nearest downbeat (librosa beat track).
- **Stops:** the music cuts to silence for 0.3-0.6 s before the twist line and on `pause_after` punch lines. Silence is the strongest SFX.
- **Levels (measured):**
  - voice over music: **+5 to +8 dB** for story narration (goopie +7.7, saveo +5.0);
  - TOWN huss and sport montages may run hot, like noahs (−1 dB), *only during montage lines without key information*;
  - wordless kits: music and SFX carry everything (0 dB reference).
- **Two exports** for each episode:
  1. `out\<ID>.mp4`, the full mix;
  2. `out\<ID>_nomusic.mp4`, voice + SFX only, so the owner can add a trending sound inside TikTok or Instagram.

### H3. Mix chain (ffmpeg, per stem)
- **Voice:** high-pass 90 Hz; de-ess at 5-7 kHz (−4 dB); compressor 3:1 with −18 dB threshold; presence +2 dB at 3 kHz.
- **Music:** high-pass 40 Hz; sidechain duck under the voice, attack 10 ms, release 250 ms.
- **Master:** −14 LUFS integrated, true peak ≤ −1 dBTP (every reference measured −14.0 to −14.5).
- **Check** the mono fold-down and a phone-speaker EQ preview (`look_test` can add an `--phone` flag).

---

## I. Automated QA, run at the end of RUN_SHORT

Write `work\qa.json` and copy a one-line summary into RENDER_STATUS. Fail the render, or flag it, when:
- **Motion:** any 1.0 s window has mean optical-flow motion below a threshold (frozen shot), or there is a camera move missing.
- **Clipping:** more than 10% of pixels clipped in any shot (the brightness problem we had on T01).
- **Captions:** caption boxes outside the 1080×1920 safe area (top 220 px and bottom 380 px are UI).
- **Loudness:** off −14 ±1 LUFS, or a true peak above −1.
- **Words:** a word error rate above 0 between the script and a faster-whisper transcript of the final mix.
- **Length:** shorter than 61 s on narrated kits.

**Owner-visible preview:** `out\<ID>_board.jpg` is a 6×4 contact sheet of the finished video, like the ones in `refs/sheets/`. The owner can then judge an episode from their laptop in OneDrive without downloading the video.

---

## J. Apply to the existing series
After A-I land:
1. Port T01-T09 to the new keys: `acts`, `face`, `speaker`, `beats`, chunk captions.
2. Re-render **T07 out_partying** as the proof episode. It is the huss episode with the most action.
3. Port W01-W06 to DOUBLE IT conventions where it fits (`03_DOUBLE_IT.md`).

The owner judges the proof against goopie and noahs (`refs/video/`) at phone size.
