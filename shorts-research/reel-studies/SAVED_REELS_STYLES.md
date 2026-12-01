# Saved-reel style library (studied 2026-11-29)

**Source:** the user's Instagram Saved tab, 54 posts. 48 are videos, downloaded to `research/saved/dl/`.
- Contact sheets are in `research/saved/sheets/` and `research/saved/styles/<id>/`.
- Transcripts of the how-to reels are in `research/saved/tx/`. Sound numbers are in `research/saved/audio_anim.json`.
- About 20 of the 48 are animation or story reels. The rest are food, fitness, sport, and creator-tool tips. The tool tips are summarized in the last section.

## The big finding: most of these are not AI video

The best-performing animated reels in the Saved tab are built, not generated:
- **3D-engine or Blender renders** with rigged, reusable characters.
- **2D vector puppets** animated in code or a 2D rig.
- **AI-drawn stills** given small moves and a lot of on-screen graphics.

That is why they look "high quality": the character is the same model in every shot, the camera is a real camera, and text and graphics are crisp vector overlays.

Our pipeline asks Wan 2.2 to invent the whole frame every 5 s. That is the hardest possible way to get consistency. To match these looks, each look has to be **routed to the engine that makes it**:

| Engine | Use it for | Tools we already have |
|---|---|---|
| **Code** (HTML, canvas or WebGL rendered frame by frame) | 2D vector, pixel game, motion-graphic metaphors, HUDs, infographic cards, captions | `repos/lemo-opuscar` (101 styles, MIT code), `repos/heygen-com_hyperframes`, `repos/famfamfam_code-cartoon`, `repos/GenielabsOpenSource_spine-animation-ai`, `repos/whaleyxbt_claude-motion` |
| **Blender** | blocky toy / brick 3D, soft toon 3D, the low-poly city | Blender 5.3, `animation-story-skills` clay pipeline, blender-mcp (to install) |
| **Image model + Wan i2v** | painterly / AI-illustrated stills, live action, anything no kit exists for | FLUX.2 klein 4B (to install, multi-reference for the same character), Wan 2.2 14B |

## Style families seen in the Saved tab

| # | Family | Reels (likes) | What makes it work | How to make it here |
|---|---|---|---|---|
| A | **Engine-rendered blocky avatars** (Roblox / brick people) | deadframetales "lightsaber at 18" (781k, 2:59, 72 shots); explaningai / ViralExplainers town (40k); youreconomicsyear "excess demand" (33k) | Same rigged characters every shot. Real volumetric light and depth of field. Big crowds (copies). First-person narration. The 3D toy cube heads have expressive 2D faces and emoji thought bubbles. | Blender blocky kit: one rig, swappable hair, shirts and face textures. Or lemo `brick-toy`, `memphis-diorama`, `lowpoly-island`. Our v1 blocky look is the closest. Upgrade it by making the characters a real kit instead of Wan-guessed. |
| B | **Low-poly city "What if" sim** | weirdsecrett_ "What if the Avengers were real?" (71k) | Second-person "you". A **running damage counter** ($0 → $160,000,000,000). A "CITY 24 NEWS / BREAKING" chyron. Serif italic one-line captions. The ending loops back to the title card. | Blender or lemo `lowpoly-island` / `tilt-shift`, plus a HUD layer in code. **A direct fit for Doomsday.** |
| C | **Soft toon 3D** (round heads, pastel rooms) | onetwistlater "every excuse came true" (1.03M), "copy talent" (843k, 10 min) | Cinematic depth of field. Phone-screen insert shots for texts. One concept escalates ("what if..."). Mostly mid and close shots. | Blender toon shading, or FLUX klein character sheet → Wan 14B i2v (cleanest AI route). |
| D | **2D vector puppets + HUD** | ponderingyoutv "how much everyone likes you" (1.29M, 4:22); 30daystofix "Day 1 of 30" (460k); suppose_so1 "Death Note" (228k); codifiedclips "The worst way to watch Doomsday" (50k); afterbuzzer "The Tower" (25k) | Flat vector characters with simple faces. A **number above every head** (like score) or a **meter at the top** (DAYS LEFT 30 / GLOW-UP 0%). Kinetic type cards. Text-message inserts. Episodic: "Day 1 of 30", the viewer picks the next fix. | Code: lemo `stick-explainer`, `rubber-hose`, `midcentury-toon`, `scifi-toon`, plus spine-animation-ai or code-cartoon rigs. **No video model needed. Fully consistent, renders on CPU.** |
| E | **AI-illustrated stills + data cards** | saveo.house "You just stole $10M" (997k); plotshift "You find $20M" (144k) | One hoodie protagonist kept identical. Painterly comic stills with slow push-ins. A **persistent stat bar** (CASH / BANKED / SUSPICION %). Cream-paper infographic cards with one pink accent ("STRUCTURING · FEDERAL CRIME"). Ends on a **vote that decides Part 2** ("Comment HIDE or SPEND"). | FLUX.2 klein with 2-3 reference images of the character → stills. Gentle Wan i2v or a Ken Burns move. Cards and HUD in HyperFrames or lemo `briefing-board`, `hardcore-info`, `halftone-dossier`. |
| F | **Pixel game life-story** | pixelmovierecaps "Life as Loki" (104k) | Chibi pixel sprites. A **life-stage progress bar** (PRINCE → VILLAIN → KING → VARIANT → GOD). QUEST boxes, HP bars, ITEM pop-ups ("SCEPTER"), "2012 SAVE LOADED". One keyword per caption in green. Ends "Whose life should I live next?" | lemo `pixel-rpg` / `hd-2d` + a game-HUD overlay. **Better than our V07 (Wan pixel art), and a direct Doomsday fit ("Life as Doom").** |
| G | **Minimal metaphor** | moonshotmotion "100 strikes" (345k); neuronvisuals "careers below ground" (322k) | One stick figure, black background, a counter (0 → 101 STRIKES). One visual metaphor, glow on the payoff. Under 20 s. | lemo `stick-explainer`, `one-line`, `silhouette-rhythm`. |
| H | **Style showcases** (demos, not stories) | doagenticly (10 styles), viashaan (10 more), borja.obeso (lightning ×10), science_in_8bit ("directed vs described"), aisenseii (Creago) | They prove Claude can draw these in code. doagenticly's names (satellite briefing, constructivist montage, pictogram motion, telestrator, caption news, microgame, live countdown, printed long take) are **lemo-opuscar styles**. | Already cloned: `repos/lemo-opuscar/styles/`. |

## What the top story reels all share (the grammar to copy)

1. **One persistent on-screen counter or HUD for the whole video.** It shows in 8 of the top 12: damage $, cash / suspicion %, days left / glow-up %, like-score bubbles, strike count, floor number, life-stage bar. It turns a story into a game the viewer tracks. Our Shorts have none.
2. **One protagonist, identical in every shot.** This is why they're built in an engine, rigged, or made from a fixed reference sheet.
3. **Second-person or "what if" framing.** "You just found $20M", "What if the Avengers were real?", "On my planet, everyone gets a lightsaber at 18". The viewer is inside the story.
4. **Word-by-word captions with one highlighted word,** lower-middle of the frame. The styles vary: white sentence lines (deadframetales), yellow single words (ViralExplainers), small line + big green keyword (youreconomicsyear), keyword in an accent color (pixelmovierecaps, afterbuzzer).
5. **Insert shots of phones, texts and UI.** These give cheap, readable story beats.
6. **Short shots:** a median of 1.3-2.7 s (youreconomicsyear 1.26 s, deadframetales 2.48 s, weirdsecrett 2.68 s).
7. **Endings that make a series:** "Comment HIDE or SPEND, the majority writes Part 2", "Day 1 of 30, you pick every fix", "Whose life should I live next?", "Part 2 tomorrow".
8. **Direction, not description** (science_in_8bit, 30M views in 3 weeks). Name the palette, the one moment, when it hits, anticipation → release → settle, smear frames, animated on twos, where the eye goes, empty space, a loop. Then give the camera a plan: pull back, dolly zoom, crane up, land.

## Doomsday ideas these unlock (one per family)

| Family | Idea |
|---|---|
| B | "What if Doctor Doom was real?": a damage counter + news chyron while Doom walks through a low-poly city. |
| D | "Day 1 of 18 until Doomsday": an episodic vector series with a DAYS LEFT meter and a "homework done %" bar; the viewer picks the next movie to recap. |
| E | "You just became Doctor Doom": a stat bar (POWER / ARMY / REED'S TRUST); vote for the next move. |
| F | "Life as Doctor Doom", pixel RPG: a life-stage bar (SCHOLAR → EXILE → KING → GOD EMPEROR), quest boxes, item pop-ups. |
| A | First-person brick story: "On my planet, everyone fears one man in a green cloak." |

## Creator-tool reels in the Saved tab (what they are, and what we use instead)

| Reel | What it sells | Local / free equivalent |
|---|---|---|
| ashutoshwithclaude | lemo-opuscar (free, MIT): 59+ film styles for Claude Code | **Already cloned**, `repos/lemo-opuscar` (101 styles now) |
| doagenticly, viashaan, borja.obeso | style prompt packs ("comment STYLES / ANIMATE") | lemo styles; the prompt trick is to name palette, texture, light and the exact second of the hit |
| aisenseii "Creago" | a 64-style pack for Claude (comment-gated, likely paid) | lemo + our own style skills |
| explaningai "ViralExplainers" | a service you connect to Claude (paid) | Blender blocky kit + lemo |
| science_in_8bit "Studio" | a director + crew service (paid) | lemo `DIRECTOR.md` + our `shorts-hooks-and-story` skill |
| heyypriyank "6 plugins" | HyperFrames, Remotion, Shortcraft, Motion Maxing, 3D Whiz, Ear Shot | HyperFrames already cloned; Remotion is skipped (license) |
| paulaimarketing "content format radar" | a skill that scores reels against each creator's own normal | our hook study does the same (outlier = 2×-5× the creator's median) |
| danishmoosaa "story loop" | stakes → big question → unexpected twist → rehook | added to `shorts-hooks-and-story` |

## Sound: how the saved animation reels use voice and music (measured 2026-11-29)

**Method:** the same as `AUDIO_RESEARCH.md`, run on 16 animation story reels (`saved/audio_anim.json`). Beats and cuts come from `saved/styles/<id>/report.json`.

| Reel | Likes | Words/s | Median pause | Longest pause | Floor between words* | Pitch | Voice swing | Music BPM |
|---|---|---|---|---|---|---|---|---|
| ponderingyoutv | 1.29M | 2.57 | 0.56 s | 2.4 s | −16.5 dB | 107 Hz | 16.4 dB | 123 |
| onetwistlater (excuses) | 1.03M | 2.59 | 0.62 s | 2.6 s | −11.4 dB | 119 Hz | 12.4 dB | 123 |
| saveo.house | 997k | 2.94 | 0.38 s | 1.0 s | −8.5 dB | 126 Hz | 9.4 dB | 112 |
| onetwistlater (talent) | 843k | 2.52 | 0.60 s | 2.7 s | −13.7 dB | 120 Hz | 13.3 dB | 123 |
| deadframetales | 781k | 2.57 | 0.48 s | 1.2 s | −16.4 dB | 129 Hz | 13.4 dB | 129 |
| 30daystofix | 460k | 2.58 | 0.60 s | 1.9 s | −8.6 dB | 97 Hz | 9.6 dB | 86 |
| moonshotmotion | 345k | no voice: music + text | | | −10.9 dB | | | 99 |
| neuronvisuals | 321k | no voice: music + text | | | −8.7 dB | | | 120 |
| suppose_so1 | 228k | 2.70 | 0.60 s | 1.1 s | −15.7 dB | 109 Hz | 15.5 dB | 136 |
| plotshift | 144k | 2.38 | 0.58 s | 2.0 s | −4.8 dB | 97 Hz | 10.5 dB | 129 |
| pixelmovierecaps | 104k | 2.66 | 0.46 s | 2.9 s | −10.4 dB | 100 Hz | 14.1 dB | 123 |
| weirdsecrett_ | 71k | almost wordless: music + captions | | | −7.1 dB | | | 144 |
| codifiedclips (Doomsday) | 50k | 3.37 | 0.32 s | 0.6 s | −14.5 dB | 213 Hz | 12.8 dB | 112 |
| explaningai | 40k | 3.58 | 0.34 s | 0.9 s | −11.5 dB | 175 Hz | 11.9 dB | 112 |
| youreconomicsyear | 33k | 2.57 | 0.46 s | 0.8 s | silence (no music) | 150 Hz | 18.7 dB | 112 |
| afterbuzzer.tv | 25k | 3.35 | 0.36 s | 0.7 s | −6.2 dB | 78 Hz | 7.8 dB | 117 |
| **Median (14 narrated)** | | **2.58** | **0.52 s** | **1.5 s** | **−11.5 dB** | **114 Hz** | **13.1 dB** | **112–129** |
| *Our V01 (for comparison)* | | *2.4* | *0.60 s* | *1.5 s* | *−5 dB* | *110 Hz* | *10.2 dB* | |

\* The floor is the quietest 10% of 100 ms frames minus the median. More negative means the music sits further under the voice.

### What this changes compared with the explainer study

1. **Story reels and explainers want different paces.**
   - Narrated *stories* run at **2.5–2.9 words a second** with real pauses: a median of 0.5 s, and 1–3 s beats before a reveal. That covers every 300k+ reel here.
   - Fast *explainers and recaps* run at **3.3–3.6** (codifiedclips, explaningai, afterbuzzer, and the Instagram/TikTok explainer study).
   - So rule A3 (3.2–3.6 words/s) applies to recap/explainer Shorts only. For a story Short (POV life, "what if", first person), aim for 2.6–2.9 and make every long pause a *deliberate* beat before a payoff.
   - **Our pace was not the main problem. Our music level was.**
2. **The music sits deep under the voice.** The top four story reels by likes have a floor of −11 to −16.5 dB; ours is −5. The two weakest-mixed reels (plotshift −4.8, afterbuzzer −6.2) are also the least-liked in their groups. youreconomicsyear runs with **no music at all** under the voice, only SFX.
3. **Calm, low, confident narrators.**
   - Story reels use mid-low voices: a median of 114 Hz, mostly male and unhurried. They are **not** bright and fast.
   - High, energetic voices (175–213 Hz) appear only on the fast comedy explainers.
   - The voice **swing** stays high (13 dB median, up to 18.7): the read is calm but not flat.
   - So for story Shorts the fix is a less flat voice, not a deeper one. For example, bm_george with more emphasis, or an expressive model such as Qwen3-TTS or IndexTTS2.
4. **One steady music bed, 110–130 BPM, with lifts every 15–25 s.**
   - The beat detector found a single steady tempo through each reel: lo-fi / light electronic / soft cinematic pulse, not per-shot changes.
   - Its peak finder shows small "lifts" (the music opening up) roughly every 15–25 s, at the story turns. Big "drops" only appear in the 4–10 min reels.
   - Our per-shot synthesized music (a new tag every shot) is the opposite of this.
5. **Cuts follow the voice, not the beat.** Only 38–52% of cuts land within 80 ms of a beat, against about 30–35% by chance. That is a slight lean, not beat-cutting. Cut on the spoken word, and let the music sit underneath.
6. **Loudness:** every reel is mastered to **−14.1 LUFS** (Instagram's normalisation target). That matches our A7 rule.

### Rules for the next sound pass (in addition to A1–A7 in AUDIO_RESEARCH.md)

- **S1 One bed per Short.** Use one continuous instrumental at 110–130 BPM, chosen by mood (mystery / heroic / comedy). Add a lift at each story turn (about every 15–25 s) and one drop or stop right before the final reveal. No per-shot music changes.
- **S2 Floor −12 dB or lower.** Measure the quietest 10% of frames minus the median and fail the stitch if it is above −10 dB. Comedy explainers may run with no bed at all, using SFX only.
- **S3 Pace by format.** Story / POV / "what if": 2.6–2.9 words/s, with deliberate 1–2.5 s beats before reveals. Recap / explainer / speed-run: 3.2–3.6 words/s, nothing over 0.8 s.
- **S4 Voice.** Story: a calm mid-low narrator with 13 dB+ loudness swing (stress one word per line). Comedy explainer: a brighter 170–210 Hz voice.
- **S5 Cut on the voice.** Cuts land on spoken words; SFX (whoosh, hit, pop) land on cuts and on HUD changes (counter ticks, stamps, pop-ups). The music is never the cut grid.
