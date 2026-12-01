# Kit build specs: 30 Nov 2026

**For:** the kit builder (partner).
**From:** the writer and owner.
**Goal:** build these kits and their series generators so the owner only has to run one command per episode, or one per series overnight, and gets finished, postable videos.

Everything renders locally on the owner's PC (RTX 5060 Ti 16 GB, Windows 11), using the shorts kit we already share: `C:\AI\shorts-kit`, which is also on GitHub. The kit already has these libraries and models:
- **Blender** 5.3 (Eevee)
- **Voice:** Qwen3-TTS, Kokoro and faster-whisper
- **Music:** ACE-Step
- **Finishing:** ffmpeg, Pillow and librosa
- **ComfyUI** with Wan 2.2 i2v 14B fp8, plus the lightx2v 4-step LoRAs, Wan 2.2 TI2V 5B, the umt5 text encoder and the Wan VAEs

The ComfyUI install already ships blueprints for Flux.2 Klein, Qwen-Image and Wan Animate. Those models are not downloaded yet.

---

## Why this exists: the owner's feedback on the current kits
1. **Audio:** the script and delivery need refinement. Lines sound read, not performed. There's no comic timing, no character voices, and too little sound design.
2. **Visuals are rudimentary:**
   - Characters slide between canned loops.
   - Faces never change.
   - Motion does not match what the line says.
   - Sets are sparse.
3. **Storytelling is flat:** episodes are lists of examples ("and then... and then...") instead of chains of cause and effect with a twist.

Also read `SHIPPING_OVERVIEW.md` for a one-page summary. A 30 Nov Instagram study of 262 In This Town reels found a median of 353k views, 35% over 1M and 20 over 5M; see `01b`.

Reading order:
1. `00_SHARED_UPGRADES.md` fixes these three problems once, in the shared engine, so every kit (including the existing IN THIS TOWN `T` and SIMULATED `W` series) benefits. **Build it first.**
2. The per-kit docs, in rank order.

---

## What was analysed
- **33 new posts in the owner's Instagram Saved,** downloaded and measured on 30 Nov 2026:
  - contact sheets
  - cut rate
  - word-timed transcripts
  - loudness, voice-over-music level, pitch and words per second

  Files are in `refs/`: `sheets/` (24 timestamped frames per reel), `transcripts/`, `video/` (the 11 key reels), `audio.json` and `meta.json`.
- **The 54 earlier saves** and the 170-video TikTok study from 29-30 Nov, in `Content Creation/research/SAVED_REELS_STYLES.md` and `reports/Viral animated Shorts formats.md`.
- **Fresh web research on 30 Nov,** in `research/`:
  - `storytelling.md`: structure, hooks, how viral animated accounts write
  - `audio.md`: TTS scripting, dialogue models, SFX, music, mix
  - `animation.md`: script-to-motion, mocap libraries, lip-sync, camera, AI hybrid
  - `format_performance.md`: how each format is trending, and platform and copyright risk
- **TikTok favourites were not included this round:** TikTok was signed out in the browser used for this. They can be added later with the same method.

## The ranking: which formats to build, for the most views and interactions

Each format was scored on four things:
- views and likes in the saves and the TikTok study
- comment and share pull
- whether it can be made locally at the quality of the reference
- whether it works as a series and can be monetised (60 s or more, original)

| Rank | Kit (doc) | Reference reels (likes on Instagram) | Why | Engine |
|---|---|---|---|---|
| **1** | **TOWN 2.0**, an upgrade of IN THIS TOWN (`01_TOWN2.md` + **`01b_TOWN_SCRIPT_BIBLE.md`**) | goopie.yt "In this town, no one has ever stepped outside" (352k likes, 986 comments, 2:04); noahsblockworld "In my town everyone plays GTA 6 except me... huzz" (80k); TikTok median for the format 1.3M views; the huss trend original 90.9M | The best-proven format in both the saves and the TikTok data. The kit and the series already exist, so the gap is quality, not concept. The huss trend is live now. | Blender (existing) plus the shared upgrades |
| **2** | **PALS**, wordless recurring-character creature mini-dramas (`02_PALS.md`) | antaryaan "Antu" the baby elephant (4.8M and 2.8M likes); zuni.hr POV-hand-and-"Bill" skits (10.5M and 5.9M); kidsfuntv giant hand fixes a tiny town (2.0M) | The biggest like counts in the saves. Wordless, so it works in every language. AI animal series are the fastest-growing story niche of 2026 (`format_performance.md`: #aistory 27× its 2025 share, median 115.8k views). | Character stills (Qwen-Image-Edit or Flux.2 Klein) → Wan 2.2 i2v 14B shots → **an ASMR sound system** (§3b, the owner's top priority for this kit) → music; no TTS |
| **3** | **DOUBLE IT**, escalation simulations (`03_DOUBLE_IT.md`) | polystoriesdaily "Every punch is twice as strong" (341k likes, **2,350 comments**); cutcountasmr "1 cut vs 10,000 cuts" (1.1M and 883k) | Pure Blender physics, which our pipeline is best at. An addictive counter that climbs. Comment wars ("he'd die at punch 3"). It upgrades the W kit. | Blender rigid body, cell fracture and particles, plus the `sim` kit and HUD |
| **4** | **YOU DECIDE**, a choose-your-path POV thriller (`04_YOU_DECIDE.md`) | saveo.house "You just took $2,000,000 off an airport carousel" (Part 1 of a vote series; **comments run to 8% of likes**, the highest ratio in the saves); the earlier saveo.house "You just stole $10M" (997k); plotshift (144k) | Comment votes ("Comment RUN or RETURN") decide Part 2, so every episode drives the next. Cheap to render and highly bingeable. | Illustrated stills (one consistent hero) + Ken-Burns / Wan i2v moves + code HUD and infographic cards + narration |

**Not recommended:**
- Higgsfield "Genjutsu" famous-character sports clips (Kung Fu Panda, LEGO Batman, Transformers). They have high reach but use copyrighted characters, and takedowns and demonetisation are documented (`format_performance.md`). The format itself (characters doing sports, a courtside phone POV) is built as the **COURTSIDE** variant in `02_PALS.md` §5b, using our own original characters.
- Food-world dioramas (minivers_41: 5-63k likes, 10 s). Too short to monetise and weak numbers.
- Fruit-cutting ASMR on its own. It peaked in 2025 and most clips run under 60 s. Its "1 vs 10,000" mechanic is kept inside DOUBLE IT.

## Build order and what "done" means
1. **`00_SHARED_UPGRADES.md`:** the acting engine, faces and lip-sync, camera grammar, kinetic captions, the audio engine and the story linter. Re-render one T and one W episode as proof.
2. **TOWN 2.0** and its 6-episode series.
3. **DOUBLE IT** and 6 episodes. Also port W02-W06 to it if the owner wants.
4. **PALS** and 6 episodes. Needs the image model download (about 20 GB).
5. **YOU DECIDE**, Part 1 of 3 stories, plus a script to make Part 2 from the winning vote.

**Done for each kit:**
- One command renders a finished `out\<ID>.mp4` + `out\<ID>.txt`. `RUN_SHORT.ps1 -Short <ID>` routes to the kit by the story's `look` key, and `RUN_BATCH` and `QUEUE_AFTER_BATCH` work unchanged.
- Progress goes to OneDrive `renders\RENDER_STATUS.txt`, as today.
- It passes that kit's acceptance checklist, and `05_RENDER_CONTRACT.md`, which has the global checklist.
- A `series\<name>\make_series.py` writes all 6 `story.json` files, and a skill `shorts-variant-<x>` documents it.
- The changes come back as a `RESULT_kits_<date>.zip` per `shorts-partner-handoff`.

## Reference index (in `refs/sheets`, `refs/video`, `refs/transcripts`)
| ID | Account | Likes | Length | Cuts (s/shot) | Voice (words/s, Hz, dB over music) | Use for |
|---|---|---|---|---|---|---|
| DgOiLtgt3zV | goopie.yt | 352k | 124.6 s | 2.3 | 3.13 wps, 182 Hz, +7.7 dB | TOWN 2.0 story and look (**the gold standard script**) |
| Df8dMAVNPKb | noahsblockworld | 80k | 89.5 s | 2.7 | 2.59 wps, 230 Hz, −1.2 dB (music as loud as voice) | TOWN 2.0 look, captions, huzz |
| De2R1FQRJve | zuni.hr | 10.5M | 15.1 s | one continuous take | short dialogue lines from the character | PALS, POV-hand variant |
| DfLDvI2T7QO | zuni.hr | 5.9M | 24.9 s | one take | dialogue, 231 Hz cartoon voice | PALS, POV-hand variant |
| DdaTC7vNd_7 | antaryaan | 4.8M | 26.6 s | 2.05 | wordless; grunts, cries, music | PALS, creature-duo variant |
| Dd5MvzxNLJC | antaryaan | 2.8M | 26.6 s | 3.3 | wordless | PALS |
| Dc8QfnmNuOs | kidsfuntvcartoonchannel | 2.0M | 24.2 s | 8.1 (3 scenes) | wordless | PALS, giant-hand variant |
| DdefgchowZB | mini_rescue1 | 34k | 21.5 s | continuous | wordless | PALS, giant-hand variant |
| DerDEV3DyBW | cutcountasmr | 1.1M | 28.6 s | continuous | ASMR SFX only | DOUBLE IT |
| De5jyRdO7lm | polystoriesdaily | 341k | 70.8 s | 3.2 | wordless, serif captions + HUD | DOUBLE IT |
| DgHU2o_h-Dx | saveo.house | 3.8k (new) | 99 s | 5.5 | 3.16 wps, 126 Hz, +5 dB | YOU DECIDE |
| Dfm3i2rzbIG | knotdbooks | 12k | 177 s | n/a | 3.47 wps | (2D vector explainer look, for later) |
| DgVpHzexl3t | bruno.ai.made.easy | n/a | 54 s | n/a | n/a | the "start at 70/100, stack peaks" story arc (in `00`) |

All loudness was measured at about −14 LUFS integrated, so keep our −14 LUFS master.
