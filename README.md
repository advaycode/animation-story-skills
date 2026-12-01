# animation-story-skills

Skills and tooling for making short animated stories with an AI coding agent: studying reference
videos shot by shot and sound by sound, a film-craft and story knowledge base, and a pipeline that
renders clay stop-motion shorts in Blender on one laptop. Everything runs locally and nothing in it
calls a paid service.

These were built as [Claude Code](https://claude.com/claude-code) skills (a folder with a `SKILL.md`
the agent reads, plus the scripts it runs). They are published as they are used, so the documents
are written for the agent doing the work.

## What is here

| Folder | What it is |
|---|---|
| [`skills/yt-watch`](skills/yt-watch) | Watch a video the way an agent can: transcript, keyframes on contact sheets, and for reels and Shorts a shot table with every cut timed. Also studies the **sound**: tempo, sections, rises and drops, and a sheet showing the frame at every strong hit. |
| [`skills/film-knowledge`](skills/film-knowledge) | A film-craft and story knowledge base: 278 named devices in 17 groups, 18 deep documents, a story factory that deals out distinct story shapes, and a procedure for turning a studied reel into a job. |
| [`skills/fruit-stories`](skills/fruit-stories) | The skill that makes a clay story Short: write one `episode.json`, lint it, have a cold reader prove it can be followed, render it. It drives the pipeline in `clay-stories/`. |
| [`clay-stories`](clay-stories) | The pipeline itself: a Blender renderer for sculpted clay people (stop-motion timing, finger-mark "boil"), a linter, a cold-reader story review, local voices, synthesised music and effects, a publish gate. |
| [`clay-stories/research/reels`](clay-stories/research/reels) | Reel study: the procedure, one breakdown note per reel studied, [`LESSONS.md`](clay-stories/research/reels/LESSONS.md) (what they have in common and what their sound does), and the tools that turn a lesson into a rule the writer has to follow (`scripts/reel_inbox.py`, `scripts/learned.py`). |
| [`clay-stories/shorts`](clay-stories/shorts) | Comparison shorts: 12 to 15 seconds, one shot, no dialogue. A scene library on top of the renderer (`shortlib.py`), a sound kit for building a soundtrack from effects (`soundkit.py`), and the two shorts made so far with their plans. |

## How the pieces fit

1. **Study a reference.** `python skills/yt-watch/scripts/yt_watch.py "<link or file>"` writes
   `watch.md`, contact sheets, `shots.json`, and for a reel `audio.md`, `audio.png` and
   `audio_hits.jpg`. The agent reads all of them and writes a breakdown
   (`clay-stories/research/reels/README.md` is the procedure).
2. **Keep what it taught.** `python scripts/learned.py add ...` puts a lesson into use as a trial rule;
   three breakdowns from two creators make it proven. The episode writer reads the live rules before
   writing.
3. **Write and render.** `skills/fruit-stories/SKILL.md` for an episode, `clay-stories/shorts/README.md`
   for a comparison short. Both end in checks the work has to pass before anyone is shown it: a
   linter and a cold-reader review for episodes, a measured soundtrack and a cold viewer for shorts.

## Needs

- Python 3.12 with `numpy`, `scipy`, `pillow`, `matplotlib`, `librosa`, `soundfile`, `faster-whisper`, `yt-dlp[default]`
- `ffmpeg` on the path, and Node (yt-dlp's challenge solver)
- Blender 5.x for the clay renderer
- For episode voices: [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) and its model files

Paths written as `<clay-stories>`, `<mograph>` or `<vault>` in the documents are the author's own
folders: replace them with where you put things. `~/.claude/skills` is where Claude Code looks for skills.

## Honest notes

- This is working material, not a product. The first comparison short was rejected by its own author
  the day it was made; why, and the checklist that came out of it, are in `LESSONS.md`.
- The agent cannot hear. Sound is studied through measurements and pictures of the audio, and the
  soundtracks here are synthesised and checked by number, not by ear.
- The reel breakdowns describe other people's videos in order to learn from them. Nothing of theirs
  is included: no footage, no frames, no audio, no lyrics.
- The crawled reference text behind `film-knowledge` is not included either; `crawler/sources.json`
  lists the sources and the crawler rebuilds it.

## Not included

Third-party skills used alongside these belong to their authors and are installed from their own
repositories: [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar) (code-rendered film styles)
and [motion-design-skill](https://github.com/lottiefiles/motion-design-skill). The Remotion
motion-graphics engine that `film-knowledge` was written for is a separate library and is not here.

## Rights

No licence has been chosen yet, so all rights are reserved for now. Items marked **(original)** in
`skills/film-knowledge` are the author's own story and visual devices.

## Shorts studio (blocky 3D series kit, added 1 Dec 2026)

| Folder | What it is |
|---|---|
| [`shorts-kit`](shorts-kit) | **The renderer for the vertical Shorts series.** It turns a `story.json` into a finished video: local voice, timing, music, Blender stage director (`kit/stage.py`, `kit/town.py`, `kit/sim.py`), finish (`kit/post.py`, `kit/sim_post.py`) and mix. It includes the series generators (`series/`), the story files (`shorts/`), the run, queue, progress and resume scripts, and `setup/SETUP.ps1`. Copy `config.example.json` to `config.json` with your machine's paths. |
| [`skills/shorts-*`](skills) | The Claude Code skills for the studio. Start with `shorts-studio`; then `shorts-kit`, `shorts-series`, `shorts-hooks-and-story`, `shorts-style-library`, `shorts-new-style-pack`, `shorts-partner-handoff`, and every look/series variant (`shorts-variant-t-in-this-town`, `-w-sim-whatif`, `v1`-`v10`). |
| [`kit-specs/2026-11-30`](kit-specs/2026-11-30) | **The build specs for the next kits.** Start with `SHIPPING_OVERVIEW.md`, then `README.md`. They cover: shared engine upgrades (acting, faces/lip-sync, camera, captions/overlays, sound, QA); TOWN 2.0 with the **In This Town script bible** (`01b`); PALS (ASMR-first creature dramas); DOUBLE IT; YOU DECIDE; the render contract; and `kit_patch/` (overlay fixes). The reference videos are not in git; they come in the partner zip. |
| [`shorts-research`](shorts-research) | The research behind it: reports, deep-research notes (formats, local models, storytelling, audio, animation, town trends) and reel studies (metadata, transcripts, cut/sound measurements and the scripts that measure them). Downloaded videos are not included. |
