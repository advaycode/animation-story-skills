# Comparison shorts

A second kind of video beside the clay stories, started 2026-11-28 after the first reels the author sent
(`../research/reels/`): all of them were wordless, and most were one unbroken shot built on a
comparison. A comparison short is **12 to 15 seconds, one shot, no dialogue**: a few neighbours of
Orchard Row do the same task in different ways, a few small labels name the ways, and one thing
happens near the end that the viewer has to finish for themselves.

It is made with the same clay people, materials, lights and stop-motion timing as the episodes, so
it reads as the same series. Nothing is paid and nothing leaves this machine.

## What makes one (from the reels, see `../research/reels/PATTERNS.md`)

- Something is already being done on frame 0. No intro.
- The sides are labelled at once, so the viewer picks one.
- One thing visibly progresses the whole time (here a plant climbing), so there is always something to watch.
- The payoff is one event in the last third, then the result is held for two or three seconds.
- The moral is not written out. The last label names what happened, not what it means.
- The bottom fifth of the frame is plain ground: Instagram covers it with the caption and buttons.
- Our own idea, our own look. Never the reference's characters, image, wording or layout trick.

## Files

| File | What it is |
|---|---|
| `make_short.py` | runs Blender, stacks the lanes, adds the labels, counters and sound, writes the video |
| `shortlib.py` | Blender-side helpers shared by the scenes: scene setup, the plain outdoor set, an `Actor` whose hands, lean, head and prop can be placed freely, a lane camera, and the photo loop for several lanes |
| `soundkit.py` | the pieces a soundtrack is built from (thunk, scrape, ting, swell, creak, boom, drone, chord) and a `Track` to lay them on a timeline |
| `<slug>/PLAN.md` | from 002 on: the idea, why a stranger can follow it, and the sound timeline, written before any picture |
| `<slug>/scene.py` | the Blender scene for that short, built on `../scripts/blender` (the renderer is imported, not changed) |
| `<slug>/sound.py` | from 002 on: the soundtrack, built from `soundkit.py` on the timeline in `short.json` |
| `<slug>/short.json` | title, length, lanes, the timeline of events, labels and counters, the caption for the post |
| `<slug>/work/` | frames, label pictures, sound, `layout.json` (where things are in the picture and when they happen) |
| `<slug>/out/` | `<slug>.mp4`, `sheet.jpg` (twelve frames in order), `caption.txt` |

## Making one

```bash
python shorts/make_short.py shorts/<slug> --sound               # build work/sound.wav first; check it with reel_audio.py before any picture
python shorts/make_short.py shorts/<slug> --draft 0.6,5,10.4   # stills at those seconds with labels and counters on, as one sheet
python shorts/make_short.py shorts/<slug>                       # every frame (15 photos per second of video), then the finish
python shorts/make_short.py shorts/<slug> --post                # keep the frames; redo labels, sound and the encode (under a minute)
```

Look at the draft sheet before the full render, and at `out/sheet.jpg` after it. A new short needs a
new `scene.py`: copy `001-forgotten-plant/scene.py`, keep `main()` and the helpers, and replace the
house, the roles and what happens. Do not edit `scripts/blender/` for a short; register new props in
the scene file the way the watering can and the lamp are.

The first render after new materials are added sits for 10 to 20 minutes while the graphics driver
compiles shaders (the Blender window shows "Not Responding" and one core is busy). That is normal,
happens once, and must not be interrupted: a killed compile starts again from nothing. Never park
objects far away to hide them (the shadow maps stretch to cover them); hide them or sink them just
under the ground.

Do not start a render between 00:15 and 06:30 or while the nightly job is rendering: both use Blender
and the same graphics memory.

## The shorts

| # | slug | idea | status |
|---|---|---|---|
| 001 | `001-forgotten-plant` | Three neighbours water, talk to and light their seedlings; the pot nobody remembered grows past all three floors and flowers | made 2026-11-28; **rejected by the author the same day** (it could not be followed, and the music of the references had not been understood); never posted |

| 002 | `002-sharpen-the-axe` | Two identical woodcutters; one never stops, one stops to sharpen and fells his tree in three blows | made 2026-11-28 with the checklist below: sound planned and measured first, two cold viewers; not posted |

## Before making another one (learned from 001)

Why 001 failed is written out in `../research/reels/PATTERNS.md` ("Why the first comparison short
failed"). In short: a flat nursery-tune soundtrack with nothing on the payoff, three different people
doing three different things, a joke that needed something to be seen not happening, and nobody who
did not know the idea looked at it first. So:

1. **Plan the sound first.** Write the sound's timeline before the scene: what it is made of, where it
   is quiet, what happens in it at the payoff (a rise of at least 8 dB, a boom, a switch or a drop
   after silence), and an effect for every visible action. Time the picture to it. Check the finished
   video with `python ~/.claude/skills/yt-watch/scripts/reel_audio.py <folder with video.mp4>`: the
   biggest rise must be at the payoff, and the level must move at least 7 dB over the short.
2. **One figure, one action, one difference.** Every lane shows the same thing done the same way until
   the one moment the video is about. If a label has to be read before the picture makes sense, the
   picture is wrong.
3. **Whoever loses must be seen to lose.** Nothing in the idea may depend on the viewer noticing that
   something did not happen.
4. **The subject is the biggest thing in the frame.**
5. **A cold viewer first.** Give the contact sheet and nothing else to a fresh subagent and ask what
   happened and what the point was. If it cannot say, the short is not shown to the author.
6. The music we can synthesise is thin beside the references' produced tracks and built effects.
   What to do about that is his decision (see "Waiting for the author" in `PATTERNS.md`).
