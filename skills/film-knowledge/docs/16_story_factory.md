# 16. Story factory: 100 to 200 distinct stories on demand

"I can just ask you to make 100-200 stories." A batch that size fails two ways: the stories blur
into each other, or they are all the same shape with the nouns swapped. The fix is to make the
SHAPE of every story a distinct, recorded combination of spine devices, and to write the words only
after the shape is fixed. `tools/story_factory.py` does the combinatorics; the writer (an agent
reading this folder) does the words and the shots.

## 1. The shape of a story, as five choices

| Slot | Options | Doc |
|---|---|---|
| archetype | the 20 plot archetypes | 01 |
| structure | the 22 structures and forms, each with a 30/60/180 s beat grid | 02 |
| lens | one time or POV device (20) | 03 |
| engine | one character engine (12) | 04 |
| turn | one tension/reveal device (16) | 05 |
| ending | one of the 8 endings, checked against the archetype in doc 05's selection table | 05 |
| original | one of the author's 10 original story devices, in a quarter of the stories | 05 |

Plus the WORLD: a setting (place, era, weather, one prop that matters), a cast of two to three with
one line each (name, want, flaw, how they talk), a genre tone, and a single visual signature (one
device from docs 06 to 12 that the whole piece is built around: a colour arc, one lighting setup,
one camera move used three times, one sound device).

Two stories are "distinct" when they differ in at least three of the seven shape slots and in the
setting. The factory enforces that; 200 stories out of 20 x 22 x 20 x 12 x 16 x 8 shapes is easy.

## 2. The grid a story is written on

Default short: 45 s at 80 bpm (60 beats, 1080 frames at 24 fps), 9:16 or 16:9 as asked. Beat
budget, from the structures doc compressed:

| Phase | Beats | Seconds | What must happen |
|---|---|---|---|
| hook | 0 to 4 | 0 to 3 | the image that raises the question; a sound before a word |
| set | 4 to 14 | 3 to 10.5 | who, where, the want, the prop planted |
| turn 1 | 14 to 24 | 10.5 to 18 | the first complication; the lens device shows itself |
| middle | 24 to 36 | 18 to 27 | pressure; the engine does its work; the midpoint shift at beat 30 |
| turn 2 | 36 to 48 | 27 to 36 | the reveal/reversal; the planted prop pays |
| end | 48 to 60 | 36 to 45 | the ending device; the last image answers the first |

Shots: 9 to 14 for a dialogue drama, up to 30 for a silent montage (the Shorts baseline in
`FruitStories/PLAYBOOK.md`). Each shot: one place, one action (PRINCIPLES 13). The twist sits in
the last third, staged reaction-first when the audience already knows (dramatic irony) and
reveal-first when they do not.

## 3. The factory

    python knowledge/tools/story_factory.py --n 200 --seed 7 --length 45 --out stories/batch_01

writes `batch_01/briefs.json` and one `brief_<nnn>.md` per story: the seven shape choices with
their one-line glosses pulled from the spine, a generated setting and cast seed (place, era,
weather, prop, two names, their wants and flaws, from word lists in the script), the beat grid for
the chosen length, the required beats of the structure, the obligatory scenes of the archetype,
and a checklist. It never writes the story itself. It refuses to emit two briefs closer than three
slots apart or with the same setting, and it balances the archetypes so no device is used more
than ceil(n / options) + 1 times.

`--themes "grief,debt,return"` biases the cast wants; `--genre comedy|drama|horror|thriller`
restricts tone words; `--vertical` sets 9:16 and the caption zones; `--originals 0.25` is the
share of briefs that carry one of his original devices.

## 4. Writing a story from a brief (the agent's loop)

For each brief, in this order, writing into `stories/batch_01/<nnn>/`:

1. **Logline** (one sentence: who wants what, what stands in the way, what it costs).
2. **Beat sheet** on the grid above: one line per beat group, each ending on the image.
3. **Shot list** = `film.json` `shots[]` with `size, camera, verb, action, live, does, device`
   (doc 15). Name the devices from the brief where they are used.
4. **Stills** = `stills[]` prompts in Wan slot order with `{character}`/`{style}` (doc 14).
5. **Clips** = `clip.prompt` per shot: action first, under 100 words, static camera.
6. **Look** = `style`, `clip_style`, `negative`, `grade`, derived with `../docs/LOOKS.md`.
7. **Sound** = the score phrase, events, silence, bridges, as data.
8. **Self-check** (section 5), then the batch index row.

Per story this is about 1,200 words of JSON and prose. Ten stories per writer session is a safe
pace; have each writer write the brief's file early and fill it in, so a cut-off session leaves
nine finished stories and one partial, not ten partials (lesson from the MMB study runs).

## 5. The self-check every story must pass

- The hook is readable with the sound off in 3 s (describe what is seen; if it needs the words, it
  fails).
- One archetype's obligatory scenes are all present (doc 01 lists them).
- The structure's required beats land on their grid positions (doc 02's table).
- The lens device is visible in at least two shots, not only stated.
- The engine explains every choice the protagonist makes; a choice it does not explain is cut.
- The turn is planted earlier (a `plants[]` entry with a `pays_in`).
- The ending is one of the 8 and is allowed for the archetype (doc 05 table), or the brief says it
  is a deliberate subversion.
- Every shot has one action; every cut has a reason; the 180 rule holds across singles.
- Nothing on screen is text or digits the model must render; counts of objects are not promised.
- No two stories in the batch share a logline noun pair (protagonist role + prop).
- The title promises only what is shown (PLAYBOOK rule).

## 6. Keeping 200 stories apart in the viewer's memory

Rotate the visual signature across the batch so consecutive stories never share one (a colour arc,
then a single camera move, then a sound device, then a lighting setup). Rotate settings across
interior/exterior, day/night, era. Keep one recurring thing across the whole batch (a title card
rhythm, a sound logo, a final-frame device such as Echo Composition) so the batch reads as a
channel, not a pile.

## 7. Output contract for a batch

```
stories/batch_01/
  briefs.json                    all briefs (the factory's output, untouched)
  index.md                       one row per story: nnn, title, archetype, structure, ending, length, status
  <nnn>/brief.md                 the factory's brief
  <nnn>/story.md                 logline, beat sheet, shot list in prose
  <nnn>/film.json                the job sheet (doc 15 schema)
  <nnn>/check.md                 the self-check, ticked, with the one thing left unverified named
```

A story is "done" when `film.json` passes the job self-test with stand-ins (no GPU) and the sheet
reads in order. Rendering is a separate step and a separate budget: 200 stories at 45 s is 9,000 s
of film, which at the habits job's rate (about 22 model frames per finished second, roughly a
minute per 4-second clip on the 5060 Ti) is a multi-day queue; batch by priority and render stills
for everything first, because a storyboard sheet is enough to choose which stories deserve clips.
