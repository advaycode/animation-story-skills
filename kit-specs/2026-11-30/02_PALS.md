# 02: PALS (rank 2): wordless recurring-character creature mini-dramas

- **Look ID:** `pals`.
- **Series:** `series/pals/make_series.py`, episodes `P01`-`P06`.
- **Skill to write:** `shorts-variant-p-pals`.
- **Engine:** this is the one kit that uses **AI video** (local Wan 2.2), because the reference look is Pixar-quality fur, water and expression that Blender won't match in our time budget.

## 1. References
| Ref | Likes | What it is |
|---|---|---|
| `refs/video/DdaTC7vNd_7.mp4` antaryaan "Antu" | **4.8M** | A baby elephant and a duckling at a pond. Wordless, Pixar-like 3D, 12 cuts in 26.6 s (2.05 s per shot). The arc: duck owns the pond → Antu sucks up the water (prank) → duck sulks and cries → Antu, guilty, refills it with his trunk → duck smug again. The only text is a **punchline card at the end**: "Nobody wins against a crying baby". The caption says "Send this to the one who always wins with the pout." |
| `refs/video/Dd5MvzxNLJC.mp4` antaryaan | 2.8M | The same duo, prank → regret → make-up. Caption: "He soaked her twice. Then he fixed it. Send this to the one who always fluffs you back up." |
| `refs/video/De2R1FQRJve.mp4`, `DfLDvI2T7QO.mp4` zuni.hr | **10.5M / 5.9M** | **The POV-hand variant:** a first-person real-looking human arm helps a cartoon character, "Bill" (a red cap and a red toy car), in a dusk landscape. One continuous handheld take of 15-25 s. Bill has short voiced lines ("Hey, wait up!", "My back!"). Running gag: Bill always crashes or runs out of fuel and you rescue him. Captions: "Never ride with Bill. Never." |
| `refs/video/Dc8QfnmNuOs.mp4` kidsfuntv | 2.0M | **The giant-hand variant:** a huge human hand fixes a tiny 3D town (a sponge soaks up a mudslide, a tube of tar fills a cracked road, a fork lifts weeds off a lake) while tiny townsfolk cheer. Three 8 s scenes. |
| `refs/video/DdefgchowZB.mp4` mini_rescue1 | 34k | The same giant hand idea (vacuum trash off a beach, unclog a drain, fix a street lamp). |

## 2. What makes them work (rules for the writer and generator)
- **One emotional mini-arc in 20-30 s, no words:** status quo → **mischief or accident** → **someone is hurt or sad** (big wet eyes) → **guilt** → **repair or kindness** → **smug or happy button**.
- **Faces carry everything.** Every second shot is a close-up on a reaction (shock, a pout, tears, a smug squint).
- **A recurring named character** ("Antu", "Bill") with a fixed look and personality, so each post builds the brand.
- **A share caption that names a person:** "Send this to the one who ___." This is the main growth lever (DM shares rank highest on Instagram, `storytelling.md` §5).
- **A punchline card** in the last 2-3 s (white rounded sans, centred upper third).
- **Length:** the references run 15-27 s. For monetisation, make **61-75 s "triple" episodes**: three linked mini-arcs where arc 3 calls back to arc 1. Also export the best single arc as a 20-25 s cut for Reels, which doesn't need 60 s.

## 3. Pipeline (`kit/pals/`)
1. **Character bible, once per character:**
   - Generate a turnaround sheet with **Qwen-Image** (or Flux.2 Klein 4B; both have ComfyUI blueprints installed, but the models are not downloaded).
   - Then make 8-12 canonical stills per character with **Qwen-Image-Edit** (multi-reference): front, ¾, side, plus 6 emotions.
   - Store them in `kit/pals/cast/<name>/`. Every shot starts from these references, which keeps the character consistent.
   - Download: Qwen-Image or Flux.2 Klein, about 8-20 GB fp8. Check that it fits 16 GB. Use a GGUF Q5 or Q6 if needed.
2. **Shot keyframes:** for each shot, compose the start frame by image edit with the character refs, the set ref and the shot prompt (framing, emotion, action), at 720×1280.
   - Also make an **end frame** when the action has to land precisely (the trunk refilling the pond).
3. **Motion:** **Wan 2.2 i2v 14B fp8 + lightx2v 4-step LoRA** (installed): 81 frames at 16 fps (about 5 s), 720×1280 or 576×1024 for speed.
   - Use **first-last-frame** (FLF2V, blueprint present) when the end pose matters.
   - Write motion prompts as *one* clear action plus a camera move ("the baby elephant sucks water up with its trunk, the pond drains, slow push-in").
4. **Continuous-take variant (zuni):** chain clips using the last frame of clip N as the first frame of clip N+1. Hide the seams with handheld motion and a 2-frame crossfade. The aim is 15-25 s with no visible cuts.
5. **Upscale and interpolate:** RIFE to 30 fps (or 24), then upscale to 1080×1920 (Real-ESRGAN or the ComfyUI upscale model).
6. **Finish (`pals_post.py`):** a gentle filmic grade, the punchline card, a small @handle watermark, and the hook flash on frame 1.
7. **Audio (no narration). The ASMR system in §3b is the priority, and these are just the outlines:**
   - **Music:** ACE-Step, gentle-playful (pizzicato, marimba, ukulele) at about 100-120 bpm. Switch to a sad cue on the "hurt" beat and back to a happy cue on the repair. Music sits at the 0 dB reference.
   - **Creature vocals:** from the `00` §B3 library: coos, giggles, a whimper, a wail, a trumpet, quacks.
   - **Foley** on every action: splash, slurp, drip, footsteps on mud, a squeak.
   - **Optional:** HunyuanVideo-Foley for a rough first layer, then hand-placed hits.
   - **POV variant:** Bill's short voiced lines via Qwen3 VoiceDesign ("goofy middle-aged cartoon man, nasal, cheerful"), 1-6 words each, plus "you" breathing and effort grunts.
8. **Budget check:** at 4-step Wan 14B fp8 on a 5060 Ti, expect several minutes per 5 s clip. A 70 s episode is about 14-16 clips, which plus retakes is an **overnight-per-episode** job.
   - `RUN_SHORT` must cache each clip, and resume and retry per shot.
   - Write `qa` thumbnails per shot so bad clips can be re-queued with a new seed: `REDO_SHOTS.ps1 -Short P01 -Shots 4,7`.

## 3b. ASMR sound: the most important part of this kit
The owner's rule: **for the little-animal videos, the ASMR is what counts most.** The picture gets people to stop scrolling, but the sound keeps them watching, rewatching and sending the video to friends. Build the sound system first and judge every episode with headphones *and* on a phone speaker.

### What the references sound like (measured 30 Nov from `refs/video`)
| Reel | Sound events per second | Harmonic/percussive | Energy above 2 kHz | Loud vs quiet range | Stereo | Reading |
|---|---|---|---|---|---|---|
| Antu, pond (4.8M) | 3.1 | 1.5 (foley-led) | 38% | 25 dB | near mono | close, crisp foley carries it; soft music under it |
| Antu, soaked (2.8M) | 4.3 | 1.5 | 36% | 19 dB | near mono | the same |
| Giant hand, town (2.0M) | 1.7 | 5.2 (music-led) | 35% | 22 dB | near mono | music carries it, with a few big satisfying hits (sponge squelch, tar pour) |
| Giant hand, rescue (34k) | 2.6 | 8.0 | 40% | 16 dB | slight stereo | music plus vacuum and hose textures |
| cutcount ASMR (1.1M) | 4.5 | n/a | 24% | 88 dB (true silence between cuts) | near mono | pure ASMR, no music |

**Targets that follow from this (creature-duo episodes):**
- **3-4.5 distinct sound events per second.**
- **At least 35% of the sound energy above 2 kHz** (crisp, close detail).
- **A 18-25 dB range** between the room tone and the hero sounds.
- **Near-mono:** sounds sit on their object, panned at most ±0.3.
- **Music under the foley, never over it.**
- **Giant-hand episodes** may lean more on music (1.5-2.5 events per second), but every fix needs one big, satisfying hero sound.

### The rules
1. **Every visible contact makes a sound, on the exact frame,** within ±1 frame:
   - a trunk touching water;
   - a duck foot on mud;
   - a fork entering the pond;
   - fur brushing fur;
   - a sponge pressing down;
   - a drop landing.

   Silence on contact is the most noticeable mistake.
2. **Close-mic intimacy:** dry, detailed, as if the microphone were 5 cm from the action. No hall reverb; at most a tiny room (0.2-0.3 s, wet ≤10%) so it sits in the scene.
3. **One hero sound per episode.** This is the signature satisfying sound: the trunk slurping the pond, the sponge squelch, the tar glug.
   - Give it the most layers, the loudest peak and **0.3-0.5 s of silence before it** (pull the music down by 12 dB or to zero).
   - Repeat it at the payoff, and that repeat becomes the loop point.
4. **Creature mouth sounds are ASMR too:** tiny breaths, sniffles, a sneeze, a kiss, giggles, a hiccup, munching and the gulp. Use small, close, high-detail versions; they matter more than loud cartoon sounds.
5. **Contrast:**
   - quiet room tone (birds far away, the water lapping) at about −40 dB;
   - small details at −22 to −16 dB;
   - hero sounds peaking near −6 to −3 dB before limiting;
   - this keeps the 18-25 dB range.

   Never let a steady music bed fill in the quiet moments.
6. **Texture over time:** pours, slurps, vacuums and hoses are continuous textures that need movement.
   - Automate their volume and filter with the on-screen action: the slurp gets brighter as the water drains and ends in a gurgle.
   - Never loop one static sample.
7. **Round-robin:** never reuse the exact same sample twice in a row. Keep 5 or more variants per sound, plus random pitch ±5% and a start offset of 0-20 ms.

### Sound palette to build (`kit/sfx/asmr/<material>/<action>_NN.wav`, 5+ variants each)
| Group | Sounds |
|---|---|
| **Water** | drip, plop, trickle, pour, splash (small and big), slurp, gulp, bubble, gurgle, spray, lap, wring |
| **Wet / sticky** | mud squish, sponge squeeze, slime stretch, tar glug, honey drip, suction pop |
| **Soft** | fur rustle, feather fluff, cloth brush, blanket flop, pillow squash |
| **Food** | crunch (apple, cracker), munch, chew, nibble, peel, slice, fork twirl, sip |
| **Small hard** | pebble click, twig snap, shell tap, wood knock, ceramic clink, glass tink |
| **Tools (giant hand)** | glue-tube squeeze, brush strokes, tweezers, vacuum (start, run, stop), hose (on, run, off), hairdryer, tape pull, screwdriver turns, bulb click and hum |
| **Creature mouth** (per character, from the `00` §B3 vocal library) | breath in/out, sniff, sneeze, giggle, coo, whimper, sob, hiccup, kiss, yawn, a contented hum |
| **Ambience beds** | jungle pond, garden, kitchen tabletop (giant hand), tiny-town street with tiny crowd murmur |

**Where the sounds come from, in order of preference:**
1. **Record our own.** A phone close to real water, food, a sponge or slime in a quiet room is the best ASMR source and is 100% ours. Write a one-page recording guide: phone in airplane mode, 5-10 cm away, 10 takes each, trimmed with a 50 ms tail.
2. **Freesound CC0 and the Sonniss GDC bundles** (commercial use, no credit needed). Log licences in `LICENSES.md`.
3. **Local generation, only to fill gaps:**
   - Stable Audio Open **Small** (Stability Community License; check our revenue tier);
   - video-to-audio (MMAudio, HunyuanVideo-Foley) for a rough draft layer. **Check both weight licences before monetised use;** some are non-commercial.
   - **Not** TangoFlux, Stable Audio Open 1.0 or BBC sounds (non-commercial).

### Engine: `kit/pals/asmr.py`
1. **The event list per shot** is written by the series generator from the shot's action, and the writer can adjust it:
   ```json
   "asmr": [{"t":0.40,"snd":"water/slurp","len":1.6,"gain":-4,"pan":0.1,"hero":true},
            {"t":0.55,"snd":"mouth/antu_breath_in","gain":-18},
            {"t":2.10,"snd":"water/drip","gain":-20,"repeat":{"every":0.35,"jitter":0.08,"n":4}}]
   ```
2. **Contact frames come from the video,** not a guess, because AI clips never move exactly as prompted:
   - compute optical-flow motion energy per frame in the region where the contact happens (the shot can give a rough `roi` box);
   - snap each event to the nearest motion peak or velocity reversal within ±0.25 s;
   - write the snapped times to `work/asmr_events.json` so they can be inspected.
3. **Layering:** each hero event plays 2-3 layers: a transient (the click or plop), a body (the water or squish) and a tail (drips or settle). Detail events play one layer.
4. **Processing chain (ffmpeg or pedalboard):**
   - **Per event:** high-pass 60 Hz (keep lows on heavy squishes and thumps), a +3 to +4 dB presence boost at 3-6 kHz, a light transient shaper, soft saturation 1-2 dB.
   - **Foley bus:** gentle compression 2:1 with slow attack (to keep transients), a de-esser only above 8 kHz if harsh.
   - **Music bus:** sidechain duck under foley hero events by 6-10 dB (attack 5 ms, release 300 ms). Duck under creature vocals by 4 dB.
   - **Master:** −14 LUFS, true peak ≤ −1 dBTP.

     Loudness normalisation will lift the quiet parts, so check the range afterwards (≥18 dB, p95-p10 of the short-term RMS).
5. **Music role:** soft and sparse (pizzicato, marimba, music box, ukulele), sitting **8-12 dB under the foley peaks**.
   - It changes cue on the emotional turn (the hurt beat) and **drops out for every hero sound.**
   - For giant-hand episodes the music can sit 4-6 dB under the hero sounds.
6. **Exports:**
   - `<ID>.mp4` (the full mix);
   - `<ID>_asmr.mp4` (foley and creature vocals only, no music) for the "sound on" ASMR audience and for adding trending audio in the app.

### ASMR acceptance checks (automatic, in `_qa.txt`)
- Event density is 3-4.5 per second for duos, or 1.5-2.5 per second for giant hand; there are no sound-free stretches longer than 1.2 s while something moves on screen.
- At least 35% of the energy is above 2 kHz.
- The range (p95-p10 short-term RMS) is 18 dB or more.
- Every contact event sits within ±1 frame of its snapped motion peak.
- The hero sound has a pre-gap of 0.3 s or more with music at least 12 dB down.
- **The owner's check:** with eyes closed you can tell what is happening from the sound alone.

## 4. story.json shape (sketch)
```json
{"look":"pals", "cast":["antu","pip"], "set":"jungle_pond",
 "arcs":[{"name":"prank"},{"name":"revenge"},{"name":"make_up"}],
 "shots":[
  {"start":"pip floating happily in the turquoise pond, sunlit jungle, 3/4 close", "motion":"pip paddles and smiles, gentle bob, slow push-in", "dur":2.5, "sfx":["water_lap","duck_coo"]},
  {"start":"antu close-up, mischievous eyes looking down at the pond", "motion":"antu's eyes narrow, trunk curls up", "dur":2.0, "vo":"antu_giggle"},
  ...],
 "card":"Nobody wins against a crying baby",
 "caption":"Send this to the one who always wins with the pout.",
 "music":[{"from":0,"cue":"playful pizzicato"},{"from":12.5,"cue":"sad solo cello"},{"from":19,"cue":"happy ukulele"}]}
```

## 5. Series to generate (`P01`-`P06`)
These are original characters only, with no IP.
- **Duo A, "Momo & Pip":** a baby hippo (big, clumsy, guilty-sweet) and a tiny baby chick (bossy, dramatic crier). 3 episodes:
  - **P01 "The Puddle":** Momo flops into Pip's puddle and empties it. Pip cries. Momo carries water in his mouth, cheek-full, a hundred times. Card: "Big hearts make big splashes".
  - **P02 "The Last Berry":** Pip hides the last berry. Momo is sad. Pip guiltily shares it, then eats it anyway. Card: "Sharing is caring (almost)".
  - **P03 "Bath Day":** Momo makes bubbles, Pip floats away on one, and Momo rescues her.
- **The POV buddy, "Gus":** a cartoon old man in a tiny tractor, with you as the real-looking hand, at golden hour. 2 episodes:
  - **P04 "Out of gas again":** you pour fuel from a jerry can, Gus speeds off, then runs out again.
  - **P05 "The Hill":** Gus flips at the hilltop, you flip the tractor back, and he says "Not the hill again."
- **The giant hand, "Tiny Fix":**
  - **P06:** three fixes in a tiny town, each with an everyday object: a sponge soaks up a flood, a glue stick fixes a cracked bridge, a hairdryer dries the laundry square. The townsfolk cheer, and the last shot pulls back to reveal the whole town on a kitchen table.

## 5b. Variant "COURTSIDE": the Higgsfield/Genjutsu look, with original characters
The owner likes the Higgsfield Genjutsu clips (Kung Fu Panda, LEGO Batman and Transformers playing basketball: 150k-800k likes). We copy the **format**, not the characters.

**The format:**
- **Look:** a famous-feeling animated character playing an NBA-style game in a real-looking arena.
- **Camera:** shot like a fan's phone from courtside, with blurred heads and raised hands in the foreground, handheld and following the play.
- **Length:** 10-20 s, one continuous take, ending on a big dunk or block and a celebration.
- **Sound:** crowd roar and sneaker squeaks.

**How we build it:**
1. Use the **PALS cast**, or a new mascot cast (a chunky panda-like bear, a tall robot, a brick-built hero; all original designs).
2. Make a **courtside start frame** by image edit: the character in a real arena, crowd heads in the foreground.
3. Use Wan 2.2 i2v, chained into a 10-20 s take: dribble → drive → dunk → celebrate (FLF2V for the dunk pose).
4. Add the audio: an arena crowd bed, ball bounces on contact frames, squeaks, a buzzer, and a roar on the dunk.
5. **Monetisation:** make a "Part" series by stringing 4-5 plays into a 61-70 s "game" with a scoreboard overlay (from `overlay.py`). Single plays are the Reels cut.

**Never use** a studio's character, name, logo, team or arena branding. The owner's account must own everything in the frame.

## 6. Acceptance checklist
- [ ] The same character is recognisable in every shot, and a side-by-side board of all shots passes the owner's eye check.
- [ ] No warping hands or melted faces in the final cut. Re-roll any shot with artefacts (`REDO_SHOTS`).
- [ ] **Every ASMR check in §3b passes,** and every shot has contact sounds within ±1 frame, plus creature mouth sounds on at least half the close-ups. The owner listens with headphones and on a phone speaker before anything else is reviewed.
- [ ] A music cue change on the hurt beat and on the repair beat.
- [ ] Punchline card plus a "Send this to the one who..." caption in `out\<ID>.txt`.
- [ ] Both versions: the 61-75 s triple episode and a 20-25 s single-arc cut (`out\<ID>_short.mp4`).
- [ ] An AI-content label reminder in `out\<ID>.txt` (TikTok and YouTube require disclosure of realistic AI). This look is stylised, but the POV hand is realistic.
