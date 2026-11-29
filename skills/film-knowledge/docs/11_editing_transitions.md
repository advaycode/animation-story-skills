# 11. Editing and transitions

The 23 cuts and transitions of the spine, each with its frame counts at 24 fps, what it does to an
audience, how an editor finds the frame, and how `stitch.py` makes it from clips that carry
handles. The pipeline facts (handles, head frames, the `transitions[]` entry, `retime`, `audio`
events) are defined in `15_scene_code_grammar.md` sections 3, 4.6 and 4.7 and are referenced, not
restated. The measured swipe, whoosh and voice-timing numbers come from `../docs/STILL_MOTION.md`
sections 2 to 4; the rule that a transition is a change of scale or register with one object
carrying attention across it is `../docs/PRINCIPLES.md` 7. In this library every cut is a designed
move with a `why`, never a jump.

### Match Cut

**What it is.** A cut in which something in the outgoing frame is answered by something in the
incoming frame: a shape, a movement, a sound, a colour, a gesture. The join is hard (0 frames) and
the rhyme does the work a dissolve would otherwise do. Walter Murch's "rule of six" ranks emotion
first, story second, rhythm third, eye-trace fourth, two-dimensional plane fifth, three-dimensional
space sixth; the match cut is the case where eye-trace and the two-dimensional plane are made to
serve emotion and story at once. In this library it is the default transition: PRINCIPLES 7 says
the outgoing frame's element becomes the incoming frame's first element.

**What it reads as.** A thought completing itself. The audience feels the two images are the same
idea at two scales or two times, and reads the comparison before they can name it. Because the eye
does not have to travel, the cut is invisible even when the content jumps centuries.

**Canonical examples.** 2001: A Space Odyssey, the thrown bone becoming the orbiting satellite.
Lawrence of Arabia, the match blown out and the desert sun rising on the cut. Psycho, the drain
dissolving into Marion's eye (a match dissolve rather than a hard match cut). Apocalypse Now, the
ceiling fan and the helicopter rotor, where the sound carries the match.

**In the cutting room.** Find the frame where the outgoing object sits where the incoming object
will sit, within a few percent of frame width. Cut on the outgoing object's last clean frame, before
it blurs or leaves. If the shapes do not quite align, a 2 to 4 frame dissolve hides the offset; if
they do, keep it hard. Listen for a sound that can bridge (a hum into a hum).

**In our pipeline.** *Stitch*: a hard cut in `cuts[]`, both stills authored so the matched subject's
`cx, cy` agree within 3% (doc 15 section 4.6); the stitch can print the matte centroid of both frames
to check. Optional `{"kind": "dissolve", "frames": 4}` when the shapes miss. *What the clips must
carry*: the outgoing clip must end on the matched object still in frame (use the handle), and the
incoming still must be generated with the object at the same position, so the first-last-frame
workflow in doc 14 section 8 is the right tool when one still must lead exactly into the other.

**Pairs well with / clashes with.** Graphic Match, Sound Bridge, Full Circle, Echo Composition,
Inherited Frame. Clashes with Smash Cut (the match wants continuity, the smash wants rupture) and
with a Dissolve longer than 6 frames (the rhyme turns into a morph).

**Failure modes.** The shapes rhyme but the meaning does not, so it reads as a trick. The objects
sit at different sizes and the eye has to jump. In generated clips the matched object drifts during
the shot, so the frame that matched in the storyboard sheet is not the frame at the cut; check the
cuts sheet, not the storyboard.

**Sources.** `web/3f12b9a284345954` (Match Cut - TV Tropes, ref); `wikipedia/5244964ae7c4c919` (Match cut, cc); `youtube/3539ede04cad9913` (Satoshi Kon - Editing Space & Time, ref); `wikipedia/c0738cdc6cc6524b` (Film transition, cc)

### Graphic Match

**What it is.** The match cut restricted to form: two frames whose dominant shapes, lines or
masses occupy the same place in the frame, regardless of what the objects are. A circle to a circle,
a diagonal to a diagonal, a bright left-heavy mass to another. Eisenstein's "graphic conflict" is the
inverse of this, a clash of shapes across a cut to create tension; the graphic match is the resolution
of that idea. Hard cut, 0 frames, or a 2 to 3 frame dissolve when the forms are close but not exact.

**What it reads as.** Order. A sequence of graphic matches feels composed and calm even when the
content is violent, because the eye is parked and the brain is comparing. The audience senses an
author arranging the world.

**Canonical examples.** The Graduate, the dive into the pool cut to Benjamin landing on Mrs
Robinson. Wes Anderson's centred compositions, which are graphic matches between every shot by
construction. Ozu's pillow shots, where a bottle and a chimney sit on the same vertical.

**In the cutting room.** Overlay the two frames at 50% opacity and move the cut point until the
masses coincide. If one shot has to be reframed, scale and reposition the incoming shot by up to 4%
rather than moving the cut. Cut on the frame where the outgoing shape is most legible.

**In our pipeline.** *Stitch*: hard cut; the stills are authored with the same `composition` word
in the Wan slot vocabulary (Center, Left-heavy, Right-heavy, Symmetrical) and the same `size`.
A `push` of equal zoom on both sides keeps the shapes converging rather than diverging. *What the
clips must carry*: no camera move in either clip ("Static camera." in the prompt, "camera movement,
zoom, pan" in the negative), because any drift breaks the match by the cut frame.

**Pairs well with / clashes with.** Match Cut, Center Framing / Symmetry, One-Point Perspective,
Mirror Interval (the second half's frames can graphic-match the first half's). Clashes with
Handheld / Shaky Cam and with Dutch Angle changes across the cut.

**Failure modes.** The forms match but the light does not, so the cut flashes (measure the mean
luminance of the last frame of A and the first of B; more than about 12% apart and it will flash).
Generated stills put the subject near but not on the intended spot; re-seed or crop rather than
accept a near match, since a near match reads as a mistake where a far miss reads as a choice.

**Sources.** `wikipedia/5244964ae7c4c919` (Match cut, cc); `youtube/3539ede04cad9913` (Satoshi Kon - Editing Space & Time, ref)

### Jump Cut

**What it is.** A cut between two shots of the same subject from the same or nearly the same
camera position, so time visibly skips. Breaks the 30-degree rule on purpose. The skip is read when
the two shots are 12 to 18 frames apart in content (half a second to three quarters) with the
camera unmoved; shorter skips read as a glitch, longer ones as an ellipsis. Godard's Breathless made
it a style; vlog editing made it the default rhythm of talking-head video.

**What it reads as.** Restlessness, compression, honesty about the edit. In a vlog it reads as
"only the good bits"; in drama it reads as a mind skipping, or a world where time is unreliable.
Repeated, it sets a nervous pulse.

**Canonical examples.** Breathless, the car conversation with Patricia, the cuts inside one
continuous shot. Run Lola Run, repeated restarts. Most YouTube talking-head editing since about
2010, where every breath is removed.

**In the cutting room.** Cut out the dead air and keep the head position as close as possible on
both sides; if the head has moved, cut on a blink or a word so the skip has a reason. Three jump cuts
in a row establish the device; one alone looks like a mistake unless the content explains it.

**In our pipeline.** *Stitch*: two takes of the same still with different seeds (or two segments of
one clip), cut 12 to 18 frames apart in content; a `cuts[]` entry per skip, no transition. For a
stutter version see Stutter Edit. *What the clips must carry*: the same start frame, the same
`does`, a different `seed` (`picks.json` `{"seeds": {"S3": 7002}}` makes a second take). The light
and the background must not drift between takes, which the matte-based stitch can check by
differencing the two clips' background regions.

**Pairs well with / clashes with.** Time Dilation, Unreliable Narrator, Stutter Edit, Second-Person
Narration (the viewer is being addressed and time is being cut around them). Clashes with Oner /
Long Take and with Slow Burn, which both depend on time being continuous.

**Failure modes.** A single accidental jump where a 30-degree change was meant (the self-test
flags two consecutive shots with the same `size` and `camera` and no `device: "Jump Cut"`).
Generated takes differ in the face (the model redraws it); cut on a frame where the face is
turned, or keep the skip under 12 frames so the redraw is not seen. Minterpolate across a jump cut
produces a one-frame morph; cuts must be made after interpolation, never interpolated across.

**Sources.** `wikipedia/62d5b0ebaff9b906` (Jump cut, cc); `youtube/5d9abeccf6c88681` (8 Sneaky YouTube Editing Techniques and how to do them in Ca, ref); `wikipedia/f7390f74f7828213` (Glossary of motion picture terms, cc); `youtube/c1ba78728eed8d76` (Thelma Schoonmaker & Scorsese - Film Editing Tips from Goodf, ref); `youtube/80607f9668ecfaef` (How to Edit Viral Videos in 2025  Viewer Retention, Hooks, C, ref)

### Smash Cut

**What it is.** An abrupt hard cut (0 frames) that changes register as violently as possible: loud
to silent, tense to banal, night to noon, a scream to a kettle. The smash is defined by the
contrast, not the cut. Often used to end a cold open or to punctuate a joke; in horror it is the
cut from the threat to the ordinary morning after.

**What it reads as.** A slap. The audience is denied the resolution of the first shot and dropped
into the second with the first still ringing. Comedy uses the gap for the laugh; horror uses it to
make the ordinary scene feel wrong.

**Canonical examples.** Dr Strangelove, the war room to the bomb run. The Sopranos' cut to black at
the end of the series, the ultimate smash. Edgar Wright's comedies, where a dramatic question is
answered by a cut to the mundane answer (Shaun of the Dead, Hot Fuzz).

**In the cutting room.** Cut on the peak of the first shot's energy, not after it: the loud sound
must be chopped mid-wave, the movement mid-swing. The incoming shot should hold still for at least
a second so the contrast lands. No sound bridge; the sound must break with the picture.

**In our pipeline.** *Stitch*: hard cut in `cuts[]`, an `audio` `mute` event at the cut with a
0-frame fade (or a 1-frame fade to avoid a click), a 24-frame hold before anything moves in the
incoming shot, `push.zoom` 1.0 for that second. *What the clips must carry*: the outgoing clip's
action must still be at full energy on the cut frame, so the clip is rendered with its action
peaking inside the handle region; the incoming clip starts from a still frame and is told "the
person stays still for a moment, then ...".

**Pairs well with / clashes with.** Cold Open, Comedy of Errors, Monster in the House, Silence
Drop, Contrapuntal Music. Clashes with Dissolve / Crossfade and Sound Bridge, which soften exactly
what the smash wants hard.

**Failure modes.** The sound is faded instead of cut and the slap becomes a sigh. Both shots are at
similar energy and it reads as a plain cut. In generated material the incoming "quiet" clip has
ambient motion the model added (curtains, flicker), so the stillness is not still; ask for "the scene
is completely still" and check the motion score of the first 24 frames.

**Sources.** `web/6c858e87cfe4e517` (Smash Cut - TV Tropes, ref); `wikipedia/d41fc4546f771ff5` (Smash cut, cc)

### J-Cut

**What it is.** The sound of the next shot starts before its picture. Named for the shape the edit
makes on a timeline (audio sticking out to the left under the previous video). The lead is usually
6 to 12 frames for a line of dialogue or an ambience, up to 48 frames when a sound is meant to pull
the audience into the next scene before they see it. Murch cuts almost every dialogue scene this
way; the audience's own attention moves to a new speaker before their eyes do, and the J-cut
imitates that.

**What it reads as.** Anticipation and smoothness. The ear arrives first, the eye follows, and the
cut feels motivated rather than imposed. A long J-cut (a siren heard over a quiet scene) reads as
dread or as the world intruding.

**Canonical examples.** Apocalypse Now, the helicopter heard over the ceiling fan before the cut.
The Conversation, Murch's dialogue scenes. Almost every scene change in Breaking Bad, where the
next location's sound starts over the last shot of the previous one.

**In the cutting room.** Extend the incoming audio back under the outgoing picture by 6 to 12
frames; ride its level up over those frames so it does not pop; cut the picture on the outgoing
shot's natural end (a look away, a door closing). For a line of dialogue, let the first word start
on the last frame of the outgoing shot so the cut lands inside the word.

**In our pipeline.** *Stitch*: an `audio` event whose `at_ms` is 250 to 500 ms before the `cut`
frame it belongs to, with `fade_in_ms` 120; the picture cut stays in `cuts[]` unchanged. For a
spoken line timed off Kokoro and Whisper cues (`scripts/voiceover.py`), place the line's first word
cue 6 to 12 frames before the cut. *What the clips must carry*: nothing special for picture; the
incoming clip's diegetic sound is ours, so its event list needs an entry that starts before the
clip does.

**Pairs well with / clashes with.** Sound Bridge, Sonic Foreshadowing, Eyeline Match, Shot / Reverse
Shot. Clashes with Smash Cut and Silence Drop, which both need sound and picture to break together.

**Failure modes.** The lead is so long the audience looks for the source and finds nothing (over
about 2 s it needs to be a deliberate Sonic Foreshadowing). The incoming sound is at full level
from frame one and pops. Two J-cuts in a row with the same lead length set a metronome; vary 6, 10,
8.

**Sources.** none crawled yet

### L-Cut

**What it is.** The sound of the current shot continues under the next picture. The mirror of the
J-cut on a timeline. Typical trail: 12 to 36 frames for a line finishing over a reaction, longer when
a speech continues over a montage. The classic use is the reaction shot: we cut to the listener
while the speaker is still talking, which is where the drama is.

**What it reads as.** Attention shifting to the effect of words rather than their source. The
audience watches someone receive the line, and the line keeps its authority because it is still
heard. Over a scene change it reads as memory or as a voice following the character.

**Canonical examples.** Every interview documentary: the subject keeps talking while B-roll
shows what they describe. The Godfather, Michael's lines over the faces around the table. Fleabag,
where a line continues as she turns to the camera.

**In the cutting room.** Cut the picture to the listener on the word that lands (the noun of the
sentence, not the end of it), keep the speaker's audio running, and come back or move on when the
listener's face has finished changing. Murch's rule of thumb for how long a reaction needs before it
is "read" is a little over two seconds; cut earlier only if the reaction is a single beat.

**In our pipeline.** *Stitch*: the `audio` event or VO line keeps its own `until_ms` past the
`cut`; the picture cut is placed on the Whisper word cue of the landing word (`cueFor(line).at(word)`
pattern from mograph, used here on the shot list). *What the clips must carry*: the reaction clip is
a `does` of listening ("the person hears something, their face changes from neutral to hurt over
two seconds, then they look down"), rendered with the head frames so the change begins at the cut,
not a quarter second after.

**Pairs well with / clashes with.** Reaction Shot, Dramatic Irony, Shot / Reverse Shot, Montage
(a speech over images). Clashes with Mickey Mousing and with cutting to a shot whose own diegetic
sound would fight the trailing line.

**Failure modes.** Cutting to the reaction after the line is finished, so the listener reacts to
nothing. The trailing audio is a library track with its own room tone, which jumps when the
picture's room changes; ours is synthesised, so give the trailing line the incoming room's
reverb from the cut frame on. A generated reaction clip that reacts too early (the model starts the
expression change on frame one): keep the head frames and start the clip earlier.

**Sources.** none crawled yet

### Cross-Cutting / Parallel Editing

**What it is.** Alternating between two or more lines of action that are happening at the same
time (or are being compared as if they were). D. W. Griffith made it the basic engine of suspense;
Eisenstein's "parallel montage" made it an argument. Shot lengths in each line usually shorten as
the sequence approaches its collision, from 4 to 6 seconds down to 1 to 2.

**What it reads as.** Inevitability. Two lines must meet, and every cut between them is a tick of
the clock. When the lines are not simultaneous but compared (a baptism and a set of murders), the
cutting itself makes the moral statement without a word.

**Canonical examples.** The Godfather, the baptism intercut with the assassinations. The Silence
of the Lambs, the FBI raid on the wrong house intercut with Clarice at the right one. Inception's
nested timelines, each at a different tempo. Dunkirk, three timescales braided.

**In the cutting room.** Build each line as its own sequence first, then interleave. Cut each line
on an unresolved action (a hand reaching, a door opening) so every return feels owed. Accelerate:
each round of cuts shorter than the last. Hold the longest shot right before the collision. One
sound usually spans both lines (the organ, the breathing) and is what makes them one sequence.

**In our pipeline.** *Stitch*: shots from two `scene` numbers alternating in `shots[]`, their
lengths on the beat grid shrinking (6, 6, 4, 4, 3, 3, 2, 2 beats), hard cuts, one `audio` element
spanning the whole sequence (`drone` or `heartbeat` with `gain_from`/`gain_to`, as the habits block's
heartbeat did from 2.5 to 16.5 s). *What the clips must carry*: because each line is revisited,
each line needs clips long enough to be cut into several shots, or several clips from one still
with the same seed family; action must be mid-motion at every out frame, so `does` describes a
continuous action and the stitch takes successive windows of it.

**Pairs well with / clashes with.** Ticking Clock, Dramatic Irony, Parallel Timelines, Hitchcock's
Bomb Under the Table, Clock Parallax (two lines at two tempos). Clashes with Bottle Episode and
Real-Time Narrative unless the two lines are in the same room.

**Failure modes.** The two lines never meet, so the cutting was a lie. Equal shot lengths all the
way through, so there is no acceleration. Light mismatch between lines reads as a mistake rather
than a contrast: make the two lines' `style` deliberately different (warm and cold) so the
difference is legible as design.

**Sources.** `wikipedia/1c420c6914750cea` (Cross-cutting, cc); `archive/e93649c45c9f10f8` (Karel Reisz - [1958] - The Technique Of Film Editing, ref); `archive/a0a2e820f438c744` (The technique of film editing, ref); `archive/1df92ac1b736fdac` (The Film Till Now A Survey Of The Cinema, ref); `archive/d231a53114f132b7` (Theory of the Film - Bela Balazs, ref)

### Montage

**What it is.** A sequence of short shots that compresses time, builds a skill, a relationship or
a mood, usually under music and without dialogue. In the Soviet sense (Eisenstein's metric,
rhythmic, tonal, overtonal and intellectual montage) it is any cutting that creates meaning from
collision; in the Hollywood sense it is the training sequence. Shot lengths 1 to 3 seconds, 12 to
40 shots, cuts on the music's bar or beat; a metric montage cuts on a fixed count regardless of
content.

**What it reads as.** Progress or passage. The audience grants the character weeks or years in a
minute and accepts the result as earned. Tonal montage (mood over event) reads as reverie; a
collision montage reads as an idea forming.

**Canonical examples.** Rocky's training. Up's married-life sequence, four minutes that carry
the whole film. Battleship Potemkin's Odessa steps, the model for rhythmic montage. Requiem for a
Dream's hip-hop montage, metric cutting as addiction.

**In the cutting room.** Choose the music first and mark its bars. Place the strongest image on
the downbeat of each phrase, fill the bars between with 1 to 2 second shots, and vary the shot
size on every cut (wide, close, insert, medium) so the rhythm has texture. End on a shot held twice
as long as any before it.

**In our pipeline.** *Stitch*: a run of shots of 2 to 4 beats on the grid, hard cuts on the beat,
the `audio.notes` phrase written so its accents fall on the cut frames (score and cuts share the
grid by construction, doc 15 section 3). `push` on every shot so none sits still. *What the clips
must carry*: a montage needs many stills, few seconds each, so render stills on the 5B model for
every shot and clips only for the four or five shots where motion matters; the rest are stills with
a push (the `source: "still"` fallback the stitch already has). Model-frame budget is what makes a
30-shot montage affordable.

**Pairs well with / clashes with.** Time Dilation, Rags to Riches, Coming of Age, Epilogue Montage,
Mickey Mousing. Clashes with Real-Time Narrative and with Slow Burn.

**Failure modes.** Cuts that ignore the music, so the sequence feels like a slideshow with a song.
Every shot the same size. Thirty generated stills with thirty slightly different faces; lock
`character` wording and seed families, and judge the storyboard sheet as a face line-up before
rendering anything else.

**Sources.** `archive/5445422193a2fc43` (A grammar of the film : an analysis of film technique, ref); `wikipedia/b68bc7f8860c3dbd` (Soviet montage theory, cc); `wikipedia/3c1cb801a1bdec6a` (Montage (filmmaking), cc); `archive/e93649c45c9f10f8` (Karel Reisz - [1958] - The Technique Of Film Editing, ref); `archive/a0a2e820f438c744` (The technique of film editing, ref)

### Kuleshov Effect

**What it is.** The audience reads a neutral face differently depending on the shot placed next to
it. Lev Kuleshov's experiment (around 1918 to 1920, as reported by Pudovkin) cut the same shot of the
actor Mosjoukine against a bowl of soup, a dead woman and a child, and viewers praised three
different performances. The principle under all continuity editing: meaning lives between shots,
not in them. Hitchcock demonstrated it on television with his own face and a woman with a baby,
then a woman in a bikini.

**What it reads as.** The audience does not notice it; that is the point. They experience the face
as expressive and the juxtaposition as perception. Used knowingly, it lets a film give a character
a thought the actor never had, or make the viewer complicit in an interpretation.

**Canonical examples.** Kuleshov's Mosjoukine experiment itself. Rear Window, where Jeff's face cut
against what he sees is the whole method of the film. Any reaction shot in any film; the effect is
what makes the Reaction Shot and Eyeline Match work.

**In the cutting room.** Shoot or keep a neutral take of the face (no acting) and let the adjacent
shot do the work. Order matters: object then face reads as reaction; face then object reads as
intention. Hold the face 36 to 60 frames; shorter and the audience does not project, longer and they
start to doubt.

**In our pipeline.** *Stitch*: a pair of shots in `shots[]`, the face shot given `does` "the person
looks at something off-screen, their face almost still, a slow blink", the object shot an insert or
a POV; hard cut; the order encoded in the shot list and named in `device`. *What the clips must
carry*: the face clip must be genuinely neutral (the model tends to add a smile; the negative gets
"smiling, laughing" for that clip), and the eyeline direction must match the object's position
(`facing` field, doc 15 section 4.6). The habits block used this exactly: the actor's small
movements read as regret only because of the prints falling next to them.

**Pairs well with / clashes with.** Eyeline Match, Reaction Shot, POV Shot, Dramatic Irony, Gravity
Character (every face reads against an absence). Clashes with Breaking the Fourth Wall, where the
face addresses us and cannot be read against the next shot.

**Failure modes.** An over-acted face that fixes its own meaning and makes the adjacent shot
redundant. Wrong order, so the character seems to know before they look. In generated clips the
face drifts into an expression over 3 seconds; cut before the drift (the first 40 frames after the
head) or re-roll.

**Sources.** `wikipedia/db0fa8c6456c97ea` (Kuleshov effect, cc); `web/3f351ba9fd06fc70` (Kuleshov Effect - TV Tropes, ref)

### Hidden Cut

**What it is.** A cut concealed inside something that already breaks the image: a whip pan's blur,
a passing object that fills the frame, a moment of darkness, a camera passing behind a pillar, a
flash. Used to join takes into a fake oner or to change a performer, a location or a time without
the audience registering a cut. The concealing frame lasts 2 to 10 frames; the cut sits in its
middle.

**What it reads as.** Nothing, if it works: the audience believes in continuous time and space.
That belief is the asset: a 90 second "single take" feels like being present.

**Canonical examples.** Birdman and 1917, joined by whip pans, passes behind walls and moments of
black. Rope, cut when a character's back fills the frame. Children of Men's car ambush, several
hidden joins. Hitchcock again: Rope's reel changes hidden on a jacket.

**In the cutting room.** Find the two or three frames where the frame is fully covered or fully
blurred, and cut between them. Match the blur direction and speed on both sides. Carry one sound
across so the ear hears no seam. If the cover is a passing object, the object's exit must be from the
same side it entered.

**In our pipeline.** *Stitch*: the speed-blurred swipe from STILL_MOTION section 2 is a hidden cut
by construction: 10 frames at 30 fps (8 at 24), quintic position, blur proportional to speed, the
join in the middle frame where blur is 1.0; the whoosh (`swipe.wav`, 0.52 s, band-pass sweep 420 Hz
to about 4 kHz and back, starting 0.10 s before the cut, gain 0.20) covers the ear. Alternatives:
a `{"kind": "pass", "frames": 6, "object": "<asset>"}` transition where a rendered sheet or print
crosses the lens (the habits `t_fall` is this with a falling photograph), and a 2-frame black
`{"kind": "blink", "frames": 2}` as the v3 cuts used under seven of thirteen cuts. *What the
clips must carry*: both clips rendered with the same `camera` and `size` so the hidden cut lands
on a frame that could plausibly be the same shot; the outgoing clip's last 8 handle frames and the
incoming clip's first 8 are consumed by the cover, so the action timing is set against the cut
frame, not the clip ends.

**Pairs well with / clashes with.** Oner / Long Take, Whip Pan, Invisible Wipe, Real-Time Narrative,
Witness Chain (each scene handed to the next through a passing extra). Clashes with Jump Cut and
Smash Cut, which want the cut felt.

**Failure modes.** Blur speeds that differ across the join, so the swipe hitches. The cover is too
short (under 2 frames at 24 fps) and the eye sees two images. Minterpolate run across the join
blends the two sides into a one-frame ghost: interpolate the clips first, stitch the swipe after.

**Sources.** `web/e327ed6abeb31996` (The Oner - TV Tropes, ref)

### Invisible Wipe

**What it is.** A transition in which an object moving through the foreground (a person, a truck,
a column, a falling card) wipes the old shot off and the new one on, timed so the object's edge is
the wipe line. A hidden cut whose cover is an object with a visible edge rather than blur or black.
8 to 16 frames; the edge travels at the object's speed.

**What it reads as.** The world turning a page. Unlike a hidden cut it is noticed, lightly, as
elegance rather than as an edit. It keeps the feeling of one continuous space while frankly changing
scene.

**Canonical examples.** Star Wars uses conventional wipes; the invisible kind is in Fincher's Panic
Room (a camera passing through a coffee-pot handle), Spielberg's foreground crosses in Minority
Report, and every television studio pass-behind-the-pillar. The habits block's `fall` transition
(a photograph falls past the lens and takes us to the next habit) is this device.

**In the cutting room.** Find or stage a foreground object that crosses the whole frame. Mask the
incoming shot along the object's trailing edge, frame by frame (or let the object be a rendered
layer, which gives you the mask for free). Match the pan or tilt of the two shots so the background
does not jump behind the edge.

**In our pipeline.** *Stitch*: `{"kind": "fall", "frames": 16, "tile": "t19", "why": "..."}` in
v2 (`t_fall`): the rendered print is a sheet with its own matte, flown by `realwall.py`/`Falls`
with a smear proportional to its speed, and the frame behind it switches from shot A to shot B at
the frame where it covers the centre. A general `{"kind": "wipe", "object": "<asset>", "dir":
"down|left|right", "frames": 12}` is the same with any rendered asset. *What the clips must carry*:
a static or slow-drift camera on both sides; the two stills should share `size` or differ by one
step so the wipe reads as a page turn, not a collision.

**Pairs well with / clashes with.** Hidden Cut, Countdown in Objects (the object that wipes is the
timer), Palimpsest Plot (the same place wiped between eras), Chekhov's Gun (the planted object wipes
us to its payoff). Clashes with Split Screen and with Iris Transition in the same piece (two
mannered transitions fight).

**Failure modes.** The object's speed does not match its smear and it reads as a slide. The wipe
edge is soft and shows both shots at once as a dissolve. Gating: a sheet flying toward the camera
that is not gated by the subject matte crosses the actor's face (the v4 lesson).

**Sources.** none crawled yet

### Iris Transition

**What it is.** A circular mask closes to a point (iris out) or opens from one (iris in), the
silent-era transition. 16 to 36 frames. Modern uses are quotation, comedy, or a formal device that
says "the end of this chapter". The iris's centre is a choice: on the face it says "this is who
this was about"; on an object it says "remember this".

**What it reads as.** Period, storybook, or wink. Because the shape is so legible, the audience
reads authorial voice. Irising in on a detail at the start of a scene says "pay attention to this
first".

**Canonical examples.** Every Chaplin and Keaton short. The 400 Blows uses an iris; Wes Anderson's
Rushmore and The Royal Tenenbaums use irises as chapter marks. Looney Tunes' "That's all folks" is
an iris out. The mograph library's loupe iris (specimen look) is an iris used as a scale change:
the magnified subunit opens from the loupe's circle (PRINCIPLES 7, "going inside something").

**In the cutting room.** Place the iris centre on the thing that should be last seen (or first
seen), ease the radius (ease-in on an iris out so it accelerates to the point, ease-out on an iris
in), and hold black for 12 to 24 frames before the next shot. Edge: hard for period, 4 to 8 px
feather for modern.

**In our pipeline.** *Stitch*: `{"kind": "iris", "frames": 24, "at": [cx, cy], "dir": "out|in",
"feather_px": 6}`; the mograph Remotion side has `loupeIris` with the same geometry, which needs
the source shape's exact on-screen box (gotcha in CLAUDE.md: fixed geometry, not flow layout).
`t_dive` in v2 is the related zoom-through into a point of the frame. *What the clips must carry*:
the object at the iris centre must be at a known position on the last frame (static camera, no
drift), because the iris centre is a fixed `cx, cy`.

**Pairs well with / clashes with.** Frame Within a Frame, Epilogue Montage, Picaresque (episode
marks), Pastel Diorama. Clashes with Found Footage and Screenlife (the device announces an author
those forms deny), and with Bleach Bypass or Neon Noir looks.

**Failure modes.** Used once, so it reads as a glitch; use it as a system (every chapter) or not at
all. Centre off the subject by more than 5% and it points at the wrong thing. A circular iris on
9:16 wastes the frame; use an oval scaled to the aspect, or iris to a small circle quickly.

**Sources.** none crawled yet

### Dissolve / Crossfade

**What it is.** One shot fades out while the next fades in, overlapping. Length is the meaning:
4 to 6 frames is a softened cut (hides a near-miss match); 12 frames (half a second) is a gentle
scene change; 24 to 48 frames says time has passed; over 72 frames (three seconds) is reverie,
memory or a deliberate superimposition. Named "lap dissolve" in the studio era when it was made on
an optical printer.

**What it reads as.** Softness, passage, connection. Two images seen at once invite comparison in a
way a cut does not, so a long dissolve between two faces says they are linked. Overused, it reads
as television or as an editor avoiding a decision.

**Canonical examples.** Citizen Kane's breakfast-table sequence, dissolves carrying years between
each exchange. Psycho's shower drain into the eye. Apocalypse Now's opening, long superimpositions
of Willard's face over the burning jungle. The habits block's `drift` transition is a dissolve
reinterpreted as a long exposure (below).

**In the cutting room.** Decide the length from the meaning, then check that neither shot has a
strong move during the overlap (two moving images dissolving read as a smear). Place the midpoint
on the beat. If the two shots have different brightness, the dissolve dips or flashes in the middle;
add a 2 to 3% gamma ride to keep the mid-dissolve luminance flat.

**In our pipeline.** *Stitch*: `{"kind": "dissolve", "frames": 12}` (linear in light, which for
8-bit frames means dissolving in linear space, not gamma space, or the midpoint goes dark); the
v2 `drift` kind is the library's own variant, a long-exposure dissolve where the outgoing frame's
bright values persist as a trail (`echo` buffer, `a*(1-trance) + max(a, echo*0.90)*trance`), used
to begin the trance inside the cut. *What the clips must carry*: at least `handle_frames` plus half
the dissolve on both sides; no camera move on either side; matched light, or the dissolve will show
the mismatch for its whole length.

**Pairs well with / clashes with.** Ellipsis, Time Dilation, Flashback, Parallel Timelines, Match
Cut (as the 4-frame softener). Clashes with Smash Cut, Jump Cut, Stutter Edit and with any Hidden
Cut (a dissolve inside a fake oner breaks the illusion).

**Failure modes.** Default 24-frame dissolves on every cut, the mark of a slideshow. A dissolve
between two generated clips of the same person reads as a morph, because the model's two faces
are nearly but not exactly the same: cut hard between takes of one person, dissolve only across
real scene changes. A dissolve between two shots at different scales of the same object is a Match
Cut done badly; make it hard or make it an iris.

**Sources.** `wikipedia/2e536ce85c563f0a` (Dissolve (filmmaking), cc); `web/3f12b9a284345954` (Match Cut - TV Tropes, ref); `archive/c5b46a67ea9bea55` (THEORY OF THE FILM, ref); `archive/d231a53114f132b7` (Theory of the Film - Bela Balazs, ref); `archive/4fe340432db2adf3` (Theory of the film : (character and growth of a new art), ref)

### Fade to Black

**What it is.** The picture darkens to full black (fade out), the sound usually following a little
later, and the next shot either cuts in from black or fades in. Fade out 24 to 48 frames; black held
12 to 48 frames; fade in 12 to 24 frames (fade-ins are faster than fade-outs, the easing grammar of
PRINCIPLES 12 applied to exposure). The one transition that means "chapter", "day", or "end".

**What it reads as.** Finality and rest. The audience is given permission to breathe and to let the
previous scene settle. Repeated fades structure a film into episodes; a fade to black that is not
followed by anything is the end of the film, which is why a mid-film fade that lasts too long makes
people check the time.

**Canonical examples.** The Godfather's door closing on Kay, then black. No Country for Old Men's
cut to black on the last line. Rocky's rounds. The habits block's `light` arc (dimming from 16.7 s to
17.9 s to a floor of 0.07) is a fade to black motivated as a lamp dying, which is the better version:
a fade with a reason in the scene.

**In the cutting room.** Fade out on a held frame, not on movement. Let the sound outlast the
picture by 12 to 24 frames, then fade it over 24 to 36; a sound that stops with the picture is a
smash, not a fade. Fade in over a shorter time than you faded out. Never fade to pure black in the
middle of a short-form piece; the platform's black UI makes it look like the video ended and the
viewer swipes.

**In our pipeline.** *Stitch*: `light: {"dim_from_ms", "dim_to_ms", "floor"}` applied through
`light_map` for a motivated fade (the pool of light shrinks to the corners' `floor`), or
`{"kind": "fade", "frames": 36, "to": [0.02, 0.02, 0.03]}` for a plain one (the taste doctrine's
"no pure black" applies: fade to a near-black with the look's tint). An `audio` fade event follows
the picture by 12 to 24 frames. *What the clips must carry*: the last clip must hold a usable still
pose through its handles so the fade sits on a settled frame.

**Pairs well with / clashes with.** Downer Ending, Bittersweet Ending, Anthology and Picaresque
(chapter marks), Candlelight Naturalism (a flame going out is the fade). Clashes with Cliffhanger
(a fade releases exactly the tension a cliffhanger holds), Open Loop and with any short meant to
loop (Short-form craft, doc 13).

**Failure modes.** Fading on a moving frame so the move dies mid-air. Sound cut with the picture.
Fading to #000000 on a phone, which merges with the UI. In generated clips the model has already
started another action in the handle frames (the person reaches for something) so the "settled"
frame is not settled; choose the fade start on the motion score's local minimum.

**Sources.** none crawled yet

### Freeze Frame

**What it is.** One frame held for a duration, time stopped while the film goes on (voice-over,
music, a title). 24 to 72 frames for a beat; longer for an ending. Truffaut's The 400 Blows ends on
one; Scorsese uses it with narration; the "Yep, that's me, you're probably wondering how I got here"
freeze is now a cliché of the device.

**What it reads as.** A photograph taken inside the film: this moment matters, remember it. With
narration it reads as the narrator's control over time; as an ending it reads as a question left
open (the face frozen mid-expression cannot resolve).

**Canonical examples.** The 400 Blows, Antoine on the beach turning to the camera. Goodfellas,
Henry's freezes under narration. Butch Cassidy and the Sundance Kid, the final sepia freeze. Thelma
and Louise, the car in the air.

**In the cutting room.** Choose the frame by expression, not by motion: a freeze on a blurred frame
is a mistake unless the blur is the point. Add a slight push (1.00 to 1.03 over the hold) so the
frame does not die, and let the ambience run under it (a frozen picture with frozen sound reads as a
playback error). Fade the frame's grain so it does not boil: a true freeze repeats one frame's grain
pattern; add fresh grain per frame.

**In our pipeline.** *Stitch*: a shot with `source: "still"` or `{"freeze": {"from_clip": "S7",
"frame": 41, "frames": 48}}`, `push.zoom` 1.03, grain applied per frame after the freeze, audio
events continuing. *What the clips must carry*: the clip from which the frame is taken must have a
clean frame at the chosen point (no motion blur, face sharp); the self-test should save the chosen
frame to the storyboard sheet so it is judged.

**Pairs well with / clashes with.** Posthumous Narrator, Breaking the Fourth Wall, Epilogue
Montage, Ambiguous Ending, Full Circle. Clashes with Real-Time Narrative and with Oner / Long Take.

**Failure modes.** The cliché framing (freeze plus "record scratch" sound). Freezing on a motion-
blurred frame from a 16 fps clip brought to 24 by interpolation, where the "frame" is an
interpolated blend; take the freeze from a native model frame, not an interpolated one. A freeze
longer than three seconds without a push, voice or music, which reads as a crash.

**Sources.** `wikipedia/f8f946962d18492d` (Freeze-frame shot, cc); `wikipedia/0d8b5cb3f348605d` (Film frame, cc); `youtube/7554ca544eb1dbc0` (How Scorsese Updated Goodfellas, ref)

### Speed Ramp

**What it is.** A change of playback speed inside one shot, usually from normal to slow and back,
with the change itself eased over 6 to 18 frames so it reads as a stretch rather than a cut. Needs
source frames: a ramp to 50% from 24 fps material means either interpolation or a 48 fps (or higher)
source. The slow section is where the impact or the face is; the fast sections are the approach and
the recovery.

**What it reads as.** Emphasis with momentum. The audience is pulled into the moment and released;
it feels like attention itself slowing down. Overused (every action beat), it reads as a video game
or an advert.

**Canonical examples.** 300, the battle ramps. Sherlock Holmes (2009), the fight analysis. Most
sports and skate edits. In the habits block the `trance` value per shot is a cousin: not a speed
change, but a long-exposure smear that reads as time thickening.

**In the cutting room.** Mark the impact frame; ramp down over 8 to 12 frames before it, hold slow
for the beat, ramp back over 6 to 8 frames. Use optical flow for the slow section and check for
warping on edges; if it warps, cut the slow section shorter. Pitch the sound down with the picture
or drop it to a sub-tone, then bring it back on the ramp up.

**In our pipeline.** *Stitch*: per-shot `retime: {"curve": [[0, 1.0], [f_a, 1.0], [f_b, 0.4],
[f_c, 0.4], [f_d, 1.0]]}` sampled per output frame, frames between source frames made by the same
`minterpolate` (`mi_mode=mci`) already used to bring 16 fps to 24. *What the clips must carry*: the
model clip at 16 fps cannot be slowed below about 0.6x before interpolation smears hands and
smoke; for a deeper ramp render that clip with the 5B model at 24 fps native, or render the action
"in slow motion" only if it is liquid or smoke (doc 14 section 5). Head frames and handles must
cover the longer real-time span the ramp consumes.

**Pairs well with / clashes with.** Slow Motion / Overcranking, Cutting on Action, Peripeteia (the
reversal in slow time), Breath Frame (original: the push-pull micro-zoom can ride the ramp).
Clashes with Real-Time Narrative, Found Footage and Screenlife, which all promise unmanipulated
time.

**Failure modes.** A ramp with no impact frame, so the slowness is arbitrary. Linear speed change
(no ease) that hitches. Interpolation artifacts on a face in the slow section; keep faces in
profile or in shadow during ramps, or ramp on an object.

**Sources.** none crawled yet

### Slow Motion / Overcranking

**What it is.** Footage shot at a higher frame rate than playback (overcranked) so motion is slowed:
48 fps for 2x, 96 for 4x, 120 for 5x, 1000 and up for impacts. The term is from hand-cranked cameras.
Slow motion stretches a gesture so its parts become visible, and it changes the weight of the
world: water becomes glass, cloth becomes liquid, a fall becomes a flight.

**What it reads as.** Importance, grace, or dread, depending on the sound. Silent slow motion reads
as memory or death; slow motion with full-speed sound reads as hyper-awareness; slow motion with
a score reads as glory. Short-form audiences now read it as "the product shot".

**Canonical examples.** The Wild Bunch and Bonnie and Clyde, violence slowed. Chariots of Fire, the
beach run. Raging Bull, the fight fragments. Zack Snyder's everything. Barry Jenkins' Moonlight,
the dance in slow motion with the sound dropped.

**In the cutting room.** Decide the playback percentage from what must be seen: 50% for a gesture,
25% for an impact, below that only for liquids. Cut into slow motion on an action start and out of
it on a still moment. Sound: either full-speed ambience (eerie) or a slowed, pitched-down version
of itself (dreamlike); never the music slowed.

**In our pipeline.** *Stitch*: `retime: {"speed": 0.5}` on a shot, which plays a 16 fps model clip at
8 effective fps and interpolates 3x to 24; acceptable for smoke, liquid, cloth, falling prints and
anything without a face. For people, the stitch's `trance` smear (the `echo` buffer mixing at
0.35 to 0.65) gives the feeling of slowed time without interpolating a face. *What the clips must
carry*: a clip meant for slow motion needs the action to span the whole clip (so there is enough
real motion to stretch) and the prompt may say "in slow motion" only for liquid, smoke or hair; the
model slows people badly (doc 14 section 5). The falling prints in the habits block are slowed by
physics in `realwall.py`, not by retiming.

**Pairs well with / clashes with.** Speed Ramp, Silence Drop, Dark Night of the Soul, Peripeteia,
Trance (`trance` field), Clock Parallax (original: two layers at two speeds). Clashes with
Undercranking in the same shot unless ramped, and with Comedy of Errors (slow motion kills a
misunderstanding's tempo).

**Failure modes.** Slow motion on dialogue. Slowing a 16 fps clip below 0.5x, which turns hands into
rubber. Everything in the piece slowed, so nothing is. A face slowed by interpolation (teeth and
eyes smear first): keep slowed faces turned away or in silhouette.

**Sources.** `wikipedia/5fd3f1920f0c81c9` (Slow motion, cc); `wikibooks/809e60bd6c06cc31` (Movie Making Manual/Effects/Slow Motion, cc); `wikipedia/42efa872e8e752a1` (Cinematography, cc); `wikipedia/cb7a16a83417c99f` (Time-lapse photography, cc); `wikipedia/b295a874c894ab35` (Bullet time, cc)

### Undercranking

**What it is.** Footage shot at a lower frame rate than playback, so motion is sped up: 12 fps
played at 24 is 2x, 6 fps is 4x, and time-lapse is the extreme (one frame a second or slower).
Silent comedy's jerky speed is undercranking by hand; modern uses are comedy, chaos, montage
compression, and time-lapse for the passage of hours.

**What it reads as.** Comedy or compression. Sped-up people are funny because intention is removed
from movement; sped-up clouds, crowds and traffic read as "the world going on" and as time passing.
Paired with a steady camera it reads as patience; with a moving camera (hyperlapse) as travel.

**Canonical examples.** Keystone chases. A Clockwork Orange, the sped-up sex scene to the William
Tell Overture. Koyaanisqatsi, the traffic and crowds. Requiem for a Dream's montages. Every
cooking video's "and then it's done".

**In the cutting room.** Pick the speed so the action is still readable (2x to 4x for people, 8x and
up for skies). Drop frames rather than blend them, or the result smears; add shutter blur in post
only for time-lapse. Sound at normal speed over sped-up picture is the standard trick; sped-up voices
are a specific comic register.

**In our pipeline.** *Stitch*: `retime: {"speed": 2.0}` drops every other frame of a clip; for
time-lapse the model is asked for it directly ("time-lapse, clouds race across the sky, shadows sweep
across the ground", doc 14 section 5), which works on landscapes and never on people. For a comic
sped-up person, render the clip at 16 fps and play at 24 without interpolation (1.5x) rather than
asking the model. *What the clips must carry*: enough frames; a 2x shot of 3 seconds consumes a
6-second clip, so the model-frame budget doubles for that shot.

**Pairs well with / clashes with.** Montage, Comedy of Errors, Ellipsis, Hyperlapse, Countdown in
Objects (original: a candle burning down in time-lapse). Clashes with Slow Burn, Real-Time
Narrative and with dialogue.

**Failure modes.** Blended frames at 2x giving a smeared double image. People at 8x, which is noise.
A time-lapse asked of the model with a person in frame, who melts. Minterpolate applied after a
frame drop, which re-blends what was dropped: order of operations is drop, then no interpolation.

**Sources.** none crawled yet

### Stutter Edit

**What it is.** A burst of very short cuts (2 to 3 frames each, three to eight of them) that repeat
or micro-skip the same action, often with a matching audio stutter. From music video and trailer
editing; also the "glitch" vocabulary of digital horror. The frames are too short to read as shots;
they read as texture, a hiccup in time.

**What it reads as.** Impact, malfunction, panic, or a beat drop. In horror it says the recording
or the mind is failing; in a trailer it is a drum fill. It is an accent, and like any accent it means
nothing if used more than two or three times in a piece.

**Canonical examples.** Requiem for a Dream's hip-hop montage. Trailers of the 2010s before a title
card. Unfriended and Host, where the stutter is the video call freezing. Music videos by Michel
Gondry and Chris Cunningham.

**In the cutting room.** Take 2 to 3 frame slices from the same action at two or three offsets and
alternate them, or repeat one slice. Land the last slice on the downbeat. Cut the audio with the
picture (a slice of the sound per slice of picture) or lay a single hit under the burst. Keep the
total under 24 frames.

**In our pipeline.** *Stitch*: `{"kind": "stutter", "frames": [3, 2, 3, 2, 3], "offsets": [0, 12,
0, 18, 0]}` on a shot, taking slices from the shot's own clip at the listed frame offsets; an
`audio` `sfx` event with `pattern: "stutter"` cutting the current sound to the same slices, or a
single hit on the last slice. Grain re-applied per output frame. *What the clips must carry*: one
clip with a clear action is enough (slices come from it); because interpolation blends adjacent
frames, slices should be taken from native model frames (every 1.5th output frame at 16 to 24) or
the stutter looks soft.

**Pairs well with / clashes with.** Jump Cut, Smash Cut, Found Footage, Screenlife, Tinnitus Ring,
Strobing / Flicker. Clashes with Slow Burn, Dissolve, Oner and with every lighting device built on
calm.

**Failure modes.** More than three bursts in a piece. Slices under 2 frames, which read as a
flicker. On a phone at 30 fps playback a 2-frame slice at 24 fps may be shown for one display
refresh or three, so the rhythm wobbles; use 3-frame slices for vertical delivery.

**Sources.** none crawled yet

### Cutting on Action

**What it is.** The cut lands in the middle of a movement that continues in the next shot: a hand
reaching in shot A, the hand arriving in shot B. The movement carries the eye across the join and the
cut disappears. The basis of continuity editing; Pudovkin and the Hollywood editors of the 1920s
codified it. The overlap rule: cut 2 to 4 frames earlier in the incoming shot than strict continuity
would say, because the eye needs a moment to re-find the action after the cut.

**What it reads as.** Nothing, which is the aim: the audience sees one action, not two shots. When
the match is slightly off it reads as energy (a small jump forward), which action editors use on
purpose.

**Canonical examples.** Every fight in a Bourne film. The door-opening cuts of classical Hollywood.
Mad Max: Fury Road, where Margaret Sixel cuts on action with the subject centred so the eye never
hunts (the "eye trace" discipline).

**In the cutting room.** Find the frame where the movement is fastest and cut there; both sides
should show the action, not the pose before or after. Repeat 2 to 4 frames of the movement in the
incoming shot. Keep the moving object in the same screen area across the cut (eye trace), and keep
screen direction (a hand moving right keeps moving right).

**In our pipeline.** *Stitch*: a hard cut in `cuts[]` placed at the mid-point of the `verb` (doc 15
section 4.6); the shot's `does` must begin the action before `in_ms` and the next shot's `does` must
continue it; the stitch's cut audit (below) checks that both sides have motion at the cut frame.
*What the clips must carry*: head frames and handles so the action spans the cut on both clips;
the two stills framed so the moving hand or body sits in the same screen region; the same
`facing`. This is the hardest cut to get from generated clips because the two clips are independent
renders: it works when the action is simple (reach, turn, stand) and the second still is the first
clip's last frame re-authored (first-last-frame workflow, doc 14 section 8).

**Pairs well with / clashes with.** Eyeline Match, Shot / Reverse Shot, Hidden Cut, Match Cut,
Oner (the fake oner is cutting on action with the join hidden). Clashes with Jump Cut and Freeze
Frame by definition.

**Failure modes.** Cutting on the pose instead of the move, so the two shots show the same instant
twice. Screen direction flipped across the cut. Generated clips where the second shot's action is
a different action (the model interpreted "reaches" as "waves"); reject at the cuts sheet, re-roll
with a more literal `does`.

**Sources.** `youtube/3325c0cd1d0a6f57` (6 Ways to Edit Any Scene - Essential Film & Video Editing Te, ref)

### Eyeline Match

**What it is.** A character looks off-screen; the next shot shows what they see, from roughly
where they are and in the direction they looked. The spatial contract of continuity editing: the
viewer builds the room from these looks. The look is held 12 to 24 frames before the cut; the
object shot is held long enough to be recognised (24 to 48 frames) before any reaction cut back.

**What it reads as.** Being inside the character's attention. The audience looks where they look
and, by the Kuleshov effect, reads the character's thought about the thing. Broken eyelines (looking
left, the object appearing on the left) read as the thing being somewhere else, which is how a
film tells you the character is wrong or hallucinating.

**Canonical examples.** Rear Window, the method of the whole film. Vertigo's first restaurant scene.
Jaws, Brody watching the beach, the eyelines interrupted by passers-by. Every dialogue scene.

**In the cutting room.** Confirm the geometry: a character looking frame-right means the object
sits frame-left in its own shot (they face each other across the cut). Cut on the look's settle,
not during the head turn. Angle the object shot so it is plausibly from the character's height and
distance (a POV) or from near them (a "near-POV", which is the common choice).

**In our pipeline.** *Stitch*: two shots with `facing` set ("right" for the looker, "left" for the
object or the other person), a hard cut on the Whisper cue or on the look's settle, `device:
["Eyeline Match"]`; the self-test flags a looker and object with the same `facing`. *What the clips
must carry*: the looker's `does` ends in a held look ("then looks to the right of frame and holds");
the object still is authored with the Wan composition word that places it on the opposite side
(Left-heavy composition for a right-looking character) and at the looker's eye height (Eye-level, or
Low angle shot if they are seated and the object is standing).

**Pairs well with / clashes with.** Kuleshov Effect, POV Shot, Reaction Shot, Shot / Reverse Shot,
Dramatic Irony, Ghost Focus (original: the eyeline leads to an empty chair). Clashes with Breaking
the Fourth Wall and with Short Siding used on the same shot (short siding deliberately denies the
eyeline its room).

**Failure modes.** Mirrored stills (both characters generated looking the same way) because the
prompt said "looking to the side"; always say left or right of frame. A look that is not held long
enough before the cut, so the audience does not register the direction. A POV at the wrong height.

**Sources.** `wikipedia/bbb92b914c79d7d9` (Eyeline match, cc); `youtube/3325c0cd1d0a6f57` (6 Ways to Edit Any Scene - Essential Film & Video Editing Te, ref); `youtube/628150cfae2efdc9` (The Filmmaking Rule You Never Notice, ref)

### Shot / Reverse Shot

**What it is.** The dialogue pattern: a shot of one speaker, the reverse angle of the other, back
and forth, both on the same side of the 180-degree line so they face each other across the cuts.
Usually over-the-shoulder or dirty singles first, tightening to clean singles and close-ups as the
scene heats. Cuts land on lines, on the landing word, or on the listener (the L-cut). A basic
exchange is 6 shots: a two-shot master, OTS A, OTS B, single A, single B, back to the master or a
close-up for the turn.

**What it reads as.** Conversation as the audience experiences it, looking from face to face. The
pattern is so standard that deviations carry meaning: staying on the listener (what the words do),
cutting late (someone is not listening), crossing the line (the relationship has flipped), a
two-shot held long (they are together), singles only (they are apart).

**Canonical examples.** Any Hawks or Wilder scene. Heat's diner scene, singles only, never a two-
shot. The Social Network's opening, cut fast on the words. Marriage Story's argument, the sizes
tightening to chokers.

**In the cutting room.** Build the master first, then cut to the first single on the line that
raises the stakes. Cut to the listener on the landing word (L-cut) more often than to the speaker on
the start of their line. Tighten sizes as the scene escalates and never loosen until the turn. Hold
the two-shot for the reconciliation or the silence.

**In our pipeline.** *Stitch*: a `scene` with alternating shots whose stills share the set and the
`facing` pair (A faces right, B faces left), sizes following the ladder (doc 07's "Shot-size ladder
for a dialogue scene"), cuts on the VO or dialogue word cues, L-cuts for reactions. *What the clips
must carry*: one speaker per clip (the FruitStories rule: one speaker and one short line per clip);
`does` for a speaking clip is "the person speaks, their expression shifting with the words, small
hand gestures, the scene otherwise still", which is the Wan rewriter's own example form; lip-sync is
not attempted by Wan i2v (the S2V model or a separate lip-sync pass would be needed), so dialogue
either lands on the listener, is framed wide, or the speaker's mouth is partly turned away. The
model draws the same character differently in A and B stills; `character` wording and the storyboard
sheet's face line-up are the control.

**Pairs well with / clashes with.** Eyeline Match, L-Cut, The 180-Degree Rule, Over-the-Shoulder,
Dirty Single, Two-Shot, Mirror Antagonist (the reverse angles rhyme). Clashes with Oner / Long Take
and with Rashomon Structure unless each retelling uses a different coverage pattern on purpose.

**Failure modes.** Crossing the line by accident (both faces looking the same way). Equal sizes all
scene, so nothing escalates. Cutting to the speaker on every line, which is tennis. Generated
speaking clips where the mouth flaps without matching the words: keep speaking clips short, or cut
to the listener for the line's length.

**Sources.** `archive/f7c0b78a35721872` (Vladimir Nilsen - [1972] - The Cinema As Graphic Art, ref); `archive/2a87d891883515cb` (The cinema as a graphic art : on a theory of representation , ref); `archive/e93649c45c9f10f8` (Karel Reisz - [1958] - The Technique Of Film Editing, ref); `web/e327ed6abeb31996` (The Oner - TV Tropes, ref); `archive/a0a2e820f438c744` (The technique of film editing, ref)

### Split Screen

**What it is.** Two or more images sharing the frame at once, each in its own region: simultaneous
action, a phone call, two timelines, a comparison. Regions can be hard-edged or separated by a
gutter; the split can be static or animate in (a wipe that stops halfway). Dialogue across a split
needs each side to face the centre. On 9:16 the natural split is top and bottom; on 16:9 it is left
and right.

**What it reads as.** Simultaneity made literal, and a reminder that someone is arranging the
frame. It is cooler than cross-cutting (the audience compares rather than anticipates), which makes
it good for irony and bad for suspense unless the two halves are about to collide.

**Canonical examples.** Pillow Talk and the Rock Hudson phone calls. Carrie's prom. Requiem for a
Dream. Timecode, four quadrants for the whole film. 24's clocks. Instagram's duet and the vertical
"reaction" layouts of short-form video.

**In the cutting room.** Decide the dominant side and give it 55 to 65% of the width (or height).
Match the two sides' light so neither blows out the other. Cut inside one half while the other
holds, so the eye knows where to look; cutting both at once is chaos. Animate the split in over 8 to
12 frames with a hard edge; a soft edge reads as a dissolve gone wrong.

**In our pipeline.** *Stitch*: a shot with `layout: {"split": "lr|tb", "ratio": 0.6, "gutter_px":
6}` and two `sources` (two shots' clips or stills composited into regions, each with its own `push`);
the split line can animate via `{"kind": "split_in", "frames": 10}`. The library's `panelWipe`
(Remotion) is the same move as a register change. *What the clips must carry*: each side needs its
own full still and clip (two renders for one shot, which the budget must allow); both at the same
`size` word so the halves read as equals, or deliberately different sizes for hierarchy; `facing`
opposite so a conversation across the split works.

**Pairs well with / clashes with.** Parallel Timelines, Rashomon Structure, Clock Parallax
(original: two halves at two speeds), Screenlife, Mirror Interval (original: the second half can
literally share the frame with the first). Clashes with Oner, Dolly Zoom and anything that needs the
whole frame.

**Failure modes.** Both halves cutting at once. Halves with different grain or sharpness (one
generated, one a photograph) that read as a collage; run the grade and grain pass after
compositing, never per half. On vertical, a left-right split makes both halves too narrow for a
face; use top-bottom.

**Sources.** `wikipedia/a1d17323f33a4697` (Split screen effect, cc); `wikibooks/6801ab45ac293428` (Movie Making Manual/Effects/Human Cloning, cc); `web/e327ed6abeb31996` (The Oner - TV Tropes, ref)

## Transition kinds the stitch has and needs

| Spine device | Exists | To be written | Params |
|---|---|---|---|
| Hard cut (default) | `cuts[]`, every stitch | | frame |
| Match Cut, Graphic Match | hard cut + authored stills | centroid report of matte in last/first frame | tolerance 3% of width |
| Dissolve / Crossfade | `t_drift` (long-exposure variant, v2) | `dissolve` in linear light with gamma ride | frames 4 to 72 |
| Hidden Cut (whip) | speed swipe, `stillmotion.py` + Remotion `speedSwipe()` | port into `stitch.py` as `t_swipe` | 8 frames at 24, quintic, blur = speed, `swipe.wav` at minus 0.10 s, gain 0.20 |
| Hidden Cut (black) | 2-frame blink (v3 cuts) | | frames 2 |
| Invisible Wipe | `t_fall` (print wipes the frame, v2) | generic `wipe` with any rendered asset | object, dir, frames 8 to 16 |
| Iris Transition | `loupeIris` (Remotion), `t_dive` (zoom through a point, v2) | `iris` in PIL | at [cx, cy], frames 16 to 36, feather px |
| Pull out across a cut | `t_pull` (v2) | | frames 16, to_width |
| Rack focus across a cut | `t_focus` (v2) | depth-matte variant | frames 10 to 16 |
| Tilt across a cut | `t_tilt` (v2, vertical smear) | pan variant (horizontal smear) | frames 8, dir, offset |
| Fade to Black | `light` dim arc (motivated), v2 | plain `fade` to tinted near-black | frames 24 to 48, hold, fade-in shorter |
| Jump Cut | two takes via `picks.json` | | content skip 12 to 18 frames |
| Stutter Edit | | `stutter` slice list from one clip | frames [3,2,3,2,3], offsets |
| Freeze Frame | `source: "still"` + push | `freeze` from a clip frame with per-frame grain | frame, frames, zoom 1.03 |
| Speed Ramp | `retime: "mci"` (global) | per-shot `retime.curve` | breakpoints, min speed 0.6 for faces |
| Slow Motion | `trance` smear (people), `retime.speed` | | 0.5 for smoke/liquid, trance 0.35 to 0.65 |
| Undercranking | | `retime.speed` > 1 by frame drop, no interpolation | 1.5 to 4 |
| Split Screen | `panelWipe` (Remotion) | `layout.split` compositing in stitch | lr/tb, ratio, gutter, split_in frames |
| J-Cut / L-Cut | `audio` events with `at_ms` | `until_ms` and `fade_in_ms` on events | lead 6 to 12, trail 12 to 36 frames |
| Smash Cut | hard cut | `mute` event with 0 to 1 frame fade | hold 24 frames after |

Every new kind is a function `t_<kind>(stitch, frameA, frameB, k, params)` registered in
`TRANSITIONS` next to the six v2 kinds, with a `NAMES` entry for the previz slate, and a row in the
cuts sheet.

## The cut audit

`stitch_report.json` already records `cuts_landed` (the frame every cut landed on, with a `seen`
flag that the frame difference at that point exceeds the cut threshold) and `stray_jumps` (frame
differences above the threshold anywhere that is not a declared cut, which must be empty), plus
fall counts and `wall_drift_px`. Three more checks worth adding, each a number in the report and a
flag on the cuts sheet:

1. **Eyeline continuity.** For consecutive shots that both carry `facing`, flag when two singles
   of different characters face the same way (the 180 rule broken by accident), and when a looker
   is followed by an object shot whose subject centroid sits on the same side as the look. Data:
   `facing` from film.json and the matte centroid from the authoring step.
2. **Light mismatch at the cut.** Mean luminance and mean chroma of the last frame of A versus the
   first frame of B after the grade pass. Report the difference; over about 12% luminance or a hue
   swing over 15 degrees on a hard cut flags "will flash", which is either a design choice (Smash
   Cut, Colour-Coded Timelines) named in `device`, or a defect.
3. **Action overlap.** For a cut marked `device: ["Cutting on Action"]`, the motion score (mean
   absolute frame difference inside the shot) must be above the shot's median on both the last 4
   frames of A and the first 4 of B; a cut on a pose on either side is flagged. For a cut not so
   marked, the inverse: a move running into a hard cut with no device named is flagged as "cut on
   motion by accident".

A fourth worth having once the audit exists: the beat check, that every cut frame is within one
frame of a beat or half-beat of the declared tempo, with the exceptions named.

