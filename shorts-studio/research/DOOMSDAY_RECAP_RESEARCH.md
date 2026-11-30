# Funny 2D Marvel recaps before Avengers: Doomsday: niche research

Date: 2026-11-28. **Avengers: Doomsday opens December 18, 2026 (US), 20 days from now.**
Method: `yt-viral` (youtube-agent-skill) on 13 search queries, 238 videos, then the recent uploads of 53
channels (1,740 videos) ranked by **views ÷ that channel's own median**. `ig-viral` couldn't run on
Instagram (login wall; the skill forbids signing in for you), so its documented fallback was used:
the same analysis on YouTube Shorts (95 channels, 807 Shorts). Raw data: scratchpad `ytv/`.

## 1. Is this already being done? Yes, and demand is peaking now

**The big combined recap is a proven, current hit, mostly from small channels:**

| Video | Channel (subs) | Uploaded | Views | × channel median | Style |
|---|---|---|---|---|---|
| The MCU since you stopped watching (22 min) | JP Kloess (37.7k) | 2026-10-13 | **12.7M** | **923×** | flat 2D pictogram animation ("Endgame to Doomsday in 20 Minutes") |
| Give Me 15 Minutes, I'll Get You Ready for Doomsday | Talkin' Bout (76k) | 2026-10-16 | 8.4M | 32× | narrated, branded "Marvel Official Recap" |
| Everything You Missed in the MCU After Endgame (23 min) | RecapToon (16.5k) | 2026-05-08 | 4.2M | 165× | narrated recap |
| Avengers: Doomsday – The Ultimate MCU Recap in 13 Minutes | NEW PHASE (tiny) | recent | 1.1M | 4,272× | "Marvel Official Recap" (Hindi) |
| Multiverse Saga RECAP | ScreenCrush (1.95M) | 2026-11-16 | 1.4M | 3× | narrated |
| Doctor Doom Explained in 27 Minutes | RecapToon | recent | 816k | 32× | narrated |

**The funny-cartoon recap format is huge, but nobody owns "funny cartoon + Doomsday prep":**

| Channel | Median views | What they make | Marvel? |
|---|---|---|---|
| **Cas van de Pol** | 3.9M | "The Ultimate '<movie>' Recap Cartoon": hand-drawn, joke-dense, 2–15 min | Iron Man 25M, Spider-Verse 20.5M, Deadpool 6.2M, Iron Man 2 4.5M, Thor 3.8M; **nothing recent on Marvel**, now on Mario, Zootopia 2, Backrooms |
| Yarcraft | 55k (shorts 105k) | Cas-style copy; Mini recap Shorts | no (Digital Circus Mini Recap Short 7.6M) |
| Tell It Animated | 2.8M | "The Evolution of X (ANIMATED)" | Fantastic Four 1.2M, Spider-Man 1.8M |
| Bad Days | 100k | superhero parody cartoons | 27M, 9M Captain America, 8M Ant-Man |
| JP Kloess | 13k | "X in N Minutes" flat animation | the 12.7M MCU one |
| **Cartoon Tofu** | 1.8k | "The Avengers (2012) in 2 Minutes", "Age of Ultron in 2 Minutes" | **only 1,700 and 293 views** |

**The warning in that last row:** per-movie Marvel recaps ("one old movie, 2 minutes") are flopping right
now, while one joined-up "everything you need" recap and recaps of **specific Doomsday threads** (Doctor
Doom, X-Men, Fantastic Four) do well. People don't want Avengers 2012 again; they want to understand what
Doomsday will throw at them.

## 2. What's trending in Shorts (ig-viral fallback)

| Short | Channel | Views | × median | What it is |
|---|---|---|---|---|
| Doom kills all the Kangs... BUT 🤯 | timeory | 21M | 46× | **AI-generated photoreal "what-if" scene with the real actors' faces** |
| Doom reveals himself to Loki and Strange, but… | timeory | 19M | 41× | same |
| Marvel teased DOOM 11 years ago | timeory | 13M | 28× | same |
| Types of Meccha Chameleon Players | Keybee Animation | 71M | 46× | stick figures on game footage, "types of" format |
| How to win Squid Game | Kotte Animation | 126M | 22× | 2D cartoon parody of a pop-culture scene |
| Remember when iron man did this | Laugh Over Life | 28M | 81× | live-action cosplay meme |

**Formulas over-indexing in titles:** "The Clock" (*X in N minutes*) in long recaps; "…, BUT 🤯" in Shorts
(the classifier calls it unclassified, but it's a pattern: setup, then a cut-off twist promise);
"Types of / Average X vs" for 2D comedy Shorts. Hook grammar to use: **a known character + an unexpected
twist + a cut-off "but…"**.

**Sample and confidence:** 1,740 long videos from 53 channels and 807 Shorts from 37 channels. That's
enough to say the recap wave is real and that funny-2D parody travels in Shorts. It's **not** enough to
predict any one video. Instagram itself wasn't measured.

## 3. The opening

**A funny 2D animated "Doomsday survival guide", split into parts, Shorts first.**

- **Long anchor (12–20 min):** "Everything before Doomsday, but it's a cartoon", the Endgame → Doomsday
  story as a joke-dense 2D recap. JP Kloess proved the topic (12.7M from 37k subs); Cas van de Pol proved
  that funny cartoon recaps beat plain ones. Nobody has done both for Doomsday.
- **The split series (3–6 min each), one per Doomsday thread, not per old movie:**
  1. Doctor Doom, who he is and why it's RDJ
  2. The Multiverse and the Incursions (Loki, the TVA, Kang)
  3. The X-Men are back (Fox to MCU)
  4. The Fantastic Four arrive
  5. The new Avengers, Thunderbolts* and who's left
  6. Spider-Man, Brand New Day, and how it leads in
- **Shorts (30–60 s):** one gag per thread ("Types of Avengers in a Multiverse crisis", "Doom meets
  everyone, but…"). They're cheap to make and drive traffic to the long one.
- **After Dec 18 the window stays open:** "Doomsday ending explained, but it's a cartoon", and prep for
  Avengers: Secret Wars. So the series isn't wasted if it lands late.

**Realistic timing:** the pipeline isn't built yet. A useful target is the anchor plus 3 Shorts before
**Dec 12** (the last week before release is the search peak), then the split series as it's made.
Everything after the 18th rides the "ending explained" wave.

## 4. How to animate it locally (the 5060 Ti, no paid generation)

| Route | Fits | Verdict |
|---|---|---|
| **lemo-opuscar code styles**: `pictogram-motion`, `stick-explainer`, `rubber-hose`, `midcentury-toon`, `comic-history`, `crayon-book` | JP Kloess-style flat recaps; characters drawn in code are consistent by construction, every frame deterministic, fully local | **Best for the long recap and the split series.** Fastest route to a finished video |
| **Cutout puppets**: character sheets generated once (Wan 5B / an image model in ComfyUI), cut into parts, animated in code (lemo/HyperFrames) | Cas-style characters with real faces and expressions | **Best look-to-effort ratio** for funny cartoons; consistent across episodes |
| **Wan 2.2 i2v on 2D style frames** | short "money shots" (a punch, Doom's reveal) | **Use sparingly**: cartoon motion is good, but character consistency drifts between clips |
| Hand-drawn frame-by-frame like Cas van de Pol | his exact look | not automatable; don't chase it |
| Blender clay (existing pipeline) | a "claymation Marvel recap" twist | possible, slower; an own-look option |

## 5. Using reanimate to "replicate fully"

**reanimate can't do this.** It records and rebuilds **website animations** (CSS, WebGL widgets on pages like
stripe.com) in a headless browser. It doesn't take a video and rebuild it. The tool that does is
HyperFrames' `reverse-any-video`, which is a **paid Pro feature** and requires that you have the rights to
the video you reverse.

Also, "replicate fully" shouldn't be the goal for someone else's video. Copying a creator's video shot for
shot is what gets channels copyright-claimed and demonetised for reused content. The repeatable part, the
**format**, is free to take: "X in N minutes", "Recap Cartoon", "…, BUT 🤯", "Types of". That's what
yt-viral is for.

## 6. Risks to decide on

1. **Marvel IP.** Recap cartoons of Marvel characters are fan works. Big channels (Cas van de Pol, Bad Days,
   Tell It Animated) run them for years at millions of views, but they're Disney's characters and a claim
   or strike is possible. Lower the risk: **no film footage, no Marvel music or logos, your own art style,
   commentary and jokes (transformative), "unofficial fan recap" in the description**. This is not legal
   advice.
2. **Don't copy timeory's route.** Its 21M views come from AI photoreal **likenesses of real actors**
   (Jonathan Majors, Tom Hiddleston, Robert Downey Jr.). That runs into right-of-publicity law and
   YouTube's AI-likeness and altered-content policies, and a likeness takedown can hit the whole channel.
   Stylised 2D caricature is the safer version of the same idea.
3. **Altered/synthetic content label:** tick it on YouTube and use the AI label on Instagram for AI-made video.
4. **Instagram data is still missing.** To run real ig-viral, sign in to Instagram yourself in the
   browser pane and I'll read (not scrape) about 10 accounts × 12 reels at human pace.

## Sources

- Release date and watch lists: [Wikipedia: Avengers: Doomsday](https://en.wikipedia.org/wiki/Avengers:_Doomsday),
  [Deadline: 15 things to watch](https://deadline.com/gallery/15-things-to-watch-before-avengers-doomsday-marvel-disney-plus/),
  [Rotten Tomatoes guide](https://editorial.rottentomatoes.com/guide/essential-marvel-movies-guide/),
  [9to5Marvel list](https://www.9to5marvel.com/what-to-watch-before-avengers-doomsday/)
- Videos: [JP Kloess](https://youtu.be/MlLwq59077w), [Talkin' Bout](https://youtu.be/Q2EVFo4uzW4),
  [RecapToon](https://youtu.be/zx5TAXq1blc), [NEW PHASE](https://youtu.be/lI6XtUoZPqU),
  [ScreenCrush](https://youtu.be/Aa48poBp598), [timeory](https://youtu.be/sRCN9B5_L90),
  [Keybee](https://youtu.be/gNq-J8H92bI), [Kotte](https://youtu.be/vSujlbxWeEM)
