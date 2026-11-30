# Animation style research for the Doomsday Shorts series

Date: 2026-11-28. Sources: Instagram (logged in, reading only): 161 posts from 6 searches, then the
reels tabs of 8 accounts, ranked by **likes ÷ that account's median likes** (Instagram's grid shows likes,
not plays, so likes are the proxy). Plus the YouTube Shorts scan from earlier. Every reference below was
broken down with **ReelMimic's `analyze.py`** (the free reverse-video tool) and transcribed with Whisper.
Raw breakdowns (contact sheets, shot tables, BPM, camera moves, transcripts): `research/styles/<name>/`.

## 1. What wins right now (Instagram, Oct–Nov 2026)

| Style | Account (followers) | Proof | What it is |
|---|---|---|---|
| **Low-poly blocky 3D "In this town…" / "What if…" fables** | storytelling101tv (12.5k) | **469k likes = 21× median** (a Doctor Doom origin), 309k = 14× (Loki), 178k = 8× | narrated first-person fable, bright blocky town, word-by-word captions |
| same genre | onetwistlater (24.6k) | median **842k** likes across 3 reels | "What if you could copy anyone's talent…" |
| same genre | polystoriesdaily (114k) | median 204k, top 1.1M | "What happens if you say bomboclat twice as loud…" |
| same genre | _paradox_pixel (20.5k), polyguystories (5k), dr.almostright, lecuden_, thirdperiod.zombie | 1.2M, 279k, 470k, 302k, 377k | the same format across many new accounts: **the format is doing the work** |
| **Chibi 2D "X in 1 minute" recap** | frachecu (1M) | "Spider-Man in 1min" **1M likes**, median 71k | the whole MCU Spider-Man arc in 60 s, wordless, to music |
| Stickman comedy | pixelsticksstudio (94k) | "1760 vs 2026" **9.1M likes** | comparison gag |
| Cinematic 3D fan fights | bcstudioyt, bigsleyrkgk (45k), sarpserter, goyart.studio | 486k (2 months' work), 603k (8×), 520k, 160k | Unreal-quality fights; **not automatable** |
| Photoreal AI fan scenes | yapayzekaserisi, timeory (YouTube) | 246k; 13–21M | real actors' likenesses; **avoid** |

**The finding:** a tiny account (12.5k) telling a **Marvel villain's origin as an "In this town" fable in
blocky 3D** beat its own median by 21× two weeks ago. That's the Doomsday series format, already proven on
Doom himself.

## 2. Style A (primary): "In this town" blocky 3D fable

Reverse-engineered from storytelling101tv's Doom (`ig-storytelling101-doom-mirror`) and Loki reels.

**Numbers:** 72 s, **48 shots, mean 1.5 s** (shortest 0.6 s, longest 6.8 s: the held reveal); 83 BPM soft
score; **96% of shots have a moving camera** (push, pull, orbit, pan: never locked off); animated on ones;
loudness builds to the transformation.

**Script skeleton (from the transcript):**

| Time | Beat | Their line (paraphrased) |
|---|---|---|
| 0–6 s | **The town's rule**, stated in 2 lines | "In this town, on your 10th birthday, a mirror shows who you'll become. It's never been wrong." |
| 6–11 s | **Three quick examples**, the third a joke | "Mia saw a surgeon. Jaden saw a captain. Tyler saw a dentist. He's still crying." |
| 11 s | **"My name is ___."** First person from here | "My name is Victor." |
| 12–27 s | **The rule turns on the hero**, cruelty piles up, one person stays kind | the square goes silent, nobody sits with him, his face scratched off the class photo, only Mum holds his hand |
| 27–34 s | **Exile**, and a parting line that becomes the motto | "Make them wrong." |
| 34 s | **Time skip** | "20 years later, I came home." |
| 36–62 s | **Transformation reveal**: the art style shifts from cute blocky to dark, detailed 3D; the hero becomes the icon; spoken in **rhymed proclamations**, big all-caps one-word cards | "Doom returns, as the glass foretold." |
| 64–72 s | **Loop**: the last line returns to the first | "In this town, a mirror shows who you'll become. Kneel, and look again." |

**Look:**
- Bright pastel blocky town (Roblox-like proportions: cube heads, simple faces), soft daylight.
- The palette turns to night, snow and the hero's colour (Doom = green) at the exile.
- The final form is the only detailed model.
- Captions are **one word at a time, yellow with an outline, centred low**. Proclamations are white all-caps words on black.

**Sound:** a soft score under a calm young narrator; the music lifts at the time skip and peaks on the
reveal (peak candidates at 18 s, 34 s, 42 s).

**Why it fits us best:**
- Blocky characters are trivial to build and keep consistent in Blender.
- The cute-then-dark switch is one render setting.
- Narration is local TTS.
- Each episode is a self-contained origin fable, so the series splits naturally.
- It retells the arc as an *original fable*: the IP only appears at the reveal, so there's much less of
  Disney's material on screen than in a straight recap.

**What not to copy:** their stories, their town names ("Hassenstadt"), their mirror premise, their lines.
The **"In this town" / "What if" framing is a genre** used by many accounts; the premise in each episode
must be ours.

## 3. Style B (secondary): chibi 2D "X in 1 minute" recap

Reverse-engineered from frachecu's "Spider-Man in 1min" (`ig-frachecu-spiderman-1min`).

**Numbers:**
- 60 s; **28 shots, mean 2.15 s**; 112 BPM upbeat track.
- **Wordless**: 3 spoken words in the whole reel. The music carries it.
- Camera mostly locked, with 36% gentle pushes.

**Look:**
- Big-head chibi characters with simple flat colour and thin dark outlines.
- **Cream paper texture** background, with scenery drawn as faint pencil-line sketches.
- One emotional colour shift per beat (grey for the Thanos fight, white flash for the dusting).

**Grammar:**
- One movie = 2–4 shots.
- Comic **"PEEW!" impact stickers** on every fight.
- **Thought bubbles** showing a logo (the Avengers A).
- A memorial picture frame for a death.
- A heart-eyes beat for romance.
- The character walks into the next scene as the transition.

**Fits us because:** the characters are simple enough for **code-drawn SVG cutout rigs**
(lemo-opuscar / HyperFrames free core / ReelMimic's `vector` and `anime-cel` engines), with no generator
drift. It's the cleanest pure "what happened" recap.

## 4. The two styles in the series

| Slot | Style | Example |
|---|---|---|
| Character origin / turning point (the emotional, shareable ones) | **A** | "In this town, every Loki gets one story…" (Loki and the TVA); "In this town, half of you vanish every five years…" (the Snap); "In this town, everyone gets one power from the sky…" (Fantastic Four) |
| "What happened in ___" (pure recap) | **B** | "Endgame in 1 minute", "Multiverse Saga in 1 minute", "X-Men in 1 minute" |

Start with **Style A**: it has the strongest evidence, it's the most automatable, and its own data shows a
Marvel villain origin is the best-performing subject in it.

## 5. What the free reverse tools gave us, and their limits

| Tool | Gave us | Limit |
|---|---|---|
| ReelMimic `analyze.py` | shot count and lengths, camera move per shot, BPM, peak moments, drawing rate, brightness, contact sheets | needs `yt-dlp`; IG download worked without cookies |
| faster-whisper | full narration timing (the script skeleton above) | PyAV mismatch: load audio with librosa first |
| ReelMimic full app (plan → multi-agent build) | not run yet | 1–3.5 h of Claude agent work per video; it **only does 2D** (3D is disabled in its styles), so Style A is built in our Blender pipeline instead |
| yt-watch reel mode + `reel_audio.py` | not run yet (deeper sound study) | next step for the score |

## 6. Next steps to replicate (needs your go-ahead)

1. **Style A test:**
   - a 10-second blocky-town shot in Blender (one character, the moving camera, the yellow word-by-word caption, Kokoro narration);
   - then the cute → dark switch on the same character;
   - compare side by side with the reference contact sheet.
2. **Style B test:**
   - one chibi character as an SVG cutout rig on paper texture;
   - one shot with a "PEEW!" sticker.
3. Write episode 1's script on the Style A skeleton. Our own fable, MCU facts checked.

Sources: [storytelling101tv Doom reel](https://www.instagram.com/reel/Df5oZjUSVVM/) ·
[Loki reel](https://www.instagram.com/reel/Df_AHm4SigL/) ·
[frachecu Spider-Man in 1min](https://www.instagram.com/reel/DbbwNIntEEI/) ·
[onetwistlater](https://www.instagram.com/reel/Dfp60zZh4wG/) ·
[polystoriesdaily](https://www.instagram.com/reel/De0os4tOM3t/) ·
[ReelMimic](https://github.com/edenfunf/reelmimic)
