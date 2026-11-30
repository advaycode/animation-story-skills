# Shorts plan: Doomsday recap series, free "reverse any video" tools, and what else is trending

Date: 2026-11-28. Shorts only (long videos dropped). Doomsday opens **2026-12-18**.
Data: yt-viral run on 28 short-form trend queries → 158 channels → 1,837 Shorts from 81 channels with
6+ Shorts, ranked by views ÷ the channel's own median. Instagram still needs your login to measure.

---

## 1. Free alternatives to HyperFrames `reverse-any-video`

HyperFrames' reverse is gated by its own server (`reverse start` checks your plan and returns an upgrade
link on Free), so it really is paid. These do the same job, or the part of it we need, for free:

| Tool | Stars / licence | What it does | Runs locally? | Verdict |
|---|---|---|---|---|
| **edenfunf/reelmimic** | 2k (reset Oct 20) / MIT | **"Show it a video you love, get a new video in the same style."** Breaks a reference (file or YouTube link) into shot count, shot lengths, BPM, transitions, framing, colours and camera moves; shows a plan; up to 6 agents build the shots and a fresh agent reviews each one. 7 drawing engines: vector/motion graphics (built on HyperFrames' free core), watercolour, crayon, pixel art, paper cut-out, whiteboard, **anime cel**. Learns the technique, never reuses footage or characters | yes: code engines + Kokoro voices; ElevenLabs etc. optional | **Adopt.** The closest free equivalent. Cost: 1–3.5 h of Claude agent work per 30–60 s video, which counts toward your plan usage |
| **mromidev/claude-animated-shorts** | 5.4k / MIT | viral animated **story Shorts** (55–70 s): 2D characters in a 3D world, ink outlines, gliding cameras, score and SFX, three.js in Remotion; a style bible measured from 20 reference Shorts | yes | **Adopt** as a Shorts template |
| **Wan2.2-Animate-14B** (in Wan-Video/Wan2.2) | 19k / Apache-2.0 | **character animation and replacement**: give it your character image + a driving video, and your character performs that body motion and expression | yes, ComfyUI, fits 16 GB in fp8 | **Adopt.** The core of "animate the characters and scenes" |
| **Wan2.2-S2V-14B** | same | audio-driven talking/singing character video | yes | **Adopt** for characters who talk |
| **Doubiiu/ToonCrafter** | 6k / Apache-2.0 | generative **cartoon in-betweening** (draw two key poses, it fills the motion) + sketch colourisation | yes | **Adopt** for smooth 2D motion between key poses |
| facebookresearch/AnimatedDrawings | 12.8k / MIT | rigs and animates a drawn character from a skeleton | yes | optional (stiff, but free) |
| GenielabsOpenSource/spine-animation-ai | 846 | auto-rig and animate 2D characters for Spine | Spine editor is paid | **Skip** |
| lisn0/reverse-engineer-any-video | new / MIT | local CLI: detect cuts, motion, on-screen text | yes | **Skip**: yt-watch already does more |
| beatra-ai/viral-video-remake-skill, zthisgood/hot-video-recreate | tiny | teardown → remake | mostly paid Seedance/Kling | **Skip** |
| calesthio `2d-character-rig-animation`, OpenMontage `svg-character-animation` | MIT / AGPL | docs for layered SVG character rigs in code | yes | **Mine** for the cutout puppet rig |

Cloned into `repos/`: reelmimic, claude-animated-shorts, openfilm, reverse-engineer-any-video,
recreate-handdrawn-videos, code-cartoon, spine-animation-ai, viral-video-remake-skill.

**How "animate the movie scenes in 2D" can work, free and local:**
1. **Design each character once** as a 2D cartoon model sheet (front, 3/4, side, 4 expressions). Generate
   them in ComfyUI, then fix them up; the sheet is the identity lock (ComfyUI-Expert covers this).
2. **Block the scene with your own reference**: act it on your phone, or block it in Blender with stand-ins.
   **Don't use the film's footage as the driving video**; that turns your Short into a traced copy of
   Disney's footage, which is exactly what gets claimed.
3. **Wan2.2-Animate** puts your cartoon character onto that motion; **ToonCrafter** smooths 2D in-betweens;
   **S2V** handles talking shots.
4. Captions, labels, jokes and sound go on top in code (lemo-opuscar / HyperFrames free core).

---

## 2. What is trending in Shorts right now

| Format | Example (channel, subs) | Proof | IP status | Can we make it? |
|---|---|---|---|---|
| **Original relatable comedy cartoon** ("First time …", "That one friend who …", "Having a sister be like") | Giddysparkle Animations (341k) | 26M (77× its median, Sep 2026), 6.9M, 2.0M; last-10 average 3.8M vs 340k median, so **rising fast** | **original characters, no IP risk** | **Yes, best long-term bet.** Recurring cast, one relatable situation, 20–80 s |
| **Humanised game characters, anime style** (Enderman as a girl, romance/comedy) | Dangoheart Animation (3.3M) | median 5.25M; 59M, 41M, 30M | Minecraft (Mojang's guidelines allow monetised fan videos; humanised designs are your own art) | yes, with our own designs |
| **Minecraft-world story Shorts** (3D) | Ethobot (9M), Little mation | medians 4.85M and 3.4M; 26M | Minecraft guidelines allow it; don't use Mojang's assets in a misleading way | yes, in Blender with blocky characters you model yourself |
| **Pop-culture parody cartoons** | Kotte Animation | median 5.6M; Squid Game 126M | fan parody of others' IP (same risk class as Marvel) | yes, with the IP caveats |
| **Game-meme fan animation** | PvZ parody (New Philippines the Cat), Deltarune memes (tonkatsu ramen), Steal-a-Brainrot (FIRENOM) | 9.1M at 46×; 3.3M at 57×; brainrot channel median 477k but recent 268k, so **fading** | fan IP | yes; ride a trend while it's hot, then move on |
| **Photoreal AI "what-if" with real actors** | timeory (Doomsday) | 13–21M | **real people's likeness** | **No**: likeness and policy risk |
| **Plain AI story Shorts** (AI baby, AI animal stories) | Echo Tales, Nate Ziller | medians 11–12k | – | **Saturated**: the hand-made look beats it |

**The one structural thing the winners share:** a **recurring character** the viewer already knows (a game
mob, a hero, the creator's own cast) put into **one relatable everyday situation**, with the joke landing
in the last 3 seconds and **no narration**: sound effects, music and on-screen text only. That matches
LESSONS.md (wordless wins) and is exactly what the clay pipeline wasn't doing.

---

## 3. The Doomsday Shorts series

**Name idea:** "Doomsday in 60 Seconds" (or "MCU But It's a Cartoon"). 45–60 s each, 9:16, one thread each,
funny narrator plus cartoon characters, a cliffhanger caption that points to the next part.

| # | Short | Hook (first 2 s) |
|---|---|---|
| 1 | Endgame in 60 seconds: the snap, who died, who retired | "Half the universe came back… and Tony didn't." |
| 2 | Loki, the TVA and the broken Sacred Timeline | "One guy holding the whole multiverse together. It's Loki." |
| 3 | The Multiverse and Incursions, explained with two pizzas | "When two universes touch, both explode. That's the plot." |
| 4 | No Way Home: why nobody remembers Peter Parker | "Spider-Man saved the world, then the world forgot him." |
| 5 | Deadpool & Wolverine: the Fox universe joins | "The X-Men's universe was dying. Deadpool tried to fix it." |
| 6 | Fantastic Four: First Steps, the other Earth, and that ending | "There's a whole other Earth… and Doom is on it." |
| 7 | Thunderbolts*: the "New Avengers" nobody asked for | "The Avengers are gone, so the government hired… these guys." |
| 8 | Brave New World: Sam is Captain America now | "Steve passed the shield. It didn't go great at first." |
| 9 | Who is Doctor Doom (the comics version) | "Smarter than Tony, magic like Strange, and he owns a country." |
| 10 | Why Doom looks familiar | the casting reveal, played as a joke |
| 11 | The X-Men are coming back | "Professor X, Magneto, Cyclops… the old team is back." |
| 12 | Spider-Man: Brand New Day leads straight in | "The last stop before Doomsday." |
| 13 | Who's on whose side? (the team chart) | a sorting-hat-style split screen |
| 14 | "Types of Avengers when the multiverse ends" | pure comedy, for reach |

After release: "Doomsday ending explained, but it's a cartoon", then Secret Wars prep. That keeps the
series alive after Dec 18.

Every fact is checked against the films before writing; the jokes can be loose, the plot facts can't.

**Schedule (honest):** nothing is built yet. Target: prototype Short #1 by about Dec 3, then one a day →
about 14 by Dec 17. The bottleneck is the character model sheets (design once, reuse across all 14).

**IP and safety rules for this series:** our own cartoon style (caricature, not the actors' faces), **no film
footage, no Marvel music, logos or title cards**, commentary and jokes throughout, "unofficial fan recap" in
the description, the AI/altered-content label on. Fan recaps of Marvel are common at millions of views, but
a Disney claim is possible. This is not legal advice.

---

## 4. Production stack for Shorts (all on the 5060 Ti)

| Stage | Tool |
|---|---|
| Find / validate | yt-viral (done), ig-viral once you log in, `swipe.py` |
| Study a reference | yt-watch reel mode + reelmimic breakdown |
| Script / hook | ig-reel + yt-script hook tools, rewritten for story hooks |
| Characters | ComfyUI (Wan 5B / Flux) model sheets → ComfyUI-Expert identity lock |
| Motion | Wan2.2-Animate (your own blocking video), ToonCrafter in-betweens, S2V talking, code-rigged cutouts |
| Look / text | lemo-opuscar or HyperFrames free core: captions, labels, transitions |
| Voice | Chatterbox (expressive) or Kokoro |
| Music / SFX | ACE-Step 1.5 + MMAudio |
| Gate | readcheck, loudness −14 LUFS, a cold viewer on the contact sheet |

## Sources
[Wikipedia: Avengers: Doomsday](https://en.wikipedia.org/wiki/Avengers:_Doomsday) ·
[reelmimic](https://github.com/edenfunf/reelmimic) · [claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) ·
[Wan2.2](https://github.com/Wan-Video/Wan2.2) · [ToonCrafter](https://github.com/Doubiiu/ToonCrafter) ·
[Giddysparkle Short](https://youtu.be/g4NYu0RMXoM) · [Dangoheart Short](https://youtu.be/HfzFoj276_0) ·
[Ethobot Short](https://youtu.be/tXIacgulLQQ)
