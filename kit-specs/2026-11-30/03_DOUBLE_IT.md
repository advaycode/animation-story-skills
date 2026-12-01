# 03: DOUBLE IT (rank 3): escalation simulations in Blender

- **Look ID:** `double`; it extends `kit/sim.py` and `kit/sim_post.py`.
- **Series:** `series/double_it/make_series.py`, episodes `D2-01` to `D2-06`. Pick the ID prefix you like, but avoid clashing with Doomsday's `D`.
- **Skill to write:** `shorts-variant-x-double-it`.

## 1. References
| Ref | Likes | What it is |
|---|---|---|
| `refs/video/De5jyRdO7lm.mp4` polystoriesdaily "Every punch is twice as strong as the last one" | 341k, **2,350 comments** | 70.8 s, wordless, 21 cuts (3.2 s per shot). Voxel/blocky boxers in an arena with a pixel crowd. The HUD is top-left: "PUNCH ENERGY **150 J**" with a sub-label ("A NORMAL PUNCH · PUNCH #1"), a red "×2 EVERY PUNCH" tag, and an **italic serif caption** for each punch explaining it ("Punch #9: He crosses the arena at highway speed"). The escalation runs through real comparisons: heavyweight KO → bounces off the ropes at 17 mph → through the wall at 140 mph → the sound barrier, windows shatter → Mach 4 → a lightning bolt, the roof goes → escape velocity, he's leaving Earth → 19 t of TNT, the arena is gone → 2.5 kt → **20 kilotons, a nuclear bomb** (a mushroom cloud). |
| `refs/video/DerDEV3DyBW.mp4` cutcountasmr "1 Cut vs 10,000 Cuts" | **1.1M** | 28.6 s, one continuous shot. An avocado floats over a cutting board, and a big label climbs "1 Cut → 10 Cuts → 100 Cuts → 1,000 → 10,000" with a small live "93 / 100" counter. Knives fly through on wireframe cut lines; the pieces fall into a pile, which gets finer each round. Satisfying sound: a knife whoosh plus a wet chop per cut, accelerating into a buzz. |
| Earlier W kit (W01-W06) | n/a | Our existing SIM look: faceless mannequins, letter-spaced readout, serif caption with a red accent word. |

## 2. Why rank 3
- **It plays to Blender's strengths:** rigid-body physics, cell fracture, particles and instancing. Nothing needs AI, everything is repeatable, and it renders fast.
- **The counter is an engine for retention.** Every 3 s the number doubles and something visibly worse happens, which is a built-in "therefore" (`storytelling.md`: "each readout change is a turn").
- **Comment bait that isn't cheap.** People argue the physics ("he'd be dead at punch 3") and suggest the next "every X doubles". polystories got 2,350 comments on 341k likes.

## 3. Format rules
1. **Premise:** "Every ___ is twice as ___ as the last one." Or "1 ___ vs 10,000 ___" (the ASMR family).
2. **Frame 1** shows the hook question as a big serif title over the arena or scene ("What would happen if every punch was doubled?") with flash and slam. The first doubling lands **by 3 s**.
3. **The doubling schedule** is chosen so the episode reaches a **real-world comparison every 1-2 steps**: highway speed, sound barrier, lightning, TNT tonnes, nuclear, asteroid, the Sun.
   - The comparisons are computed in Python from real physics (E = ½mv², TNT = 4.184 GJ/t), never invented.
   - Store the facts in the story as `facts` with a source note.
4. **Each step has two parts:**
   - a **visible consequence** that is bigger than the last (the object moves faster or further, the environment breaks more);
   - a **serif caption** of 6-12 words with one accent word in red.
5. **Pacing:** steps 1-5 at about 3 s each; later steps **skip** doublings ("Punch #20...") to keep about 3 s per beat. The climax is held for 4-5 s.
6. **Ending:** the absurd final state (Earth cracked, a black hole), a hard cut to black, and an **end card question**: "At which punch would you stop it? Comment the number." Or "What should we double next?"
7. **Length:** 61-75 s, wordless, music + SFX + captions.

## 4. Engine work (`kit/double.py` on top of `sim.py`)
- **Characters:** blocky voxel people like polystories, or our faceless mannequins. Add a voxel crowd (instanced, 500 or more, with colour variety and per-instance cheer offsets).
- **Physics per step:** a scripted impulse on the target from the computed energy (clamped and stylised). Rigid-body world with cached bakes per shot.
- **Destruction toolkit:**
  - Cell Fracture or a Geometry Nodes Voronoi fracture for walls, rings, roofs and buildings;
  - a shockwave ring (expanding torus with refraction or heat);
  - a glass-shatter particle burst;
  - dust or smoke volumes;
  - debris instancing;
  - a mushroom cloud (volume shader with an animated noise column and cap);
  - a sonic boom cone;
  - plasma trails (emissive streak + bloom);
  - a city block grid for the wide shots (procedural buildings, already partly in `sim.py`).
- **Cutting family:** voxel-remesh slicing.
  1. Boolean cuts along generated planes.
  2. At high counts, swap to a pre-diced instanced mesh, so the "10,000 cuts" step is instances, not real booleans.
  3. A knife array follows the cut planes with motion blur.
- **Cameras:** fixed hero angle for steps 1-3, then follow-cams on the flying object, a satellite wide shot for the city scale, and a slow-motion ramp on each new record.
- **HUD (`sim_post.py`, new `hud.type: "doubler"`):**
  - top-left big number (e.g. `9.83 million J`), formatted with units;
  - a small caps sub-label (`LAUNCH SPEED: MACH 1.4 · PUNCH #17`);
  - a red pill tag (`×2 EVERY PUNCH`);
  - the number **rolls up** between steps (0.4 s ease-out) with a tick SFX.
- **ASMR mode** (`"asmr": true`): a single continuous shot, a big centred label ("1,000 Cuts"), a small live "n / N" counter, and no music, only layered cutting sounds accelerating into a texture.

## 5. Audio
- **Music:** orchestral or electronic tension that **grows with the counter**.
  - Use ACE-Step with 3 cues (calm → driving → epic). Raise the bed 1 dB every 3 steps.
  - Drop all music for 0.5 s before the final step, then a sub-boom.
- **SFX per step, scaled by energy:**
  - punch thump → crack → whoosh → sonic boom → thunder → explosion → nuclear rumble with a high-pitched ring;
  - crowd gasps early, crowd screams later, then silence after the blast (only wind).
- **ASMR family:** knife-swish plus a wet chop per cut. Above 20 cuts per second, crossfade to a granular "buzz" built from the same samples.

## 6. Series to generate
1. "Every punch is twice as strong as the last one": our own version, with a different arena and our own comparisons.
2. "Every jump is twice as high as the last one": trampoline → rooftops → clouds → the ISS → the Moon.
3. "Every scream is twice as loud": the library ("shh") → a stadium → windows → an earthquake.
4. "1 slice vs 10,000 slices: watermelon" (ASMR mode).
5. "Every step is twice as long": a walk across town → country → ocean → orbit.
6. "Every second, the ball gets twice as heavy": a basketball game that ends in a black hole.

Optional: port W01-W06 premises that fit ("100 m tall" → "Every day you grow twice as tall").

## 7. Acceptance checklist
- [ ] The first doubling happens in 3 s or less, there's a visible consequence on every step, and no step lasts more than 4 s except the climax.
- [ ] Every number and comparison is computed and correct to within 10%; check the `facts` list in `story.json`.
- [ ] The HUD number rolls with a tick, the red ×2 tag is present, the serif caption has a red accent word, and everything stays inside the safe area.
- [ ] At least 3 destruction types per episode, and physics bakes are cached so a re-render reuses them.
- [ ] Music grows, there's a pre-climax silence, and the end card has a comment question.
- [ ] The ASMR episode is one continuous shot with sound that accelerates.
