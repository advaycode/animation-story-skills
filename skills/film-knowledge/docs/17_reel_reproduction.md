# 17. Reel reproduction: from a reel he sends to a job the 5060 Ti can render

"Send you reels and you can reproduce or produce with extreme quality." Reproduce means: the same
grammar (shot count, cut rhythm, sizes, moves, where the hook lands, how the twist is staged, how
captions arrive), a new story, new people, new set, our own look. Never the reference's footage,
art, script, palette or branding (memory `feedback_reference_style`). If the reel shows a different
KIND of thing from what we have (clay people, not fruit), we build that kind.

## 1. Study first, with the tools that exist

1. `python ~/.claude/skills/yt-watch/scripts/yt_watch.py "<url or file>"` runs in reel mode for
   an upright video under 3 minutes: it cuts the reel at its cuts and writes `watch.md` (Rhythm
   block, shot table, words filed per shot) and `shots.json` with, per shot: `n, start, end, len,
   kind (start|cut|soft|join), cut (score), motion, said`. Frames: first and last picture of every
   shot plus interior frames for long shots, 8 per contact sheet. `--strip a-b` pulls a moment
   frame by frame (a caption popping in, a cut on action). `--res 1080` for small on-screen text.
2. Read every sheet. Confirm the `?` and `join` rows by eye; generated edits with dissolves lose
   about a third of their joins to the detector.
3. If the reel is a reference for his own story videos, the write-up goes where
   `<clay-stories>/research/reels/README.md` says (one breakdown per reel,
   then `PATTERNS.md`), not into a Learned/YouTube note. A pattern becomes a rule only after three
   reels from two creators show it.

## 2. The breakdown: what to extract from a reel

Fill this table from `shots.json`, the sheets and the audio. Every row maps onto a film.json field,
so the breakdown IS the first draft of the job.

| Column | From | Becomes |
|---|---|---|
| shot n, in, out, len | shots.json | `in_ms`, `out_ms` on our beat grid (re-quantised, see 4) |
| how entered (cut / join / soft) | shots.json `kind` + sheets | `transitions[].kind` (hard cut, dissolve, swipe, hidden cut) |
| size (EWS..ECU) | the `in` frame | `size`, the Wan shot-size word in the still prompt |
| angle, composition | the `in` frame | still prompt slots (doc 07); `facing` for the 180 rule |
| subject count and who speaks | frames + `said` | `character` sheet; one speaker per clip |
| action inside the shot | `in` vs `out` frame + motion score | `verb`, `does` (the clip prompt) |
| camera move inside the shot | motion score + strip frames | `camera`; stitch op from doc 08 or "static" |
| light and palette | frames | `style`, `negative`, `grade` (doc 09, 10); derive OUR look, never copy theirs |
| words spoken, words per second | `said`, Rhythm | the script; VO timing via Kokoro + Whisper cues (`scripts/voiceover.py`) |
| caption style: when it appears, where, how many words, highlight | strip frames | caption events in the stitch (top 12% and bottom 25% are UI zones) |
| sound: music, beat, cut-on-beat, silence drops, SFX | audio + Rhythm loudness | `audio` data on the grid; `mute` events |
| hook (first 3 s): what is seen, what is heard, the question raised | shot 1 + `said` | S0 design (doc 13 and doc 05 Cold Open) |
| twist / turn: which shot, how staged (reaction first or reveal first) | shot table | the midpoint or reveal shot and its reaction insert |
| ending: loop, cliffhanger, finished, CTA | last shots | ending device (doc 05); ours is a finished ending unless asked |
| views, likes, comments, sound name | yt-watch metadata | goes in the breakdown, not the film |

## 3. What to copy and what to change

Copy (grammar): shot count within plus or minus 20%, median shot length, where the first cut
lands, size ladder (wide, medium, close pattern), the ratio of talking shots to silent shots, where
the reel goes silent, where captions arrive, whether cuts land on the beat, the position of the
twist as a fraction of runtime, the kind of ending.

Change (content): everybody and everything on screen, the words, the place, the palette, the music,
the title. Derive a look from OUR subject with the LOOKS.md sheet (`../docs/LOOKS.md`). If the
reel's genre is new to us (clay people, screenlife, found footage), build that genre with our own
assets; a new coat on old assets was rejected (2026-11-23).

## 4. Re-quantising the rhythm

Reels are cut to a sound, not to a grid, so the measured cut times are irregular. Choose the tempo
that fits: tempo = 60 / median shot length times a small integer, rounded to a common bpm (80, 90,
100, 110, 120, 128, 140). Snap every cut to the nearest beat or half beat; keep the first cut
and the twist cut exactly where the ratio puts them. Check that no shot falls under 2 beats unless
it was a deliberate stutter in the reference. Write the result as `in_ms`/`out_ms` and let the
self-test assert the tiling.

## 5. From breakdown to job

1. Write the story (doc 16 if many; otherwise by hand) so that it has the same number of beats as
   the reel has shot groups.
2. Cast and set: `character` sentences (one each), the set in one sentence, the look (`style`,
   `clip_style`, `negative`) from LOOKS.md.
3. Stills: one T2V prompt per shot in the Wan slot order (doc 14 section 2), size and angle from the
   breakdown row, `{character}` and `{style}` substituted. Generate on the 5B model, judge the
   storyboard sheet, re-seed what is wrong.
4. Clips: a `does` per shot, under 100 words, static camera; moves from the breakdown become stitch
   ops with overscan (doc 15 section 4.2).
5. Captions: the reel's caption grammar as caption events (word-by-word highlight, two to four
   words per line, inside the safe zone), timed off the Whisper word cues like the mograph VO.
6. Sound: an original phrase on the same grid; cut-on-beat where the reel cut on beat; silence
   drops where it dropped.
7. Pack as a job (doc 15 section 6), run the no-GPU self-test, send the zip. A preview with held
   stills must carry slates that name the action, or it reads as "the job forgot the action".

## 6. Several reels at once

When he sends a batch, break each one down into the table, then build the PATTERNS.md style
synthesis: which columns agree across reels (those are the genre's rules), which differ (those are
free choices). Rules shared by three reels from two creators go into the job's defaults. The
baseline from the first nine Shorts (FruitStories PLAYBOOK, 2026-11-10): dialogue drama 52 to
98 s, 6 to 17 shots of 5 to 10 s, 1.9 to 3.2 words per second, lip-synced voices, soft or no
music; silent montage 52 to 61 s, 32 shots of 1.6 to 1.9 s cut on the bar, one loud beat.

## 7. Quality bar

The reel is reproduced well when a viewer who saw both would say ours is the same kind of video,
not the same video; when every cut in ours has a reason that the reference's corresponding cut
also had; when the hook is readable in 3 s with the sound off; and when nothing on screen could be
mistaken for the reference's property.
