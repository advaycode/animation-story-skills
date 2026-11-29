# knowledge/ : the film-craft context folder of the video library

Built 2026-11-27 so that an agent working in this library can write a scene, a shot list, a story
or a whole render job at the level of the first an earlier PSA job habits block (v2, 2026-11-24)
without being told how film works. The habits job was the proof: 13 shots, every cut a designed
move, the model asked only for what it can do (people, hands, liquid, smoke, light), everything
else (camera, falls, transitions, light dying, sound) done frame-exact in the stitch. This folder
is what that job knew, written down, widened to the whole of film grammar and story craft, and
backed by a crawled corpus.

the author's ask, verbatim: "the idea is that you should be so well versed in content production that
you can write the code for scenes in such detail that i can just ask you to make 100-200 stories
etc or send you reels and you can reproduce or produce with extreme quality."

## Read order for an agent

1. `00_SPINE.md`: the taxonomy. 278 named devices in 17 groups, each with a one-line gloss. Scan
   it to pick devices by name.
2. `docs/15_scene_code_grammar.md`: how any device becomes `film.json` fields and stitch operations,
   and what the GPU is and is not asked for. Read this before writing any job.
3. `docs/14_video_model_prompting.md`: what a Wan 2.2 clip obeys, the official vocabulary, the
   negative prompt as a style lock, the proven 5060 Ti settings, how other models differ.
4. The deep doc for whatever you are doing: `docs/01` to `docs/13`, one per spine group.
5. `docs/16_story_factory.md` when asked for many stories; `docs/17_reel_reproduction.md` when
   sent a reel.

The library's own motion rules still apply on top: `../docs/PRINCIPLES.md` (13 principles),
`../docs/STILL_MOTION.md` (the swipe/whoosh/label grammar), the taste doctrine in memory `taste.md`.

## What is in here

| Path | What |
|---|---|
| `00_SPINE.md` | The taxonomy, the author's list of 2026-11-27, with his original devices marked |
| `docs/01_plot_archetypes.md` | 20 archetypes: engine, obligatory scenes, how each compresses to a short |
| `docs/02_narrative_structures.md` | 22 structures and forms, each with a beat grid and a 30, 60 and 180 s version |
| `docs/03_time_pov_narration.md` | time manipulation and point of view: 20 devices |
| `docs/04_character_engines.md` | 12 engines that make a character move |
| `docs/05_tension_reveals_endings.md` | hooks, reveals, 8 endings, and the 10 original story devices worked out |
| `docs/06_lens_exposure.md` | 18 lens and exposure facts and what each reads as |
| `docs/07_shots_angles_composition.md` | 18 shot sizes, 10 angles, 20 composition rules |
| `docs/08_camera_movement.md` | 24 moves: what each means, what the model can do, what the stitch does |
| `docs/09_lighting.md` | 22 setups with ratios, colour temperatures and the prompt words that get them |
| `docs/10_color_grade.md` | 11 grades, palettes as numbers, grading in ffmpeg/PIL |
| `docs/11_editing_transitions.md` | 23 cuts and transitions, with frame counts |
| `docs/12_sound.md` | 11 sound devices and how `score.py`/`finish.py` make them |
| `docs/13_short_form_vertical.md` | reels, Shorts, TikTok: hook, retention, captions, loop, what the data says |
| `docs/14_video_model_prompting.md` | Wan 2.2 and friends: prompting, settings, limits, the 5060 Ti recipe |
| `docs/15_scene_code_grammar.md` | the device to code mapping, the `film.json` schema, stitch operations |
| `docs/16_story_factory.md` | generating 100 to 200 distinct stories: combinatorics, constraints, QA |
| `docs/17_reel_reproduction.md` | from a reel's shot table (yt-watch) to a shot list to a job |
| `docs/18_original_visual_techniques.md` | the author's 10 original visual devices, each with its exact stitch operation and a worked shot |
| `tools/story_factory.py` | distinct story shapes for a batch (docs/16) |
| `crawler/fill_sources.py` | refills every term's Sources line from the corpus (relevance-gated) |
| `crawler/film_crawl.py` | the crawler (see below) |
| `crawler/sources.json` | every seed: titles, URLs, queries; edit this, never the corpus |
| `corpus/` | the crawled documents, one Markdown file each, plus `catalog.json`, `index_by_topic.json`, `summary.json`, `crawl.log` |

## The corpus and how to use it

Every file in `corpus/<source>/<uid>.md` has a header: `url`, `title`, `license`, `tag`, `chars`.
`corpus/index_by_topic.json` maps every spine term to the documents that mention it most, so

    python -c "import json;print(json.load(open('corpus/index_by_topic.json'))['Dolly Zoom / Vertigo Effect'][:5])"

gives the five best documents for a device, and `corpus/catalog.json` turns a uid into a path.
`grep -ril "dolly zoom" corpus/` works too.

**Licenses.** `cc`: Wikipedia, Wikibooks (CC BY-SA), MIT OCW, public-domain books, Apache/MIT
model repos. May be quoted with attribution. `ref`: everything else (craft blogs, YouTube
transcripts, archive.org scans of books still in copyright). Read for understanding, paraphrase,
never quote into a film, a script or a doc. Nothing in the corpus is ever copied into a film.

**Sources that refuse automated clients** (403 with an honest User-Agent, 2026-11-27):
studiobinder.com and masterclass.com. The crawler does not disguise itself to get past that; those
pages stay listed in `sources.json` so a person can read them in a browser if wanted. Several
guessed article URLs on premiumbeat, frame.io, wolfcrow, ascmag and ted.com were 404 or
script-only pages and were not pursued. TV Tropes, No Film School, Backstage, MIT OCW and the
model repositories did land. Wikipedia rate-limits anonymous clients to roughly 500 requests an
hour (HTTP 429), so that source runs at one request every 8 s and skips the per-term search unless
`WIKI_EXPAND=1`. Gutenberg's API (gutendex) and gutenberg.org were unreachable; the same
public-domain books (Aristotle, Freytag, Münsterberg, Lindsay, Sargent, Pudovkin) come from
archive.org instead.

## The crawler

    cd knowledge
    python crawler/film_crawl.py all              # everything, resumable (existing files skipped)
    python crawler/film_crawl.py web youtube      # chosen sources
    python crawler/film_crawl.py index            # rebuild catalog + topic index only
    python crawler/film_crawl.py --max 20 wikipedia

Derived from `HolyClaude/agents/crawler_agent.py` (rate limiter, backoff, sha256 catalog,
validation gate) and `~/tools/yt-research` (yt-dlp search). Generic User-Agent, robots.txt
respected, per-domain delays, no video or audio downloaded (YouTube gives English captions only).
Needs `requests`, `bs4`, `lxml`, `yt_dlp` (all present in the laptop's Python 3.12).

To widen the corpus: add titles, URLs or queries to `crawler/sources.json` and run the source
again. To study one video properly (frames as well as words) use the `yt-watch` skill, not this.

## Rules for writing with this folder

- Pick devices by name from the spine and say the name in the shot list (`"device": "dolly zoom"`),
  so the choice is reviewable.
- Every device in a job must be executable: either a prompt the model obeys (doc 14) or a stitch
  operation that exists (doc 15). If neither, it is not in the film.
- the author's original devices (marked in the spine) are ours. Use them; never credit them elsewhere.
- Never copy a reference's footage, art, script, layout, palette or branding. Learn the device,
  make the thing new (memory `feedback_reference_style`).
- His team's shot list or previz owns order and cut times (memory `feedback_sequence_from_reference`).
- When real footage exists, build from it; generation only continues frames (memory
  `feedback_real_footage_over_generated`).
