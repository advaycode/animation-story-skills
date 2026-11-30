
# Hooks and story for explainer Shorts

## Why this skill exists

- **What failed:** the first Doomsday series. It used a fable frame ("In this town, once a year...") with invented townsfolk (Priya, Marcus, Gus) and a first-person villain metaphor. The user's verdict: "the stories and the hooks are all terrible... I could barely understand what was going on."
- **What works:** every reel we studied that worked does the opposite. It names the real thing in the first second and explains cause and effect in plain sentences.

## The ten rules

1. **The first line is the payoff, said plainly, in under 2 s.** Say the most surprising true fact or the promise, never set-up.
   - Good: "Doctor Doom just caught Thor's axe with one hand."
   - Good: "If the Doomsday trailer confused you, here's what's actually going on."
   - Bad: "In this town, once a year..."
2. **Put the hook on screen as text from frame 0 too,** in different words from the spoken line (most viewers start muted). Max 6 words, upper case, top third: "WHO CAN BEAT DOOM?"
3. **No invented characters, no metaphors that stand in for the plot.** Use only real characters, by their real names. A frame device is fine (POV, ranking, quiz) only if every sentence inside it is a real fact.
4. **Name-tag every character the first time they appear,** with a name plus one identifier ("REED RICHARDS · smartest man alive"; "DOCTOR DOOM · Robert Downey Jr."). Viewers who stopped at Endgame don't know who anyone is.
5. **One idea per line, 4-12 words, cause and effect spelled out.** Use "which means", "so", "that's why", "but". Spoken pace 2.6-3.0 words/s. Change the picture every 1.5-3 s; the studied reels averaged 1.2-2.3 s per shot.
6. **Signpost every turn with a question the viewer is already asking.** "So what started it?" "Now, where does Doom come in?" "Who can actually beat him?" (jenkz.p, d0wen, 174k-2.1M likes).
7. **Open a loop in the first 5 s and close it in the last 10 s.** Example: "...and the one person Doom actually fears is four years old" opens it; #1 on the ranking closes it.
8. **Tier the facts out loud.** Confirmed things are said flatly. A theory is called a theory ("fans think...", "theory:") and gets a THEORY tag on screen. Never state a rumour as fact; the comments will kill it.
9. **A reveal or a joke every 8-10 s.** A beat of escalation (a new character, a twist, a number, a punchline) so the middle doesn't slide.
10. **The ending works as a loop or a call to action, never a fade.** Either the last line sets up the first one (replays count), or it asks one easy question ("Comment your #1"), or it names the next part ("Part 2: life as Franklin").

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

# Reels studied on 2026-11-29 (Instagram keyword search, logged-in browser; metadata with yt-dlp)

Full breakdowns (ReelMimic analyze.py pacing + Whisper transcripts) are in
`<CONTENT_DIR>\research\hooks\<code>\` (transcript.txt, report.json, sheet_*.jpg).
Re-run: `.venv\Scripts\python research\hooks\breakdown.py <code> ...`

| likes | account | code | length | mean shot | hook (first line) |
|---|---|---|---|---|---|
| 2.12M | d0wen | DfEJJGiP_Au | 178 s | 3.8 s | "This is everything you need to know before Doomsday. Lock in. Eight movies in two minutes." |
| 788k | goyart.studio | Df7QRY7tDlR | - | - | wordless "WORTHY: Spider-Man vs Doom" cinematic 3D action |
| 672k | mightyraccoontv | DH_mIBkMZET | - | - | comic-book vs cinematic comparison, Doom vs Thanos |
| 471k | storytelling101tv | Df5oZjUSVVM | - | - | "In this town..." fable (the format we tried; strong for them, rejected by the user for our series) |
| 194k | vivicosmic | Dbkvp1uToks | 218 s | 2.8 s | "Stopped watching Marvel after Endgame? Here's everything you need to know" |
| 174k | jenkz.p | DbBSvwbgKW- | 80 s | 2.3 s | "If you're confused after watching the trailer..." |
| 102k | bigscreenberkan | DgN2D18gxDz | 88 s | 11 s | two-person quiz: "If you are not prepared for Doomsday, you can leave!" |
| 89k | hzjoe | DgF6aSuM17h | 113 s | 2.1 s | "Everybody missed this hidden cameo..." |
| 37k | pixelmovierecaps | DfE-7B9hLYa | 75 s | 1.9 s | "Life as Dr. Doom." second-person origin, animated |
| 33k | pixelmovierecaps | DgDRJxuB8Fm | 111 s | 2.3 s | 3-fact stack, then "Marvel's homework is 14 movies. Here it is in two minutes." |
| 33k | couchcanonyt | Df3RucUhekI | 57 s | 1.2 s | fact + ironic punch; "30 days to Doomsday, part 12" countdown |
| 32k | adolfoloratv | DgIriKUxmJ6 | 69 s | 6.9 s | "If you watch Doomsday without knowing these five things, you won't understand anything." |
| 12.5k | gabezyro | DcMY6OrSc9p | 53 s | - | "I am convinced that Dr. Doom is 100% in the right." |
