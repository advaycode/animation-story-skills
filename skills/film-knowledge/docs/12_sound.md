# 12. Sound

The 11 sound devices of the spine: what each is, what it does to a listener, where it has been
used, and how this pipeline makes it as data. Sound here is never a library track laid under the
picture. The score is written in `film.json` (`audio`: `notes`, `heartbeat`, `drone`, `sfx`,
`mute`, `bridge`, `motifs`) on the same beat grid as the cuts, rendered by `score.py` and
`build_audio()` in the stitch, and finished by `scripts/finish.py` at minus 16 LUFS. The schema
lives in `15_scene_code_grammar.md` section 4.7 and is referenced, not restated. Everything
synthesised here is original and royalty-free by construction; a found recording or a song would
need the copyright form, so the default is to make the sound, not find it.

### Diegetic Sound

**What it is.** Sound whose source exists in the story world: footsteps, a kettle, rain on the
window, a radio in the room, a character's voice heard by other characters. The characters could
hear it. The term comes from narratology's diegesis (the told world). Diegetic sound has a position
(it can be panned to where its source is), a distance (level and reverb), and a room (the space
colours it). It is what makes a generated frame feel like a place.

**What it reads as.** Reality and presence. Audiences forgive a flat image with convincing
diegetic sound far more readily than a rich image with none. A single well-placed diegetic sound
(a clock in a silent room) also sets the pace of the scene without music.

**Canonical examples.** No Country for Old Men, nearly scoreless, carried by boots, wind and the
cattle gun. Blow Out, a film about diegetic sound. A Quiet Place, where diegetic sound is the plot.
The habits block: the paper sound of every falling print, the vape's exhale, the can.

**In the cutting room.** Build from the room outward: room tone first, then the sounds the picture
shows (sync), then the sounds the picture implies (off-screen), then the ones that are only felt
(a fridge hum). Pan to the source's screen position but keep low frequencies centred. Level by
distance: a close-up's sounds are intimate and dry, a wide's are small and roomy.

**In our pipeline.** *Stitch*: `audio.sfx` events, each `{"at_ms", "kind", "pan", "gain",
"room"}` on the beat grid or on a frame event (a print's release frame, a hand reaching the can);
`score.py` synthesises them (paper, glass, cloth, breath are noise shaped by envelopes and filters,
all original and royalty-free by construction) and `build_audio()` places them. A sound that must
match a specific on-screen motion is keyed to that frame from the clip's motion score rather than
guessed. Wan i2v renders no audio; MMAudio (in the corpus) can generate diegetic sound from a clip
when a synthesised sound will not do, and its output is also royalty-free. Found recordings would
need the copyright form; the default is to make the sound.

**Pairs well with / clashes with.** Room Tone and Ambience Shifts, Sonic Foreshadowing, Sound
Bridge, Silence Drop (a drop only works if diegetic sound was there to drop), Practical Lights (the
lamp that hums). Clashes with Mickey Mousing when both try to mark the same action.

**Failure modes.** Sync sound that misses its frame by more than 2 frames (visible on footsteps and
impacts). Everything at the same distance. A generated clip whose on-screen action does not match
the planned sound (the hand never reaches the can); the sound must be placed from the rendered
clip's actual motion, not from film.json's intention alone.

**Sources.** `wikipedia/4070e2c49783d70d` (Cinematic techniques, cc)

### Non-Diegetic Sound

**What it is.** Sound the characters cannot hear: the score, a narrator who is not in the scene,
sound design that is purely for the audience (a low drone under a calm room). It can slip across
the boundary: music that starts as a radio in the room (diegetic) and swells into the score
(non-diegetic) is a "trans-diegetic" move, one of film's oldest tricks.

**What it reads as.** The author's voice. Score tells the audience how to feel about what they
see; narration tells them what to think. Both are trusted until they are caught lying, which is the
hinge of the Unreliable Narrator and of Contrapuntal Music.

**Canonical examples.** Jaws' two notes, which the shark cannot hear. Goodfellas' needle drops that
are both (the jukebox in the bar, the score in the edit). Barry Lyndon's Sarabande. Fleabag's
addresses to camera, which are narration that other characters sometimes notice.

**In the cutting room.** Decide the boundary per scene and keep it: if the score is non-diegetic,
it does not react to a door closing. Start score under the last diegetic sound of a scene, not in a
gap. Narration sits above the mix at a fixed level (minus 18 to minus 16 LUFS short-term) with the
score ducked 6 to 9 dB under it.

**In our pipeline.** *Stitch*: `audio.notes` (the phrase), `heartbeat`, `drone` and `motifs` are
the non-diegetic layer, written on the beat grid so accents land on cuts; VO from
`scripts/voiceover.py` (Kokoro) is the narrator, timed by Whisper word cues. Ducking is a gain curve
derived from the VO's envelope. All synthesised, so royalty-free and form-free. *Trans-diegetic
moves* are two events: a diegetic `sfx` with `room` and `pan`, crossfading at a declared frame into
the `motif` with no room.

**Pairs well with / clashes with.** Leitmotif, Contrapuntal Music, Omniscient Narrator, Posthumous
Narrator, Epilogue Montage. Clashes with Found Footage, Screenlife and Real-Time Narrative, which
pretend no author is present; in those forms every sound must be diegetic.

**Failure modes.** Score that starts in silence and announces itself. Score and narration at the
same level fighting for the same frequencies. A piece that is all non-diegetic (music over mute
clips), the "AI slideshow" sound; the FruitStories baseline found the watched dialogue dramas used
soft or no music and lip-synced voices.

**Sources.** none crawled yet

### Sound Bridge

**What it is.** A sound that spans a cut or a scene change, binding the two sides: the J-cut and
the L-cut are the local forms, and a sound bridge proper carries across a change of place or time
(a scream that becomes a train whistle, rain that continues from the city to the country, a line of
dialogue finishing in the next scene). Length anywhere from 12 frames to several seconds.

**What it reads as.** Continuity of thought where the picture has none. The audience accepts the
cut as a move within one idea. A bridge that transforms (one sound becoming another) says the two
scenes are the same thing in different clothes, which is the sound version of a match cut.

**Canonical examples.** The 39 Steps, the landlady's scream cut to the train whistle. Apocalypse
Now, the fan and the rotor. Breaking Bad's constant J-cut ambiences. The habits block's heartbeat,
which runs from 2.5 s to 16.5 s under every cut and makes six shots one sequence.

**In the cutting room.** Pick the sound that both scenes can own (ambience, a tone, a musical
note). Start it 12 to 48 frames before the cut and end it 12 to 48 frames after, or let it transform
at the cut (crossfade two sounds with related pitch over 8 to 16 frames). The picture cut can then be
hard.

**In our pipeline.** *Stitch*: an `audio` event with `at_ms` before the cut and `until_ms` after
(`bridge: true` for the previz slate), optionally `morph_to: "<sfx kind>"` with `morph_ms` so one
synthesised sound crossfades into another at the cut frame; `drone` and `heartbeat` are bridges by
construction when their spans include cuts. *What the clips must carry*: nothing; the bridge is
ours. The outgoing clip's visual should hold still at the cut so the bridge, not motion, carries the
join.

**Pairs well with / clashes with.** J-Cut, L-Cut, Match Cut, Ellipsis, Parallel Timelines,
Cross-Cutting, Palimpsest Plot (original: the same room sound across three eras). Clashes with
Smash Cut and Silence Drop.

**Failure modes.** A bridge with a room tone that does not fit the incoming scene (dry sound in a
cathedral). Bridges on every cut, so scenes never end. A bridge that transforms between unrelated
pitches and reads as two sounds.

**Sources.** none crawled yet

### Leitmotif

**What it is.** A short musical idea (two to eight notes, a rhythm, a chord colour, or a timbre)
attached to a character, a place, an object or an idea, returning whenever that thing is present or
thought of, and changing (key, tempo, orchestration, inversion) as the thing changes. From Wagner
by way of Steiner, Korngold, Herrmann, Williams. In sound design the same job is done by a signature
sound (the lightsaber, the TARDIS).

**What it reads as.** Recognition and foreknowledge. Once learned, the motif tells the audience who
is coming before the picture does (Jaws), what a character is feeling about another (the Force theme
over Luke), and, when it is played wrong (minor, slow, broken), what has been lost.

**Canonical examples.** Jaws, two notes. The Imperial March. Vertigo's Carlotta motif. Up's
"Married Life" theme returning on the badge. The habits block's music-box phrase that loses a note
at each pull is a leitmotif that decays with the memory it stands for.

**In the cutting room.** Choose where the motif is first heard (its full statement, with its
subject clearly on screen) and make every later occurrence shorter or changed. Place it on the
entrance or the thought, not on the cut. Reserve one occurrence for the ending, transformed.

**In our pipeline.** *Stitch*: `audio.motifs: {"<name>": {"notes": [[hz, beats, gain], ...],
"timbre": "sine|bell|pluck|music_box"}}` and events `{"at_ms", "motif": "<name>", "transform":
{"transpose": -3, "speed": 0.75, "drop_notes": [2]}}`; `score.py` renders each occurrence from the
definition, so the variations are data and the motif is original and royalty-free. The decay
device from the habits score (`drop_notes` growing per pull) generalises: a motif that loses or
gains notes with the story's count of something. *What the clips must carry*: the subject of the
motif must be on screen or just implied at each occurrence, which is a shot-list check, not a clip
one.

**Pairs well with / clashes with.** Non-Diegetic Sound, Gravity Character (original: the motif
plays for a character never seen), Color Arc (two arcs that change together), Full Circle, Echo
Composition. Clashes with Contrapuntal Music if the motif is also the ironic music, and with
Mickey Mousing, which uses music for action rather than identity.

**Failure modes.** A motif stated so often it becomes wallpaper (more than once per 12 to 15 s in a
short). A motif never varied, so its return carries no news. Attaching motifs to more than two
things in a 45 s piece; one, transformed, is enough.

**Sources.** `wikipedia/2dd96f3bb3dee635` (Leitmotif, cc); `web/28dee0b3f8ab1bf1` (Leitmotif - TV Tropes, ref); `web/0b4936481618461e` (Mickey Mousing - TV Tropes, ref); `archive/5445422193a2fc43` (A grammar of the film : an analysis of film technique, ref); `wikipedia/0a83b17e80d237ba` (Film score, cc)

### Silence Drop

**What it is.** All sound removed at the most intense moment (or a sudden near-silence: one thin
element left, a breath, a tinnitus tone). The drop is 2 to 3 frames of fade at most; the hold is
12 frames to several seconds; the return is either a smash (full level on one frame) or a slow
re-entry. It is the loudest thing a mix can do, because loudness is relative and the ear has been
given a reference.

**What it reads as.** Shock, the instant before impact, a held breath, a death. In short-form video
it is also a pattern interrupt that pulls a scrolling thumb back. The audience leans in to hear.

**Canonical examples.** No Country for Old Men's coin toss and the motel scenes. Saving Private
Ryan's beach (muffled drop). Children of Men's hospital silence. Inception's kick. Moonlight's dance,
the sound pulled out under slow motion.

**In the cutting room.** Build the loudness before the drop so there is something to lose. Cut, do
not fade (a 2-frame fade avoids the click but reads as a cut). Leave one quiet element if full
digital silence would read as a playback fault on phones (a very low room tone at minus 60 dB, or a
single tone). Return on a picture event.

**In our pipeline.** *Stitch*: `audio` event `{"at_ms", "mute": true, "fade_ms": 80, "hold_ms":
1500, "keep": ["tinnitus"|"room"|none], "return": "smash|fade", "return_ms": 400}`; `build_audio()`
applies it to every layer except those in `keep`. Place the drop frame on a picture event (the cut
into the reveal, the last print leaving the wall). *What the clips must carry*: a visually still or
slow moment to sit inside the silence; a busy clip under silence reads as a mute button.

**Pairs well with / clashes with.** Smash Cut, Peripeteia, Anagnorisis, Slow Motion, Tinnitus Ring,
Dark Night of the Soul, the Breath Frame (original). Clashes with Mickey Mousing and Montage; with
Sound Bridge at the same cut.

**Failure modes.** Fading instead of cutting. Full digital silence on a platform that mutes
autoplay anyway (nothing happens). Two drops in a 45 s piece; one is a device, two is a habit. A
drop on a frame where the generated clip has visible motion, which makes the silence feel like an
error.

**Sources.** none crawled yet

### Tinnitus Ring

**What it is.** A thin, steady high tone (typically 3 to 8 kHz, often around 4 kHz, sometimes two
close tones beating) that replaces or sits on top of the mix after an explosion, a blow or a shock,
putting the audience inside a damaged ear. It is a subjective sound: the world's sounds drop out or
go dull while the ring stays. Duration 1 to 6 seconds, fading as hearing "returns".

**What it reads as.** Concussion, isolation, the body's own noise. It is the sound of being alone
inside your head, so it also works for panic, grief and dissociation without any explosion at all.

**Canonical examples.** Saving Private Ryan's Omaha beach. Children of Men's cafe bomb, where the
ring persists over the end credits. Dunkirk. Oppenheimer's Trinity test, where the ring and the
silence precede the blast's sound.

**In the cutting room.** Cut the full mix to the ring on the impact frame (a Silence Drop with
`keep: ring`), bring back the diegetic world muffled (low-pass 300 to 800 Hz) under it over 2 to 4
seconds, then open the filter as the ring fades. Keep the ring at a level that is uncomfortable but
not painful (around minus 20 dBFS; it will read as loud because nothing else is there).

**In our pipeline.** *Stitch*: `audio` event `{"at_ms", "mute": true, "keep": ["tinnitus"],
"tinnitus": {"hz": 4100, "beat_hz": 3, "gain": 0.12, "decay_ms": 3500}, "return": "lowpass",
"return_ms": 3000}`; `score.py` makes the tone (two sines a few hertz apart so it beats, a tiny
amount of noise so it is not sterile); `build_audio()` low-passes the returning layers with a
cutoff sweeping 400 Hz to 16 kHz. Original by construction. *What the clips must carry*: a visual
that matches the subjectivity (a slow push, slight `trance`, the person still), otherwise the ring
reads as a technical fault.

**Pairs well with / clashes with.** Silence Drop, Muffled POV Audio, Slow Motion, Breath Frame
(original), Peripeteia. Clashes with Mickey Mousing and with any music until the ring has faded.

**Failure modes.** A ring at full level for too long (over 6 s hurts and empties the room). A ring
with no cause, visual or emotional. Starting the ring before the impact frame.

**Sources.** none crawled yet

### Muffled POV Audio

**What it is.** The mix filtered to what a character hears: underwater (low-pass around 400 Hz
plus a slow modulation), behind glass or a door (low-pass 1 to 2 kHz, reverb of the far room),
dazed or drugged (low-pass with a slow wobble and pitch drift), through a hand over the ears,
through a phone. A subjective sound device like the tinnitus ring, but about the medium rather than
the injury.

**What it reads as.** Being inside the character's body or position. It converts a visual POV into
a physical one; the audience feels the water or the door. Transitions in and out of it (surfacing,
the door opening) are reliable release moments.

**Canonical examples.** The Graduate, Benjamin in the pool. Jaws' underwater shots. Punch-Drunk
Love. Baby Driver's hearing-aid moments. Gravity, where the sound exists only through contact.

**In the cutting room.** Set the filter from the medium (water about 400 Hz, a door about 1.5 kHz),
add the medium's reverb, drop high-frequency transients, and cross-fade in over 6 to 12 frames when
the picture enters the medium. The reverse on exit, faster. Keep one direct element (the
character's own breath or heartbeat) dry.

**In our pipeline.** *Stitch*: `audio` event `{"at_ms", "until_ms", "filter": {"lowpass_hz": 400,
"wobble_hz": 0.3, "reverb": "pool"}, "keep_dry": ["breath", "heartbeat"]}`; `build_audio()`
applies it to the sum of the diegetic layers. The habits block's `heartbeat` under the trance shots
is the dry element this device keeps. *What the clips must carry*: a POV or near-POV still (doc
07) and a `camera` that reads subjective (handheld noise or slow float).

**Pairs well with / clashes with.** POV Shot, Tinnitus Ring, Slow Motion, Second-Person Narration,
Clock Parallax (original: one layer muffled, one clear, for two experiences of time). Clashes with
Omniscient Narrator and Non-Diegetic score at full level.

**Failure modes.** A low-pass with no reverb, which sounds like a broken speaker. Filtering the
narration too. Entering the filter on the cut instead of on the picture event (the head going under).

**Sources.** none crawled yet

### Mickey Mousing

**What it is.** Music synchronised to on-screen action beat for beat: a rising scale as a character
climbs stairs, a cymbal on a fall, a pizzicato for tiptoeing. Named for the Disney cartoons that
perfected it (Steamboat Willie, 1928) and for a while used as an insult by composers who wanted
music to carry feeling rather than movement. Sync tolerance is tight: within 2 frames of the action.

**What it reads as.** Playfulness, cartoon logic, or (used sparingly in live action) wit. It makes
the world feel scored and intentional. In a short with no dialogue it can carry comedy entirely.

**Canonical examples.** Every classic Disney and Warner cartoon (Carl Stalling). Steiner's King
Kong. Baby Driver, where the whole film is cut to its songs. The Grand Budapest Hotel's chase and
the Fantastic Mr Fox score. The habits block's music-box note on each pull is Mickey Mousing used
for grief instead of comedy: the action (a print letting go) has a note.

**In the cutting room.** Mark the action frames first, then write or edit the music to them, never
the other way. Hit the biggest action with the biggest accent and let smaller actions have smaller
ones or none; hitting everything is noise. Keep the sync within 2 frames.

**In our pipeline.** *Stitch*: `audio.notes` entries whose `at_ms` are read from film.json events
(`falls[].at_ms`, a hand reaching a frame, a cut) rather than from the bar grid, with `gain` scaled
by the event's size; `score.py` already does this for the pulls (a note per pull that drops from
the phrase). For comedy, a `motif` with `transform` per hit (a rising transpose per stair). Original
by construction. *What the clips must carry*: the action must land on a known frame, which generated
clips do not promise; so Mickey Mousing is used on stitch-controlled events (falls, cuts, composited
objects) and only on clip actions after reading the rendered clip's motion score to find the true
frame.

**Pairs well with / clashes with.** Montage, Comedy of Errors, Undercranking, Claymation timing,
Countdown in Objects (original: a tick per object state). Clashes with Silence Drop, Contrapuntal
Music, Slow Burn and with any realist register (Found Footage, Survival).

**Failure modes.** Sync off by 3 or more frames, which is worse than no sync. Every action hit.
Sync built against film.json's intended action frame when the rendered clip did the action a half
second late; always place against the clip, not the plan.

**Sources.** `web/0b4936481618461e` (Mickey Mousing - TV Tropes, ref); `wikipedia/e4b0579bc1eeb4fc` (Mickey Mousing, cc)

### Contrapuntal Music

**What it is.** Music whose mood runs against the picture: a cheerful song over violence, a lullaby
over a threat, a waltz over a massacre. The dissonance is the meaning; the audience is made to feel
the gap between what they see and how they are being told to feel. The term is borrowed from musical
counterpoint; Eisenstein and Pudovkin argued for sound used in counterpoint to the image rather than
in illustration of it.

**What it reads as.** Irony, horror, or detachment. It frames the violence as the world's
indifference, or the perpetrator's calm, or the author's judgment. When the music is diegetic (the
killer's own record) it characterises; when non-diegetic it comments.

**Canonical examples.** A Clockwork Orange, "Singin' in the Rain". Reservoir Dogs, "Stuck in the
Middle with You". Dr Strangelove's "We'll Meet Again" over the bombs. Goodfellas' "Layla" over the
bodies. Jojo Rabbit's Beatles opening.

**In the cutting room.** The music must be genuinely pleasant on its own terms; half-hearted irony
is just a bad cue. Start it before the violence so the audience is already with the music when the
picture turns. Do not cut the picture to the music's rhythm (that becomes Mickey Mousing); let the
picture run against the beat.

**In our pipeline.** *Stitch*: an `audio.motifs` phrase written in a bright mode and timbre
(`music_box`, `pluck`, major key, steady tempo) placed over the shots whose `device` names the
contrast, with no Mickey Mousing events during it. Because everything is synthesised, a found
"cheerful song" (the usual source of this device) is not used; the original phrase carries the irony
and needs no form. *What the clips must carry*: the picture's own rhythm should not land on the
music's beats; choose shot lengths off the music's bar (e.g. 7-beat shots over a 4-beat phrase).

**Pairs well with / clashes with.** Dramatic Irony, Smash Cut, Tragedy, Corruption Arc, Downer
Ending, Day-Glo Saturation. Clashes with Mickey Mousing, Leitmotif (if the motif is the ironic cue
the identity is lost) and with Sonic Foreshadowing.

**Failure modes.** Music that is merely neutral rather than cheerful (no gap, no irony). The
picture cut to the music's beat, which turns horror into a dance number. Using an actual song
without clearance.

**Sources.** none crawled yet

### Room Tone and Ambience Shifts

**What it is.** Room tone is the sound of a space with nothing happening in it (the hum, the air,
the distant traffic), recorded on set for 30 to 60 seconds so the editor can fill gaps; ambience
is the layered background of a location. An ambience shift is a change in that background (the
fridge stops, the rain starts, the street goes quiet, a new room's air) used to mark a change in
mood, time or threat without a visible event. The ear notices a background change within about
200 ms even when nothing on screen moves.

**What it reads as.** Place, and then unease when it changes. A room tone that suddenly thins makes
an audience hold their breath without knowing why; a warm ambience arriving under a cold scene says
relief. Mismatched room tone across a cut is the single most common tell of an amateur edit.

**Canonical examples.** David Lynch's rooms (Eraserhead's hum, Twin Peaks' electrical tone). The
Shining's hotel. Hereditary's silences. In the habits block, the room's low tone under the whole
piece and the way it is pulled out with the light at the end.

**In the cutting room.** Lay room tone under every frame first, including under music. Give each
location its own tone and change tones only on cuts or on a visible event. For a shift, change one
element (stop the hum, add wind) over 12 to 48 frames at the moment the scene's temperature changes.

**In our pipeline.** *Stitch*: `audio.rooms: {"<name>": {"hum_hz": 60, "air": 0.02, "traffic":
0.01, "rain": 0}}` assigned per shot (`room: "bedroom"`), rendered by `score.py` as filtered noise
and low sines, crossfaded at cuts over 6 frames, and `shift` events `{"at_ms", "room": "<name>",
"over_ms": 1500}` for a change within a scene. Original by construction. *What the clips must
carry*: nothing; but if the stills show two rooms, the shot list must name two rooms, or the tone
will contradict the picture.

**Pairs well with / clashes with.** Diegetic Sound, Sonic Foreshadowing, Silence Drop, Slow Burn,
Bottle Episode (one room, its tone slowly changing is the whole sound design), Gravity Character
(original: the absent person's room keeps its tone). Clashes with nothing; it is the floor every
other device stands on.

**Failure modes.** No room tone, so silence between sounds reads as a dropout. The same tone for
every location. A shift with no motivation in the story, which reads as a mix error. Room tone
louder than minus 45 dBFS, which fights the dialogue.

**Sources.** none crawled yet

### Sonic Foreshadowing

**What it is.** A threat, an event or a theme heard before it is seen or understood: the shark's
notes before the shark, a train in the distance three scenes before the train matters, a motif
played faintly in a scene where its subject has not yet appeared, a sound effect that is later
revealed to have been something else. It is Chekhov's Gun for the ear, and it can be subliminal
(under the room tone) or overt.

**What it reads as.** Dread or anticipation that the audience cannot locate, which is more
unsettling than a visible threat. On a second viewing it reads as fairness: the film told us.

**Canonical examples.** Jaws' theme before every attack. The Conversation's tape. Blow Out. There
Will Be Blood's score, which arrives before the events it scores. Don't Look Now's sounds of water
and glass.

**In the cutting room.** Place the sound 2 to 20 seconds before its visual, at a level just above
the room tone (minus 35 to minus 28 dBFS), from a direction that will turn out to be correct. Repeat
it once, closer, before the reveal. Never let a character react to it unless the reaction is the
point.

**In our pipeline.** *Stitch*: `audio.sfx` or `motif` events with `foreshadows: "<shot id>"`, placed
before that shot, with `pan` set to the direction the thing will enter from and `gain` low; the
self-test can check that every `foreshadows` target exists and comes later (the same check as
`plants[]` in doc 15 section 4.8). MMAudio is not used for this (its sound follows the picture);
the foreshadowed sound is synthesised or is the reveal shot's own event played early at low level.
*What the clips must carry*: no visible reaction in the clip during the foreshadowed sound (the
`does` does not include "turns toward a sound" unless meant).

**Pairs well with / clashes with.** Hitchcock's Bomb Under the Table, Chekhov's Gun, Planting and
Payoff, Monster in the House, Leitmotif, Room Tone and Ambience Shifts, Witness Lens (original:
the sound comes from where the witness object sits). Clashes with Contrapuntal Music and with
Twist Ending if the sound gives the twist away (foreshadow the category of the event, not the
event).

**Failure modes.** Too loud, so it is a sound effect looking for a source. Too specific, so the
reveal is pre-empted. Never paid off, which is the one thing the device must not do.

**Sources.** none crawled yet

## The score as data

An `audio` block for a 45 s short at 80 bpm (beat 750 ms), with a motif, a bridge across the
midpoint cut, a silence drop at the reveal and a list of diegetic events. Field names follow the
v2 and v4 blocks (`notes`, `heartbeat`, `drone`) and the additions named above (`motifs`, `sfx`,
`mute`, `bridge`, `rooms`, `shift`); `score.py` and `build_audio()` are where new fields are
implemented, one function per field.

```json
"audio": {
  "bpm": 80,
  "rooms": {
    "kitchen": {"hum_hz": 60, "air": 0.02, "traffic": 0.008, "rain": 0.0},
    "street": {"hum_hz": 0, "air": 0.03, "traffic": 0.03, "rain": 0.02}
  },
  "motifs": {
    "ada": {"timbre": "music_box", "notes": [[523.25, 1, 0.22], [659.25, 1, 0.2], [783.99, 2, 0.24], [659.25, 2, 0.18]]}
  },
  "notes": [
    {"at_ms": 0, "hz": 130.81, "gain": 0.16, "beats": 8},
    {"at_ms": 27000, "hz": 98.0, "gain": 0.22, "beats": 12}
  ],
  "drone": {"gain": 0.10, "from_ms": 10500, "swell_to_ms": 27000, "cut_ms": 27000},
  "events": [
    {"at_ms": 3000, "motif": "ada", "gain": 1.0, "why": "first full statement, Ada enters"},
    {"at_ms": 18000, "motif": "ada", "transform": {"transpose": -3, "speed": 0.75}, "why": "midpoint, the want turns"},
    {"at_ms": 26250, "until_ms": 28500, "sfx": "train_distant", "pan": 0.6, "gain": 0.3, "bridge": true, "why": "bridges the cut at 27000 from kitchen to street"},
    {"at_ms": 36000, "mute": true, "fade_ms": 80, "hold_ms": 1500, "keep": ["room"], "return": "smash", "why": "the reveal"},
    {"at_ms": 42750, "motif": "ada", "transform": {"drop_notes": [1, 3], "speed": 0.6}, "why": "the ending: the motif with two notes gone"},
    {"at_ms": 5250, "sfx": "kettle_click", "pan": -0.3, "gain": 0.5, "room": "kitchen"},
    {"at_ms": 12000, "sfx": "paper_set_down", "pan": 0.1, "gain": 0.4, "room": "kitchen"},
    {"at_ms": 19500, "sfx": "chair_scrape", "pan": -0.2, "gain": 0.45, "room": "kitchen"},
    {"at_ms": 27000, "shift": "street", "over_ms": 400},
    {"at_ms": 30750, "sfx": "car_pass", "pan_from": -1.0, "pan_to": 1.0, "gain": 0.35, "room": "street"},
    {"at_ms": 38250, "sfx": "breath_in", "pan": 0.0, "gain": 0.3, "dry": true}
  ],
  "vo": {"id": "ada-45", "duck_db": -8, "target_lufs_short": -17}
}
```

Rules the data must obey: every `at_ms` is on a beat or half beat (375 ms) unless it is tied to a
clip's measured frame; `bridge` events straddle a cut in `cuts[]`; `mute` events name what they
keep; every `motif` event after the first is transformed; every `foreshadows` target exists later;
every `sfx` kind is one `score.py` can synthesise (the list is printed by `score.py kinds`), so the
soundtrack stays original and royalty-free without a form.

## Loudness and delivery

- Target minus 16 LUFS integrated, true peak minus 1.5 dBTP (`scripts/finish.py`: two-pass EBU R128
  `loudnorm`, `I=-16:TP=-1.5:LRA=11`, measured values fed back in with `linear=true`, video stream
  copied, audio AAC 192 kbps at 48 kHz). The raw mix from the stitch sits near minus 22 LUFS, so the
  pass always runs; never pre-boost in the stitch.
- The LRA target of 11 LU tolerates a silence drop and a smash return without the normaliser
  squashing them; a piece with more dynamics than that will be gain-ridden by `loudnorm`, so keep
  the drop short (under 2 s) and the return on one frame.
- Platforms re-normalise (YouTube to about minus 14 LUFS, TikTok and Instagram louder, with their
  own limiters): mix for minus 16 and let them turn it up; a mix delivered at minus 10 is only
  turned down and loses its transients.
- Phones are mono or near-mono: keep every element that carries meaning (VO, the motif, the
  reveal's sound) within plus or minus 0.3 of centre, use wide pans only for air and passes, and
  check the mix summed to mono for cancellations (two sines a few hertz apart, as in the tinnitus
  ring, survive; a stereo-widened pad may not).
- VO sits at minus 18 to minus 16 LUFS short-term, the score ducked 6 to 9 dB under it; the FruitStories
  reels baseline is lip-synced voice with soft or no music, so when a voice is present the score is
  the smaller element.
- Deliver the `_final.mp4`; the previz copy with slates keeps the same audio so the two can be
  compared frame for frame.

