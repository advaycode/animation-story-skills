# Doomsday Shorts: series bible

Ten Shorts before **Avengers: Doomsday (December 18, 2026)** and two after it. Everything an episode needs
is in `authoring/spec.py`; this file is the "why" and the rules every episode follows.
GPU steps: `START_HERE.md` (top of the job folder). Frame-exact films: `job/films/<ID>.json`. Readable, with every prompt: `docs/02_SCREENPLAY_<ID>.md`.

---

## 1. What the plan is built on (research, 2026-11-28)

| Evidence | What it proved | Used for |
|---|---|---|
| storytelling101tv (12.5k followers): Doctor Doom origin as an "In this town" fable, **469k likes = 21× its median** (Nov 18); Loki fable 309k = 14× | a Marvel villain origin told as a blocky-3D fable beats a tiny account's median by 21× **right now** | Style A, the whole fable structure |
| onetwistlater, polystoriesdaily, _paradox_pixel, polyguystories, dr.almostright | the "What if / In this town" low-poly narrated genre is exploding on new, small accounts (medians 204k to 842k likes) | the format is doing the work |
| frachecu "Spider-Man in 1min" (1M likes) | a whole saga in 60 s, chibi 2D, **no words**, music-led | Style B |
| JP Kloess 12.7M (923×), RecapToon 4.2M, Talkin' Bout 8.4M on YouTube | demand for "everything before Doomsday" is real and peaking | the series topic |
| Cartoon Tofu's one-movie Marvel recaps: 300–1,700 views | "Avengers 2012 in 2 minutes" is dead; people want the threads Doomsday depends on | one *thread* per episode, never one old movie |
| ReelMimic `analyze.py` + Whisper on 10 references (`../research/styles/`) | shot counts, lengths, camera moves, tempo, peaks, transcripts | every number in sections 3 and 4 |

## 2. The series

**Name:** *Doomsday, as told in Sixteen Hills* (Style A) and *in 1 minute* (Style B). Our town is
**Sixteen Hills** (a nod to Earth-616). It recurs in every Style A episode, with the same three kids.

**Our running gag (ours, not the reference's):** every Style A episode opens with the town's rule and three
examples: **Priya, Marcus, then Gus**. Gus always gets the joke ("Gus called his goldfish. It didn't pick
up."). Viewers learn the pattern by episode 2 and wait for Gus. Gus is also the mascot of Style B.

| Release | ID | Style | Episode | Narrator | Length |
|---|---|---|---|---|---|
| Dec 3 | A01 | A | Who is Doctor Doom? (the boy the town turned away) | Victor | ~79 s |
| Dec 4 | B02 | B | The Multiverse Saga in 1 minute | none | 38 s |
| Dec 6 | A02 | A | The Snap, explained | Peter | ~59 s |
| Dec 7 | B01 | B | The Infinity Saga in 1 minute | none | 46 s |
| Dec 9 | A03 | A | Why Loki is holding the multiverse | Loki | ~59 s |
| Dec 10 | A04 | A | What is an Incursion? | Stephen Strange | ~50 s |
| Dec 12 | A05 | A | The Fantastic Four, by the guy made of rocks | Ben | ~60 s |
| Dec 13 | A06 | A | Thunderbolts*: how the leftovers became the New Avengers | Yelena | ~50 s |
| Dec 15 | A07 | A | Why the X-Men are in Doomsday | Charles | ~51 s |
| Dec 16 | B03 | B | Who's in Doomsday (every confirmed team) | none | 26 s |
| Dec 20 | B04 | B | Avengers: Doomsday in 1 minute | none | written after release |
| Dec 22 | A08 | A | The Doomsday ending, as a Sixteen Hills fable | tbd | written after release |

Lengths are planned from the script at the references' speaking rate; they lock to the real voice in stage 1.
**Doom goes first** because it's the proven subject in this exact format, and the Doom/RDJ question is the most
searched one right now.

## 3. Style A: "In this town" blocky 3D fable (exact numbers)

Measured from the Doom and Loki references: 72 s and 68 s; 48 shots at 1.5 s mean (0.6 to 6.8 s);
**96% of shots have a moving camera, almost all a slow push-in**, with a fast push or pull on emphasis and
a slight roll on 1 shot in 5; 83 to 92 BPM; narration 3.2 words a second; the drawing changes on ones.

**The fable skeleton.** Every Style A episode follows it; the spec's shot order *is* this table:

| Beat | Share of runtime | What happens | Our rule |
|---|---|---|---|
| The rule | 0–8% | "In this town, ___." Two lines, the town's magic law | concrete, visual, one sentence |
| Three examples | 8–16% | Priya, Marcus, Gus; the third is the joke | Gus. Always Gus |
| "My name is ___." | ~16% | first person from here on | the narrator is the Marvel character |
| The turn | 16–45% | the rule turns against the narrator; it piles up; one person stays kind | 3 escalations, each worse |
| The motto | 45–55% | a line said to them that becomes their creed | it comes back at the end |
| Time skip | ~55% | "Twenty years later," / "Then one night," | always a card or a hard cut to black |
| The reveal | 60–85% | the look switches from cute blocky to the dark detailed final form; rhymed or chant-like lines on black cards | the loudest moment of the episode; silence first |
| The callback | 85–92% | one line paying off a line from the first half | — |
| The tease and the loop | 92–100% | the Doomsday thread (green light, a cloaked masked figure), then the opening line again, so the video loops | the last frame matches the first |

**Look:**
- **Day:** pastel blocky town, soft warm GI, shallow depth of field.
- **Night:** moonlight blue with warm windows.
- **Dark (the reveal):** snow, deep green and charcoal, green rim light, volumetric green glow.
- **Memory:** warm golden vignette.

The **hero** shots (the final form) are the only detailed models; everything else stays blocky. The exact
prompt strings are `style_lock` in each film.json.

**Camera** (stitch ops on a 20% overscan, cubic ease in and out):
- `push_s` 1.00→1.05, `push_m` 1.00→1.10, `push_f` 1.00→1.18
- `pull_*` are the same moves in reverse
- `roll_l` / `roll_r` add ±2°

Wan clips are told "Static camera" every time; the stitch owns every move (doc 14 rule).

**Cuts:**
- Hard cuts on the beat grid (80 BPM, 18 frames).
- A 2-frame white flash on explosions and snaps.
- A black card for every time skip.
- No dissolves.

**Captions:**
- One word at a time, **yellow #FFD93B, Montserrat Black 900, 96 px tall at 1080 wide, 9 px black outline**, centred, baseline at y = 1400 (73% down; clear of Instagram's bottom 20%).
- Each word pops in over 3 frames (scale 1.15 → 1.0).
- Cards: **white Montserrat Black 120 px on pure black**, revealed word by word on the voice.
- Planned timings are in `captions.srt`; the stitch re-times them from whisperX on the real voice.

**Voice:**
- One narrator per episode, first person, calm and slightly wistful, never shouting. Kokoro voice and speed are in each film.json; Chatterbox, with the given exaggeration, is the upgrade.
- The reveal lines are the same voice, 6% slower, with a large-hall reverb (pre-delay 30 ms, decay 2.2 s, wet 25%).
- Second voices (Reed in A01) are marked `[REED]` in the spec.

## 4. Style B: chibi 2D "in 1 minute" (exact numbers)

Measured from frachecu's "Spider-Man in 1min":
- 60 s, 28 shots, 2.15 s mean (0.8 to 5.2 s).
- **73% of shots locked off**, with whip-pans and fast push/roll moves at the beat changes.
- 112 BPM; 3 spoken words in the whole reel.

**Look:**
- Characters are chibi with **head = 55% of height**, flat fills, a 4 px dark outline (#2B2B2B) and dot eyes with one highlight.
- The background is **cream paper (#F3EAD9) with a faint grain**, and scenery is drawn as **pale pencil lines (#B9A99A, 2 px)**. Never full-colour backgrounds.
- One colour shift per emotional beat: grey paper for loss, purple wash for Thanos and Doom, a white flash for a snap.

**Grammar:**
- One event = 2 to 4 beats.
- **Comic stickers** on every hit (PEEW!, SNAP!, THWIP!), drawn hand-lettered, popping 0.9→1.15→1.0 over 6 frames.
- Thought bubbles with faces, never logos.
- "POP" line-ups introduce a team, one character per half-beat.
- Transitions: cut, whip (8 frames, motion blur), walk-in, flash.
- The camera is mostly static; `push_s` / `push_m` / `pull_m` only where the spec says.

**Production:**
- Code-drawn SVG cutout rigs (no GPU).
- One rig per character (`CAST_B`): head, torso, two arms (2 segments), two legs, swap mouths (6) and eyes (5).
- Rendered by the HyperFrames free core or lemo-opuscar's page renderer at 1080×1920, 24 fps.
- Music: original 120 BPM, light and comic (pizzicato, glockenspiel, claps, kick), with a stop on every SNAP.

## 5. Characters and sets (Style A kit)

**The blocky body:**

| Part | Size |
|---|---|
| Head cube | 1.0 |
| Torso | 1.0 wide × 1.1 tall × 0.55 deep |
| Arms | 0.35 × 1.0, one elbow bend |
| Legs | 0.42 × 0.95 |
| Hands | mitten blocks with a separate thumb |

- Faces are **painted decals**, swapped per shot:
  - eyes (open, wide, half, closed, crying, angry)
  - brows (neutral, raised, worried, angry, sad)
  - mouths (closed, smile, grin, open, frown, gasp, shout, tight)
- Hair is a block mesh per character.
- Materials are matte plastic (roughness 0.55), plus one fabric material for cloaks and capes so they move in Wan.

**Cast:** 49 characters with exact descriptions in `authoring/spec.py` → `CAST_A`. Build them in this order (by episode):

| Episode | Characters |
|---|---|
| Recurring | Priya, Marcus, Gus |
| A01 | Victor (kid, teen, hooded), Mother, Reed (teen, adult), Doom (hero model) |
| A02 | Tony, Peter (kid, teen), Thanos |
| A03 | Loki, Loki the King (hero), Mobius, clerk, purple-robed man, Sylvie |
| A04 | Strange, dark Strange, Clea |
| A05 | Reed, Sue, Johnny, Ben, Franklin, Surfer, Galactus |
| A06 | Valentina, Yelena, Red Guardian, Walker, Ghost, Bucky, Bob, Sentry |
| A07 | Charles, Erik, Cyclops, Mystique, Nightcrawler, Beast, Gambit, Deadpool, Wolverine |

**Sets:** 22, described in `SETS_A`. Sixteen Hills is one Blender file with named cameras per set. Every
outdoor set has a snow variant and a night variant (the reveal needs them).

**Rules for the kit:**
- No logos, emblems or chest symbols.
- No real actor's face anywhere.
- Doom's mask and the other heroes are our own caricatures in our own style.

## 6. Music and sound cue sheet

`music` tags in the spec, at the episode's tempo, all original (ACE-Step 1.5 locally, or soundkit synthesis):

| Tag | Style A | Level |
|---|---|---|
| `bed` | music box + pizzicato strings, D minor leaning to F major, gentle | −22 LUFS under voice |
| `cut` | the music stops for the rest of the shot (comic beat or a held breath) | silence |
| `build` | low string ostinato, rising every bar | −20 |
| `sad` | solo piano, sparse | −22 |
| `drone` | sustained low strings + sub | −24 |
| `swell` | 2-beat riser into the next shot | rising |
| `drop` | **the reveal: choir + big drums + full strings, the loudest moment of the film** | about +12 dB over the bed |
| `hit` | one orchestral hit, then silence | peak |
| `none` | silence | — |

The two rules from the research (LESSONS.md L009/L010):
- **Silence comes before every reveal.** The shot before each `drop` or `hit` is `none` or `cut`.
- **Every visible action has a sound** (the `sfx` lists).

Check every finished episode with `reel_audio.py`: the biggest rise must sit on the `drop` shot, and the
level must move at least 10 dB.

## 7. Posting

- **Caption:** the episode's hook line, then "Part N of the Doomsday Saga. Follow for the next one." End
  with "Unofficial fan recap. Not affiliated with Marvel or Disney. Doctor Doom's origin follows the comics."
  (A01 only).
- **Hashtags (5):** #avengersdoomsday #doomsday #marvel #mcu #animation, plus the character tag (#doctordoom,
  #loki…).
- **AI labels:** switch on Instagram's AI label; tick "altered or synthetic content" on YouTube.
- **Post times:** 6–8 pm local, one a day per the calendar. Cross-post to YouTube Shorts and TikTok the same
  day.
- **Cover frame:** the first frame. It matches the last frame, so the loop works on autoplay.

## 8. Rules (IP, facts, safety)

1. **Our own art only.** No film footage, stills, Marvel music, logos, title cards or fonts. No real actor's
   likeness, including in AI renders: the hero models are masked, stylised or our caricatures.
2. **Facts are locked.** Each episode's `facts` list is what the story may claim. Anything after a film's
   release that isn't on Marvel's own pages stays out (Brand New Day's Doomsday ties are rumours, so B02
   says only that Peter is alone). B03 uses only Marvel's official cast list; recheck it on Dec 14.
3. **Jokes are free, plot facts aren't.** The fable changes *how* it's told (a radio tower, a wall of stars),
   never *what happened*.
4. **Not legal advice:** fan recaps of Marvel are common at millions of views, but a claim is possible. These
   rules keep the work transformative and clearly unofficial.
