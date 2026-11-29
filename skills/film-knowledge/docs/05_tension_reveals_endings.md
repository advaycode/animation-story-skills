# 05. Tension, hooks, reveals, endings, and the original devices

This doc covers the devices that control what the audience knows and when: the sixteen hooks and
reveals that hold attention, the eight shapes an ending can take, and the author's ten original story
devices, each worked out as a 45 second short so it can be used straight away. Tension is the
distance between what the audience knows and what the character knows, and every device here either
widens that gap, holds it open, or closes it. For a short the gap has to open inside the first
three seconds and close in the last cut. Field names and stitch operations are in
`15_scene_code_grammar.md`.

## Tension, hooks and reveals

### Cold Open

**What it is.** A scene that begins the film or episode before any title, credit or framing device,
usually at high stakes and often with characters or a situation we have not been introduced to.
The term comes from American television, where the cold open was invented to stop viewers
changing channel during the title sequence. In features it is the pre-credits sequence (Bond's
gun-barrel teaser is the formal ancestor).

**Why it works on an audience.** Attention is highest and least committed in the first seconds; a
cold open spends that attention on a question rather than on names. Dropping the viewer in without
context forces active watching (who are these people, why is this happening), which is the
Zeigarnik effect in miniature: an open loop that the mind wants closed. It also sets register
(tone, pace, danger level) by example rather than promise.

**How to build it.**
1. Choose a moment of consequence that the main story will explain or pay off.
2. Strip every line of exposition from it; let objects and behaviour carry context.
3. End it on an image or line that is a question, then cut to the title or the ordinary world.
4. Make the main story reconnect to it at a known point (often the midpoint or the start of act
   three) so the open is a promise kept.
5. Keep it short relative to runtime: under ten percent.

**Canonical examples.** Inglourious Basterds opens with the farmhouse interrogation, a complete
short film before the title. Breaking Bad's pilot opens on the RV and the trousers in the desert.
The Dark Knight's bank heist introduces the Joker before anyone says his name. Nearly every
episode of The X-Files and Law & Order is a cold open by design.

**In a 30-60 s short.** A short is almost entirely cold open; the device becomes "no title, no
establishing shot, the first frame is already the problem". 0 to 3 s the consequential image.
3 to 6 s one beat of context by object. Then the story. The cut that matters is the first cut,
which must change scale (ECU to WS or the reverse) so the viewer knows the open is over and the
story has begun.

**In our pipeline.** Clips: the first clip is the one with the strongest single action in the
whole film, rendered first and with the most takes. Stitch: no fade in (`fade_in_frames` 0 or
minimal), the first cut as the film's largest scale change, title or caption never before the
first cut.

**Pairs well with / clashes with.** Pairs with In Medias Res, Howcatchem, Hitchcock's Bomb Under
the Table, Smash Cut. Clashes with Freytag's Pyramid taken literally, which wants exposition first.

**Failure modes.** The open is a spectacle with no question, so it is forgotten. The open is never
reconnected to the story. The open explains itself in dialogue.

**Sources.** `web/e5734ebcf29daf4c` (The Teaser - TV Tropes, ref); `wikipedia/3e16459ef025ea13` (Cold open, cc)

### Chekhov's Gun

**What it is.** The principle, attributed to Anton Chekhov in letters to younger writers, that
anything given prominence early must be used later: if a rifle hangs on the wall in act one it
must fire by act three, and if it will not fire it should not hang there. As a device it is a
planted object, line or skill whose later use resolves the plot. It is a subset of Planting and
Payoff, specific to a concrete thing.

**Why it works on an audience.** Prominence creates expectation; the mind files the object and
waits. When it fires, the payoff feels inevitable rather than convenient, because the audience was
told. The device also rewards attention, which trains the audience to watch everything closely,
raising engagement across the whole film.

**How to build it.**
1. Choose the object that will solve or turn the climax.
2. Introduce it early in a scene that is about something else, with one moment of emphasis (a
   close-up, a character touching it, a line).
3. Do not mention it again until the payoff, or mention it once more in a way that seems to
   dismiss it.
4. Fire it at the climax in a way that is surprising in use but obvious in hindsight.
5. Make sure nothing else given equal emphasis is left unused.

**Canonical examples.** The ring in Shaun of the Dead's garden scene, where nearly every object
mentioned is later used. The flare gun in Jaws, shown aboard the Orca before it matters. Hermione's
Time-Turner, introduced as a schedule gadget. Edgar Wright's films are built almost entirely of
Chekhov's guns.

**In a 30-60 s short.** One gun, planted at 3 to 6 s in an insert cut, fired at 24 to 30 s. The
emphasis at planting must be the only insert in the first half, or it does not register. The cut
that matters is the insert at planting: hold it one beat (0.75 s) longer than the rhythm wants.

**In our pipeline.** Clips: the object handled once early (a hand sets it down) and used once late;
both actions from start frames where the object already exists, since i2v will not invent a
consistent object. Stitch: a locked insert at planting with the same screen position reused at the
payoff; a Sonic Foreshadowing cue (its sound) at both moments.

**Pairs well with / clashes with.** Pairs with Planting and Payoff, Foreshadowing, Countdown in
Objects, Insert Shot, Mentor's Death. Clashes with Red Herring if the audience cannot tell the gun
from the herring at planting; they must look different in treatment.

**Failure modes.** The gun is planted so heavily it is a spoiler. The gun is never fired (an
unfired gun is a continuity promise broken). The gun is fired by someone who was never shown
knowing it existed.

**Sources.** `web/bc800b869ae2178a` (Chekhov's Gun - TV Tropes, ref); `wikipedia/4cd12f93622ff7a3` (Chekhov's gun, cc)

### Red Herring

**What it is.** A clue, character or event given weight so that the audience (and often the
characters) pursue a false explanation, which the true explanation later displaces. The name is
folk etymology about dragging a smoked fish across a trail to mislead hounds. The device belongs
to mystery but is used wherever a reveal needs protecting: the writer gives the audience something
plausible to believe so they stop looking.

**Why it works on an audience.** People stop searching once they have a satisfactory answer, so a
herring buys the writer time. When the truth arrives, the herring's collapse is itself a pleasure
(the detective's "I was wrong"), and the audience re-reads earlier scenes, which lengthens the
film in memory. A fair herring also makes the final reveal feel earned: we were given a chance.

**How to build it.**
1. Write the true solution first.
2. Design a false solution that explains the same early evidence at least as well.
3. Give the false solution a champion, a character who believes it, so it is argued for in scene.
4. Plant one detail early that is consistent only with the truth, and bury it under the herring.
5. Collapse the herring in one scene, then reveal the truth within the next.

**Canonical examples.** Bishop Aringarosa in The Da Vinci Code, built to look like the villain.
Severus Snape in the first Harry Potter book, where every clue points at him and one points at
Quirrell. The entire middle of Knives Out, where the film shows us Marta's apparent guilt so we
stop suspecting Ransom. Scream's Billy, cleared on screen and then revealed.

**In a 30-60 s short.** One herring, one truth, one planted detail. 0 to 3 s the crime or question.
3 to 15 s the herring built from two shots that point one way. 15 to 18 s the planted detail,
unremarked. 18 to 27 s the herring collapses. 27 to 30 s the truth. The cut that matters is the
one from the collapse to the truth, which should re-show the planted detail.

**In our pipeline.** Clips: the herring's actions must be as fully rendered as the truth's; a
cheap herring reads as the stitch favouring the truth. Stitch: give the herring the same framing
treatment as the truth (same push, same light) so no visual bias leaks; the planted detail as a
quiet insert without a sound cue.

**Pairs well with / clashes with.** Pairs with Whydunit, Plot Twist, Twist Ending, Unreliable
Narrator, Obstructed Frame. Clashes with Howcatchem (the audience already knows the truth) and
with Dramatic Irony aimed at the same question.

**Failure modes.** The herring is the only suspect, so nobody is fooled. The truth was never
plantable in retrospect, so the twist cheats. The herring is dropped without a collapse scene.

**Sources.** `web/adc580c693ee9894` (Red Herring - TV Tropes, ref); `wikipedia/87e0b7dc72031dbd` (Red herring, cc); `wikipedia/7450fb21ad839003` (Plot twist, cc); `web/e5734ebcf29daf4c` (The Teaser - TV Tropes, ref); `web/bc800b869ae2178a` (Chekhov's Gun - TV Tropes, ref)

### MacGuffin

**What it is.** An object or goal that everyone in the story pursues and that drives the plot, but
whose nature does not matter to the audience. Hitchcock popularised the term and told the story
of two men on a train and a device for trapping lions in the Scottish Highlands, where there are
no lions, so the device is nothing at all. The MacGuffin's value is entirely in who wants it;
unlike Chekhov's gun it never has to do anything.

**Why it works on an audience.** Pursuit is legible even when the prize is abstract, so the writer
can spend screen time on character and set pieces rather than on explaining what the prize does.
The audience accepts the stakes because the characters visibly do. A MacGuffin also keeps a story
portable: it can be stolen, hidden, swapped and lost, producing plot from one object.

**How to build it.**
1. Decide what every faction wants and why each wants it (the why can differ per faction).
2. Give it a physical form that can be carried, hidden and shown in a hand.
3. Resist explaining its contents or function beyond a line; if the audience needs a lecture, it
   is not a MacGuffin.
4. Move it between hands at every act turn.
5. End either with its recovery, its destruction, or its reveal as unimportant.

**Canonical examples.** The briefcase in Pulp Fiction, whose contents are never shown. The Maltese
Falcon, which turns out to be a fake, which is the point. The Rabbit's Foot in Mission: Impossible
III, never explained. The letters of transit in Casablanca. Marion's stolen money in Psycho, which
the film discards once it has served.

**In a 30-60 s short.** The MacGuffin is the fastest way to give a short a plot: an object, three
hands, one outcome. 0 to 3 s the object in hand one. 3 to 12 s hand two takes it. 12 to 24 s the
chase or negotiation. 24 to 30 s hand three, or the object gone. The cut that matters is each
change of hands; make them the only hard cuts and let everything else carry a transition.

**In our pipeline.** Clips: the object must be in the start frame of every clip it appears in,
designed as a simple high-contrast shape so i2v keeps it consistent; hand-offs are two clips
joined on a Cutting on Action frame, not one clip. Stitch: the object's screen path is planned so
each cut lands it where the eye already is (PRINCIPLES 1).

**Pairs well with / clashes with.** Pairs with Golden Fleece / Heist, The Con, The Quest,
Cross-Cutting, Match Cut. Clashes with Chekhov's Gun on the same object (a thing cannot be both
irrelevant and the solution).

**Failure modes.** The writer explains it at length, so it becomes a plot device the audience
can argue with. Nobody but the protagonist wants it. It is forgotten before the end instead of
being resolved or deliberately dismissed.

**Sources.** `web/a98fce123350e2ca` (MacGuffin - TV Tropes, ref); `wikipedia/e926dad1429b719d` (MacGuffin, cc); `wikipedia/ab0fc17f3f9b65e6` (Alfred Hitchcock, cc)

### Plot Twist

**What it is.** A reveal that changes the meaning of what came before: a fact the audience did not
know that, once known, forces a re-reading of earlier scenes. A twist differs from a surprise in
that it is retrospective; the surprise is in the past of the film, not its future. Aristotle's
peripeteia and anagnorisis (below) are the two halves of it, reversal and recognition, and the
classical rule still holds: it must arise from what was shown, not from outside.

**Why it works on an audience.** The pleasure is double: the shock of the reveal and the replay of
the film in memory with the new key. A well-built twist makes the viewer feel they could have seen
it, which flatters them, and makes them want to watch again, which is the only free second viewing
in cinema. It also converts the whole runtime into setup, so no scene was wasted.

**How to build it.**
1. Write the true story in full, then decide which fact the audience will not be told.
2. Write the film so that every scene is consistent with both the false reading and the true
   one; test each scene against both.
3. Plant at least three clues that read as texture on first viewing and as evidence on second.
4. Place the reveal where the story can still use it (a late-act twist needs a short tail; a
   midpoint twist needs a new act).
5. Show the re-reading on screen in a few shots (the replay montage is a convention for a reason).

**Canonical examples.** The Sixth Sense, whose rule (no one but Cole speaks to Malcolm) is kept in
every scene. Fight Club, where the twist recontextualises every two-shot. The Usual Suspects, built
as an unreliable narration. Psycho's twist is at the midpoint, killing the protagonist, and the
film changes genre to survive it. Oldboy's twist is a recognition that destroys the hero.

**In a 30-60 s short.** One fact withheld, two clues, the reveal, one replay beat. 0 to 3 s the
situation as the audience will misread it. 3 to 18 s the story with two clues planted as inserts.
18 to 24 s the reveal in one shot. 24 to 30 s a flash of one earlier shot, now readable. The cut
that matters is the reveal cut; it should be a scale change and a register change at once (a
Smash Cut).

**In our pipeline.** Clips: the reveal shot is a new start frame from the T2V model that shares
geometry with an earlier clip's frame; i2v cannot be relied on to produce the reveal inside a
clip. Stitch: the replay is a two-frame-per-shot re-cut of earlier frames with a grade shift,
which the stitch does from frames it already has.

**Pairs well with / clashes with.** Pairs with Twist Ending, Red Herring, Unreliable Narrator,
Rashomon Structure, Smash Cut, Mirror Interval. Clashes with Howcatchem and Dramatic Irony, which
give the audience the truth up front.

**Failure modes.** The twist contradicts something shown, so it cheats. The twist is the only
thing the film has, so it has no second viewing. The clues are so visible the audience arrives
early.

**Sources.** `wikipedia/7450fb21ad839003` (Plot twist, cc); `web/da9681fe9c7a15a2` (Gainax Ending - TV Tropes, ref)

### Anagnorisis

**What it is.** Aristotle's term in the Poetics for the moment of recognition: a change from
ignorance to knowledge, most powerfully when the knowledge is about one's own identity or
situation and the people one loves or hates. Oedipus learning who his wife is; Othello learning
what he has done. In modern craft it is the realisation beat, usually placed at the end of act
two or inside the climax, and it is the character's side of what the audience experiences as the
twist.

**Why it works on an audience.** Recognition is the emotional climax of tragedy because the
suffering becomes understood by the sufferer; pity needs the character to know. It also closes
the dramatic-irony gap the whole film has run on, and closing a long-open gap releases
accumulated tension in one moment. The best recognitions are silent, because the audience already
knows and only needs to see the face.

**How to build it.**
1. Decide what the character does not know that the audience does, or will learn at the same
   moment.
2. Build the scenes so that the character's ignorance is active, not passive: they act on the
   wrong belief.
3. Choose the object or line that will carry the recognition: something small and concrete.
4. Stage the recognition as a look, a stillness, then one action, in that order.
5. Follow it with the reversal (peripeteia) or make it the reversal.

**Canonical examples.** Oedipus Rex is the type. The ending of Arrival, where Louise understands the
shape of her own life. Charles Foster Kane's Rosebud is a recognition given to the audience and
withheld from every character. Michael Corleone's "I know it was you, Fredo" is a recognition
played as a kiss.

**In a 30-60 s short.** A short can be a single recognition if the setup is fast. 0 to 3 s the
false belief acted on. 3 to 18 s the belief pursued. 18 to 21 s the object that tells the truth,
in insert. 21 to 27 s the face, no cut. 27 to 30 s one action that shows the new knowledge. The
cut that matters is from the insert to the face; the face shot must be the longest in the film.

**In our pipeline.** Clips: a face changing from one state to another slowly, which i2v does well
with a prompt that names the two states and the order ("looks down at the letter, expression
shifts from hope to understanding, eyes close"). Stitch: a Slow Creep push during the face shot,
all sound dropped except room tone (Silence Drop), the next cut hard.

**Pairs well with / clashes with.** Pairs with Peripeteia, Tragedy, Fatal Flaw, Lie the Character
Believes, Silence Drop, Choker. Clashes with Deus ex Machina, which replaces understanding with
rescue.

**Failure modes.** The character says what they have realised. The recognition is cut away from
too early. There was no active ignorance before it, so there is nothing to recognise.

**Sources.** `wikipedia/987a754dd59f4b3b` (Anagnorisis, cc); `wikipedia/bd2666fc684a74b6` (Peripeteia, cc); `wikipedia/7450fb21ad839003` (Plot twist, cc)

### Peripeteia

**What it is.** Aristotle's reversal: a sudden change of the action to its opposite, in the
direction of probability or necessity. The messenger who comes to relieve Oedipus's fear and
instead reveals his origins is the classical case. In modern terms it is the reversal of fortune,
the turn, the beat on which a scene or act flips from winning to losing or the reverse. McKee
treats every scene as needing one; the midpoint and the act-two low are the structural ones.

**Why it works on an audience.** A reversal is a surprise that obeys the rules, so it delivers
shock without cheating. Human attention is reset by change of direction; a scene that reverses
is remembered as a scene, one that proceeds is remembered as filler. Reversals also make outcome
genuinely uncertain, which is the condition for suspense to exist at all.

**How to build it.**
1. Set the scene's apparent direction clearly in its first third (she is about to win).
2. Introduce the reversing agent as something already present or already promised, not new.
3. Flip the direction in one beat, not gradually.
4. Let the characters react in behaviour before any line.
5. Make the new direction the one the next scene follows; a reversal that is undone is a fake.

**Canonical examples.** The Red Wedding in Game of Thrones, set up as a reconciliation feast. The
midpoint of Parasite, when the old housekeeper rings the doorbell. Marion's murder in Psycho. The
car hitting Casey in Burn After Reading is a comic reversal. Aristotle's own example is the
messenger in Oedipus.

**In a 30-60 s short.** One reversal is the natural shape of a short: setup, turn, consequence. 0
to 3 s the direction stated. 3 to 15 s the direction pursued with growing confidence. 15 to 18 s
the reversing agent arrives (one beat). 18 to 30 s the new direction and its cost. The cut that
matters is the one on which the agent arrives; it should break the rhythm the first half has
established (a cut on the off-beat).

**In our pipeline.** Clips: the reversing agent is the action the clip is asked for (a hand
appears, a door opens, a glass tips); keep the first half's clips calm so the agent's motion is
the biggest movement in the film. Stitch: the pulse grid is held strictly until the reversal cut,
which lands off the grid; sound bed drops one register at the same frame.

**Pairs well with / clashes with.** Pairs with Anagnorisis, Midpoint Shift, False Victory, Smash
Cut, Kishōtenketsu's ten (turn). Clashes with Slow Burn if used more than once; a slow burn has
one reversal at the end.

**Failure modes.** The reversing agent is new to the story, so it is a Deus ex Machina. The
direction before the turn was never clear, so there is no turn. The reversal is undone in the
next scene.

**Sources.** `wikipedia/bd2666fc684a74b6` (Peripeteia, cc); `archive/e36d1601cf101909` (Play-making: A Manual of Craftsmanship, ref); `wikipedia/987a754dd59f4b3b` (Anagnorisis, cc); `wikipedia/7450fb21ad839003` (Plot twist, cc)

### Cliffhanger

**What it is.** An ending placed at the point of maximum danger or maximum question, so that the
audience must return for the resolution. The term comes from serial fiction (Thomas Hardy's hero
literally hanging from a cliff in A Pair of Blue Eyes, and the movie serials of the 1910s and
1920s). In television it is the act-out and the season finale; in short-form video it is the loop
ending and the part-two hook.

**Why it works on an audience.** An unfinished task is held in working memory with more energy
than a finished one (the Zeigarnik effect); a cliffhanger weaponises that. It also converts a
passive audience into one that acts (returns, comments, shares), which is the entire economy of
serialised and short-form content. Within a single film, an act-break cliffhanger carries the
viewer across the dip of the second act.

**How to build it.**
1. Identify the question the audience most wants answered at this point.
2. Bring the answer to within one action of being shown.
3. Cut before the action completes, on a frame that implies both outcomes.
4. Make the return (the next episode, the second part) deliver the answer in its first ten
   percent and then raise a new question.
5. Never resolve a cliffhanger with "it was a dream" or an off-screen fix; the audience punishes
   that.

**Canonical examples.** "Who shot J.R.?" in Dallas, the television model. Han Solo frozen in
carbonite, a feature cliffhanger that waited three years. Breaking Bad's "Face Off" is a resolved
act; its "Ozymandias" ends on a cliffhanger of departure. Nearly every episode of 24 ends on one
by format.

**In a 30-60 s short.** In short-form the cliffhanger is either a part-one ending ("part 2 in
comments") or, more honestly, a loop ending where the last frame leads back to the first. 0 to 3 s
hook, 3 to 24 s story, 24 to 29 s the action approaching completion, 29 to 30 s cut on the
ambiguous frame. The cut that matters is the last one, and it must be on a frame where the
outcome is genuinely undetermined, not merely hidden. FruitStories' playbook deliberately prefers
a finished ending over the reference channels' cliffhangers; use the device only when a part two
exists.

**In our pipeline.** Clips: the final clip is rendered with handle frames past the cut so the exact
frame can be chosen in the stitch. Stitch: the last frame is picked by eye from the clip's
frames, the sound is cut hard with no tail, and for a loop ending the last frame is matched to the
first frame's geometry.

**Pairs well with / clashes with.** Pairs with Open Loop, Ticking Clock, Hitchcock's Bomb Under
the Table, Real-Time Narrative, Smash Cut. Clashes with Full Circle and Epilogue Montage, which
want closure.

**Failure modes.** The question is one nobody cares about. The resolution cheats. The device is
used on every piece, so the audience learns there is never an ending and stops trusting the
channel.

**Sources.** `wikipedia/2ee2c330a6c0e492` (Cliffhanger, cc); `wikipedia/f8f946962d18492d` (Freeze-frame shot, cc); `web/e5734ebcf29daf4c` (The Teaser - TV Tropes, ref); `web/da9681fe9c7a15a2` (Gainax Ending - TV Tropes, ref); `wikipedia/7450fb21ad839003` (Plot twist, cc)

### Hitchcock's Bomb Under the Table

**What it is.** Hitchcock's distinction, given in his interviews with Truffaut, between surprise and
suspense. Two men talk about baseball for five minutes and a bomb goes off: fifteen seconds of
surprise. Show the audience the bomb under the table first, and the same innocuous conversation
becomes five minutes of suspense, because the audience is now a participant who wants to warn the
characters. The device is dramatic irony aimed at danger: the audience knows, the characters do
not, and the scene is ordinary on its surface.

**Why it works on an audience.** Suspense is sustained anticipation, and anticipation of a known
threat is far longer-lived than the shock of an unknown one. The ordinariness of the surface
makes it worse: every mundane line delays the thing we are waiting for. Hitchcock added that the
bomb must not actually go off, or the audience is punished for caring; the device is about the
waiting, and the release must come by other means.

**How to build it.**
1. Show the threat to the audience in a clear, unambiguous shot, before the scene.
2. Write the scene as if the threat did not exist: ordinary stakes, ordinary pace.
3. Return to the threat two or three times with inserts, each shorter than the last.
4. Let the characters nearly discover it and miss it at least once.
5. Resolve by discovery, escape or interruption, not by detonation (unless the story needs the
   loss, in which case the audience must have been warned the rules are cruel).

**Canonical examples.** Hitchcock's own Sabotage, where the bomb does go off and he regretted it.
The opening of Inglourious Basterds, where we know the family is under the floor. The Boston
Marathon sequence in Patriots Day. The dinner scene in Get Out once the audience suspects. Every
scene in Breaking Bad where Hank is in the room.

**In a 30-60 s short.** This is the single most useful device for a short because it makes an
ordinary scene gripping with no additional action. 0 to 3 s the bomb (the threat, shown plainly).
3 to 24 s the ordinary scene, with two inserts of the bomb at 9 and 18 s. 24 to 30 s the near
miss and the resolution. The cut that matters is the first return insert at 9 s: it tells the
audience the film knows what they are worried about.

**In our pipeline.** Clips: the ordinary scene as calm, slightly slow actions; the threat as a
still or a very small motion clip (a fuse, a timer, a leaking tap). Stitch: inserts cut on the
beat, each shorter (18, 12, 6 frames), with a Sonic Foreshadowing cue under the ordinary scene
rising in level; a Slow Creep on the ordinary scene across the whole span.

**Pairs well with / clashes with.** Pairs with Dramatic Irony, Howcatchem, Ticking Clock,
Countdown in Objects, Slow Creep, Insert Shot, Sonic Foreshadowing. Clashes with Plot Twist on
the same threat and with Red Herring (the bomb must be real).

**Failure modes.** The threat is shown ambiguously, so the audience is not sure and cannot worry.
The scene abandons ordinariness and becomes a chase. The bomb goes off with no warning that the
film is that cruel.

**Sources.** none crawled yet

### Foreshadowing

**What it is.** A hint, early in the story, of something that will happen later, placed so that it
does not read as a hint until the later event occurs. Foreshadowing differs from planting in that
it points at an event rather than at an object, and from a spoiler in that it is deniable on first
viewing: a line of dialogue with a second meaning, a weather change, a story told by a minor
character, a shot composition that will recur.

**Why it works on an audience.** It makes the later event feel fated rather than arbitrary, which
is the difference between a plot and a sequence of things. On a second viewing it creates the
sense of a controlled world, which is what makes films rewatchable. In the moment, well-placed
foreshadowing produces unease the viewer cannot explain, which is the texture of dread.

**How to build it.**
1. Write the ending first; list its key images, lines and sounds.
2. Place a muted version of each in the first act in a context where it means something else.
3. Keep each instance deniable: it must have a complete first-reading meaning.
4. Match form, not just content: a composition, a colour, a camera move that will recur.
5. Do not over-plant; two or three instances per payoff is enough, and more becomes a tell.

**Canonical examples.** Jaws' opening with the ocean, where the camera takes the shark's position
before we know there is a shark. The Godfather's oranges, which precede every death. "I have a bad
feeling about this" is comic foreshadowing by convention. The toy ships and trains in Titanic's
first act. Chekhov's rifle is both a gun and a foreshadowing.

**In a 30-60 s short.** One instance, placed in the first six seconds, paid in the last six. 3 to
6 s the deniable image (a shadow in the shape of the ending, a line that will mean something else).
24 to 30 s the ending, which should re-use the first image's framing. The cut that matters is the
one that lands on the echoing frame; let the audience see the match for a full beat before the
end.

**In our pipeline.** Clips: no special request; foreshadowing is a stitch and composition
decision. Stitch: the early shot and the late shot share `push` values and composition targets
(Echo Composition); a motif in the score (Leitmotif) appears quietly at the early shot and fully at
the late one.

**Pairs well with / clashes with.** Pairs with Chekhov's Gun, Planting and Payoff, Full Circle,
Echo Composition, Leitmotif, Sonic Foreshadowing, Debt Lighting. Clashes with Deus ex Machina by
definition (a rescue that was foreshadowed is not one).

**Failure modes.** The hint is too clear, so it spoils. The hint has no first-reading meaning, so it
is a dangling oddity. The payoff does not visually or aurally echo the hint, so nobody connects
them.

**Sources.** `web/34e186a748d76bf7` (Foreshadowing - TV Tropes, ref); `wikipedia/5fa9d7e1ec5c0810` (Foreshadowing, cc); `archive/c6de1d996ac08a5d` (THE ART OF DRAMATIC WRITING, ref); `archive/e36d1601cf101909` (Play-making: A Manual of Craftsmanship, ref); `archive/da2caa2987800d24` (Play-making; a manual of craftsmanship, ref)

### Planting and Payoff

**What it is.** The general discipline of which Chekhov's gun and foreshadowing are special cases:
every element that matters later is introduced earlier (planted), and every element introduced
with emphasis is used later (paid off). Plants can be objects, skills, rules of the world, lines,
relationships, or running gags. Payoff is the plant's return with a changed meaning or a new use.
The pairing is the basic unit of structure below the scene.

**Why it works on an audience.** It is how a story earns its ending: solutions that were planted
feel discovered, solutions that were not feel imposed. It also builds a contract with the viewer
(watch closely, it will matter), which raises attention across the whole film. Multiple plants
paying off in sequence at a climax produce the cascading satisfaction that the best third acts
have.

**How to build it.**
1. Outline the climax and list every element it uses: objects, skills, facts, relationships.
2. For each, find a scene in the first half where it can be introduced doing something else.
3. For each element you have introduced with emphasis, confirm it pays off; cut it if not.
4. Space the plants so no scene is only plants.
5. Pay off in an order that escalates, smallest first.

**Canonical examples.** Back to the Future, where almost every line of the first act is a plant
(the clock tower flyer, the lightning, Marty's guitar). Shaun of the Dead's opening monologue plans
the whole film. Hot Fuzz pays off nearly every background detail. Pixar's Up plants the grape soda
badge in the first five minutes and pays it in the last.

**In a 30-60 s short.** Two plants, two payoffs, in reverse order (last planted, first paid).
3 to 6 s plant A, 9 to 12 s plant B, 21 to 24 s B pays, 27 to 30 s A pays. The cut that matters
is the one onto A's payoff, which should re-use A's planting framing.

**In our pipeline.** Clips: plants are usually inserts, so render them as short still-based shots
rather than clips. Stitch: every plant is a shot entry with a `pairs_with` note naming its payoff
shot (see `15_scene_code_grammar.md`), and the self-test refuses a plant with no payoff and a
payoff with no plant.

**Pairs well with / clashes with.** Pairs with everything structural; it is the mechanism under
Chekhov's Gun, Foreshadowing, Full Circle, Echo Debt, Countdown in Objects. Clashes with
Picaresque and Anthology where segments are independent, unless plants cross segments
deliberately.

**Failure modes.** A plant with no payoff (a broken promise). A payoff with no plant (a cheat).
Plants that are flagged by the camera so heavily they become predictions.

**Sources.** none crawled yet

### Midpoint Shift

**What it is.** A turn at or near the exact centre of the story that changes its direction, its
stakes or its genre: the hero goes from reacting to acting, the goal is achieved early and proves
hollow, the threat is revealed to be something else. Snyder's beat sheet puts a "false victory or
false defeat" at the midpoint; Truby and Vogler describe an ordeal or a point of no return.
Formally, the midpoint divides the second act into two halves with different energy.

**Why it works on an audience.** Second acts sag because the audience knows the shape of pursuit;
a midpoint shift breaks the pattern and resets attention for the second half. It also raises the
cost of failure at the exact point where the audience has invested enough to feel it. In genre
terms a midpoint flip (romance to horror, heist to survival) is a reversal of the viewer's
expectations about the film itself, which is the largest reversal available.

**How to build it.**
1. Find the exact centre of the runtime.
2. Decide what changes: direction (defence to attack), knowledge (a reveal), or register (genre).
3. Make the first half's goal either achieved or made irrelevant at this point.
4. Give the second half a new concrete goal with a deadline.
5. Change the look from the midpoint on (lens, light, palette) so the shift is visible as well as
   narrative.

**Canonical examples.** Psycho's shower scene kills the protagonist at the midpoint. Parasite's
doorbell. From Dusk Till Dawn changes genre at the bar. In Alien the chestburster is the midpoint,
after which the crew is hunted rather than investigating. The Empire Strikes Back's midpoint is
the Falcon's arrival at Cloud City, from flight to trap.

**In a 30-60 s short.** The midpoint shift is often the whole story of a short: a thing that looks
like one kind of story turns into another at 15 s. 0 to 3 s hook in genre A. 3 to 15 s genre A
pursued. 15 s the shift, one cut. 15 to 27 s genre B. 27 to 30 s an ending that belongs to B but
rhymes with A's opening. The cut that matters is the one at 15 s, which should change framing,
light and sound at once.

**In our pipeline.** Clips: two sets of start frames with different `style` strings (the second
half's lighting and palette differ by design), both from the same character description. Stitch:
a hard register change at the midpoint frame (grade, bed, pulse rate), with `transitions` before
it soft and after it hard, or the reverse.

**Pairs well with / clashes with.** Pairs with Peripeteia, False Victory, Mirror Interval, Color
Arc, Smash Cut, Kishōtenketsu. Clashes with Slow Burn (which withholds its turn) and with
Real-Time Narrative where a genre change strains credibility.

**Failure modes.** The shift is a new complication rather than a change of direction. The two
halves look identical, so the audience does not feel the turn. The shift is placed at the
one-third point and leaves a long second half with no shape.

**Sources.** none crawled yet

### False Victory

**What it is.** A beat where the hero appears to have won, often by achieving the stated want, after
which the real problem appears or the victory is revealed as hollow. Snyder places one option for
it at the midpoint ("false victory") and TV Tropes calls the variant where hope is raised just
before disaster the "hope spot". It is a reversal engineered from success rather than from
failure, and its job is to show that the want was the wrong goal.

**Why it works on an audience.** Relief lowers the guard, so the next blow lands harder. Relief also
lets the audience feel, for a moment, the ending they expected, and then shows them it would have
been inadequate, which teaches the theme without a speech. Structurally the false victory lets a
film have two climaxes, a small satisfying one and the real one.

**How to build it.**
1. Let the hero achieve the stated want through competence, not luck, so the victory is credible.
2. Celebrate it briefly on screen; the audience must be allowed to believe it.
3. Reveal, through a consequence already set up, that the want was not the need or that the
   victory created the real threat.
4. Make the hero's reaction to the hollowness the thing that changes them.
5. The real climax must then cost more than the false one gained.

**Canonical examples.** The team escapes with the Ark in Raiders, then it is taken back on the
submarine. Harry catches the Snitch in his mouth and his team wins while the plot's real stakes
are elsewhere, a comic version. In The Social Network the launch of Facebook is a false victory for
Eduardo. The dinner celebration in Jurassic Park's first act before the power fails. In Up, reaching
Paradise Falls is the false victory; the house is there and Ellie is not.

**In a 30-60 s short.** The false victory is a strong shape for a short because the celebration is
a natural midpoint. 0 to 3 s the want. 3 to 15 s the pursuit. 15 to 18 s the win, with the brightest
frame in the film. 18 to 21 s the hollowness revealed by one object. 21 to 30 s the real problem
and the hero's response. The cut that matters is the one from the celebration to the object; it
should be the quietest cut in the film, no transition, sound dropped.

**In our pipeline.** Clips: the celebration as the most animated clip (a raised arm, a laugh), the
hollowness as a near-still (a hand lowering). Stitch: the celebration frame gets the highest key
and saturation in the grade and the object shot drops both, a Silence Drop across the cut, and the
real climax's light is darker than anything before.

**Pairs well with / clashes with.** Pairs with Midpoint Shift, Peripeteia, Want vs. Need, Pyrrhic
Victory, Silence Drop, High-Key into Low-Key. Clashes with Downer Ending if the false victory is the
only bright point (it reads as mockery).

**Failure modes.** The victory is won by luck, so its loss is not felt. The hollowness is explained
in dialogue. The real climax is smaller than the false one.

**Sources.** none crawled yet

### Dark Night of the Soul

**What it is.** The hero's lowest point, after the plan has failed and before the final push: the
beat where the goal looks lost and the character confronts the lie they have believed. Snyder's
beat sheet names it directly (beat 12, after "All Is Lost"); Vogler calls it the ordeal or the
death and rebirth; the phrase itself is a sixteenth-century mystical poem by John of the Cross
about the soul's passage through despair to union. In practice it is the moment of stillness before
act three.

**Why it works on an audience.** The ending's value is proportional to the depth of the low before
it. The dark night also performs the lie's breaking: stripped of the want, the character is
finally able to see the need, and the audience watches a mind change rather than a situation. It is
also a rest beat, which the viewer needs before the climax's pace.

**How to build it.**
1. Make the preceding failure total and the hero's fault.
2. Take away the help: allies gone, mentor dead, resources spent.
3. Stage the beat in stillness and in a place that rhymes with the ghost or the opening.
4. Let the recognition come from something small and already planted, not from a new arrival.
5. End the beat with one decision expressed as an action, and cut to act three.

**Canonical examples.** Luke in the swamp after Yoda refuses him and before he lifts the X-wing.
Rocky's night before the fight. Woody in the box in Toy Story, lit by one bulb, before Buzz's
"to infinity". Andy in Shawshank after Tommy's death, in solitary. The bus-stop scene in Whiplash's
first draft arc, where Andrew quits.

**In a 30-60 s short.** The dark night is the held shot before the last six seconds. 0 to 3 s hook.
3 to 18 s the attempt and the failure. 18 to 24 s the still shot, the longest in the film, lit
lowest. 24 to 30 s the decision as an action and its result. The cut that matters is the one out of
the still shot; it should be a change of light as much as of frame (dark to bright, or a practical
switching on).

**In our pipeline.** Clips: the stillness as a prompt for minimal motion ("sits unmoving, breathes,
one hand tightens"), which i2v does well and which also hides model drift. Stitch: the light map's
floor at its lowest here, a Slow Creep push, room tone only, then the cut out carries the first full
chord of the score.

**Pairs well with / clashes with.** Pairs with Mentor's Death, Lie the Character Believes, Low-Key
/ Chiaroscuro, Silence Drop, Slow Creep, Candlelight Naturalism. Clashes with Comedy of Errors
unless played as a comic beat of defeat.

**Failure modes.** The low point is a mood, not a consequence of failure. A new character arrives
with the answer (Deus ex Machina). The beat is skipped and the climax follows the failure
directly, so the win feels unearned.

**Sources.** none crawled yet

### Deus ex Machina

**What it is.** A resolution delivered by an agent or event from outside the story's established
logic: the god lowered on a crane in Greek theatre, the cavalry that was never mentioned, the
convenient power the hero suddenly has. Aristotle objected to it in the Poetics on the grounds
that resolution should arise from the plot itself. It is listed here as a device to recognise and
usually avoid, with the narrow cases where it is used on purpose.

**Why it works on an audience (or does not).** It does not: an unearned rescue tells the viewer
that effort and setup did not matter, which retroactively drains the film. The exceptions are
deliberate: comedy, where an absurd rescue is the joke; theology or fable, where grace from outside
is the theme; and stories that have carefully set up a world where such interventions are a rule
(then it is not a deus ex machina but a payoff).

**How to build it (when intended).**
1. Decide why the story needs an external rescue: comic, thematic or formal.
2. Signal the register early so the audience knows the rules permit it.
3. Make the rescue cost something anyway, or be the setup for a reversal.
4. In comedy, make the rescue more absurd than the problem.
5. Never use it to fix a plot hole; that is the failure case, not the device.

**Canonical examples.** The eagles in The Lord of the Rings are the usual accusation, defended by
the fact that they were established. The Martians dying of the common cold in War of the Worlds is
the original intentional thematic case. The ending of Monty Python and the Holy Grail (the police
arrive) is the comic use. Life of Brian's spaceship is the same joke.

**In a 30-60 s short.** Use only as a comic ending: the problem is unsolvable and a rescue of
ridiculous scale arrives at 27 s. For any serious short, check that the ending's agent was on
screen before 15 s. The cut that matters is the arrival cut; in comedy it should be a Smash Cut
from the hero's despair to the absurd rescue.

**In our pipeline.** Clips: none specific. Stitch: the self-test for a story job flags any shot
whose resolving element has no earlier shot in `pairs_with`, and the agent must mark it `deus:
true` deliberately for the film to pass, so it is never an accident.

**Pairs well with / clashes with.** Pairs with Comedy of Errors, Shaggy Dog Story, Smash Cut.
Clashes with nearly everything else, especially Planting and Payoff, Dark Night of the Soul,
Tragedy and Fatal Flaw.

**Failure modes.** Used to fix a corner the writer wrote into. The agent of rescue is introduced in
the same scene it rescues. The audience was not told the register permits it.

**Sources.** `web/17d7b51c4888fc14` (Deus ex Machina - TV Tropes, ref); `wikipedia/c6ce539ddec8d5a3` (Deus ex machina, cc); `wikipedia/7450fb21ad839003` (Plot twist, cc); `archive/5acd6d0ec30c004c` (Aristotle's theory of poetry and fine art, ref); `archive/4211707961d6eea6` (The poetics of Aristotle, ref)

### Shaggy Dog Story

**What it is.** A long, elaborate buildup to an ending that is deliberately anticlimactic, trivial
or absurd, where the pointlessness is the point. The name comes from a family of jokes about a
search for a shaggy dog that ends with "not that shaggy". As a narrative device it is the
honest version of the anticlimax: the audience is let in on the joke, and the pleasure is in the
disproportion between journey and destination.

**Why it works on an audience.** Expectation is a tension the storyteller can either pay or spend;
the shaggy dog spends it on a laugh at the audience's own investment. When done with warmth it
reads as a comment on storytelling itself (all quests are shaggy dogs). It also disarms: after a
shaggy dog, a real emotional beat lands harder because the guard is down.

**How to build it.**
1. Build the quest with full seriousness; the buildup must be good on its own terms.
2. Escalate the promised payoff through the mouths of characters.
3. Deliver the payoff as something tiny, literal or mundane, played straight.
4. Hold on the characters' reaction long enough for the audience to laugh.
5. Optionally, follow with a real small payoff that was there all along.

**Canonical examples.** Burn After Reading, which ends with the CIA chief asking what was learned
and answering "not to do it again". The Big Lebowski's missing money plot. Seinfeld's "The Parking
Garage". The Monty Python Grail ending again, which is both a deus ex machina and a shaggy dog.
Rashomon's ending sidesteps resolution deliberately in a graver key.

**In a 30-60 s short.** The shaggy dog is a good shape for a comic short because the buildup can
be fast and the drop instant. 0 to 3 s the promise. 3 to 24 s the quest, escalating. 24 to 27 s the
payoff, tiny. 27 to 30 s the reaction, held. The cut that matters is onto the tiny payoff, framed
exactly as the promise shot framed its grand version.

**In our pipeline.** Clips: the payoff object as a still, the reaction as a minimal-motion clip (a
blink, a slow exhale). Stitch: the payoff shot reuses the promise shot's `push` values at a
smaller scale, the score stops dead (Silence Drop) rather than resolving, and the reaction hold is
the longest shot.

**Pairs well with / clashes with.** Pairs with Comedy of Errors, Picaresque, MacGuffin (revealed
as nothing), Silence Drop, Deus ex Machina (comic). Clashes with Tragedy, Want vs. Need, Dark Night
of the Soul; a serious film with a shaggy ending reads as a failure.

**Failure modes.** The buildup is lazy because "it does not matter", so the drop has no height. The
audience was not let in on the register and feels cheated. The anticlimax is explained.

**Sources.** `wikipedia/f6b1574997464e47` (Shaggy dog story, cc)

## Endings

### Ambiguous Ending

**What it is.** An ending that withholds the answer to the story's final question and leaves two or
more readings genuinely open: did the top fall, is he dreaming, did she get on the train. It is
not an unfinished ending; the plot's action is complete and only its meaning is undecided. The
device belongs to art cinema by reputation but is common in genre (The Thing, Inception) when the
question withheld is the one the film was about.

**Why it works on an audience.** The audience finishes the film themselves, which makes the ending
theirs and keeps the film alive in conversation. Ambiguity also respects a theme that is itself
undecidable (is it worth knowing, can we trust perception), so the form matches the content. The
Zeigarnik effect applies: an undecided question stays in memory longer than a closed one.

**How to build it.**
1. Identify the one question whose answer would resolve the theme, and decide that the film will
   not answer it.
2. Resolve every other question so the ambiguity is a choice, not neglect.
3. Build the final image so both readings are equally supported by evidence on screen.
4. Plant evidence for each reading earlier, in roughly equal measure.
5. Cut before the deciding frame, or hold on an image that does not decide.

**Canonical examples.** Inception's spinning top, cut before it falls or steadies. The Thing's two
survivors, each possibly infected. Lost in Translation's whispered line. The Sopranos' final cut
to black. Blade Runner's unicorn, in the director's cut. Barton Fink's beach.

**In a 30-60 s short.** Ambiguity in a short needs an unusually clear setup, or it reads as a
missing ending. 0 to 3 s the question posed as an image. 3 to 24 s the story that makes the
question matter. 24 to 29 s the final image that could go either way. 29 to 30 s cut, before the
deciding motion completes. The cut that matters is the last one, placed by frame.

**In our pipeline.** Clips: the final clip rendered with long handles so the exact undecided frame
exists. Stitch: the last frame is chosen by eye; the score ends on an unresolved chord (the
music-box phrase missing its final note, as in the habits v4 score); no fade, hard cut to black.

**Pairs well with / clashes with.** Pairs with Unreliable Narrator, Rashomon Structure, Open
Loop, Reflection Shot, Silence Drop. Clashes with Epilogue Montage and Full Circle, which decide.

**Failure modes.** Other questions are also left open, so the ambiguity reads as sloppiness. The
evidence favours one reading, so it is a twist the film was too timid to state. The ambiguity is
about the plot rather than the theme.

**Sources.** `web/da9681fe9c7a15a2` (Gainax Ending - TV Tropes, ref)

### Bittersweet Ending

**What it is.** An ending in which the hero gets the need but not the want, or wins the goal at a
real and visible cost: the war is won and the friend is dead, the couple is saved and separated.
It is the most common ending of serious popular film because it satisfies both the demand for
resolution and the demand for honesty. In the want/need grid it is "need, not want".

**Why it works on an audience.** Pure happy endings read as false to adults; pure sad endings are
rejected by most audiences. The bittersweet ending gives catharsis (the cost is felt) and
satisfaction (the meaning is secured) at once, and the mix is remembered as more "true" than either
alone. The peak-end rule means the final minutes carry the memory of the whole; a bittersweet end
colours the whole film as mature.

**How to build it.**
1. Separate want and need clearly in the first act.
2. Make the climax force a choice between them.
3. Let the hero choose the need, and show the want lost in one concrete image.
4. Give the cost a face: a character, an object, a place.
5. End on the gain, not the loss, but with the loss in frame.

**Canonical examples.** Casablanca: Rick loses Ilsa and regains himself. The Lord of the Rings:
the Shire is saved and Frodo cannot live in it. Toy Story 3's handover to Bonnie. Her, which ends
with the loss of the relationship and two people on a roof. Arrival, where knowing the future
includes knowing the loss.

**In a 30-60 s short.** Show the gain and the cost in a single final composition. 0 to 3 s want
and need both present. 3 to 21 s the pursuit. 21 to 27 s the choice. 27 to 30 s the final frame
holding the gain in focus and the cost soft or at the edge. The cut that matters is the one into
the final composition; it should arrive on the beat and hold.

**In our pipeline.** Clips: the final clip has both elements in the start frame; prompt the
gesture toward the gain. Stitch: Rack Focus plate from the cost to the gain within the final hold,
or Negative Space placing the cost in the empty half; score resolves but on a minor chord.

**Pairs well with / clashes with.** Pairs with Want vs. Need, Redemption Arc, Mentor's Death,
Full Circle, Rack Focus, Negative Space. Clashes with Comedy of Errors (which wants everyone
restored) and with Downer Ending.

**Failure modes.** The cost is stated rather than shown. The cost is trivial, so the ending is just
happy with a frown. The gain is shown without the cost in frame, which splits the ending into two
scenes.

**Sources.** `web/687005a936b26f83` (Bittersweet Ending - TV Tropes, ref)

### Pyrrhic Victory

**What it is.** A win whose cost is so great it is indistinguishable from defeat: the city taken
and the army destroyed. Named for Pyrrhus of Epirus, who said one more such victory against the
Romans would undo him. It is the bittersweet ending pushed to the point where the sweet is almost
gone, and it is the natural ending of war, revenge and obsession stories.

**Why it works on an audience.** It indicts the goal: the character got what they wanted and the
audience sees it was not worth it, which is theme by demonstration. It also honours the effort (the
win is real) while refusing the lie that effort is always rewarded. The end carries moral weight
without a lecture.

**How to build it.**
1. Make the goal genuinely desirable and the hero genuinely competent.
2. Escalate the costs across the second half, each one accepted by the hero as "worth it".
3. Deliver the win fully and unambiguously.
4. In the same scene or the next, show what remains: the empty room, the one survivor.
5. Do not let the hero comment; let the frame do it.

**Canonical examples.** The Searchers, where Ethan brings Debbie home and is left outside the door.
There Will Be Blood's "I'm finished". Unforgiven's final rampage. The Godfather Part II's closing
image of Michael alone. Chinatown is the darker variant where even the win is refused.

**In a 30-60 s short.** Win at 24 s, remainder at 27 s. 0 to 3 s the goal. 3 to 21 s the pursuit
with two costs shown as losses of people or objects from frame. 21 to 25 s the win. 25 to 30 s the
remainder, framed wide, hero small. The cut that matters is from the win to the remainder; a
Dolly Out or a cut from CU to WS.

**In our pipeline.** Clips: the win as an action clip; the remainder as a near-still with the hero
unmoving. Stitch: Scale Contrast (the hero small in a wide plate), Negative Space where the lost
people were, the light map's floor dropping across the final shot, the score's last note held
without resolution.

**Pairs well with / clashes with.** Pairs with Revenge, Overcoming the Monster, Corruption Arc,
Scale Contrast, Negative Space, Dolly Out. Clashes with Epilogue Montage (which would soften it)
and Comedy of Errors.

**Failure modes.** The cost is paid off-screen. The hero gets a speech about what it cost. The
win was never shown as desirable, so there is no irony.

**Sources.** none crawled yet

### Downer Ending

**What it is.** An ending in which the protagonist fails, dies without achieving the need, or
succumbs to the flaw, and the world is not improved. Tragedy's native ending, but also the ending
of horror, noir and much satire. It is distinct from the bittersweet ending in that the need is
not achieved either, and from the pyrrhic in that there is no win at all.

**Why it works on an audience.** Catharsis in Aristotle's sense needs loss; a downer ending can
purge fear and pity more completely than a mixed one. It also makes a claim about the world (some
flaws are not survivable, some systems win) that an audience may find more honest than hope. The
risk is that the audience rejects the film; the ending must be earned by inevitability.

**How to build it.**
1. Make the ending inevitable from the flaw or the system in the first act; the audience should
   be able to see it coming and hope anyway.
2. Give the hero every chance and show them refusing each for reasons the audience understands.
3. Let one small good thing survive, or none, by decision.
4. Stage the final loss with restraint; the larger the loss, the smaller the shot.
5. Do not undercut it with a joke, a sequel hook or a text card.

**Canonical examples.** Chinatown's "forget it, Jake". Requiem for a Dream's fourfold collapse. The
Mist's ending, changed from the novella to be worse. Se7en's box. Night of the Living Dead, where
the survivor is shot by the rescuers. The Vanishing (1988), buried alive.

**In a 30-60 s short.** Shorts can carry a downer ending more easily than features because the
investment is small and the shock is the point, which is why horror shorts favour it. 0 to 3 s
hook. 3 to 21 s the hero refusing two exits. 21 to 27 s the loss. 27 to 30 s stillness. The cut
that matters is from the loss to the stillness; no transition, and the stillness is a locked
frame with one motion in it (a light, a drip).

**In our pipeline.** Clips: the final clip is minimal motion in a dark start frame. Stitch: the
light map dims to its floor over the final shot (as the habits block's `light.dim_from_ms`), the
score loses its notes (the v4 music-box device), and the cut to black is hard.

**Pairs well with / clashes with.** Pairs with Tragedy, Fatal Flaw, Corruption Arc, Monster in
the House, Low-Key, Debt Lighting, Fade to Black. Clashes with Epilogue Montage and with Flat
Arc (the steady hero should hold).

**Failure modes.** The ending is cruel without being inevitable, so it reads as the writer's
mood. A text card or voice-over explains the lesson. The loss is spectacular rather than small.

**Sources.** `web/4e834f8d1ff7a160` (Downer Ending - TV Tropes, ref); `web/687005a936b26f83` (Bittersweet Ending - TV Tropes, ref); `web/88e98644fe06c0e8` (Darkest Hour - TV Tropes, ref)

### Twist Ending

**What it is.** A plot twist placed as the final beat, so that the re-reading it forces is the
film's last experience: the narrator was dead, the twins were one person, the planet was Earth.
Because nothing follows it, the twist ending carries the whole weight of the film's memory (the
peak-end rule), and because nothing follows it, there is no room to use the twist dramatically;
the audience does the using afterwards. It is the short story's ending (O. Henry, Saki) brought
to film.

**Why it works on an audience.** Maximum re-reading with minimum tail: the viewer leaves replaying
the film. It makes a short piece feel larger than its runtime, which is why short-form video is
built on it. The risk is proportionate: a twist ending that cheats is remembered as a cheat
forever, because there is no later scene to redeem it.

**How to build it.**
1. Write the true story first and the false reading second; both must be complete.
2. Place three clues readable only in hindsight.
3. Choose the single image or line that delivers the twist without explanation.
4. Give the audience one or two beats of replay (a flash of an earlier shot) and stop.
5. Test the film against the rule: with the twist known, does every scene still make sense?

**Canonical examples.** The Sixth Sense (he was dead). Planet of the Apes 1968 (the Statue of
Liberty). The Others. Primal Fear's final scene. Soylent Green's last line. In short form, almost
every "AI story" reel ends on a twist, which FruitStories treats as a format rule.

**In a 30-60 s short.** The twist ending is the dominant ending of the short-form genre and should
be assumed unless the brief says otherwise. 0 to 3 s hook in the false reading. 3 to 24 s story
with clues at 9, 15 and 21 s. 24 to 28 s the twist image. 28 to 30 s one replay flash, cut. The
cut that matters is onto the twist image, a Smash Cut with a Silence Drop.

**In our pipeline.** Clips: the twist image is its own start frame from the T2V model, built to
share composition with the hook shot (Echo Composition). Stitch: the replay flash is two to six
frames of an earlier shot re-cut with the twist's grade; the score stops rather than resolves.

**Pairs well with / clashes with.** Pairs with Plot Twist, Red Herring, Unreliable Narrator,
Echo Composition, Smash Cut, Silence Drop, Mirror Interval. Clashes with Epilogue Montage (which
would explain) and with Ambiguous Ending (a twist decides).

**Failure modes.** The twist is the only content, so the first 24 seconds are dull. The twist is
guessable from the genre. The replay flash is a full montage that explains the trick.

**Sources.** `web/99006c71a8817195` (Twist Ending - TV Tropes, ref); `wikipedia/7450fb21ad839003` (Plot twist, cc)

### Open Loop

**What it is.** An ending in which the story's main action is resolved but a new question is
raised in the final moments, leaving a loop open for a sequel, a next episode or simply for the
audience's imagination. Distinct from the cliffhanger (which does not resolve the main action)
and from the ambiguous ending (which withholds meaning rather than raising a new question). The
"sequel hook" and the "stinger" are its commercial forms.

**Why it works on an audience.** Resolution satisfies and the new question re-engages, so the viewer
leaves content and curious. For a series or channel it is the retention device that does not
cheat: the audience got an ending and was given a reason to return. The Zeigarnik effect applies to
the new question while the old one is closed.

**How to build it.**
1. Resolve the main action fully; the audience must feel the ending.
2. In the final shot or an added tag, introduce one new element that implies a next story.
3. Make the new element rhyme with the film's theme, not contradict it.
4. Keep it to one image or one line; a scene is a cliffhanger.
5. If a next piece exists, honour the hook in its first act.

**Canonical examples.** Nick Fury's tag at the end of Iron Man. The hand bursting from the grave at
the end of Carrie, which is a nightmare but reads as an open loop. Hannibal Lecter's "having an old
friend for dinner". Inception's top is often read as ambiguous but functions partly as an open
loop. Every post-credits scene in a franchise.

**In a 30-60 s short.** Resolve at 27 s, hook at 29 s. 0 to 3 s hook, 3 to 24 s story, 24 to 27 s
resolution, 27 to 30 s one new image. The cut that matters is onto the new image, which should
change register (a new colour, a new sound) so the audience knows it is a door, not a coda.

**In our pipeline.** Clips: the new element as a short clip or a still with one motion. Stitch: a
grade shift for the final shot toward a palette not used before, a new musical phrase of two
notes, and the shot held exactly one beat before cut.

**Pairs well with / clashes with.** Pairs with Cliffhanger (its sibling), Anthology, Picaresque,
Twist Ending (the twist can be the loop), Sonic Foreshadowing. Clashes with Full Circle, Epilogue
Montage and Downer Ending.

**Failure modes.** The main action was not resolved, so it is a cliffhanger wearing a resolution's
clothes. The hook is for a sequel that is never made, which retroactively weakens the film. The
hook contradicts the theme (the villain is back after a story about his defeat meaning something).

**Sources.** `youtube/4ba990a433faa3e4` (how to hook viewers in first 3 seconds open loop technique f, ref)

### Full Circle

**What it is.** The final image, line or situation echoes the opening, but its meaning has changed
because of what happened between. The circle is the oldest closure device (the frame of a tale,
the refrain of a song) and the most reliable: it tells the audience the film is over without a
title card and tells them what the film was about by the difference between the two instances. In
the spine's visual list this is Echo Composition; in structure it is Bookending with change.

**Why it works on an audience.** Recognition of the opening produces an immediate sense of
completion, and the altered meaning produces understanding in one beat without a line. The
audience measures the character's journey by the gap between the two instances, which is the
cleanest possible statement of an arc. It also rewards attention to the opening, which the
audience gave freely.

**How to build it.**
1. Write the opening image to be repeatable: a place, a composition, an action, a line.
2. Write the ending as the same image with one element changed (present, absent, reversed).
3. Make the changed element the one the story was about.
4. Shoot both with identical lens, height and light so the difference is isolated.
5. Hold the final instance longer than the first.

**Canonical examples.** Lawrence of Arabia opens and closes on a vehicle. Taxi Driver's mirror.
Fight Club's gun in the mouth. The Shawshank Redemption's bus, which inverts the prison transport.
Groundhog Day's alarm clock, the same shot with a different meaning on the final morning. Up's
grape soda badge.

**In a 30-60 s short.** The full circle is the recommended default ending for shorts that are not
twists, because it is instant closure. 0 to 3 s the opening image. 3 to 26 s the story. 26 to 30 s
the opening image again, one element changed, held. The cut that matters is the one onto the final
image; the audience should recognise the composition within half a second.

**In our pipeline.** Clips: the final clip's start frame is the opening frame edited (the element
removed or added in PIL, then handed to i2v), so the match is exact rather than re-generated.
Stitch: identical `push` values for the two shots, the ending held two beats longer, the score's
opening phrase returned with one note changed (as the habits v4 score loses notes).

**Pairs well with / clashes with.** Pairs with Echo Composition, Bookending, Circular / Ouroboros,
Flat Arc, Lie the Character Believes, Bittersweet Ending, Leitmotif. Clashes with Open Loop and
Cliffhanger.

**Failure modes.** The repeated image is exact, so nothing is said. The changed element is not the
one the story was about. The two shots differ in lens or light, so the match is not seen.

**Sources.** none crawled yet

### Epilogue Montage

**What it is.** A sequence after the climax showing where the characters are later: the
"where are they now" cards of Animal House, the wedding and the children, the news clippings. A
montage because it compresses time; an epilogue because the story's action is already complete.
It is the ending of comedies, true stories and ensembles, where many threads need a sentence each.

**Why it works on an audience.** It extends the pleasure of resolution and lets the audience say
goodbye to each character, which ensembles particularly need. In true stories it bridges to the
real world. It can also plant a final joke or a final sting (a card that contradicts the warm
mood), which the form's rhythm sets up.

**How to build it.**
1. List every thread the audience will want closed.
2. Give each one image or one card, in escalating order of importance or of comedy.
3. Keep the rhythm steady and the shots short; the montage is a coda, not a new act.
4. End on the protagonist, or on the one card that recolours the rest.
5. Match the montage's music to the opening's, to close the circle.

**Canonical examples.** Animal House's freeze-frame cards, the comic model. The end of The Return
of the King, criticised for its length and still effective. Four Weddings and a Funeral's photo
montage. The Social Network's refresh button is a one-shot epilogue. American Graffiti's cards are
the sober version.

**In a 30-60 s short.** Rarely room; a short's epilogue is one card or one image at 28 s. If the
piece is an ensemble, three one-beat shots at 27, 28 and 29 s, same framing. The cut that matters
is the first epilogue cut, which should change register (a freeze frame or a grade shift) so the
audience knows the story is over and the coda has begun.

**In our pipeline.** Clips: none needed; the epilogue uses frames the stitch already has, frozen
(Freeze Frame) with a caption, or stills from the T2V model. Stitch: a Freeze Frame op on the
chosen frame, a caption under the taste rules, equal durations on the beat, score returning to the
opening phrase.

**Pairs well with / clashes with.** Pairs with Ensemble Dynamics, Comedy of Errors, Freeze Frame,
Full Circle, Hyperlink Cinema. Clashes with Twist Ending, Downer Ending, Ambiguous Ending and
Pyrrhic Victory.

**Failure modes.** It runs long and the real ending is forgotten. It introduces information that
changes the story (that is a twist, not an epilogue). Threads nobody cared about get cards.

**Sources.** none crawled yet

## Invented story devices (original)

### The Echo Debt (original)

**What it is.** Every choice the hero makes in the first act returns in the third act as a
consequence they have forgotten, so that the audience remembers each one and the character does
not. The debt is structural dramatic irony: the plants are the hero's own actions, and the payoffs
land on a hero who cannot see them coming. the author's device, 2026-11-27.

**Why it works on an audience.** The audience is made the keeper of the ledger. Each return produces
recognition for the viewer and surprise for the hero at once, which is the rarest and most pleasurable
double beat in storytelling. It also makes the first act matter retroactively: nothing the hero did
was free.

**How to build it.**
1. In act one, give the hero three to five small choices, each shown as an action with a visible
   effect on someone or something else, and each one quickly forgotten by the hero (they move on,
   the camera does not).
2. Leave each choice's residue in the world: a person slighted, a door left open, a coin not given.
3. In act two, keep the residues off screen.
4. In act three, return the residues in reverse order, each as the next obstacle or help, each
   framed exactly as the original choice was framed.
5. Let the hero recognise none of them, or only the last.

**Worked example.** Genre: urban drama. Setting: one city block at dusk. Logline: a courier racing
to deliver a last package before a shop closes is blocked at every turn by the small things he did
on the way out that morning.
1. 0 to 4.5 s. Morning. ECU hand pushes a cafe door open and lets it swing into an old man behind
   him; the courier does not look back. (Choice one.)
2. 4.5 to 9 s. He steps over a dropped wallet, glances, keeps walking. (Choice two.)
3. 9 to 13.5 s. He takes the last umbrella from a rack outside a shop as rain starts. (Choice three.)
4. 13.5 to 18 s. Dusk. The package in hand, the shop closing in minutes; he runs.
5. 18 to 24 s. The same rack, the shopkeeper locking the shutter early because she got soaked. He
   bangs on it. Framed as shot 3.
6. 24 to 30 s. He cuts through the cafe; the old man, now at a table, sticks a cane across the
   aisle without looking up. Framed as shot 1.
7. 30 to 37.5 s. He trips, the package slides, and a woman picks it up and hands it back: she is
   holding the wallet from shot 2, found by someone else. She smiles; he does not recognise her.
8. 37.5 to 45 s. He reaches a side door, delivers, breathes. Behind him the three faces pass in
   the street. He never turns. Hold.

**Rules of the device.** Each act-one choice must be an action, not a thought, and the camera must
stay with its residue a beat after the hero leaves. The returns come in a different order than the
plants so the audience is kept guessing which is next. The hero's non-recognition is mandatory for
at least all but the last return; if the hero recognises every debt, the device collapses into
ordinary payoff.

**In our pipeline.** Clips: the choices and returns are near-identical start frames with different
secondary actors; the stitch marks each pair in `pairs_with` and reuses the plant's `push`. Stitch:
the residue hold is a fixed extra beat after the hero exits frame.

**Pairs well with / clashes with.** Pairs with Planting and Payoff, Dramatic Irony, Echo
Composition, Fatal Flaw, Mirror Interval. Clashes with Flashback (which would show the hero
remembering) and with Omniscient Narrator.

### The Borrowed Ending (original)

**What it is.** The story ends with the exact final line (or final image) of a different character's
subplot, revealing that the two arcs were the same arc all along. The main plot does not get its own
closing beat; it borrows one, and the borrowing is the recognition. the author's device, 2026-11-27.

**Why it works on an audience.** The audience has been tracking two threads and judging them as
different; the borrowed line snaps them into one and the whole film re-sorts in memory. It is a
twist about structure rather than fact, which cannot be guessed from genre. It also honours the
subplot, which usually dies unresolved.

**How to build it.**
1. Write a subplot with its own small, complete arc and a distinctive final line or image.
2. Make the main plot thematically identical but surface-different (different stakes, scale,
   people).
3. Keep the two visually distinct through the middle (palette, framing side, lens).
4. At the main plot's climax, cut to the subplot's final line delivered by the subplot's character,
   or have the main character say it word for word.
5. Hold on the main character's face as the line lands; no further line.

**Worked example.** Genre: quiet science fiction. Setting: a lunar relay station and a kitchen on
Earth. Logline: an astronaut deciding whether to abandon a failing station intercuts with her
daughter deciding whether to put down the family dog.
1. 0 to 4.5 s. Moon. Alarms. The astronaut's hand on a shutdown lever, not pulling.
2. 4.5 to 9 s. Earth. A kitchen. The daughter's hand on a dog's grey muzzle, the vet's card on the
   table.
3. 9 to 15 s. Moon. Mission control: "It is not coming back, Ana." She keeps patching.
4. 15 to 21 s. Earth. The vet, gently: "He is not coming back, love." The daughter keeps brushing.
5. 21 to 27 s. Moon. The station's lights fail one by one down the corridor behind her.
6. 27 to 33 s. Earth. The dog's breathing slows; the daughter lies down beside him on the floor.
7. 33 to 39 s. Moon. Ana sits with her back against the lever, lights nearly gone, and does not
   pull it. The daughter's voice, carried over from Earth: "I will stay till you go."
8. 39 to 45 s. Earth. The daughter says it on screen, the same words, to the dog. Cut to Ana's face
   in the last light. Hold. End.

**Rules of the device.** The borrowed line must be the subplot's actual last line, said once there
and once (or carried over) at the main plot's end, word for word. The two plots must never share a
character or location before the borrowing. The main plot must not receive any closing line of its
own afterwards.

**In our pipeline.** Clips: two visual worlds from two `style` strings, cut alternately on the beat
(Cross-Cutting). Stitch: a J-Cut carries the subplot's line over the main plot's final shot; the
two palettes converge one notch on the last two shots (Color Arc).

**Pairs well with / clashes with.** Pairs with Cross-Cutting, Hyperlink Cinema, J-Cut, Color Arc,
Parallel Timelines. Clashes with Clean Single structure (there must be a second plot) and with
Epilogue Montage.

### Inheritance Structure (original)

**What it is.** The protagonist dies at each act break and the next act is led by whoever inherited
their goal. The story is continuous; the carrier is not. Three leads for a three-act piece, each
picking up the previous one's object or task, each shot in the previous lead's framing (see
Inherited Frame in the visual spine). the author's device, 2026-11-27.

**Why it works on an audience.** Losing a protagonist mid-film is the strongest shock available
(Psycho), and doing it twice teaches the audience that the goal, not the person, is the hero.
Identification shifts under the viewer's feet and lands on the task, which gives the ending a
collective rather than personal weight. Each new lead is also met with suspicion and then earned,
which is a fresh arc every act.

**How to build it.**
1. Define the goal as an object or a task that can be physically handed on.
2. Write lead one as fully as a protagonist, then kill or remove them at the act break in a way
   that passes the object to lead two in the same shot.
3. Make lead two someone the audience already saw as minor in act one.
4. Repeat at the second act break with lead three, who should be the least likely carrier.
5. The ending belongs to the goal; show it completed and the three leads' traces in one frame.

**Worked example.** Genre: period war drama. Setting: a mountain pass, winter, a message to be
delivered before dawn.
1. 0 to 4.5 s. A rider in snow, a sealed letter in his glove. The village below is dark.
2. 4.5 to 10.5 s. His horse falls on the ice; he crawls, pushes the letter into the hand of a boy
   who was following him for a coin, and stops moving. Framed from the rider's eye height.
3. 10.5 to 15 s. The boy runs. The camera at the rider's height, the boy small in it. Act two.
4. 15 to 21 s. Wolves on the ridge. The boy climbs a tree, letter in his teeth.
5. 21 to 27 s. A woman gathering wood below. He drops it to her and the branch breaks; the frame
   does not follow him down. She picks it up. The camera at the boy's height now.
6. 27 to 33 s. Act three. She walks the last mile, the letter inside her coat, the camera at her
   shoulder, dawn starting.
7. 33 to 39 s. She hands it through a door. A hand breaks the seal.
8. 39 to 45 s. From inside: the letter read, the bell rung, the village waking. In the snow
   outside, three sets of tracks converge on the door. Hold.

**Rules of the device.** The hand-off must happen inside the death shot, not after it, so there is
never a frame without a carrier. Each new lead inherits the previous lead's framing (height, lens,
side of frame) for their first shot, then earns their own. The goal must be completed; an
Inheritance Structure that fails is a Downer with extra funerals.

**In our pipeline.** Clips: each hand-off is one clip in which an object passes between two actors
already in the start frame. Stitch: `camera.height` and `push` copied from the previous lead's last
shot to the new lead's first (Inherited Frame), and the final plate composited with three tracks.

**Pairs well with / clashes with.** Pairs with Inherited Frame, The Quest, Mentor's Death,
Survival, Full Circle. Clashes with Flat Arc and Secret Identity (identity continuity is the
opposite premise).

### The Witness Chain (original)

**What it is.** Every scene is narrated (in voice, in caption, or by whose eyes the camera takes)
by someone who was a background extra in the previous scene. The story is handed from bystander to
bystander, so the plot is seen only from its edges and the protagonist is never the narrator. A
relay of limited third persons, each one picked up from the last frame's background. the author's
device, 2026-11-27.

**Why it works on an audience.** The audience learns to scan backgrounds, because the next narrator
is hiding there; every frame becomes a search. Each hand-off is a small recognition ("the woman at
the bus stop"). The main story gains the authority of being overheard rather than told, and the
form says something about cities and crowds: everyone is a protagonist to someone.

**How to build it.**
1. Write the main event as a simple linear sequence of five to eight scenes.
2. For each scene, choose one background figure and give them a visible, specific detail.
3. Open the next scene from that figure's point of view, with their voice or caption, and let
   them carry the main event one step.
4. Plant the following narrator in the background of their scene.
5. Close the chain by returning to the first narrator, who was in the background of the last
   scene all along.

**Worked example.** Genre: romantic comedy. Setting: a rainy market street, one hour. Logline: a
dropped engagement ring travels the length of a street market and back, each leg told by someone who
happened to be standing there.
1. 0 to 4.5 s. Narrator one, a flower seller (caption: "I saw him drop it"). A man fumbles a ring
   box; the ring rolls under her stall. In the background a girl on a bike.
2. 4.5 to 10.5 s. The girl ("It came out from under the buckets"). She picks it up, is called by her
   mother, pockets it. Behind her, a busker tuning.
3. 10.5 to 16.5 s. The busker ("She dropped a coin in my case. It was not a coin"). He holds it up
   to the light. Behind him, the man searching, and an old woman watching the man.
4. 16.5 to 22.5 s. The old woman ("I had seen that face before. The face of a man who has lost the
   one thing"). She takes the ring from the busker's case, nods to him. Behind her, a woman waiting
   under an awning, checking her phone.
5. 22.5 to 28.5 s. The woman under the awning ("He was late. He is never late"). The old woman
   presses the ring into her palm and walks off. She stares at it.
6. 28.5 to 34.5 s. The man arrives, soaked, empty-handed, starts to explain. She holds out her hand
   with the ring on her palm. In the background, the flower seller.
7. 34.5 to 45 s. Narrator one again ("I saw him drop it. I saw her catch it"). The two under the
   awning, the market behind them. Hold.

**Rules of the device.** The next narrator must be visibly present, unremarked, in the previous
scene. The protagonist is never a narrator. Each narrator knows only what they saw; the audience
assembles the whole. The chain closes (the first narrator returns) or the piece feels like it ran
out of people.

**In our pipeline.** Clips: every start frame is composed with the next narrator planted in the
background (a `plant` field on the shot naming the figure); the T2V stills are built with that
figure described. Stitch: a POV match at each hand-off (the new shot begins from where that figure
stood), narrator captions under the taste rules, one voice per narrator from the Kokoro voice list.

**Pairs well with / clashes with.** Pairs with Limited Third Person, Multiple Narrators, Hyperlink
Cinema, Obstructed Frame, Reveal Move. Clashes with Omniscient Narrator and Clean Single.

### Countdown in Objects (original)

**What it is.** A ticking clock in which the timer is never shown. The deadline is read off props:
a plant wilting, a candle burning down, a phone battery draining, ice melting in a glass. The
audience assembles the countdown from the state of things, and the film never cuts to a clock.
the author's device, 2026-11-27.

**Why it works on an audience.** A visible clock tells; an object shows, and the audience has to do
the reading, which is more engaging than being told. Objects also carry mood a clock cannot (a
wilting flower is sad as well as late). Because the objects are in the scene, the countdown never
interrupts the drama; it is the set dressing, which is where tension belongs.

**How to build it.**
1. Set the real deadline in minutes or hours and decide what the characters are doing in that time.
2. Choose two or three objects whose decay runs at roughly that rate and is visible in a still
   frame (candle, battery indicator, ice, a baking timer's shadow, a sunset on a wall).
3. Return to each object at regular intervals, always in the same framing, always briefer.
4. Let a character glance at one object once, late, so the audience knows the characters feel it
   too.
5. End the countdown with the object's final state in the same frame as the outcome.

**Worked example.** Genre: domestic thriller. Setting: one apartment, one evening. Logline: a woman
has until her phone dies to find a number she never saved, while the man she is hiding from waits
outside.
1. 0 to 4.5 s. Phone on the table, 9 percent, cracked screen. A chain lock on the door.
2. 4.5 to 10.5 s. She tears through a drawer of receipts. The candle on the sill is tall.
3. 10.5 to 15 s. The door handle turns against the chain, once. She freezes. Insert: 7 percent.
4. 15 to 21 s. A shoebox of letters. She finds a postcard, no number. The candle at half.
5. 21 to 27 s. A knock, soft. She writes numbers from memory on her arm. Insert: 4 percent.
6. 27 to 33 s. The candle guttering. She dials from the arm; wrong voice; dials again.
7. 33 to 39 s. "Pick up." The ring tone. Insert: 1 percent, the screen dimming itself.
8. 39 to 45 s. The candle goes out. In the dark the phone's screen lights the room for one more
   second with a connected call, then dies. A voice from the handset, very small: "I am downstairs."
   Hold on black.

**Rules of the device.** No clock, watch or countdown graphic anywhere in the film. Each object is
shown at least three times in identical framing. The objects' rates must agree with each other and
with the drama's apparent duration. The outcome lands in the same shot as an object's final state.

**In our pipeline.** Clips: the objects are stills handed to i2v with minimal-motion prompts (a flame
flickers, a screen dims); the decay states are authored in PIL from one still (candle height,
battery percentage) so they are exactly consistent, then handed to i2v. Stitch: the inserts shrink
on the beat (18, 12, 9, 6 frames), a Sonic Foreshadowing tone rises one step per insert.

**Pairs well with / clashes with.** Pairs with Ticking Clock, Bomb Under the Table, Insert Shot,
Candlelight Naturalism, Debt Lighting, Real-Time Narrative. Clashes with Ellipsis (a time jump breaks
the objects' rates) and with Time Loop.

### The Reverse Mentor (original)

**What it is.** The wise elder, introduced as the hero's teacher, learns from the naive hero and
turns out to be the real protagonist. The structure wears the Hero's Journey's costume and then
reveals that the mentor had the want, the lie and the arc, and the hero was the catalyst. the author's
device, 2026-11-27.

**Why it works on an audience.** Mentors are the characters audiences trust and do not watch; the
device uses that blind spot. The reversal recolours every lesson scene as a scene about the teacher.
It also tells a true thing about teaching, which gives the twist warmth rather than cleverness. The
hero's naivety becomes the story's wisdom.

**How to build it.**
1. Write the mentor's lie and want first; this is the real arc.
2. Give the hero a flat arc: a truth they hold without knowing it is rare.
3. Stage every lesson so the mentor states a rule and the hero, without arguing, does the opposite
   and it works.
4. Place the mentor's dark night where the hero's would be; the hero does not notice it.
5. End on the mentor doing the hero's thing, and the hero unaware they taught anything.

**Worked example.** Genre: sports drama. Setting: an empty chess club above a laundromat. Logline:
a retired grandmaster agrees to coach a delivery girl who plays on her phone and discovers she is
not afraid of losing.
1. 0 to 4.5 s. The old man resets a board with great precision. The girl comes in with a parcel and
   a phone, mid-game.
2. 4.5 to 10.5 s. He corrects her opening. She shrugs, plays it anyway, loses, laughs, resets.
3. 10.5 to 16.5 s. Montage of three lessons: each time he says "never", each time she does, each
   time she loses and sets up again faster. He watches the resets more than the games.
4. 16.5 to 22.5 s. Alone, he opens a drawer: a 1998 tournament sheet, one game unfinished,
   resigned.
5. 22.5 to 28.5 s. She beats him for the first time with a move he called a mistake. She is
   already resetting. He has not moved.
6. 28.5 to 34.5 s. Night. He sits at the board alone with the 1998 sheet, sets up the resigned
   position.
7. 34.5 to 40.5 s. He plays it out, loses, and resets. Faster.
8. 40.5 to 45 s. Morning. She comes in with a parcel. He has already set up a board and is smiling
   at a losing position. Hold on him, not on her.

**Rules of the device.** The mentor must have a visible wound planted before the midpoint. The hero
must never articulate the lesson; they simply behave. The final image belongs to the mentor and the
hero's framing stays the same from first shot to last (flat arc), while the mentor's framing changes.

**In our pipeline.** Clips: the hero's gesture (the reset) is the same prompt in every clip; the
mentor's gestures change from precise to loose across the piece. Stitch: the hero's `push` and
framing locked for the whole film, the mentor's shots slowly warming in grade (Color Arc) toward the
hero's palette.

**Pairs well with / clashes with.** Pairs with Flat Arc, Hero's Journey (as costume), Lie the
Character Believes, Color Arc, Twist Ending. Clashes with Mentor's Death (the mentor must live to
change).

### Palimpsest Plot (original)

**What it is.** The same location appears in three eras, and each era's events are physically
scratched into the set for the next: a burn mark, a repaired wall, a name carved in a beam. The
story in the latest era is solved or deepened by reading the marks the earlier eras left, and the
audience watches the marks being made. the author's device, 2026-11-27.

**Why it works on an audience.** It makes time visible as texture. The viewer who saw the mark made
recognises it decades later, which is the pleasure of foreshadowing with the added weight of
history. The place becomes the protagonist across the three stories, and the device argues that
every room is full of other people's stories.

**How to build it.**
1. Design one room or exterior with three or four surfaces that can carry marks.
2. Write three short stories set there, in order, each ending with a mark being made in anger,
   love or accident.
3. In era two, a character notices era one's mark without knowing what it means; the audience does.
4. In era three, the marks together explain something the era-three character needs.
5. Shoot the room from the same camera positions in every era, so the marks are findable.

**Worked example.** Genre: generational mystery. Setting: a kitchen with a window seat, 1962, 1991,
2026. Logline: a woman clearing her late grandmother's kitchen reads the room's scars and learns why
her mother left.
1. 0 to 4.5 s. 1962. A young wife carves a tally mark into the window-seat frame with a paring
   knife. One mark. Warm film grain.
2. 4.5 to 9 s. 1991. A teenage girl in the same seat, headphones. Beside her, dozens of tally marks.
   She adds one with a pen knife and looks at the door.
3. 9 to 15 s. 1991. A fight off screen. A plate hits the wall; a chip in the tile at a particular
   height. The girl climbs out of the window. Her hand leaves the pen knife on the sill.
4. 15 to 21 s. 2026. The granddaughter, boxes everywhere. Cool digital light. She sits in the window
   seat and feels the marks under her hand.
5. 21 to 27 s. She finds the chip in the tile, the pen knife in a drawer, and the marks: she counts
   them, stops at a number.
6. 27 to 33 s. 1962. The young wife adds marks, one each night the husband does not come home. The
   tally grows across a cut.
7. 33 to 39 s. 2026. The granddaughter sees that the marks change hands halfway down: the knife
   marks become pen-knife marks. The daughter kept the mother's count.
8. 39 to 45 s. She takes the pen knife and adds one mark, then stops, and instead sands the frame
   smooth. The camera position is shot 1's. Hold.

**Rules of the device.** The camera positions repeat across eras exactly. Each era adds at least one
mark the audience sees being made. The latest era must read the marks, and the reading must change
what its character does. Grade and grain code the eras (Color-Coded Timelines) without titles.

**In our pipeline.** Clips: one set, three `style` strings for three eras, all start frames derived
from one base still with marks added in PIL in order (so the marks are identical across eras).
Stitch: Color-Coded Timelines grade per era, Match Cuts across eras on the marks, the same `push`
values per camera position.

**Pairs well with / clashes with.** Pairs with Parallel Timelines, Color-Coded Timelines, Match
Cut, Full Circle, Mosaic. Clashes with Real-Time Narrative and Bottle Episode in one era.

### The Unsent Draft (original)

**What it is.** The story is told through a message the narrator keeps rewriting, and each revision
changes what "really" happened. The drafts are the structure: we see the event as draft one tells
it, then as draft two corrects it, and the truth is the version the narrator finally cannot send.
An epistolary form with an unreliable narrator who is unreliable to themselves. the author's device,
2026-11-27.

**Why it works on an audience.** Rewriting is universal and intimate; everyone has deleted a text.
Each revision is a small confession, and the audience reads the gap between versions as the
character's conscience working. The event is shown several times with changes (Rashomon's pleasure)
but by one person, so the differences are character, not perspective.

**How to build it.**
1. Decide the true event and the narrator's guilt or fear about it.
2. Write draft one as the version that flatters the narrator; stage the event that way.
3. Write two or three revisions, each closer to the truth, each triggered by something in the
   narrator's present (a photo, a sound).
4. Show the typing, deleting and retyping on screen as the frame between restagings.
5. End on the true draft, and on the decision to send or not to send.

**Worked example.** Genre: grief drama. Setting: a car in a hospital car park at night, and a
kitchen the previous morning. Logline: a son composing a text to his sister about their father's
last morning rewrites it until it says what he did.
1. 0 to 4.5 s. Phone in a hand, dashboard light. He types: "He was peaceful. He asked for you."
2. 4.5 to 10.5 s. The kitchen, morning, as typed: the father calm at the table, asking after the
   sister, the son pouring tea. Warm.
3. 10.5 to 15 s. Car. He deletes "He asked for you." Types: "He was quiet."
4. 15 to 21 s. Kitchen, again: the father silent, the son on his phone, the tea going cold between
   them. The light a notch cooler.
5. 21 to 25.5 s. Car. He deletes "quiet". Types: "We argued."
6. 25.5 to 31.5 s. Kitchen: the son's raised voice, the father's hand flat on the table, a chair
   pushed back. Cooler still.
7. 31.5 to 37.5 s. Car. He deletes it all. Types: "I left before the ambulance came. I am sorry."
   The cursor blinks.
8. 37.5 to 45 s. Kitchen, the true version: the son in the doorway with his keys, looking back; the
   father alone at the table. Cut to the car: his thumb over Send. He does not press it. The screen
   dims. Hold.

**Rules of the device.** Each restaging must change only what the new draft changes; everything else
is identical, shot for shot. The drafts move monotonically toward the truth. The on-screen text is
read in full each time and is short. The final draft is the true one and the sending is the choice.

**In our pipeline.** Clips: the kitchen scene from one start frame, re-rendered with the one changed
action per draft (the T2V still edited in PIL for the changed element, then i2v); the car as a
minimal-motion clip. Stitch: the typed text as taste-compliant on-screen type, a Fracture Grade step
per draft cooling the kitchen, exact `push` repetition across restagings.

**Pairs well with / clashes with.** Pairs with Epistolary, Unreliable Narrator, Rashomon Structure,
Fracture Grade, Screenlife. Clashes with Omniscient Narrator and Real-Time Narrative.

### Gravity Character (original)

**What it is.** A character who never appears on screen, but every scene bends around their absence:
people lower their voices at their door, a chair is left empty, a plate is set and cleared. The
story's mass is where the camera never goes. Distinct from an unseen antagonist (who acts) and from
a dead character (who is mourned): the gravity character may be alive, present in the house, and
simply never framed. the author's device, 2026-11-27.

**Why it works on an audience.** Absence is the strongest attractor of attention; the eye goes to the
empty chair. The audience builds the character from the others' behaviour, which is more vivid than
any performance, and the withheld reveal is a constant low tension. The device also lets a film be
about someone without the cost of showing them, which suits illness, power and shame.

**How to build it.**
1. Decide who the character is and what they mean to each person in the story.
2. Give them a place in every set (a door, a chair, a corner of the frame) that is always empty
   or always just out of frame.
3. Write each scene so the other characters' blocking responds to that place (they look at it,
   avoid it, speak toward it).
4. Let sound carry them: a cough, a radio, a step upstairs.
5. Never show them, or show only a trace (a hand, a shadow) at the end if the story needs it.

**Worked example.** Genre: family drama. Setting: a farmhouse over one Sunday. Logline: three adult
siblings cook a lunch for a father upstairs who is never seen, and decide the farm's future by what
each of them carries up to his door.
1. 0 to 4.5 s. A tray on a staircase. Steps going up, off screen. A door we do not see opens.
2. 4.5 to 10.5 s. Kitchen. The eldest chops with the knife their father used; the chair at the head
   of the table is empty and set.
3. 10.5 to 16.5 s. The middle sibling comes down the stairs, tray untouched. "He will not." They cook
   louder.
4. 16.5 to 22.5 s. The youngest arrives with papers. They are laid at the empty place at the head.
   Everyone looks at the ceiling when a floorboard creaks.
5. 22.5 to 28.5 s. Lunch. The three eat; the fourth plate steams; the conversation is addressed to
   the stairs.
6. 28.5 to 34.5 s. The youngest takes the papers up. We stay in the kitchen. The others listen. A
   long silence, then a single sound: a pen scratching.
7. 34.5 to 40.5 s. The youngest comes down without the papers and sits in the empty chair. The
   others do not stop him.
8. 40.5 to 45 s. The tray on the staircase again, now empty of food. Steps going up. Hold on the
   stairs.

**Rules of the device.** The character has a fixed place in the frame geometry that is never
occupied by them. Every scene contains at least one action or look toward that place. Sound may
represent them; the picture never does, except a trace in the last shot if the story turns on it.

**In our pipeline.** Clips: start frames composed with the empty place in a consistent screen
position (a `gravity` field naming it per shot); prompts specify looks and turns toward it. Stitch:
Ghost Focus on the empty place for at least one shot, Negative Space holding it, the character's
sounds placed in the mix at a fixed stereo position (`score.py` pans them to that side).

**Pairs well with / clashes with.** Pairs with Ghost Focus, Negative Space, Through-Frame / Doorway
Shot, Institutionalized, Sonic Foreshadowing. Clashes with Omniscient Narrator and POV Shot from the
absent character.

### Mirror Interval (original)

**What it is.** The second half replays the first half's scene structure beat for beat, with the
roles of hero and villain swapped. Scene one is scene N, scene two is scene N minus one, and so on,
or in the same order; what matters is that each second-half scene has a first-half twin with the
same shape and the opposite occupant. the author's device, 2026-11-27.

**Why it works on an audience.** The audience recognises each twin as it arrives and reads the swap
as meaning: the hero is now doing what the villain did. The structure argues the Mirror Antagonist's
case formally. Because the twin is recognised a beat before the swap is understood, every
second-half scene carries a small dread. It also makes the midpoint shift feel inevitable rather
than imposed.

**How to build it.**
1. Write the first half as a clear sequence of scenes with distinct shapes (a chase, a meal, a
   threat, a mercy).
2. At the midpoint, swap the power: the hero gains what the villain had.
3. Write each second-half scene as its first-half twin with roles exchanged, in reverse order
   (palindrome) or forward (echo).
4. Shoot twins with mirrored composition: what was left is right, what was high is low.
5. End on the twin of the opening with the hero in the villain's place, and let the audience decide.

**Worked example.** Genre: western. Setting: a one-street town and a dry riverbed. Logline: a
rancher hunted by a hired gun turns the hunt around and finds himself repeating every one of the
gunman's moves.
1. 0 to 5 s. The gunman at the bar, back to the door, pours two glasses. The rancher enters. (Shape:
   the invitation.)
2. 5 to 10 s. The riverbed. The gunman walks the rancher at gunpoint; the rancher's hat is knocked
   off and left in the dust. (Shape: the walk.)
3. 10 to 15 s. The gunman lets him go: "Tomorrow." (Shape: the mercy.)
4. 15 to 22.5 s. Midpoint. Night. The rancher takes the gunman's rifle from the stable. Framing
   turns: everything that was on the left is on the right.
5. 22.5 to 27.5 s. The riverbed, mirrored. The rancher walks the gunman at gunpoint; the gunman's
   hat is knocked off. (Twin of 2.)
6. 27.5 to 32.5 s. The rancher does not say "tomorrow". He hesitates on the mercy, and the frame
   holds on the hat in the dust. (Twin of 3, broken.)
7. 32.5 to 40 s. The bar, mirrored. The rancher at the bar, back to the door, pours two glasses. The
   door opens; we do not see who. (Twin of 1.)
8. 40 to 45 s. The two hats in the dust, side by side, from above. Hold.

**Rules of the device.** Each twin pair must share scene shape, duration and composition, mirrored.
The swap must be of role, not of morality announced in dialogue. At least one twin should be broken
(the hero does not complete the villain's move) or the device says nothing about choice. The opening
and closing scenes are twins.

**In our pipeline.** Clips: first-half start frames are flipped horizontally in PIL and re-dressed
for the second half's actor swap before i2v, so mirroring is exact. Stitch: twin shots share
duration and `push` with the x-axis negated; `pairs_with` links every twin; the pulse grid runs
identically in both halves.

**Pairs well with / clashes with.** Pairs with Mirror Antagonist, Midpoint Shift, Bookending,
Reflection Shot, Juxtaposition Framing, Corruption Arc. Clashes with Picaresque and Anthology
(no fixed scene sequence to mirror).

## Ending selection table

How the eight endings sit against the twenty archetypes of doc 01. "natural" means the ending the
archetype's engine produces unforced; "subvert" means a deliberate reversal of the expected ending
that can work if earned; "no" means the combination fights the archetype so hard it reads as a
mistake. Pick "natural" by default, "subvert" on purpose, and justify any "no" in the brief.

| Archetype | Ambiguous | Bittersweet | Pyrrhic | Downer | Twist | Open Loop | Full Circle | Epilogue |
|---|---|---|---|---|---|---|---|---|
| Overcoming the Monster | subvert | natural | natural | subvert | subvert | natural | natural | natural |
| Rags to Riches | subvert | natural | subvert | subvert | subvert | no | natural | natural |
| The Quest | subvert | natural | natural | subvert | subvert | natural | natural | natural |
| Voyage and Return | natural | natural | subvert | subvert | natural | subvert | natural | subvert |
| Rebirth | no | natural | subvert | subvert | subvert | no | natural | natural |
| Tragedy | subvert | subvert | natural | natural | natural | no | natural | no |
| Comedy of Errors | no | subvert | no | no | subvert | subvert | natural | natural |
| Fish Out of Water | subvert | natural | no | subvert | subvert | natural | natural | natural |
| Golden Fleece / Heist | subvert | natural | natural | subvert | natural | natural | subvert | natural |
| Dude with a Problem | subvert | natural | natural | subvert | subvert | natural | natural | subvert |
| Institutionalized | natural | natural | natural | natural | subvert | subvert | natural | subvert |
| Superhero / Chosen One | subvert | natural | natural | subvert | subvert | natural | natural | subvert |
| Whydunit | natural | natural | subvert | natural | natural | subvert | natural | no |
| Howcatchem | no | natural | subvert | subvert | no | subvert | natural | subvert |
| Revenge | natural | subvert | natural | natural | subvert | subvert | natural | no |
| Forbidden Love | natural | natural | subvert | natural | subvert | subvert | natural | subvert |
| Coming of Age | natural | natural | no | subvert | subvert | natural | natural | natural |
| Survival | natural | natural | natural | natural | subvert | subvert | natural | subvert |
| The Con | subvert | subvert | subvert | subvert | natural | natural | natural | natural |
| Monster in the House | natural | subvert | natural | natural | natural | natural | subvert | no |

Reading the table for a short: Twist and Full Circle are the two endings short-form audiences accept
from nearly every archetype, which is why they are the defaults in `16_story_factory.md`. Epilogue
Montage almost never fits under sixty seconds. Ambiguous endings need a setup most shorts cannot
afford; use them only where the table says natural.

## Sources

Checked against `knowledge/corpus/index_by_topic.json` and `grep -ril` over `knowledge/corpus/`
on 2026-11-27 while the crawl was still running; rerun `python crawler/film_crawl.py index` and
refresh this list when the crawl finishes. The ten original devices have no sources by definition.

Corpus state at check time: 162 documents (web, youtube, archive); the Wikipedia source had not yet
produced files, so the `cc` encyclopedic references are still to come. TV Tropes pages are `ref`
(paraphrase only); archive.org scans of Aristotle, Freytag, Archer and Egri are public domain or
treated as reference per their header.

- Cold Open: `web/e5734ebcf29daf4c` (The Teaser, TV Tropes).
- Chekhov's Gun: `web/bc800b869ae2178a` (Chekhov's Gun, TV Tropes); `web/adc580c693ee9894` (Red
  Herring, TV Tropes) for the contrast.
- Red Herring: `web/adc580c693ee9894` (Red Herring, TV Tropes); `web/4dd523271b965350` (Rashomon
  Style, TV Tropes).
- MacGuffin: `web/a98fce123350e2ca` (MacGuffin, TV Tropes).
- Plot Twist: `web/da9681fe9c7a15a2` (Gainax Ending, TV Tropes); `web/99006c71a8817195` (Twist
  Ending, TV Tropes).
- Anagnorisis: Aristotle's Poetics, `archive/4211707961d6eea6` (Butcher); Archer's Play-making,
  `archive/2691bd88d72b9602`; Freytag, `archive/ed13f2e24d293044`.
- Peripeteia: Aristotle's Poetics, `archive/4211707961d6eea6`; Archer's Play-making,
  `archive/e36d1601cf101909`; Freytag, `archive/da9fd9d77186a765`.
- Cliffhanger: `web/e5734ebcf29daf4c` (The Teaser, TV Tropes); `web/03c65f0fe22beffc` (Sequel Hook,
  TV Tropes).
- Hitchcock's Bomb Under the Table: none crawled yet (the Truffaut interview is not in the corpus).
- Foreshadowing: `web/34e186a748d76bf7` (Foreshadowing, TV Tropes); Egri's The Art of Dramatic
  Writing, `archive/c6de1d996ac08a5d`; Archer, `archive/da2caa2987800d24`.
- Planting and Payoff: none crawled yet.
- Midpoint Shift: none crawled yet.
- False Victory: `web/96c0e7f6d564e2da` (Hope Spot, TV Tropes).
- Dark Night of the Soul: `web/88e98644fe06c0e8` (Darkest Hour, TV Tropes).
- Deus ex Machina: `web/17d7b51c4888fc14` (Deus ex Machina, TV Tropes); Aristotle's Poetics,
  `archive/4211707961d6eea6` and `archive/5acd6d0ec30c004c`.
- Shaggy Dog Story: `web/a58678da3d4202ae` (Shaggy Dog Story, TV Tropes).
- Ambiguous Ending: `web/da9681fe9c7a15a2` (Gainax Ending, TV Tropes).
- Bittersweet Ending: `web/687005a936b26f83` (Bittersweet Ending, TV Tropes); `web/4e834f8d1ff7a160`
  (Downer Ending, TV Tropes).
- Pyrrhic Victory: `web/96c0e7f6d564e2da` (Hope Spot, TV Tropes); `web/687005a936b26f83`
  (Bittersweet Ending, TV Tropes).
- Downer Ending: `web/4e834f8d1ff7a160` (Downer Ending, TV Tropes); `web/88e98644fe06c0e8` (Darkest
  Hour, TV Tropes).
- Twist Ending: `web/99006c71a8817195` (Twist Ending, TV Tropes); `web/fb5c4a8ea7f470a9` (Silence Is
  Golden, TV Tropes) for the silence drop at the reveal.
- Open Loop: `web/03c65f0fe22beffc` (Sequel Hook, TV Tropes).
- Full Circle: `web/e18f731a01ee8013` (Bookends, TV Tropes); `web/fd61f410151e38ad` (Back to Front,
  TV Tropes).
- Epilogue Montage: `web/dcfe86b2968cd97e` (Where Are They Now Epilogue, TV Tropes).
- The ten original devices: no sources by definition.

Terms with "none crawled yet": 3 of 24 (Hitchcock's Bomb Under the Table, Planting and Payoff,
Midpoint Shift).
