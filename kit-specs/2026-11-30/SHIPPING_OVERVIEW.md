# What we're shipping to the kit builder: overview (30 Nov 2026)

**One zip:** `handoff/JOB_kitspecs_2026-11-30.zip`. Share it by OneDrive link; it's too big for chat.
**The partner's job:** code the kits and the series generators to these specs. The owner only renders, with one command per episode or series.

## In the box
| File | What it is | Why it matters |
|---|---|---|
| `README.md` | Start here: the 4 kits ranked by expected views and interactions, the reference index and the build order | The "why" |
| `00_SHARED_UPGRADES.md` | **Build first.** The engine upgrades every kit uses. | Fixes the 3 complaints: lines sound read, visuals are rudimentary, stories are flat |
| `01_TOWN2.md` | TOWN 2.0, the look and audio (rank 1) | The format going "insanely viral" right now |
| `01b_TOWN_SCRIPT_BIBLE.md` | **New:** the writing system for In This Town | The scripts are what make these blow up |
| `02_PALS.md` | Wordless creature mini-dramas, **ASMR-first sound**, plus the POV-hand, giant-hand and COURTSIDE variants (rank 2) | The biggest like counts in the saves (Antu 4.8M, Bill 10.5M) |
| `03_DOUBLE_IT.md` | "Every punch is twice as strong" and "1 vs 10,000 cuts" physics sims (rank 3) | Pure Blender, strong comment wars |
| `04_YOU_DECIDE.md` | A "you just found $2M…" POV thriller where comments vote on Part 2 (rank 4) | The highest comment rate in the saves |
| `05_RENDER_CONTRACT.md` | What "done" means for the owner: commands, outputs, progress file, quality gates, hand-back | So you can just render |
| `refs/` | Contact sheets, transcripts and the 11 key reference videos from the saves, plus `refs/town/` (27 top In-this-town transcripts and sheets) | The bar to match |
| `research/` | Notes on storytelling, audio, animation, format performance and town trends | The sources behind every rule |

## The upgrades in one line each (`00`)
- **Story:** a beat sheet (rule → world gags → me → but → escalate → twist → loop), a linter that rejects "and then" lists, and required callbacks.
- **Voice:**
  - every line performed separately with its own emotion;
  - real comic pauses;
  - a designed voice per character, with lip-sync;
  - laughs, gasps and panting.
- **Acting:** a library of 80-120 motion-capture clips, each one landing on the exact word in the line, with an idle layer, anticipation and reaction cutaways.
- **Faces:** 16 expressions plus lip-sync shapes on every character.
- **Camera:** a move in every shot, the right shot size per beat, six flashy hook moves, impact shake and hit-stop, whip transitions.
- **Sets:** 12 or more props per set, joke signs, crowds of 60 or more, depth and lighting per beat.
- **Captions and overlays:** 2-4-word kinetic chunks with an accent word. **HUD cards blend with the scene and can't overlap** (already fixed in the current kit, and written up as rules for all kits).
- **Sound:**
  - sound effects placed automatically from the actions;
  - music cues that change with the story and drop for punchlines;
  - a mix chain to −14 LUFS;
  - a no-music export for adding trending audio in the app.
- **QA:** automatic checks plus a contact-sheet preview of every video in OneDrive, so you can judge it from your laptop.

## The In This Town bible in one breath (`01b`)
**Built from:**
- 262 Instagram reels: median 353k views, and 35% passed 1M;
- the 27 biggest transcribed word for word.

**What it contains:**
- **The 8 story engines that win:**
  1. trend satire;
  2. countdown resource;
  3. horror mystery;
  4. tearjerker reversal;
  5. absurd world tour;
  6. global escalation;
  7. famous origin in disguise;
  8. comment participation.
- **A line-by-line template with timings.**
- **Joke craft.**
- **Premise sources:**
  - live trends: huss, Krillion, the GTA 6 launch, the Hunger Games prequel film, slang, holidays;
  - 16 dystopia, movie and TV engines;
  - public-domain myths;
  - real life, exaggerated.
- **A recurring town (Brickdale)** with running gags and point-of-view flips. This is the model of thedrizzleshow, whose three reels from one shared town total 42M views.
- **Two full sample scripts:**
  - "One in a krillion": the trend plus comedy;
  - "Ten thousand hugs": the tearjerker.
- **A 10-episode season.**
- **A script QA checklist.**

## Build order and what you get back
1. **Shared upgrades.** Proof: T07 (huss) re-rendered next to the old one.
2. **TOWN 2.0** plus season 2 (T10-T19). The owner approves the scripts first.
3. **DOUBLE IT** plus 6 episodes.
4. **PALS** plus 6 episodes; needs the image model download.
5. **YOU DECIDE,** Part 1 of 3 stories.

**Each delivery comes back** as `RESULT_kits_<date>.zip`: kit_patch, CHANGES.md, proof videos and the new skills. Then push to GitHub.

## Decisions already made (so the partner doesn't have to ask)
- **Everything renders locally on the 5060 Ti.** No paid cloud tools (that includes Higgsfield).
- **No copyrighted characters, names or logos.** Borrow premises and structures only: famous-character sports becomes COURTSIDE with original characters; Marvel-style origin twists become public-domain myths.
- **The town lighting stays toned down** (the owner's T01 feedback).
- **For PALS, the ASMR sound is the priority:** build and judge it first.
- **Monetised cuts are 61 s or longer.** Short cuts are extra exports.
