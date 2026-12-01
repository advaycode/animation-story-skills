# Skill stack research: what to add before building the pipeline

Date: 2026-11-28. Goal: better **stories, hooks, scripts, pacing, sound, motion and trend-finding** for fully
automated AI shorts rendered locally on the RTX 5060 Ti. No paid generation.

How it was found: the `find-skills` skill from **vercel-labs/skills** (41k stars, MIT; now installed at
`~/.claude/skills/find-skills`). It searches the skills.sh index, and I queried that same index directly
for 38 topics (2,248 unique skills came back). Then GitHub search for local models, then 22 repos cloned and
read. Every repo below was opened, not just judged from its description.

Everything cloned is in `repos/` (about 2.3 GB). Full list of every skill found is in `skills_inventory.txt`.

> **OneDrive warning:** this folder is on your OneDrive Desktop, so 2.3 GB of repos (and later, models and
> renders) will sync to the cloud. Consider moving the project to a local drive like `C:\Content` before the build.

---

## 1. Why the stories are weak (diagnosis of animation-story-skills)

The rendering is good because it was engineered. The stories are weak because they were engineered for
**clarity only**, never for wanting to keep watching.

| Problem | Where it comes from | Effect |
|---|---|---|
| **5 fixed plot templates** (backfire, misjudged, test, underdog, framed) with a fixed beat table | `fruit-stories/SKILL.md` step 2 | every episode is the same moral fable with the names swapped |
| **Lines capped at 2–10 words, "9-year-old" vocabulary, "say what you see", "no hints"** | step 3 rules | dialogue is on-the-nose ("Chad, you took it!"); there's no subtext, wit or voice |
| **The writer is Haiku** and the only judge is a Haiku cold reader | NIGHTLY.md, story_review.py | quality is capped at the weakest model; the reader checks *understanding*, and "hooked" is a self-rating |
| **The gate measures comprehension, not appeal** | story_review.py | a boring story that's easy to follow passes; nothing scores surprise, emotion or humour |
| **Variety is mechanical rotation** (least recently used hero / prop / place) | variety.py | stories feel assembled from parts, not born from an idea |
| **Ideas come from titles of one fruit channel** | trends.py, trends.json | the idea pool is a narrow, peaked trend (the repo says it peaked in spring 2026) |
| **No benchmark, no treatment, no alternatives** | missing step | the first idea gets made; lemo-opuscar's director guide calls that "usually its cliché" |
| **The research says wordless, the product is dialogue** | LESSONS.md | all 8 studied reels have no dialogue; every episode is all dialogue |
| **The story vocabulary is the library** (28 props, 39 set pieces, 20 gestures, 10 emotions) | library.py | stories bend to fit what can be rendered |
| **Music is numpy synthesis** | make_music.py | the repo admits it's "thin beside the references' produced tracks" |
| **Animation is pose snaps** with no anticipation or follow-through | clay_people.py `Person.update` | it reads as puppets switching poses, not acting |

**The fix isn't one more rule.** Add a creative layer *before* the existing gates:
1. idea from evidence, not rotation
2. a benchmark and three candidate structures
3. a hook written and scored
4. a script with a beat and retention map
5. then the existing linter and cold reader
6. plus a new **appeal judge** (a stronger model, scoring surprise, emotion and replay)

---

## 2. The recommended stack

Each verdict: **Adopt** (install as a skill), **Mine** (take the method or docs into our own skills),
**Skip**.

### A. Trends and niche finding

| Repo | Stars / licence | What it is | Local / free? | Verdict |
|---|---|---|---|---|
| **Jakeschincariol/youtube-agent-skill** → `yt-viral` | 7.9k, MIT | ranks what works in a niche by **how far each video beat its own channel** (outlier ratio), names the formula | free: `yt-dlp --flat-playlist`, read-only, no logged-in scraping | **Adopt** |
| **Jakeschincariol/instagram-agent-skill** → `ig-viral` | 10.2k, MIT | the same for reels, ~10 accounts × a dozen reels, reading only | free; uses a browser at human pace | **Adopt** |
| format-finder (your zip) | – | Format × Editing-Style heat matrix, white space | method free; the skill needs **paid Sandcastles** | **Mine**: port `build_matrix.py` scoring onto yt-viral's outlier data |
| social-media-skills/skills → `trend-jacking`, `viral-reverse-engineering` | 453, MIT | frameworks to ride a trend and to extract why something went viral | docs only | **Mine** |
| ScrapeCreators/social-media-research-skills | 8.2k, MIT | outlier finder, trend discovery, comment mining | needs the **paid ScrapeCreators API** | **Skip** (copy its outlier-post method only) |
| apidojo-io / Apify skills | – | trending scrapers | paid APIs | **Skip** |

### B. Story, structure, script

| Repo | Stars / licence | What it is | Verdict |
|---|---|---|---|
| **lemo-opuscar** → `DIRECTOR.md` | 20k, docs CC BY-NC 4.0 with explicit permission to use for your own (commercial) films; code MIT | a directing method: benchmark first, **3 candidate structures**, treatment, cue map, "one native move", the failures seen most, a pre-delivery check | **Adopt** as the creative front-end |
| **zenstory-ai/drama-skills** | 5.2k, MIT (Chinese) | the full **AI short-drama** pipeline: develop → write → visual bible with continuity locks → storyboard with **first/last-frame prompts** → video prompts → edit → independent review. `short-drama-breakdown` measures episode length, shot length, dialogue density and **hook rhythm** of a reference | **Adopt**: this is the closest thing to what the trending AI drama channels do, and its first/last-frame shots map straight onto Wan 2.2 i2v |
| **social-media-skills/skills** → `storytelling-and-narrative`, `short-form-video-script`, `hook-writer`, `reels-script`, `tiktok-script`, `scripting-and-storyboarding` | 453, MIT | craft docs for short-form scripts | **Mine** (good docs; the other 100 skills are marketing) |
| **youtube-agent-skill** → `yt-script` and **ig-reel** (`hooks.json`, `hookscore.py`, `beats.py`) | MIT | 21/26 hook formulas with traps, a local hook scorer (honestly reports AUC 0.83 at catching bad hooks, 0.56 at picking winners), a timed beat sheet | **Adopt** the tools; **rewrite the formulas** for story hooks (they're business and talking-head hooks) |
| zenstory-ai/oh-story-claudecode | 9k, MIT (Chinese web novels) | `story-short-analyze` (5-part rhythm of commercial short fiction), `story-deslop` (removes the AI voice at 3 levels), adversarial `story-review` | **Mine** `story-deslop` and `story-review` |
| film-knowledge (already ours) | – | 278 devices, `story_factory.py` | **Keep**: wire `story_factory` in place of the 5 fixed plots |

### C. Visuals, motion, animation

| Repo | Stars / licence | What it is | Local / free? | Verdict |
|---|---|---|---|---|
| **lemo-opuscar** | 20k, code MIT | 99 **code-rendered** film styles (HTML/canvas/WebGL rendered frame by frame), Kokoro + Whisper line check, `readcheck` (text on screen long enough to read), sampled-instrument scoring, two-pass loudnorm | fully local, no video model | **Adopt**: the "motion graphics library" to pair with the clay and Wan renders; styles like brick-toy, paper-popup, shadow-puppet, rubber-hose, midcentury-toon fit story shorts |
| **heygen-com/hyperframes** | 92k, Apache-2.0 | HTML → deterministic MP4, ~450 ready blocks (captions, kinetic type, transitions, overlays) | **core is free and local**; `reverse-any-video`, `style-sampling` and parts of `media-use` need **HyperFrames Pro ($25/mo)**; skills send a usage beacon (you can say no) | **Adopt the core** for captions and titles; skip the Pro skills |
| **MCKRUZ/ComfyUI-Expert** | 95, MIT | 15 skills for ComfyUI: inventory, workflow builder, **character consistency** (PuLID/IP-Adapter/Kontext), **LoRA training for a recurring cast**, Wan 2.2 video pipeline, troubleshooting | local (ElevenLabs/Kling optional) | **Adopt**: fixes the AI-drama problem of characters changing between clips |
| kijai/ComfyUI-WanVideoWrapper | 6.8k, Apache-2.0 | the standard advanced Wan nodes (long video, context windows, VACE, camera control) | local | **Adopt** at build time (cloned in `repos/local-models`) |
| dylantarre/animation-principles | 708, MIT | Disney's 12 principles, 144 small skills incl. `rhythm-pacing` | docs | **Mine** for `Person.update` (anticipation, follow-through, ease) |
| lottiefiles/motion-design-skill | MIT | motion principles **for UI** (buttons, modals) | docs | **Mine only** the emotion→motion and choreography tables for labels and captions |
| whaleyxbt/claude-motion | 1.1k, MIT | motion design toolkit, sound-design skill | docs + code | **Optional** |
| reanimate | MIT | clones website animations | – | **Skip** (said before) |
| OpenMontage | 84k, **AGPL-3.0** | a huge "agentic video studio": 12 pipelines, 700+ skills. Has a free path (Piper TTS, local Wan 2.2 5B, Remotion) | mostly built around paid Kling/Veo/ElevenLabs; AGPL obligations if you ship it | **Mine** its pipeline definitions and Backlot board idea; don't adopt it, since it duplicates what we're building |
| MoneyPrinterTurbo (146k), ShortGPT, story-flicks | MIT | topic → stock footage + TTS + captions slideshows | – | **Skip**: that's the "reused / inauthentic content" YouTube demonetises |

### D. Sound: the biggest quality jump available

| Repo | Stars / licence | Replaces | Why |
|---|---|---|---|
| **ace-step/ACE-Step-1.5** | 15k, MIT | `make_music.py` numpy beds | local music generation "near commercial quality", runs on a 16 GB card. Directly fixes the "thin music" problem the repo admits |
| **hkchengrex/MMAudio** | 2.3k, MIT | hand-placed `sfx.py` hits | **video → synced foley**: generates sound for what's on screen. Fits LESSONS rule L010 (a sound on every action) automatically |
| **resemble-ai/chatterbox** | 28k, MIT | Kokoro | expressive, emotion-controllable, local voice cloning for a fixed cast |
| **index-tts/index-tts** (IndexTTS2) | 25k, custom licence (check before commercial use) | Kokoro | emotion and duration control, so lines can be timed to shots |
| **m-bain/whisperX** | 26k, BSD-2 | faster-whisper | word-level timestamps for karaoke captions and lip timing |
| calesthio/generative-media-skills → `sound-design-foley`, `music-supervision-scoring`, `audio-mixing-mastering`, `cinematic-shot-direction`, `performance-direction`, `generated-media-qa` | 257, MIT | – | **Mine**: provider-independent craft docs (most of its 153 skills are for paid APIs) |

### E. Tooling

| Repo | Verdict |
|---|---|
| **vercel-labs/skills** (`find-skills`, `npx skills`) | **Installed.** Use it to search for more skills later |
| remotion-dev/skills | Skip for now: Remotion's licence needs a paid company licence above 3 people, and lemo/HyperFrames cover the same ground |

---

## 3. What the new pipeline front-end should look like

```
 1. FIND     yt-viral / ig-viral outliers  ─► format matrix (ported format-finder)  ─► pick niche + format
 2. STUDY    yt-watch reel mode + drama-skills breakdown on the top 3 outliers  ─► learned rules
 3. DEVELOP  lemo DIRECTOR: benchmark, 3 candidate structures (film-knowledge story_factory), treatment
 4. HOOK     write 10 hooks off story-adapted formulas  ─► hookscore.py  ─► keep the top 3
 5. SCRIPT   beat sheet + retention map (yt-script / short-form-video-script); deslop pass
 6. JUDGE    linter + cold reader (exists)  +  NEW appeal judge (Opus/Sonnet: surprise, emotion, replay, hook)
 7. BIBLE    drama-skills assets: character / place / prop locks; ComfyUI-Expert character LoRA
 8. BOARD    storyboard with first/last-frame prompts  ─► Wan 2.2 (or Blender clay, or a lemo style)
 9. SOUND    ACE-Step score on a cue map, MMAudio foley, Chatterbox voices, -14 LUFS mix
10. FINISH   HyperFrames/lemo captions and titles, readcheck, prepublish gate (exists)
```

Steps 1–6 cost tokens but no money; 7–10 run on the 5060 Ti.

## 4. Decisions needed from you before the build

1. **Format bet**: wordless/visual stories (what the research shows wins), dialogue drama (the AI-drama
   trend), or both as two channels.
2. **Look**: Wan 2.2 generated (trend look), Blender clay (own look, already works), lemo code styles,
   or a mix per format.
3. **Writer model**: keep Haiku for drafts but add a stronger appeal judge, or use a stronger writer.
   Better stories cost more tokens; rendering stays free either way.
4. Whether to **move the project off OneDrive**.
