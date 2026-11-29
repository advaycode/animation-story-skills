# Fruit-story Shorts: how they are made

Source: 12 shorts from youtube.com/@aifruitstories-333 watched frame-by-frame with audio measurements
(2026-11-10), plus two web-research passes on the 2026 "AI fruit drama" trend. Raw data:
`research/crawl_raw.json`. 9 of the 12 were in-genre; the channel also reposts unrelated shorts, and one
clip carried another channel's watermark.

Confidence: shot timings, loudness, pitch and caption layout were measured. Tool attribution is inferred
from evidence (watermarks, clip-length grids); no creator has confirmed their stack. Tempo figures are
weak wherever speech sits on top of the music.

## 1. What the format is

A 50-100 s vertical melodrama played completely straight by food-headed characters. No narrator in any of
the nine: the story is either all in-character dialogue or wordless with music. The absurd cast stops
the scroll; a soap-opera plot with one clear injustice keeps people watching.

Three sub-formats on the channel:

| Sub-format | Seen in | Shots | Words/s | Audio |
|---|---|---|---|---|
| Dialogue drama | 5 videos | 5-10 s each, 9-17 shots | 1.9-3.2 | lip-synced voices generated with the clip |
| Fast silent montage | 2 videos | 1.6-1.9 s each, 32-33 shots | 0-0.4 | one loud meme beat, cuts on the bar |
| Wordless slapstick | 1 video | 8 untrimmed 10 s clips | 0 | only the model's own sound effects |

## 2. Story mechanics that held across all nine

- **Hook in under 3 s, no intro.** The first line states the stakes ("I can only take one of you") or the
  first image shows the premise through a prop (a MISSING poster, gold bricks, an eviction letter).
- **Title = setup + reversal:** "<Who> <does what>, But/Then <reversal>". Every in-genre title used it.
  Titles often promise more than the video shows, which drives comments. We do not copy that part.
- **One injustice, one twist.** Themes: betrayal punished, greed backfires, underdog vindicated, a
  parent's test. The twist lands mid-video (35-85%), usually shown by a prop, sometimes in silence.
- **A new place every 5-11 s**, each with its own colour. Poor = grey-brown, rich = gold and navy.
- **One speaker and one short line per clip** (12-20 words max in the source; we cap lower).
- **Names said aloud constantly** so viewers track who is who.
- **Ending: 6 of 9 stop on a cliffhanger**, often mid-sentence, with "Part 2" on screen or in the
  description. The moral is written in the description, never spoken.
- Retention spikes used late: a silent reveal, a villain introduced around 60%, a comic humiliation.

## 3. How they are produced (inferred)

1. LLM writes scene cards: place, action, who speaks, one line.
2. One still per character, reused. Then one still per scene (Gemini sparkle watermark on two videos).
3. Image-to-video with native audio. Clip lengths sit on 5 s or 10 s grids, so clips are mostly used
   untrimmed. Voices drift between clips (same character measured 150 Hz then 110 Hz).
4. A caption app adds word-highlight captions: all caps, heavy sans, 2-4 words per card, about 70-84%
   down the frame. Auto-transcription typos were left in ("PAIR" for Pear).
5. Little or no mix: loudness measured from -25 to -9.7 LUFS and jumps at clip boundaries.

Voices separate by pitch: men 100-155 Hz, women 235-425 Hz, child or cute voices 400-560 Hz. Two
female leads at the same pitch were hard to tell apart, so cast voices far apart.

Music: no single style. Dialogue dramas run a soft bed 10-20 dB under the voice or none at all; montages
run a hot 120-160 BPM loop with a whistle or pluck lead. Per-beat mood changes are the recommended
practice (bouncy setup, tense reveal, sad low point).

## 4. What we do differently, on purpose

We do not use an AI video model at all: nothing paid beyond the Claude plan. The picture is
rendered on this machine in Blender (free), driven entirely by our own scripts in
`scripts/blender/`: fruit bodies revolved from smooth profiles, skin shaded with subsurface light,
pores, freckles and a waxy coat, a gesture and emotion rig with eyelids and bent limbs, a data
library of props and set pieces, an automatic town backdrop, soft shadows and depth of field.
Voices are local Kokoro TTS, pitch-shaped per character, and the mouth follows the voice's
loudness. Music and sound effects are synthesized in `scripts/make_music.py` and `scripts/sfx.py`.

Cost per episode is zero and a render is repeatable. The trade-offs: a 35 second episode takes
about an hour to render on this laptop's integrated graphics, it looks like a polished toy
cartoon rather than generated footage, and a story can only use what the library contains.
An earlier three.js renderer was dropped on 2026-11-11 because its output looked too cheap.

| Reference habit | Our rule | Why |
|---|---|---|
| Glossy studio-3D look, fruit head on a human body | Clay-toy look, whole-fruit bodies (`config/cast.json`) | Own look; consistent characters in every shot by construction |
| Voices drift between clips | One fixed voice per character | TTS settings live in the cast file |
| Sexualised designs, a character being hit | Banned by the linter | Takedown and demonetisation risk; kids see this format |
| Other people's characters (meme mascots, TV cartoons) | Original cast in `config/cast.json` only | IP |
| Auto-captions with typos | Captions rendered from the script text | Accuracy |
| Unmixed audio | Per-clip levelling, ducked music bed, -14 LUFS master | Sounds finished |
| Title promises scenes that are not shown | Title must match the episode | Trust |
| Same plot with swapped fruit | New plot each part; recurring cast | YouTube "inauthentic content" policy allows series, not templates |

## 5. Risks to keep in mind

- YouTube can demonetise a whole channel for templated, mass-produced AI stories. Distinct storyline per
  video and a recurring original cast are the stated safe side.
- The trend peaked in spring 2026 and is crowded now. Quality and an own look matter more than volume.
- Tick the altered-content disclosure on upload; it costs nothing.
- Do not mark the channel "made for kids": comments get disabled.

## 6. Proven by the reels the author sends

Rules that three studied reels from at least two creators agree on. The live list, trial rules
included, is `python scripts/learned.py`; the evidence is in `research/reels/PATTERNS.md`.

- **L001, hook (proven 2026-11-28).** Something is being done with the story's object from the very
  first frame; nothing is explained first. In an episode: in clip 1 the object is already on screen and
  someone is doing something with it, and the clip-1 line is 6 words or fewer. Seen in all three reels
  he sent on 2026-11-28 (first action at 0.6 s, 0.4 s and 0.0 s; no intro in any).
- **L002, story (proven 2026-11-28).** One object carries the story and matters more each time it
  comes back. In an episode: show the story's object in at least three clips before the payoff, first
  only seen, then used for something small, then it decides the twist. Seen in three reels from three
  creators: the book in royal vs wise (3.44M likes), the bomb and the cash in olive.explains (126k), and
  the jar in sarahbentoon's jar trick (2.71M), which is opened for her three times, becomes his hiding
  place, and is the thing she opens at the twist.

- **L009, sound (proven 2026-11-28).** The reveal lands out of a quiet moment and has a sound of its
  own. In an episode: the clip just before the twist has `music: none`, and the twist clip starts with
  `sting@0` or `boom@0`. Seen in four reels from four creators: eight seconds of near silence before
  the lid pops in the jar trick (+23 dB), ten quiet seconds before the surge in how outlets work
  (+13 dB), a bass swell and a boom on the break in quits at 99, and the quietest bar of the song just
  before the chorus in royal vs wise.
- **L010, sound (proven 2026-11-28).** Every action a viewer can see has a sound on it. In an episode:
  `steps` for walking in or out, `thud` or `rattle` for putting down or dropping, `paper` or `creak`
  for opening, `pop` for something appearing. Seen in three reels from three creators, each with its
  own built soundtrack ("Original audio"): an impact on every hammer blow in quits at 99, clicks, whip
  and patter in how outlets work, pops and stings in the jar trick.

Sound was studied properly only on 2026-11-28, after the author said the music had not been understood; the
table of what each reel's sound does is at the top of `research/reels/PATTERNS.md`.

Also true of all three, but not something a rule for the writer can deliver: **none has a single line of
dialogue, and each is built as a comparison** (the same task done two or more ways, side by side). Our
episodes are dialogue stories. What to do about that is the author's call; it is under "Waiting for the author"
in `research/reels/PATTERNS.md`.
