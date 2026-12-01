---
name: shorts-hooks-and-story
description: Rules for writing the hook and the story of an explainer or recap Short (YouTube Shorts / Reels / TikTok, 45-90 s), drawn from top-performing Marvel/Doomsday reels studied on 2026-11-29. Use whenever writing or reviewing a Short's script, hook, narration or shot list, especially recaps or "everything you need to know" pieces, and before any shorts-variant-* skill writes its script.
---

# Hooks and story for explainer Shorts

## Why this skill exists

- **What failed:** the first Doomsday series. It used a fable frame ("In this town, once a year...") with invented townsfolk (Priya, Marcus, Gus) and a first-person villain metaphor. The user's verdict: "the stories and the hooks are all terrible... I could barely understand what was going on."
- **What works:** every reel we studied that worked does the opposite. It names the real thing in the first second and explains cause and effect in plain sentences.

## User feedback on DOOMSDAY FILES D01-D10 (2026-11-30) - these override softer advice above
1. **Pacing too slow.** Narration ~3.3 words/s (kit default now; set `voice.wps`), pauses x0.6 (`pause_scale`), and the
   picture changes every 1.5-2.5 s: the stage director now cuts to a second/third angle inside any shot over ~2 s
   (`cut_every`, frames). Write more, shorter shots rather than long ones. A 61 s Short has ~25-35 picture changes.
2. **The hook must hit all at once on frame 1:** the biggest, most eye-catching image of the video (explosion, a giant
   reveal, the villain's face filling the frame, two Earths colliding) + a white flash + an impact sound + the title
   slamming in - simultaneously, no build-up. The kit does the flash, slam and boom by default on shot 1; the writer must
   supply the image (a bespoke `scene` or a stage with fx). Shot 1 = 8 words max and under ~1.8 s. Never open on a
   character standing still in a set.
3. **Voice must fit the story's vibe.** Pick the speaker + style per series by ear from `out/voice_samples/`
   (`kit/voice_samples.py`: every speaker x soothing / epic / mystery). Lore and emotional stories: soothing, warm,
   intimate. Villain and threat pieces: deep epic. Mysteries: hushed. Put it in `voice.speaker` + `voice.base_instruct`,
   and keep it the same for the whole series.
4. **Something moves in every shot** (see shorts-kit "Motion and sets") and **every setting is worth looking at**.
   If a shot is a person standing in a room, it is a filler shot - give it an action, an effect or a different place.

## The ten rules

1. **The first line is the payoff, said plainly, in under 2 s.** Say the most surprising true fact or the promise, never set-up.
   - Good: "Doctor Doom just caught Thor's axe with one hand."
   - Good: "If the Doomsday trailer confused you, here's what's actually going on."
   - Bad: "In this town, once a year..."
2. **Put the hook on screen as text from frame 0 too,** in different words from the spoken line (most viewers start muted). Max 6 words, upper case, top third: "WHO CAN BEAT DOOM?"
3. **No invented characters, no metaphors that stand in for the plot.** Use only real characters, by their real names. A frame device is fine (POV, ranking, quiz) only if every sentence inside it is a real fact.
4. **Name-tag every character the first time they appear,** with a name plus one identifier ("REED RICHARDS · smartest man alive"; "DOCTOR DOOM · Robert Downey Jr."). Viewers who stopped at Endgame don't know who anyone is.
5. **One idea per line, 4-12 words, cause and effect spelled out.** Use "which means", "so", "that's why", "but". Spoken pace 3.2-3.6 words/s (see A3). Change the picture every 1.5-3 s; the studied reels averaged 1.2-2.3 s per shot.
6. **Signpost every turn with a question the viewer is already asking.** "So what started it?" "Now, where does Doom come in?" "Who can actually beat him?" (jenkz.p, d0wen, 174k-2.1M likes).
7. **Open a loop in the first 5 s and close it in the last 10 s.** Example: "...and the one person Doom actually fears is four years old" opens it; #1 on the ranking closes it.
8. **Tier the facts out loud.** Confirmed things are said flatly. A theory is called a theory ("fans think...", "theory:") and gets a THEORY tag on screen. Never state a rumour as fact; the comments will kill it.
9. **A reveal or a joke every 8-10 s.** A beat of escalation (a new character, a twist, a number, a punchline) so the middle doesn't slide.
10. **The ending works as a loop or a call to action, never a fade.** Either the last line sets up the first one (replays count), or it asks one easy question ("Comment your #1"), or it names the next part ("Part 2: life as Franklin").

## The three-step hook formula (context lean, scroll-stop interjection, contrarian snapback)

From a creator with about a million followers and billions of views, pasted by the user on 2026-11-29. The hook is the first 3-4 sentences. Its job is a curiosity loop: each line makes the next one impossible to skip.

1. **Context lean (lines 1-2).** Two jobs at once:
   - *Topic clarity:* say exactly what the Short is about, so the right viewer opts in and the wrong one leaves.
   - *Lean in:* give them a reason to care. Use common ground, a benefit or pain point, a metaphor for a hard idea, or a mind-blowing fact.
   - Example: "The tech in the Vegas Sphere is insane. Biggest screen ever built, 20 times bigger than an IMAX."
2. **Scroll-stop interjection (one line).** A stun-gun line that starts with a contrast word (*but, however, yet, although, on the other hand*). It sets up the snapback.
   - Example: "But get this: the screen is actually the least impressive part."
3. **Contrarian snapback (one line).** Snap the viewer the other way, still on topic. The bigger the surprise, the stronger the hook. The payoff must be real, or viewers churn and you look like a fraud.
   - Example: "Because the most impressive part is the audio."
   - General shape: "If you want X, don't do Y, do Z." Z must truly be worth hearing.

**Doomsday examples:**
- "Doctor Doom is the villain of the next Avengers movie. Robert Downey Jr. plays him. **But** Doom isn't the one the Avengers should be scared of. **Because** in the comics, Doom only wins when Reed Richards loses his family."
- "Everyone thinks the Doomsday trailer is about the Avengers. **But** look at who's actually in it. **This is an X-Men movie in disguise.**"

### Five more hook tactics

4. **Visual hook.** It is about 100 times stronger than the spoken hook, because people read faster than they listen.
   - Put 3-5 big bold words on screen that state the context lean. Prefer the plain idea over a jargon name.
   - The first shot needs *just enough* motion. Think of a deer catching movement: too much overwhelms, too little bores. Use one clear moving subject, not chaos.
   - Text plus motion plus the spoken line, all from frame 0.
5. **Lead with the benefit or the pain point.** "If you want to understand Doomsday, you need to know one thing about Doom," not "Doom is a character from 1962."
6. **Culture hopping.** Wrap an unfamiliar idea in something everyone knows: a famous brand, a celebrity, a meme, a movie. People bounce when they feel dumb and stay when something is familiar.
   - Example: "Doom is basically Tony Stark if Tony never had Pepper."
7. **Compress the time to value.** For Shorts, the fuse is about **4 s** before viewers bail. Deliver the first real hit of value inside the hook, or right after it. Then repeat: context, value, context, value. Never save the best fact for the end.
8. **Staccato hook sentences.** The hook is short, clipped sentences with maximum value per word. Vary the rhythm later: short → medium → longer as the Short goes on.

**Hook checklist:** topic named in line 1 · a lean-in reason · a "but" line · a real snapback · 3-5 words on screen · one moving subject in shot 1 · first value before 4 s · every hook sentence under 10 words.

## Hook shapes that performed (Marvel / Doomsday, Nov 2026)

| shape | example opener | account, likes |
|---|---|---|
| Fact stack | three jaw-drop facts in 8 s, then "Marvel's homework is 14 movies. Here it is in two minutes." | pixelmovierecaps (animated), 32k |
| Self-identification | "Stopped watching Marvel after Endgame? Here's everything you need..." | vivicosmic, 194k |
| Confusion fixer | "If you're confused after the trailer... here's roughly everything" | jenkz.p, 174k |
| Personality speed-run | "This is like eight movies in two minutes. Lock in." Plus self-Q&A ("I'm so glad you asked") | d0wen, 2.1M |
| Hidden detail | "Everybody missed this hidden cameo..." | hzjoe, 89k |
| Threat / FOMO | "If you watch Doomsday without knowing these 5 things, you won't understand anything." | adolfoloratv, 32k |
| Hot take | "I am convinced Doctor Doom is 100% in the right." | gabezyro, 12.5k |
| POV life story | "Life as Doctor Doom." Then second person, birth to now, one fact a line | pixelmovierecaps, 37k |
| Versus | "THOR VS DOCTOR DOOM": wordless cinematic action, music-led | goyart.studio, 117k-788k |
| Countdown series | "30 days to Doomsday, part 12", 1.2 s shots, fact then ironic punch | couchcanonyt, 33k |

## Structures (pick one per Short, never mix two)

- **Fact stack → speed-run:** a 3-fact cold open, then the promise card, then rapid single-fact beats in story order, ending on the release date and the next part.
- **Confusion fixer:** "If X confused you" → "the trailer shows A, which means B" → signpost question → Doom's part → what the movie is probably about → the date.
- **Roll-call guide:** a self-ID hook, then a team-by-team name card with one power and one reason each matters, a recap line, and "save this".
- **POV life:** "Life as <character>", second person, chronological, one fact per line. A dry joke every few beats, ending on where they are now.
- **Ranking / versus:** a question hook, then #5 → #1 with a verdict line for each, and a twist #1 that closes the opening loop. The comment CTA invites argument.
- **Hot take:** the claim, then evidence ×3, then the counter-evidence, then a question to the viewer.
- **Speed-run comedy:** "N movies in M seconds", each beat a fact plus a one-clause joke, with self-Q&A as signposts.

## Checklist before a script is done

- [ ] The first spoken line contains the main noun (Doom / Doomsday / the trailer) and a surprise.
- [ ] Hook text on screen from frame 0, ≤ 6 words.
- [ ] Every character is real and name-tagged on first appearance.
- [ ] No line over 12 words; total 140-200 words for 55-75 s.
- [ ] Every theory is flagged.
- [ ] There's a signpost question at every turn.
- [ ] The opening loop is closed.
- [ ] The ending is a loop, a question, or the next part.
- [ ] Read it aloud: could someone who stopped at Endgame explain the plot back afterwards?

Sources for this skill: see `references/studied_reels.md`. It also folds in the viral-video-hooks-retention, viral-tiktok-hooks and yt-shorts skills, cloned in `Content Creation/repos/hook-skills/`.

## Sound: voice, music and pace (measured 2026-11-29)

Measured on 19 Instagram reels and 16 TikTok explainers, against our V01. Full study: `C:\Users\<user>\OneDrive\Desktop\Content Creation\research\AUDIO_RESEARCH.md`.

- **A1 Voice on top.** Keep the music bed 20 dB under the voice while talking and 14 dB under in short gaps. Let it rise only in a deliberate beat of 0.8 s or more (a card or a reveal).
- **A2 Less music.** Music plays under at most 60% of the Short. Use hit, drop and swell only at 2-4 marked moments. No drums or choir under words.
- **A3 Pace.** Aim for 3.2-3.6 words a second (top reels: Instagram 3.3, TikTok 3.7; our V01 was 2.4).
- **A4 Gaps.** Start the next line 0.25-0.4 s after the last one ends. Never leave more than 0.8 s, except one planned beat before a reveal. Cut to the voice; don't make the voice wait for the cut.
- **A5 Voice.** Use a mid-pitch, conversational, energetic narrator (Kokoro af_heart, af_bella, am_michael, am_puck). A deep, slow documentary read (bm_george) is for the villain's own lines only.
- **A6 Emphasis.** Stress one word per line: put a short pause before the payoff word and highlight it in the captions.
- **A7 Check.** Final mix at -14 LUFS with true peak -1 dB. The quietest 10% of 100 ms frames must sit 10 dB or more below the median (V01 was only 5 dB below). Run `research/hooks/audio_breakdown.py` and `bed_floor.py` on the film.

## Story loop and series grammar (from the user's Saved tab, 2026-11-29)

Full study: `C:\Users\<user>\OneDrive\Desktop\Content Creation\research\SAVED_REELS_STYLES.md`.

- **The story loop (danishmoosaa):**
  1. **Stakes:** someone to root for, something at risk, and why it matters *now*.
  2. **Big question:** the viewer wonders whether it is even possible.
  3. **Unexpected twist:** they expect A, and you reveal B.
  4. **Rehook:** answer one question, then open the next one immediately.
- **A persistent HUD or counter.** Give the viewer a number to track the whole way through. 8 of the top 12 saved story reels have one: damage $, cash / suspicion %, days left, life-stage bar, strike count.
- **Second person or "what if".** Put the viewer inside the story: "You just became Doctor Doom." "What if the Avengers were real?"
- **One protagonist, identical in every shot.** Never let the hero drift between shots.
- **Insert shots of phones, texts and UI** make cheap, readable beats.
- **Series endings:** a vote that decides Part 2, "Day 1 of 30", or "Whose life should I live next?"

### Sound by format (saved animation reels, 2026-11-29)

Full numbers are in `research/SAVED_REELS_STYLES.md`, section "Sound".

- **Story / POV / "what if" Shorts:**
  - pace 2.6-2.9 words/s, with deliberate 1-2.5 s pauses before reveals;
  - a calm mid-low narrator (about 115 Hz) whose loudness still swings 13 dB+.
- **Recap / explainer Shorts:** keep A3/A4 (3.2-3.6 words/s, gaps of 0.4 s or less).
- **Music, in both formats:**
  - one continuous 110-130 BPM instrumental bed, never per-shot changes;
  - lifts at the story turns;
  - the bed floor 12 dB or more under the voice;
  - mastered to -14 LUFS.
- **Cuts follow the voice;** SFX land on cuts and on HUD changes.
