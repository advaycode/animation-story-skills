---
name: film-knowledge
description: A film-craft and story knowledge base for an agent that writes scenes, shot lists, story batches and video-model render jobs. 278 named devices in 17 groups (plot archetypes, narrative structures, time and point of view, character engines, tension, reveals and endings, lens, shots, camera movement, lighting, colour, editing, sound, short-form vertical), each worked out in a deep document, plus a story factory that deals out many distinct story shapes and a procedure for turning a studied reel into a job. Use when asked to write a story, a scene, a shot list or a batch of stories, to pick a device by name, or to turn a reference reel into a plan. Not a renderer: it is the knowledge a renderer's operator needs.
---

# film-knowledge

Everything is in this folder. Read `README.md` first; it gives the read order:

1. `00_SPINE.md`: the taxonomy. Scan it to pick devices by name.
2. `docs/15_scene_code_grammar.md`: how a device becomes fields in a job file and operations in the stitch.
3. `docs/14_video_model_prompting.md`: what a video model's clip obeys, and what must be done outside it.
4. The deep document for the group you are working in: `docs/01` to `docs/13`.
5. `docs/16_story_factory.md` when asked for many stories; `docs/17_reel_reproduction.md` when given a reel.

Many stories at once:

```bash
python tools/story_factory.py --n 200 --seed 7 --out stories/batch_01
```

It deals out distinct story shapes (at least three of six slots differ between any two, balanced,
unique settings); the agent then writes the words and the job for each brief.

Notes for anyone using this outside the author's own setup:

- Items marked **(original)** in the spine and the documents are the author's own inventions.
- Some documents point at files that are not in this repository: the motion engine's own rules
  (`../docs/PRINCIPLES.md`, `../docs/STILL_MOTION.md`) live in a separate, private library.
- `crawler/` rebuilds the reference corpus the documents were written against. The crawled text
  itself is not included: it is other people's writing. `crawler/sources.json` lists where it came from.
- Paths written as `<clay-stories>`, `<mograph>` or `<vault>` are the author's own folders; point them at yours.
