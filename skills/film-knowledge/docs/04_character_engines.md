# 04. Character engines

The twelve devices in this doc are what make a character move rather than merely appear. A plot
archetype (doc 01) says what happens; a structure (doc 02) says in what order; a character engine
says why this person cannot help doing the next thing. In a 30 to 60 second short the engine is
usually the whole film: one flaw, one want against one need, one lie, shown in one action and
broken in one cut. Each term below ends with how the device is executed in our pipeline, where the
video model is asked only for the actor's visible behaviour and the stitch does the rest.
Field names and stitch operations are in `15_scene_code_grammar.md`.

### Fatal Flaw (hamartia)

**What it is.** Aristotle's word in the Poetics for the error or missing of the mark that brings a
basically good protagonist down. In modern craft it has narrowed to a character trait: the one
quality that is also a strength (pride, loyalty, ambition, curiosity) and that, pushed by the plot,
guarantees the fall. The flaw is not a vice bolted on; it is the hero's best quality in the wrong
room.

**Why it works on an audience.** The audience sees the flaw before the character does, so every scene
runs on dramatic irony: we watch someone walk toward a wall we can already see. Because the flaw is
also admirable, we cannot simply want them to stop, which is where pity and fear (Aristotle's
pair) come from. The fall feels earned rather than imposed, and earned outcomes are the ones that
stay in memory.

**How to build it.**
1. Pick a virtue the story needs the hero to have (she is loyal, so she stays).
2. Write the situation where that same virtue is the wrong answer (loyalty to the wrong person).
3. Give the hero at least two visible chances to act against the flaw and have them refuse each
   time for a reason that sounds good in the moment.
4. Make the climax a third chance where the flaw and the goal point in opposite directions.
5. Decide whether they fail it (tragedy) or finally break it (redemption, see below).

**Canonical examples.** Oedipus pursues the truth about the plague with relentless intelligence,
and the intelligence is what destroys him. Macbeth's ambition is announced as a virtue by everyone
in the first act. Michael Corleone's family loyalty in The Godfather is what pulls him into the
business he swore off. Walter White's pride in Breaking Bad is named by the writers as the real
engine; the money was an excuse.

**In a 30-60 s short.** Show the flaw as a strength in the first shot (someone being praised or
winning because of it), then the one situation where it is wrong, then the refusal, then the
cost. On the 80 bpm grid: 0 to 3 s the flaw wins (hook), 3 to 12 s the setup where it will not
work, 12 to 24 s two refusals as two short clips, 24 to 30 s the cost in one wide shot. The cut
that matters is the one into the cost; it should be the only hard cut from close to wide in the
film.

**In our pipeline.** The WAN clips are asked for the behaviour, not the trait: a hand that keeps
hold of something, a head that does not turn when called, a smile that stays too long. The stitch
carries the flaw as a repeated frame geometry (same size, same side of frame every time the flaw
acts) and breaks that geometry at the cost shot.

**Pairs well with / clashes with.** Pairs with Tragedy, Corruption Arc, Peripeteia, Anagnorisis,
Echo Composition. Clashes with Flat Arc (a flat-arc hero's flaw is the world's, not theirs) and
with Deus ex Machina (a rescue cancels the flaw's logic).

**Failure modes.** The flaw is only a vice, so the audience wants the fall and feels nothing. The
flaw never costs anything before the climax, so the climax reads as bad luck. The character is told
about the flaw in dialogue instead of being shown acting on it.

**Sources.** none crawled yet

### The Want vs. The Need

**What it is.** The distinction between the external goal a character consciously chases (the want:
the money, the medal, the girl) and the internal change they actually require (the need: to be
honest, to let go, to belong). The terms come out of American screenwriting teaching (Truby,
Snyder, Hauge all use versions) and the device is older than any of them: it is Aristotle's
reversal applied to desire. The plot is the want; the theme is the need; the climax is the moment
they are forced to choose.

**Why it works on an audience.** Two tracks give the viewer two things to track and a question only
the ending answers: will they get what they want, and will they get what they need? The four
answers (both, neither, want only, need only) are the four basic ending flavours, so the device
makes the ending feel chosen rather than arbitrary. The need is usually visible to the audience
long before the character, which again is dramatic irony doing the work.

**How to build it.**
1. State the want as a noun the character could hold or a line they could say ("I want the
   promotion").
2. State the need as a verb that changes the character ("to stop needing his father's approval").
3. Make the want's pursuit the thing that keeps the need out of reach for most of the runtime.
4. Build the climax so getting the want costs the need, or getting the need costs the want.
5. Pick one of the four outcomes and make the final image show it without a line.

**Canonical examples.** In Casablanca Rick wants Ilsa and needs to rejoin the fight; the airport
scene is him giving up the want for the need. In Whiplash Andrew wants Fletcher's approval and
needs to play for himself; the ambiguous final drum solo deliberately refuses to separate the
two. In Up, Carl wants to reach Paradise Falls and needs to let Ellie go; the house lands at the
falls while he walks away from it.

**In a 30-60 s short.** You have time for one want, one need and one choice. 0 to 3 s the want
stated by an action (reaching for the thing). 3 to 15 s the pursuit, two or three short clips.
15 to 22 s the need appears as a second object or person in frame. 22 to 28 s the choice, held
in one clip with no cut. 28 to 30 s the final image: which object is still in frame. The cut that
matters is the one that puts want and need in the same shot for the first time.

**In our pipeline.** Clips: the actor's hands and eyes moving between two objects, which is the
one thing i2v does reliably when both objects are already in the start frame. Stitch: the want
and need objects get fixed screen positions (left and right, or near and far) in every shot so
the choice reads geometrically; a slow push toward whichever wins.

**Pairs well with / clashes with.** Pairs with Rags to Riches, The Quest, Bittersweet Ending,
Full Circle. Clashes with Shaggy Dog Story (the shaggy dog refuses to resolve either track) and
with Picaresque (episodic forms do not sustain one need).

**Failure modes.** Want and need are the same thing dressed twice, so there is no choice. The need
is stated by a wise character in dialogue instead of discovered. The climax lets the character
have both at no cost, which is a Deus ex Machina in disguise.

**Sources.** none crawled yet

### Foil Character

**What it is.** A secondary character built as a contrast to the protagonist so that the
protagonist's traits become visible by comparison. The term comes from the jeweller's practice
of backing a gem with foil to make it shine. A foil is not an antagonist (though one can be both);
the foil's job is to be different in the exact dimension the story is about, and otherwise
similar enough that the difference is the only thing we see.

**Why it works on an audience.** People read traits by contrast far faster than by description. Two
characters who respond to the same event differently tell us more in one shot than a page of
backstory, and the audience does the comparing themselves, which makes the conclusion feel like
their own. A foil also lets a writer externalise an internal conflict: the two choices the hero
is torn between walk around as two people.

**How to build it.**
1. Name the one dimension the story tests (caution versus courage, loyalty versus honesty).
2. Build the foil to sit at the other end of that dimension and to match the hero in most other
   respects (age, job, situation), so the dimension is isolated.
3. Give the pair at least one shared scene where the same stimulus hits both and their reactions
   are cut against each other.
4. Let the foil's path show what the hero's choice would have cost or saved.
5. Keep the foil from becoming a mouthpiece: they want things of their own.

**Canonical examples.** Laertes against Hamlet: both have a murdered father, one acts at once and
one delays. Draco Malfoy against Harry Potter in the early books is a foil before he is anything
else. In The Social Network, Eduardo's loyalty is the foil to Mark's ambition and the film is
structured as their depositions cut against each other.

**In a 30-60 s short.** A foil is the fastest characterisation tool there is, because one split
or one shot/reverse shot does all the work. 0 to 3 s the stimulus. 3 to 9 s hero's reaction, 9
to 15 s foil's reaction, same framing, same size. 15 to 27 s the consequence of each, intercut.
27 to 30 s the two in one frame, outcomes visible. The cut that matters is the first cut from
hero's reaction to foil's reaction: match the framing exactly so only the behaviour differs.

**In our pipeline.** Clips: two actors given the same start-frame geometry and prompts that differ
in one verb (one reaches, one withdraws). Stitch: mirrored or identical framing per pair, a
split-screen or hard shot/reverse pattern, and lighting kept identical so no accidental contrast
competes with the designed one.

**Pairs well with / clashes with.** Pairs with Juxtaposition Framing, Cross-Cutting, Mirror
Antagonist (its stronger form), Ensemble Dynamics. Clashes with a Clean Single style that
isolates the hero in every shot; a foil needs shared frames.

**Failure modes.** The foil differs in many dimensions, so the contrast is noise. The foil exists
only to lose arguments. The foil's framing is nicer or uglier than the hero's, so the camera
takes a side before the story does.

**Sources.** none crawled yet

### Mirror Antagonist

**What it is.** A villain built from the same material as the hero: same wound, same want, same
talent, and one different choice somewhere in the past. The antagonist is therefore not the
hero's opposite but the hero's possible future, and the conflict between them is the hero's
internal conflict with the costume off. Jung's shadow is the usual theoretical ancestor; in craft
terms it is the foil taken to the point where the two characters are the same person at a fork.

**Why it works on an audience.** Fear of the villain becomes fear for the hero, which is a stronger
and more personal fear. Every scene with the antagonist doubles as a scene about the hero's
temptation, so no screen time is wasted. The final confrontation can be won by refusing to become
the villain rather than by out-fighting them, which lets a story end on a choice instead of a
punch.

**How to build it.**
1. Write the hero's wound and want first.
2. Give the antagonist the identical wound and want.
3. Write the one past decision where the antagonist went the other way, and make it a decision
   the hero will face in the present story.
4. Give the antagonist at least one speech or scene where they are right, so the mirror is
   tempting rather than grotesque.
5. Stage the two with matching framing, lenses and light at least once.

**Canonical examples.** Batman and the Joker in The Dark Knight, where the Joker's interrogation
speech is explicitly about how one bad day makes them the same. Luke and Vader, made literal by
the parentage reveal and by Luke's severed hand echoing Vader's prosthetic. Heat cuts Vincent
Hanna and Neil McCauley in parallel for most of its runtime before the coffee shop scene seats
them at one table. Killmonger in Black Panther is T'Challa with the same father wound and the
opposite answer.

**In a 30-60 s short.** The mirror can be stated in one composition: two people, same frame
geometry, one past choice visible as a prop or scar. 0 to 3 s the hero at a decision. 3 to 12 s
the antagonist doing the thing the hero is tempted by, shot in the hero's framing. 12 to 24 s the
two meet and the antagonist makes the case. 24 to 30 s the hero's choice, framed so that for one
beat the two are visually identical before the hero breaks the symmetry. The cut that matters is
the one into that symmetric two-shot.

**In our pipeline.** Clips: the two actors given deliberately parallel prompts (same gesture, same
speed) from start frames composed as mirrors. Stitch: reuse the exact `push` and framing values
across the pair, then break them on the hero's choice shot; a Reflection Shot plate if a mirror or
glass is in the set.

**Pairs well with / clashes with.** Pairs with Corruption Arc, Mirror Interval, Inherited Frame,
Fatal Flaw, Reflection Shot. Clashes with Overcoming the Monster in its pure form, where the
threat must stay inhuman.

**Failure modes.** The villain is given the hero's backstory in a monologue instead of in action.
The mirror is so exact there is no reason for the hero not to fall. The visual mirroring is done
once and forgotten.

**Sources.** none crawled yet

### Mentor's Death

**What it is.** The removal, by death or departure, of the character who has been protecting or
teaching the hero, placed so that the hero must act alone for the first time. In Campbell's
monomyth the mentor hands over the gift and then steps aside; the twentieth-century screen
version made the stepping aside fatal. Snyder's beat sheet puts it at or near "All Is Lost" with
the note that a death there (the "whiff of death") sharpens the low point.

**Why it works on an audience.** The audience has been borrowing the mentor's confidence as much as
the hero has; removing it exposes both. Grief also converts an external goal into a personal one,
so stakes rise without new plot. The death works as a promise: the writer is willing to hurt
characters we like, so the climax is now genuinely uncertain.

**How to build it.**
1. Establish the mentor doing something the hero cannot yet do.
2. Let the hero fail at that thing once while the mentor watches.
3. Kill or remove the mentor at the moment the hero still believes they are not ready.
4. Make the first thing the hero does alone the thing they failed at in step 2.
5. Give the mentor one object or phrase that recurs after the death (a planted payoff).

**Canonical examples.** Obi-Wan in Star Wars, who chooses the moment and whose voice returns at the
climax. Gandalf's fall in Moria, which forces Aragorn and Frodo to lead. Mufasa, whose death is
engineered by the antagonist specifically to remove the protection. Dumbledore at the end of
Half-Blood Prince, after which the school itself is no longer a shelter.

**In a 30-60 s short.** Too long a device for a short unless the mentor is already dead when the
film opens: a photograph, a voicemail, an empty chair (see Ghost Focus in the spine). 0 to 3 s
the empty place. 3 to 12 s the hero attempting the mentor's task and stalling. 12 to 24 s the
planted object comes into the hero's hand. 24 to 30 s the task done, badly or well, alone. The
cut that matters is the one onto the planted object.

**In our pipeline.** Clips: hands hesitating over a task, then committing; a face that turns toward
an empty part of frame. Stitch: Ghost Focus as a fixed soft region on the empty place, a
dimming of the mentor's practical light, and the planted object's insert cut on the beat.

**Pairs well with / clashes with.** Pairs with Hero's Journey, Dark Night of the Soul, Chekhov's
Gun, Inheritance Structure, Inherited Frame. Clashes with Comedy of Errors (a real death stops
the misunderstandings from being funny).

**Failure modes.** The mentor dies before teaching anything, so nothing is lost. The hero is not
actually alone afterwards because a second helper appears at once. The death is played for shock
rather than for the hero's next action.

**Sources.** `web/6fe04d5441c147fd` (Mentor Occupational Hazard - TV Tropes, ref)

### Redemption Arc

**What it is.** The movement of a villain, antihero or failed character back toward the good, paid
for by a sacrifice or a cost that the character accepts. Redemption is distinct from forgiveness:
forgiveness is granted by others, redemption is earned by the character, usually by giving up the
thing the original wrong was committed for. The arc is the Rebirth archetype seen from inside
one person.

**Why it works on an audience.** It flatters the viewer's belief that people can change while
demanding proof, which satisfies both hope and fairness. The cost makes the change credible: a
redemption with no price reads as a writer's pardon. There is also a structural pleasure in
watching a character we distrusted become the one we rely on at the climax.

**How to build it.**
1. Establish the wrong clearly and make it hurt someone the audience likes.
2. Give the character a selfish reason to start helping, so the first steps are not sainthood.
3. Place a moment where they could take the old road again and almost do.
4. Make the final act of good cost them the exact thing the original wrong was done for.
5. Do not let the wronged party forgive them before the cost is paid; forgiveness after, or
   not at all.

**Canonical examples.** Zuko across Avatar: The Last Airbender, including the relapse in Ba Sing Se
that makes the eventual turn credible. Darth Vader, whose redemption costs him his life and is
earned in one action. Jaime Lannister in the middle seasons of Game of Thrones, built around the
loss of his sword hand. Kylo Ren's turn in The Rise of Skywalker is often cited as the failure
case: the cost is paid but the earning is thin.

**In a 30-60 s short.** Compress to wrong, relapse, cost. 0 to 3 s the wrong, as one action with a
visible victim. 3 to 12 s the character profiting from it. 12 to 21 s the relapse offered and
refused, held in one clip. 21 to 30 s the cost paid, and the victim seeing it. The cut that
matters is from the refused relapse to the cost; make it the one cut in the film without a
transition.

**In our pipeline.** Clips: an actor setting something down and stepping back, or giving an object
away, which i2v handles well when the object is in the start frame. Stitch: a colour arc across
the piece (doc 10) moving from the character's cold palette toward the victim's warm one, one notch
per shot; the final shot in the victim's palette.

**Pairs well with / clashes with.** Pairs with Rebirth, Mirror Antagonist, Color Arc, Bittersweet
Ending, Debt Lighting run in reverse. Clashes with Downer Ending unless the redemption is the one
light in it.

**Failure modes.** The redemption is announced by other characters forgiving rather than by an act.
No relapse, so the change looks instant. The sacrifice is of something the character never wanted
anyway.

**Sources.** none crawled yet

### Corruption Arc

**What it is.** The redemption arc run backwards: a character who begins decent, or at least
ordinary, makes a series of small compromises that each feel justified and ends somewhere they
would once have called monstrous. The engine is incremental: no single step is the fall, which is
why the character never notices the fall happening. Also called the negative or disillusionment
arc in Weiland's taxonomy; Macbeth is the model and Breaking Bad the modern textbook.

**Why it works on an audience.** Each compromise is one the viewer can imagine making, so the
audience is complicit and keeps a running account of where they would have stopped. The gap
between the character's self-image and their actions widens into sustained dramatic irony. The
arc also lets a story end on recognition (Anagnorisis) rather than defeat, because the real
climax is the moment the character sees what they are.

**How to build it.**
1. Open with a genuine virtue and a genuine deprivation (talent and no recognition, love and no
   money).
2. Offer a first compromise that is small, reversible and clearly in service of the virtue.
3. Make each later compromise necessary to protect the one before it; the chain, not any link,
   is the corruption.
4. Give the character a line early that states what they would never do, and have them do it
   late without remarking on it.
5. Decide whether they recognise it (tragedy) or do not (horror).

**Canonical examples.** Walter White, whose "I did it for me, I liked it" in the finale is the
recognition beat. Michael Corleone from the restaurant shooting to the closing door. Anakin in the
prequels, told as a corruption arc even where the execution is argued over. Nightcrawler's Lou
Bloom is the no-recognition variant.

**In a 30-60 s short.** Three compromises and the line that comes back. 0 to 3 s the virtue in
action. 3 to 9 s the stated limit ("not that"). 9 to 24 s three compromises as three near-identical
shots, each slightly darker and slightly tighter (Debt Lighting and Fracture Grade are built for
this). 24 to 30 s the limit crossed, same framing as 3 to 9 s, and no line. The cut that matters
is the last one, and its power comes from the framing match.

**In our pipeline.** Clips: three small physical actions escalating (pocketing a bill, signing a
form, closing a door on someone), each from a start frame composed identically. Stitch: a
per-shot dimming of the key light and a one-notch grade shift per compromise, with the final shot
composited to match the second shot's geometry exactly.

**Pairs well with / clashes with.** Pairs with Tragedy, Fatal Flaw, Debt Lighting, Fracture Grade,
Echo Composition, Downer Ending. Clashes with High-Key lighting held constant, which fights the
arc's visual logic.

**Failure modes.** The first compromise is already large, so there is no slope. The character
comments on each step, which removes the irony. The arc ends on a crime rather than on a
recognition or its absence.

**Sources.** none crawled yet

### Flat Arc

**What it is.** A protagonist who does not change; instead the world or the people around them
change because of their steadiness. The hero already holds the truth the story is about and is
tested on whether they will keep holding it under pressure. Weiland names it the flat or
testing arc; older criticism calls such heroes catalysts. Most action and procedural leads and
many comic protagonists run this arc.

**Why it works on an audience.** A steady centre lets everything else move, so the arc suits
ensembles, series and stories about communities. The audience's anxiety shifts from "will they
change" to "will they hold", which is a cleaner, faster question for a short. The flat hero also
gives the viewer a stable point of identification while the supporting cast carries the lesson.

**How to build it.**
1. State the hero's truth in action in the opening (they stop to help when nobody else does).
2. Build the world as the thing that believes the opposite lie.
3. Pressure the hero with offers and threats aimed exactly at the truth.
4. Let a secondary character change because of the hero's example; this change is the plot.
5. End with the hero doing the opening action again, now with the world's response reversed.

**Canonical examples.** Paddington, whose politeness is unmoved and changes the Brown family and
then a prison. Captain America in The First Avenger, where the test is whether power changes him
and the answer is no. Mad Max in Fury Road is largely flat while Furiosa and the wives carry the
change. Sherlock Holmes in almost every incarnation.

**In a 30-60 s short.** The flat arc is the natural short-film arc because it needs no interior
change, only a test and a world that bends. 0 to 3 s the truth as an action. 3 to 18 s two
pressures, each refused by repeating the same small gesture. 18 to 27 s a bystander copies the
gesture. 27 to 30 s the opening action again, wider, with more people in it. The cut that matters
is the one onto the bystander's hands.

**In our pipeline.** Clips: the same gesture performed by the hero in two or three settings, then
by someone else; i2v is reliable at a repeated small hand action. Stitch: identical framing for
every hero gesture, the final shot a Dolly Out revealing more people doing it, which the stitch
does by pulling back from a wider plate.

**Pairs well with / clashes with.** Pairs with Institutionalized, Ensemble Dynamics, Full Circle,
Echo Composition, Picaresque. Clashes with Fatal Flaw and Corruption Arc by definition.

**Failure modes.** The hero is flat because they are thin, not because they are steady; give them
a cost for holding. Nobody around them changes, so nothing happened. The pressures are not aimed
at the truth, so the holding proves nothing.

**Sources.** none crawled yet

### Ensemble Dynamics

**What it is.** The design of a group so that each member owns a function that the others lack
and the plot requires: the tank who absorbs, the brain who plans, the heart who holds them
together, the wildcard who breaks the plan. The roles are older than any name for them (the
commedia dell'arte troupe, the Argonauts); TV Tropes' "Five-Man Band" codified the modern set
and heist films are built on it. The point is coverage: every situation needs exactly one of
them, and the scenes where the wrong one is forced to act are the drama.

**Why it works on an audience.** Distinct functions make a group legible instantly, which a short
needs. Viewers also pick a favourite and track them, which spreads attention across the cast
without losing anyone. Conflict comes free: each role sees the same problem differently, so a
single event produces four reactions, and the plan versus wildcard tension is a self-running
engine.

**How to build it.**
1. List the plot's obstacles and assign each to the one role that can solve it.
2. Give each member a visible signature (object, posture, speech rhythm) that reads in silhouette.
3. Write the introduction scene so each role solves or fails a small problem in character.
4. Put the midpoint crisis on the member least equipped for it.
5. Let the climax require all four in sequence, each handing off to the next.

**Canonical examples.** The Guardians of the Galaxy, where the first film's prison break assigns one
job to each. Ocean's Eleven, which is an ensemble-dynamics film with a heist as excuse. The
Fellowship in Lord of the Rings, consciously built from distinct peoples. The Breakfast Club,
where the roles are stereotypes the film then dismantles.

**In a 30-60 s short.** Four people is the maximum a short can introduce, and only by one action
each. 0 to 3 s the problem. 3 to 15 s four introductions of three seconds each, same framing,
one signature action per person. 15 to 24 s the plan fails and the wildcard breaks it. 24 to 30 s
the four-shot with the problem solved. The cut that matters is the one that puts all four in
frame.

**In our pipeline.** Clips: one short action per member from matching start frames; a group shot
is usually a composited plate of singles rather than a four-person i2v clip, which drifts. Stitch:
a strict grid of introductions (same duration, same swipe), signature props kept at fixed screen
positions, and the final four-shot assembled from mattes.

**Pairs well with / clashes with.** Pairs with Golden Fleece / Heist, The Quest, Triangle
Composition, Cross-Cutting, Foil Character. Clashes with Clean Single and Bottle Episode when the
cast is above three.

**Failure modes.** Two members share a function, so one is dead weight. The heart is written as
the one with no skill. The group is introduced in dialogue around a table rather than in action.

**Sources.** none crawled yet

### The Lie the Character Believes

**What it is.** A false belief about themselves or the world that the protagonist holds at the
start and that the plot is built to break: "I am only worth what I win", "people always leave",
"control keeps you safe". K. M. Weiland's name for it has become standard; the idea is the
thematic core of Truby's "moral need" and of McKee's controlling idea seen from the character's
side. The lie is why the character wants the wrong thing (the want) and cannot see the right one
(the need).

**Why it works on an audience.** A lie gives every scene a hidden second meaning: whatever happens,
the audience checks it against the lie. The lie is usually a universal one stated specifically,
so the audience recognises their own version. Breaking it produces the recognition beat that
most satisfying endings turn on, and the break can be shown without a line because the
character's behaviour simply changes.

**How to build it.**
1. Write the lie as a sentence the character would actually say if asked.
2. Write the truth as its direct contradiction.
3. Give the lie a source in the backstory (the wound, below) but show it in present behaviour.
4. Build the plot as evidence against the lie, with the character explaining each piece away.
5. Place one piece of evidence that cannot be explained away at the climax, and show the new
   behaviour at once.

**Canonical examples.** Elsa in Frozen believes her power must be hidden; the plot is her lie
being proved wrong by the people who love her. Marlin in Finding Nemo believes the world is too
dangerous for his son. Tony Stark in the first Iron Man believes his inventions are not his
responsibility. Lightning McQueen believes he needs nobody.

**In a 30-60 s short.** State the lie by a habit, present evidence twice, break it once. 0 to 3 s
the habit that embodies the lie (checking the lock three times). 3 to 15 s two situations where
the lie fails quietly. 15 to 24 s the evidence that cannot be ignored. 24 to 30 s the habit not
performed, same framing as the opening. The cut that matters is onto the unperformed habit;
hold it longer than any other shot.

**In our pipeline.** Clips: the habit as a small repeated action, then the same start frame with
the action withheld (prompt the stillness explicitly, "hands stay in lap"). Stitch: the opening
and closing shot share geometry (Echo Composition); the final hold is extended with a slow push.

**Pairs well with / clashes with.** Pairs with Want vs. Need, Ghost / Wound, Anagnorisis, Full
Circle, Echo Composition. Clashes with Flat Arc (the flat hero holds a truth, not a lie).

**Failure modes.** The lie is stated in dialogue in the first minute. The evidence is one event
rather than an accumulation, so the break looks like a mood swing. The character explains the
truth after learning it instead of acting on it.

**Sources.** none crawled yet

### Ghost / Wound

**What it is.** A past trauma, usually before the story begins, that explains the character's lie
and present behaviour. "Ghost" is McKee's and Truby's word, "wound" is Hauge's and Vogler's;
Snyder puts the matching beat as the hero's "stasis equals death" backstory. The ghost is the
cause; the lie is the belief it produced; the flaw and want are the behaviour. A story may reveal
the ghost (Batman's parents), hint at it (Rick's Paris) or never state it (Furiosa's home, until
the prequel).

**Why it works on an audience.** It converts behaviour we might judge into behaviour we understand,
which buys sympathy for difficult protagonists. Withholding it creates a mystery that runs under
the plot, and revealing it late gives a second climax that is emotional rather than physical.
Even unrevealed, a ghost gives the actor and the writer a consistent reason for every choice,
which the audience reads as depth.

**How to build it.**
1. Decide the event, specifically: who, where, what was lost.
2. Derive the lie from it (one sentence) and the present habit from the lie.
3. Choose how much to show: nothing, a fragment, or the full scene; shorts should pick nothing
   or a fragment.
4. Plant one object or sound from the ghost in the present-day world.
5. Make the climax rhyme with the ghost so that acting differently this time heals it.

**Canonical examples.** Bruce Wayne's parents, which every Batman film restages because the ghost
is the character. Rick Blaine's Paris, shown as one flashback sequence in Casablanca. Will Hunting's
abuse, revealed late and in a scene built to break the lie ("it's not your fault"). Mad Max's
family in Fury Road, present only as hallucinated figures.

**In a 30-60 s short.** Never show the ghost; show its object and its rhyme. 0 to 3 s the present
habit. 3 to 9 s the planted object (a child's shoe, a scorched photo) in frame but unremarked.
9 to 21 s the present situation that rhymes with the wound. 21 to 30 s the character acting
against the old pattern, with the object in frame. The cut that matters is the one that puts the
object and the rhyming situation in the same shot.

**In our pipeline.** Clips: present-day actions only; a flash of the ghost is a single still from
the T2V model treated with the Fracture Grade of a different era, held two to four frames. Stitch:
the object as a locked insert at a fixed position, Ghost Focus on it in one shot, a two-frame
flash cut with a sound bridge if a fragment is shown at all.

**Pairs well with / clashes with.** Pairs with The Lie the Character Believes, Flashback, Ghost
Focus, Gravity Character, Sonic Foreshadowing. Clashes with Comedy of Errors and Picaresque, where
heavy backstory kills the lightness.

**Failure modes.** The ghost is shown in full in a flashback that stops the present story. The ghost
explains everything, so the character has no agency. The ghost is a generic dead parent with no
specific object or rhyme.

**Sources.** `youtube/fec585c4f329ba60` (How Ghostbusters Became Ghostbusters, ref); `web/c0299d03d2c70f38` (The Ghost - TV Tropes, ref); `web/6fe04d5441c147fd` (Mentor Occupational Hazard - TV Tropes, ref); `archive/ed13f2e24d293044` (Freytag's Technique of the drama : an exposition of dramatic, ref); `archive/da9fd9d77186a765` (Freytag's Technique of the drama, an exposition of dramatic , ref)

### Secret Identity

**What it is.** A character living two lives, where one must be hidden from the people in the
other, so that every scene carries the risk of exposure. The device is the engine of superhero
fiction, spy stories, undercover crime drama and comedy of disguise alike. The secret can be
noble (Zorro), criminal (Dexter), or social (Mrs Doubtfire); what matters is that exposure would
cost something concrete and that the two lives keep colliding.

**Why it works on an audience.** The audience knows the secret, so every ordinary interaction is
charged with dramatic irony: a dinner conversation becomes a bomb under the table. The double
life externalises the question of which self is real, which gives the story a theme without
stating one. Near-exposures provide a renewable supply of set pieces, each with a built-in
ticking clock.

**How to build it.**
1. Define the two lives and the one person in each who must not know.
2. State the cost of exposure in the first act, specifically.
3. Build at least three collisions of increasing closeness: an object out of place, a person from
   one life appearing in the other, a direct question.
4. Make the climax force the character to choose which life to save.
5. Decide whether the reveal happens and to whom; a reveal to the one person who matters is the
   usual ending.

**Canonical examples.** Spider-Man 2, where the identity's cost is the whole film and the unmasking
to Mary Jane is the ending. Breaking Bad, which runs five seasons on Skyler's knowledge and Hank's
ignorance. The Americans, where the children are the ones who must not know. Mrs Doubtfire's
restaurant scene is the comic version of the collision beat.

**In a 30-60 s short.** One collision and one choice. 0 to 3 s life one, a visible emblem of it. 3
to 9 s life two, the emblem hidden. 9 to 21 s the collision: a person from life two sees the
emblem's edge. 21 to 30 s the character's choice, covering or revealing, held on their face. The
cut that matters is the one onto the emblem's edge in the collision shot.

**In our pipeline.** Clips: hands concealing or revealing an object, a head turn toward an arrival;
both are start-frame actions i2v handles. Stitch: the emblem's screen position is kept constant
across both lives so the audience can find it instantly; a Reveal Move or a Rack Focus plate
moves attention to it at the collision beat.

**Pairs well with / clashes with.** Pairs with Dramatic Irony, Hitchcock's Bomb Under the Table,
Superhero / Chosen One, Ticking Clock, Obstructed Frame. Clashes with Omniscient Narrator (the
narrator would tell).

**Failure modes.** No one in either life would be hurt by exposure, so there is no stake. The
collisions do not escalate. The audience is not let in on the secret early, so the irony is
wasted on a late twist instead.

**Sources.** `wikipedia/d50b80da50db1471` (Secret identity, cc); `web/ac6791ea1631f1e1` (Dramatic Irony - TV Tropes, ref); `web/e327ed6abeb31996` (The Oner - TV Tropes, ref)

## Sources

Checked against `knowledge/corpus/index_by_topic.json` and `grep -ril` over `knowledge/corpus/`
on 2026-11-27 while the crawl was still running; rerun `python crawler/film_crawl.py index` and
refresh this list when the crawl finishes.

Corpus state at check time: 162 documents (web, youtube, archive); the Wikipedia source had not yet
produced files (its API calls were being refused by the crawler's own robots check), so the
`cc` encyclopedic references for these terms are still to come.

- Fatal Flaw (hamartia): `web/7da0eee9f7de05d1` (Evil Counterpart, TV Tropes, ref); Aristotle's
  Poetics via `archive/4211707961d6eea6` and `archive/5acd6d0ec30c004c` (Butcher translation and
  commentary, public domain).
- The Want vs. The Need: none crawled yet.
- Foil Character: none crawled yet.
- Mirror Antagonist: `web/7da0eee9f7de05d1` (Evil Counterpart, TV Tropes, ref).
- Mentor's Death: `web/6fe04d5441c147fd` (Mentor Occupational Hazard, TV Tropes, ref).
- Redemption Arc: none crawled yet.
- Corruption Arc: none crawled yet.
- Flat Arc: none crawled yet.
- Ensemble Dynamics: none crawled yet (the Five-Man Band page was in `sources.json`; check `web/`
  after the crawl finishes).
- The Lie the Character Believes: none crawled yet.
- Ghost / Wound: Freytag's Technique of the Drama, `archive/ed13f2e24d293044` (public domain), on
  the antecedent action that motivates present behaviour.
- Secret Identity: `web/ac6791ea1631f1e1` (Dramatic Irony, TV Tropes, ref), for the mechanism.

Terms with "none crawled yet": 7 of 12.
