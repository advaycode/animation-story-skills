# What the studied reels taught

The clean summary of the reel studies in this folder (one breakdown note per reel; the procedure is
in `README.md`). A lesson is put into use from its first reel as a trial rule and becomes proven when
three breakdowns from at least two creators back it. `scripts/learned.py` keeps the live list and
every change made for a rule; `config/learned.json` is its store.

## What the reels have in common

1. **Almost none has dialogue.** A song or a built effects mix carries the feeling; a few words of
   text on screen carry the rest.
2. **Most are one unbroken shot**, 12 to 24 seconds long. The one that cuts runs a minute.
3. **Something is already happening on frame 0.** No title, no greeting, no establishing shot.
4. **Many are comparisons**: the same task done two or more ways, side by side or in turn, and the
   difference between the ways is the whole story.
5. **One object carries the story** and matters more each time it comes back.

## What they do with sound

Sound was first studied as a loudness figure, and the first video made from that study was rejected
for it. Every reel is now studied with `reel_audio.py` (tempo, sections, rises and drops, the frame
at every strong hit), and the track's name is read off the post.

| reel | track (as named on the post) | what the sound is | what it does at the payoff |
|---|---|---|---|
| Royal vs Wise | a library song about a child and an absent father | one emotional song, no effects | the three turns of the story sit on the song's three changes (chorus in, bass out, swell back), each within 0.1 s |
| Quits at 99 | original audio | a quiet pad plus an impact on every hammer blow, quickening with the picture | a bass swell from 0.7 s before, a boom on the break, a held chord after |
| Motivation vs Discipline vs Ego | original audio | a drone and one huge slow hit every 2.5 s: the sound of weight | the whole sound switches from grinding to breezy as the punchline arrives |
| Gave his last | a library track | one sad song at a constant level; the lines are on caption cards | nothing changes: the song sets the mood, the cards tell the story |
| How outlets work | original audio | effects only: clicks, whip cracks, patter, a roar, a chime | +13 dB (bass +26 dB) the instant the machine takes off |
| The jar trick | original audio | an upbeat bed with effects on the actions | 8 s of near silence, then a +23 dB drop on the frame the lid comes off |

1. **The payoff has a sound of its own**, and it is the biggest sound event in the reel. Four ways of
   doing it: a change of section in a song, a swell and a boom, a switch of style, silence and then a drop.
2. **Quiet comes before loud.** The level moves 7 to 23 dB in most of them. The one flat soundtrack
   belongs to the one reel that has caption cards doing the talking.
3. **Most build their own sound** and lay effects on the action: a hit for every blow, patter for
   every scurry. The ones that use a library song chose one whose feeling, or whose words, are the story's.
4. **Nothing is cut to the beat.** Cuts land on a beat about as often as chance. What is timed is the
   big moments of the story against the big changes in the sound.
5. **The tone is serious.** Most are in a minor key and none sounds like a nursery tune. The comic
   ones play it straight until the drop.

## Rules in use for the clay episodes

Printed for the episode writer by `python scripts/learned.py`:

1. **Hook (proven).** In clip 1 the story's object is already on screen and someone is doing something
   with it, and the clip-1 line is 6 words or fewer.
2. **Story (proven).** Show the story's object in at least three clips before the payoff: first only
   seen, then used for something small, then it decides the twist.
3. **Sound (proven).** The clip just before the twist has no music, and the twist clip starts with a
   sound effect, so the reveal lands out of a quiet moment.
4. **Sound (proven).** Every action a viewer can see has a sound on it: steps, a thud, paper, a pop.
5. **Story (trial).** Three escalation clips that show the same struggle three times, each worse; no
   side plot to fill time.
6. **Pacing (trial).** 14 to 16 clips, so the episode runs 40 to 48 seconds.
7. **Story (trial).** In the payoff, a different character says back a short line first said to them
   early on, so the ending answers the beginning.
8. **Story (trial).** In the twist clip, the one the object proves wrong is on screen watching.

## Why the first comparison short failed, and the checklist that came out of it

`shorts/001-forgotten-plant` was rejected the day it was made. Measured the same way as the reels:

- **Sound.** A cheerful major-key loop at one level from start to finish (it moved 4 dB where the reels
  move 7 to 23), with nothing on the payoff.
- **Too much to read.** Three different people doing three different things: three labels had to be
  read before the picture meant anything.
- **Nothing visibly failed.** The joke needed something to be seen not happening.
- **The subject was the smallest thing on screen.**
- Nobody who did not know the idea looked at it first.

So, before any new short (full version in `shorts/README.md`):

1. Plan the sound first, build it, and measure it: the biggest rise must be at the payoff and the
   level must move at least 7 dB.
2. One figure, one action, one difference.
3. Whoever loses must be seen to lose.
4. The subject is the biggest thing in the frame.
5. A cold viewer gets the labelled draft sheet and nothing else, and must be able to say what
   happened and what the point was.
