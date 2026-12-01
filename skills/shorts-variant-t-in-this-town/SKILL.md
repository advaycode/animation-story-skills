---
name: shorts-variant-t-in-this-town
description: Make an "In this town..." Short - bright Roblox-style blocky toy town (kit/town.py on the stage director), one absurd town rule, first-person kid narrator (Qwen3 'ryan' kid style), one-word captions, counter HUD, bouncy loud bed. The IN THIS TOWN series (T01-T06+). Use when the user asks for an "In this town" story, the town series, or a new town rule episode.
---

# IN THIS TOWN

**Why this format:** in the 2026-11-30 TikTok study it was the strongest format: a 1.3M median view count across 26 recent videos, with 54% passing 1M. Top examples: synelite1 12.8M, jexario 9.9M, herrorbit 7.8M. The data is in `research/trend2026/`, and the full report is `Content Creation/reports/Viral animated Shorts formats.md`.

## The "huss huss huss" trend (researched 2026-11-30): T07-T09
- **Origin:** @larpniverse, "While they are out partying" (Roblox, 13 Nov 2026, 90.9M views). A blue-hoodie, blue-beanie kid grinds alone, panting "huss, huss, huss" over a phonk beat.
- **Spread:** reportedly about 284k videos within a week, with Google searches peaking on 24 Nov. NFL teams used it too.
- **Top spin-offs make "huss" the town rule:**
  - "my name is Huss, $1 each time someone says it": 11.8M
  - "every huss makes your head bigger": 9.6M
  - "everybody says huss except me": 1.6M
- **Core lines:**
  - The catchphrase: "When did you get so good?" - "**While you were out partying.**"
  - The chant: "Huss, huss, huss." as panting training montages. Instruct: heavy breathy exhales.
- **Our hero** is `hoodie` (blue tracksuit and beanie). The bed is phonk/jersey club.
- **Props:**
  - `party: true` gives coloured spinning lights, a disco ball and confetti; use it with mood `party`.
  - `ball: {dribble: [x, y]}` or `ball: {from, to, t0, t1, arc}` (defaults to the `court` hoop).
  - `barbell: {at, z}`.
- **Source:** `series/in_this_town/huss_eps.py`. Data: `research/trend2026/huss/`. Pass new prop keys through `Ep.s()`'s key list.

## Measured grammar (12 reference reels)

**Picture**
- A new picture every **~2.1 s**.
- Bright saturated blue sky with puffy clouds.
- A toy suburb, a town square with bunting and a town hall, and school and home interiors.
- In-world signs and scoreboards.
- A red-lit night version for horror episodes.

**Voice**
- Young, bright and bouncy: about **212 Hz**, a 13 semitone range and **3.0 words/s**.
- Talking from frame 0, with 10 words in the first 3 s.
- Gaps of 0.38 s.
- Our match: Qwen3 speaker **`ryan`** with the kid instruct (209 Hz, 14.6 semitones). Samples are in `out/voice_town/`.

**Music**
- A loud continuous bed only **~7 dB under the voice**.
- Comic SFX on the beats (pop, boing, record stop, cash, cheer).

**Story**
1. The rule as the hook (8 words or fewer).
2. 4-6 funny examples on townsfolk.
3. "But me?" The hero is the exception.
4. Their problem.
5. An inciting event plus a goal or prize plus a rival (Brock).
6. An escalation montage with a counter.
7. The rival cheats.
8. The win.
9. A twist that flips the rule, often a loop back to line 1.
10. An end CTA: "Comment the rule for our next town."

Length is 65-95 s.

## Make an episode
1. Add an `Ep(...)` block in `C:\AI\shorts-kit\series\in_this_town\make_series.py`, then run it. It writes `shorts/T0N_slug/story.json` and runs a variety pass (no set over 45% of an episode, no 3 identical framings in a row, frame-1 flash).
2. Lint every episode: `kit\lint_story.py shorts\T0N_x\story.json`.
   - "Plain statements" and "characters standing" warnings are acceptable for this format.
   - Fix hooks over 8 words, shots over 16 words, and spacing problems.
3. Render with `QUEUE_AFTER_BATCH.ps1 -Shorts T0N_x` in a Terminal tab. Never watch it from Claude.
   - Progress goes to OneDrive `renders\RENDER_STATUS.txt`.
   - The finished .mp4 and .txt are copied to `renders\`.

## Story keys
- **Defaults:** `caption_mode: "word"` (one word at a time, yellow accent), `hud: {"type": "counter", "label": "WORDS LEFT"}` with a per-shot `hud` value, `mix: {"bed_db": -5, "duck_db": -3.5, "fx_db": 5}`, and `voice.speaker: "ryan"`.
- **Stage spec (`kit/town.py` docstring):**
  - sets: town, town_square, school, home, kitchen, night_town, hills, street_shop, stadium_town, bank
  - moods: sunny, golden, night_red, overcast_town
  - cast: me, bff, sis, bully (Brock), mom, dad, mayor (top hat), granny, grandpa, teacher, cop, doctor, scientist, kid1-6, man1-4, woman1-3. Use `scale` for giants and tiny people.
  - props: `signs: [{text: "LINE 1|LINE 2", at, w, h, bg, fg}]`, `board: {title, left, right, a, b}`, `crowd: {n, area, do, face}`, `money`, `confetti`, `balloons`, `spotlight`.
  - Sign and board textures come from `kit/signs.py`, which RUN_SHORT runs in step 1.
- **Town looks** render with the Standard view transform for punchy toy colours, toned down after T01 (the user said it was too bright: 40-70% of each frame clipped):
  - exposure -0.75 (`town.py`, per-shot `exposure` overrides);
  - sun 2.6;
  - story `bloom: 0.3` (`post.py` default 0.9).
  - Result: 3-8% clipped. Keep these.
  - Night uses `night_town` + `night_red`.
