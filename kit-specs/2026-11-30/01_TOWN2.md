# 01: TOWN 2.0 (rank 1): upgrade IN THIS TOWN to reference quality

- **Look ID:** `town2`; existing story keys keep working.
- **Series:** `series/in_this_town2/make_series.py`, episodes `T10`-`T15`.
- **Skill to write:** `shorts-variant-t2-town` (supersedes `shorts-variant-t-in-this-town`).
- **Prerequisite:** `00_SHARED_UPGRADES.md` must be built first: acting engine, faces, lip-sync, chunk captions, SFX and music cues.

## 1. References: what to match (watch these at phone size first)
| Ref | What to take |
|---|---|
| `refs/video/DgOiLtgt3zV.mp4` goopie.yt (352k likes, 986 comments, 124.6 s) | **The story bar.** See the beat sheet in `00` §A1. The look is Roblox-style blocky with very rich interiors (bunting, chalkboards with the rule on them, signs with jokes, floor numbers floating over heads). It uses a lot of **POV shots**, extreme close-ups of a big-eyed face and a hero with a shirt logo (a star). It opens on a **flashy hook frame**: a spiral zoom up a 144-floor stairwell. 53 cuts, 2.3 s per shot. |
| `refs/video/Df8dMAVNPKb.mp4` noahsblockworld (80k, 89.5 s) | **The look bar for outdoor and sport.** Blender-like blocky toy town, soft sun, **expressive 2D faces on cube heads** (eyebrows, open mouths), white chunk captions with an orange or yellow accent word, a poster prop ("TOWN CUP WINNER GETS $100,000"), and a big stadium crowd. A real story: underdog → tournament → last-second goal → "the whole town started playing football again". The crowd chants "Huzz!" |
| `research/trend2026/huss/` (from the last round) | The huss trend: catchphrase, panting chant, blue hoodie hero. |

## 2. Look spec
- **Characters:** keep the cube-head blocky rig. Add:
  - **The D1 face atlas** with 16 expressions and 9 visemes.
  - A hero outfit with **one bold logo** (a star, a number) for instant recognition.
  - **Per-series hair meshes:** 6 styles (spiky, curly, cap, beanie, bun, flat).
  - Slightly bigger heads, about 1.15× the current size, for readable faces in close-up.
- **Lighting:** keep the toned-down settings the owner approved after T01 (exposure −0.75, sun 2.6, bloom 0.3, 3-8% clipped).
  - Add soft AO and a warm/cool key/fill.
  - Interiors: practical lights (lamps, fairy lights) with bloom on the lights only.
- **Sets:** upgrade every existing set (town, town_square, school, home, kitchen, night_town, hills, street_shop, stadium_town, bank, court) to at least 12 dressing props each (`00` §F). Add these new sets:
  - `stairwell` (a tall spiral, for spectacular hooks);
  - `underground` (floors and corridors);
  - `vault_door` (a "DO NOT OPEN" style reveal door);
  - `bus` (interior);
  - `living_room_tv` (couch + TV, for "everyone plays X");
  - `town_hall_stage` (the mayor's announcements);
  - `police_station`;
  - `hospital`;
  - `rooftop_night`.
- **Hook shots library:** these are not in the current kit, and the owner insists the hook be flashy. Create 6 reusable camera moves for frame 1:
  - spiral zoom down or up a vertical space;
  - a crash-zoom from sky to face;
  - a whip-around 360 of the square;
  - a drone dive into a window;
  - fast dolly through a crowd to the hero;
  - an explode-in (the camera flies back from the action).

  Each takes 1.5-2.5 s with motion blur, the white flash, a title slam and an impact SFX.

## 3. Audio spec
- **Narrator:**
  - The hero kid via Qwen3 VoiceDesign: "bright 11-13 year old boy, energetic, slightly raspy, American", then cloned for every line.
  - Target 3.0-3.2 words/s, a pitch of about 180-230 Hz (goopie 182 Hz, noahs 230 Hz) and an expressive range of 13 semitones or more.
- **Supporting voices:** the rival (Brock), mom, the mayor, the police officer, the coach and a grandma, each designed once.
- **Dialogue:** in-scene lines are lip-synced on the speaker.
- **Music cues:**
  - **Normal episodes:** HOOK/WORLD bouncy kids-pop or chiptune at 112-129 bpm; LAW/mystery a low synth pad; ESCALATE driving drums; TWIST a swell; END the hook theme reprised.
  - **Huss episodes:** phonk / jersey club; the crowd chant "HUSS! HUSS! HUSS!" layered with stomps.
- **SFX:** auto-spotted (`00` §H1), plus stings for gags: boing, record scratch, cash, crowd laugh, sad trombone.

## 4-5. Story, scripts and the series → see `01b_TOWN_SCRIPT_BIBLE.md`
The writing system replaces the earlier T10-T15 loglines:
- data from 262 reels;
- the 8 story engines;
- the line-by-line template;
- trend, dystopia and myth premise sources;
- the Brickdale franchise;
- two sample scripts;
- the 10-episode season;
- script QA.

The look and audio in §2-3 stay as they are. Add these visual needs from the bible:
- an on-screen **countdown counter** for engine B episodes (the existing HUD counter, popping each step);
- **glowing wrist and chest numbers** on characters (an emissive text decal);
- a **"sinking into the ground"** effect (a boolean or displacement ground mask);
- **ghost hands** (a transparent material swap);
- a **hospital/NICU set** and a **town clock tower set**;
- **signs that quote earlier episodes** (callbacks).

## 6. Acceptance checklist (on top of `05`)
- [ ] Frame 1 is one of the six hook moves, with a flash, a slam and an impact. The hook is spoken and on screen within 2 s.
- [ ] Every shot has at least one `act` whose key pose lands on its word (±3 frames). A random check of 10 shots must pass.
- [ ] Faces change expression at least once every 2 shots, and lip-sync is visible on every in-scene speaking shot.
- [ ] 12 or more dressing props per set and 2 or more joke signs per episode; the stadium has 60 or more extras.
- [ ] At least 3 shot sizes per 10 shots, at least one POV per episode, and ECU on every emotional peak.
- [ ] Cut rate is 2.1-2.7 s per shot and every shot has a camera move.
- [ ] Voice sits 5-8 dB over the music (montages excepted), at −14 LUFS, and the music drops on at least 2 punch lines.
- [ ] Story lint passes, **including the `--town` checks in `01b` §10**.
- [ ] T07 (huss) re-rendered with TOWN 2.0 looks closer to noahs than to the old T07 when the owner compares them side by side.
