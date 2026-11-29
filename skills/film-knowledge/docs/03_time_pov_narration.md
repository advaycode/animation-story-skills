# 03. Time manipulation, point of view and narration

Ten ways to bend story time and ten ways to decide who is telling it. These are the devices that make the same twelve shots read as a different film: a flashback is only an order; an unreliable narrator is only a gap between what is said and what is shown. For a short they are cheap, because they cost no extra pictures, only a decision about the cut and the voice. Every entry says what the device is, why it works, which beats cannot be skipped, how it compresses onto the 0.75 s beat grid of the habits job, and what the GPU clips and the stitch are each asked for. Field names and stitch operations are in `15_scene_code_grammar.md`; this doc only names them.

## Time manipulation

### Reverse Chronology

**What it is.** The scenes are shown in reverse order: the end first, then what came before it, back to the beginning. Memento (2000) runs its colour scenes backward and its black-and-white scenes forward until they meet; Irréversible (2002) and Betrayal (Pinter, 1978) are the pure form. Within each scene time runs forward; only the order of scenes is reversed, so every scene ends where the previous one began.

**Why it works on an audience.** Effect is shown before cause, so each new scene is an explanation and the suspense is about the past, not the future. The audience knows how it ends and watches for why, which converts a thriller into a tragedy. It also makes every scene's first moment a recognition: this is where the last one started.

**Obligatory beats.**
1. The end, shown as an end: a death, a parting, a result (10%).
2. Scenes stepping back, each closing on the previous scene's first frame (70%).
3. A scene that reverses the moral reading of the end (10%).
4. The beginning, innocent, now unbearable (10%).

**Canonical examples.** Memento: the Polaroid that un-develops is the first image. Irréversible: the title says it. 5x2 (2004): a marriage from divorce to meeting. Eternal Sunshine of the Spotless Mind partly, as memories are erased newest first.

**In a 30-60 s short.** Four scenes backward, joined at the frame. At 45 s: 0 to 9 s, the end; 9 to 18 s, the scene before, ending on the end's first frame; 18 to 30 s, the scene before that; 30 to 39 s, the scene that changes the reading; 39 to 45 s, the beginning, a smile. The cuts that matter are the joins, which must be frame matches: the last frame of each scene is the first frame of the one already seen.

**In our pipeline.** Clips: each scene rendered with a long tail so its last frame can match the next scene's first; use the same still as end frame of scene N and start frame of scene N-1 (first-last-frame mode). Stitch: no transitions, frame-exact joins, a rewind sound cue or none, the grade warming as time goes back.

**Pairs well with / clashes with.** Pairs with Tragedy, Dramatic Irony, Match Cut, Full Circle, Color Arc (run backward). Clashes with Ticking Clock, Cliffhanger, Real-Time Narrative.

**Failure modes.** Scenes that do not join at the frame, so the order is only shuffled. An ending that is not worth explaining. A beginning that adds nothing to the end.

**Sources.** `wikipedia/4ef6bf468c4c42e5` (Reverse chronology, cc)

### Flashback

**What it is.** A jump to an earlier time inside a story told in the present, for context, motive or revelation, and then back. The oldest editing device after the cut (Griffith used it in 1908). Its grammar is the entry and exit: a trigger in the present (a look, an object, a sound), a marked transition, the past scene, and a return that shows the present changed by what was recalled.

**Why it works on an audience.** It answers a question the present has made the audience ask, at the moment they most want the answer, and it lets cause arrive after effect, which makes the cause land as a shock rather than a setup. Shared memory also binds the audience to the character who remembers.

**Obligatory beats.**
1. A present-tense question (why does she flinch at that sound?) (planted early).
2. The trigger (5%).
3. The transition in (2%).
4. The past scene, shorter than it would be if told in order (15 to 30%).
5. The transition out onto the present, which now reads differently (5%).

**Canonical examples.** Casablanca: the Paris flashback triggered by "As Time Goes By". Citizen Kane, told entirely in flashbacks from witnesses. Ratatouille (2007): the critic's bite. Once Upon a Time in the West (1968): the harmonica flashback, withheld until the duel.

**In a 30-60 s short.** One flashback, no more, and it must change the present. At 45 s: 0 to 12 s, the present with the question; 12 to 13.5 s, the trigger; 13.5 to 27 s, the past; 27 to 28.5 s, back; 28.5 to 45 s, the present, now readable. The cut that matters is the return at 27 s: cut to the same present frame you left, so the audience measures the change on the face.

**In our pipeline.** Clips: the trigger as a reaction, the past scene in a different light and with a younger or different character description in the prompt; return to the held present frame. Stitch: Dissolve / Crossfade or a focus pull in (the library's focusPull), a different grade for the past (warmer or desaturated, never a filter cliché), room tone changes, Rack Focus out.

**Pairs well with / clashes with.** Pairs with Ghost / Wound, Rack Focus, Color-Coded Timelines, Sound Bridge, Anagnorisis. Clashes with Real-Time Narrative and Found Footage.

**Failure modes.** A flashback that answers a question nobody asked. Entering and leaving on different present frames. A past that is the whole story, which means the present should have been cut.

**Sources.** `wikipedia/a794efdb49504208` (Flashback (narrative), cc); `web/4d90ad24f1d6218a` (How We Got Here - TV Tropes, ref); `web/3f12b9a284345954` (Match Cut - TV Tropes, ref); `web/4dd523271b965350` ("Rashomon"-Style - TV Tropes, ref); `web/cdf422aad743bb1b` (Unreliable Narrator - TV Tropes, ref)

### Flash-forward

**What it is.** A glimpse of the future inside a story told in the present: a shot or scene from later, shown early, that creates dread (we know the crash is coming) or curiosity (how do they get there?). Television's cold-open flash-forward (Breaking Bad's desert, Lost's season finales) is the common form; the prophecy and the dream are its older cousins.

**Why it works on an audience.** It plants a destination, so the ordinary present acquires a slope. Every scene is read against the glimpse, and the question shifts from what happens to how. Dread is the strongest form: the audience wants to warn the character and cannot.

**Obligatory beats.**
1. The glimpse, unexplained, often with one detail that will matter (5%).
2. The present, with the glimpse's details appearing one at a time (70%).
3. The moment the present reaches the glimpse (10%).
4. What the glimpse did not show (15%).

**Canonical examples.** Breaking Bad "Seven Thirty-Seven" through "ABQ": the pink teddy bear in the pool. Arrival (2016), where the flash-forwards are mistaken for flashbacks, which is the film. Don't Look Now (1973). Six Feet Under's finale as a cascade.

**In a 30-60 s short.** A one-second glimpse at the top and its arrival near the end. At 45 s: 0 to 1.5 s, the glimpse (a hand letting go, a glass falling); 1.5 to 36 s, the present, with the glimpse's objects entering one by one; 36 to 39 s, the glimpse reached, from a different angle; 39 to 45 s, what it did not show. The cut that matters is the arrival at 36 s, a Graphic Match to the glimpse.

**In our pipeline.** Clips: the glimpse clip rendered first and reused at the arrival from the same start frame with a second prompt that widens the action. Stitch: the glimpse desaturated or over-exposed to mark it, a Graphic Match at the arrival, a Sound Bridge of the glimpse's sound under the present at two points, Countdown in Objects as the glimpse's props appear.

**Pairs well with / clashes with.** Pairs with Hitchcock's Bomb Under the Table, Dramatic Irony, Graphic Match, Countdown in Objects, Cold Open. Clashes with Twist Ending that contradicts the glimpse, unless the contradiction is the twist (Arrival).

**Failure modes.** A glimpse that is a lie. A glimpse so complete it spoils rather than slopes. No detail planted, so the arrival is unmarked.

**Sources.** none crawled yet

### Time Loop

**What it is.** The same period repeats until the character changes: a day, an hour, a minute. Groundhog Day (1993) fixed the form; Edge of Tomorrow (2014), Happy Death Day (2017), Russian Doll (2019) and Palm Springs (2020) vary it. The loop is a moral machine: the only variable the character controls is themselves, so the plot is their learning curve, shown as changing responses to identical prompts.

**Why it works on an audience.** Repetition with variation is the deepest comic and musical structure, and the loop makes it literal: the audience learns the day as well as the character does, so every deviation is noticed and every mastery is shared. The exit condition, usually a change of heart rather than a solved puzzle, carries the theme.

**Obligatory beats.**
1. The day once, straight, with its anchor (the alarm, the song, the puddle) (15%).
2. The first repeat and disbelief (10%).
3. Exploitation: using the loop selfishly (20%).
4. Despair: the loop cannot be escaped by force (15%).
5. Mastery and kindness: the day perfected for others (25%).
6. The exit, marked by the anchor failing to repeat (15%).

**Canonical examples.** Groundhog Day: "I Got You Babe" at 6:00. Edge of Tomorrow: dying as the reset. Russian Doll: the bathroom mirror. Source Code (2011): eight minutes. Palm Springs: a loop shared by two.

**In a 30-60 s short.** Three passes of one moment, each a different response, and the anchor breaking. At 45 s: 0 to 9 s, the moment once; 9 to 18 s, again, the anchor identical, the response selfish; 18 to 27 s, again, despair; 27 to 39 s, again, kindness; 39 to 45 s, the anchor does something new. The cuts that matter are the resets, which must be the identical frame each time.

**In our pipeline.** Clips: one start frame rendered four times with four prompts (same seed for the anchor portion if possible, different actions after); the anchor as a plate or a locked clip reused. Stitch: identical first frames at each reset (reuse the file), the anchor sound identical each time and then different, a Stutter Edit on the resets if the piece is fast, the grade constant until the exit.

**Pairs well with / clashes with.** Pairs with Rebirth, Circular / Ouroboros, Mirror Interval, Stutter Edit, Mickey Mousing on the anchor. Clashes with Real-Time Narrative and Ellipsis.

**Failure modes.** Passes that differ in the anchor, which breaks the rule. An exit by puzzle rather than by change. Too many passes for the runtime: three is the minimum to read as a loop and the maximum a short can afford.

**Sources.** `web/a2a5ee0e55c98ecc` ("Groundhog Day" Loop - TV Tropes, ref); `wikipedia/3166e9c08c084a63` (Time loop, cc)

### Parallel Timelines

**What it is.** Two or more eras intercut so that each informs the other: a father's youth against a son's present, a crime and its investigation, a before and an after. Distinct from flashback by weight: both lines are stories with their own arcs, and the cutting between them is a rhythm rather than an excursion. The Godfather Part II (1974) is the model; Dunkirk (2017) runs three timelines at three speeds.

**Why it works on an audience.** Juxtaposition makes meaning the characters cannot see: a cut from a young man's hope to an old man's result is an argument without words. The alternation also gives two hooks and the chance to end one line on a question while the other answers.

**Obligatory beats.**
1. Both lines opened, each with a clear time marker (15%).
2. Alternation establishing the rhythm (25%).
3. A rhyme: the same action or object in both lines (10%).
4. Alternation tightening, cuts closer to the rhyme (30%).
5. The lines converge or comment on each other's end (20%).

**Canonical examples.** The Godfather Part II: Vito's rise, Michael's fall. Dunkirk: a week, a day, an hour. Godfather-style cutting in The Hours (2002). Cloud Atlas. Arrival. This Is Us as a serial.

**In a 30-60 s short.** Two lines, four alternations, one rhyme. At 60 s: 0 to 9 s, line A; 9 to 18 s, line B; 18 to 24 s, A; 24 to 30 s, B, the rhyme (the same gesture); 30 to 36 s, A; 36 to 42 s, B; 42 to 54 s, cuts of one pulse each; 54 to 60 s, the two frames side by side or the one that outlives the other. The cut that matters is the rhyme at 24 to 30 s.

**In our pipeline.** Clips: the same gesture rendered in two settings with two character descriptions; both lines in their own light. Stitch: Color-Coded Timelines, Cross-Cutting with shot lengths that shorten geometrically, a Graphic Match at the rhyme, a shared piece of music that is diegetic in one line and score in the other.

**Pairs well with / clashes with.** Pairs with Cross-Cutting / Parallel Editing, Color-Coded Timelines, Graphic Match, Clock Parallax, Hyperlink Cinema. Clashes with Bottle Episode and Real-Time Narrative.

**Failure modes.** One line much stronger than the other, so cuts away from it are resented. No rhyme, so the lines merely alternate. Time markers missing, so the audience cannot tell which is which.

**Sources.** none crawled yet

### Ellipsis

**What it is.** Time skipped in a single cut: a minute, a night, twenty years. The basic tool of film time; every cut that is not continuous is an ellipsis. The famous ones make the gap itself the statement: the bone becoming the satellite in 2001 (four million years in one match cut), the sweater in Jules and Jim, the clock in Up's married-life montage.

**Why it works on an audience.** The audience fills the gap with inference, which is faster and more vivid than being shown. A large gap also makes a claim: nothing in between mattered, or everything did and this is the result. The cut carries meaning in proportion to the time it skips.

**Obligatory beats.**
1. A state before (any length).
2. The cut, carried by a continuity of something (an object, a sound, a gesture, a position in frame).
3. A state after, with the time elapsed legible in the first second (age, season, light, wear).

**Canonical examples.** 2001: A Space Odyssey, bone to satellite. Citizen Kane's breakfast table: a marriage in a series of ellipses across one table. Lawrence of Arabia: the match blown out and the sunrise. Up's montage. Boyhood, where the ellipses are a year each and unmarked.

**In a 30-60 s short.** Ellipsis is how a short holds a life. The rule is one carrier per cut: the same object or position across the gap. At 45 s: 0 to 9 s, state one; 9 s, cut on the object; 9 to 18 s, years later, the object worn; 18 s, cut on the object; and so on, five states, with the carrier the same each time and the light changing. The cut that matters is whichever gap is largest; give it a Silence Drop.

**In our pipeline.** Clips: the same action rendered from stills that differ in age, season and wear, generated with a shared prompt and a changed modifier; the carrier object in each. Stitch: Match Cut on the carrier (same position in frame, PRINCIPLES 7), a hard cut not a dissolve, a time marker in the picture (light, weather, a plant) never a caption unless the piece's look has captions.

**Pairs well with / clashes with.** Pairs with Match Cut, Graphic Match, Montage, Rags to Riches, Coming of Age, Countdown in Objects. Clashes with Real-Time Narrative by definition.

**Failure modes.** A gap with no carrier, which reads as a mistake. The elapsed time illegible. Dissolves on every ellipsis, which is the lazy default.

**Sources.** `wikipedia/1866e938cc2fd956` (Ellipsis (narrative device), cc); `wikipedia/49adb84f3ad24b74` (Continuity editing, cc); `archive/f69728fefd6509a8` (Vladimir Propp and the structural analysis of folktales: an , ref)

### Bookending

**What it is.** Opening and closing on the same moment, place or image, so the ending is measured against the beginning. Weaker than Circular (no causation) and more specific than Full Circle (the same shot, not merely an echo). Often the frame of a frame narrative; also the "and that's how I got here" return to a cold open.

**Why it works on an audience.** Recognition is pleasure, and repetition makes change visible: the same shot with a different face in it is the clearest possible statement of what the story did. It also gives the audience a sense of completion that no new image can.

**Obligatory beats.**
1. The opening image, held long enough to be remembered (3 to 5%).
2. The story (85 to 90%).
3. The same image, with the change (5 to 10%).

**Canonical examples.** Raging Bull (1980): De Niro in the dressing room mirror. Saving Private Ryan: the cemetery. Lady Bird: the car. Sunset Boulevard: the pool. Fight Club's gun, in a way.

**In a 30-60 s short.** Nearly free, and it fixes the ending problem most shorts have. At 45 s: 0 to 3 s, the image; 3 to 40.5 s, the story; 40.5 to 45 s, the image again. The cut that matters is into the second bookend: cut from the story's loudest frame to the quiet repeat.

**In our pipeline.** Clips: the bookend rendered once with a long handle, reused; or two renders from the same start frame with the change prompted. Stitch: identical plate and camera for both ends, the change as the only difference (Echo Composition if something is removed), the first bookend's sound returning under the last.

**Pairs well with / clashes with.** Pairs with Full Circle, Echo Composition, Frame Narrative, In Medias Res, Story Circle. Clashes with Cliffhanger and Open Loop.

**Failure modes.** A repeat with no change, which is a loop with nothing in it. The opening not held long enough to be remembered. Explaining the repeat in voice-over.

**Sources.** none crawled yet

### Ticking Clock

**What it is.** A hard deadline, known to the audience, that compresses every decision: the bomb timer, the midnight curfew, the last train, the oxygen gauge. Hitchcock's bomb theory depends on it. The clock can be literal (a display), a process (a candle, a tide) or social (the wedding is at four).

**Why it works on an audience.** It converts time into stakes and makes waiting active; the audience counts along. Every delay costs visibly, and every scene inherits urgency without having to earn it, which is why thrillers reach for it and why it must be used sparingly, or everything is urgent and nothing is.

**Obligatory beats.**
1. The clock set, and the consequence of missing it stated (5%).
2. Progress against the clock (40%).
3. A delay that costs real time (15%).
4. A check of the clock at the point of greatest doubt (5%).
5. The deadline met or missed, with a margin shown (10%).

**Canonical examples.** High Noon: clocks in nearly every scene, the train at noon. Speed. 24. Uncut Gems: the game. Dunkirk: the hour timeline. Apollo 13 (1995): the CO2 scrubber.

**In a 30-60 s short.** The clock is the structure; cut back to it at fixed pulses. At 45 s: 0 to 3 s, the clock set; 3 to 42 s, the task with the clock inserted at 12, 24 and 36 s and a delay at 24 s; 42 to 45 s, the deadline. The cut that matters is the clock insert after the delay, when it has jumped.

**In our pipeline.** Clips: the task actions; never the model's clock face (digits drift). Stitch: the clock as a plate or an object (Countdown in Objects) with the stitch writing the time; inserts at fixed frames; a pulse in the score that quickens; a Silence Drop in the last second.

**Pairs well with / clashes with.** Pairs with Real-Time Narrative, Countdown in Objects, Cross-Cutting, Hitchcock's Bomb Under the Table, Dude with a Problem. Clashes with Slow Burn, Kishōtenketsu, Mosaic.

**Failure modes.** A clock the audience does not know. Time that runs at the convenience of the plot (the last ten seconds take a minute). A deadline with no stated consequence.

**Sources.** `youtube/38fcd9d9ae9d9e01` (I tried Nelson’s 9 Steps for Story Writing (and it's brillia, ref); `youtube/d6db5e218580e46f` (Why Mass Effect Should Be the Next Game of Thrones, ref)

### Slow Burn

**What it is.** Tension that grows over long stretches without release: no jump scares, no set pieces, only accumulation. The Shining's hotel, The Witch (2015), Hereditary (2018) in its first hour, Zodiac, No Country for Old Men. The engine is withholding: the audience is given signs and denied payoff until the signs are unbearable.

**Why it works on an audience.** Anticipation is stronger than event. Each unreleased moment adds to a pressure the audience carries into the next, and the eventual release is proportionate to the wait. It also makes small things (a door, a sound, a look) enormous, because they are all there is.

**Obligatory beats.**
1. A normal that is slightly wrong (20%).
2. Signs, each one unanswered (40%).
3. A false release that releases nothing (10%).
4. The sign that cannot be ignored (10%).
5. The release, short and total (10%).
6. Silence (10%).

**Canonical examples.** The Shining. The Witch. No Country for Old Men: the coin toss scene. Under the Skin (2013). Blue Velvet's first act. Prisoners (2013).

**In a 30-60 s short.** Hard, because the short wants a hook; the trick is a hook that is a sign, not an event. At 60 s: 0 to 6 s, a normal with one wrong detail; 6 to 36 s, four signs, each held a beat longer than comfortable; 36 to 42 s, a false release; 42 to 51 s, the sign that cannot be ignored; 51 to 57 s, the release; 57 to 60 s, silence. The cut that matters is the one that does not come: hold the fourth sign past where the audience expects a cut.

**In our pipeline.** Clips: near-still people, small motions (a curtain, breath, a hand on a surface); the release as the only high-motion clip. Stitch: Slow Creep on every sign, shot lengths that grow not shrink, a drone in the score rising by a semitone per sign, no Silence Drop until the end, a locked-off final frame.

**Pairs well with / clashes with.** Pairs with Slow Creep, Sonic Foreshadowing, Monster in the House, Kishōtenketsu, Negative Space. Clashes with Fichtean Curve, Ticking Clock, Stutter Edit.

**Failure modes.** Slow with no signs, which is boring. A release that is small. Cutting at the expected moment, which lets the pressure out.

**Sources.** none crawled yet

### Time Dilation

**What it is.** Emotional moments stretched and routine compressed, so that screen time follows felt time rather than clock time. The slow motion of a fall, the overcranked instant before a crash, the long held look, against the montage that disposes of a week. Not a single device but a principle that governs how the others are mixed.

**Why it works on an audience.** Felt time is how people actually remember, so following it reads as true. Stretching a moment lets the audience see what the character sees, in the detail that shock produces; compressing routine says what the story thinks of routine.

**Obligatory beats.**
1. Routine compressed, so the norm is established (any length, fast).
2. The moment, stretched: entry into slow time marked by sound or motion.
3. Detail inside the moment (what the eye lands on).
4. Exit, usually abrupt, back to clock time.

**Canonical examples.** Inception's van falling. The Matrix's bullet time as the extreme. Raging Bull's fights. Dunkirk's three speeds. The Tree of Life. Most music videos use it as grammar.

**In a 30-60 s short.** Spend 60 percent of the runtime on 3 seconds of story time. At 45 s: 0 to 9 s, a day in nine cuts of one pulse; 9 to 36 s, one moment (a glass slipping, a word landing) at a tenth of speed, with three details; 36 to 45 s, the aftermath at normal speed. The cut that matters is the entry into slow time at 9 s, a Speed Ramp with the sound dropping to a drone.

**In our pipeline.** Clips: the stretched moment rendered at the model's native rate and retimed in the stitch with optical-flow interpolation (the habits job's minterpolate path brings 16 to 24 fps; 4x slow is the practical ceiling before artefacts); details as separate close clips. Stitch: Speed Ramp in and out, Muffled POV Audio inside the moment, a Rack Focus to each detail, the compressed routine as one-pulse cuts with a Stutter Edit feel.

**Pairs well with / clashes with.** Pairs with Speed Ramp, Slow Motion / Overcranking, Montage, Muffled POV Audio, Coming of Age, Clock Parallax. Clashes with Real-Time Narrative and Found Footage.

**Failure modes.** Slow motion on things that are not moments. Interpolation artefacts (warped hands) from too high a factor. Routine shown at normal speed, so the stretch has no contrast.

**Sources.** none crawled yet

## Point of view and narration

### Unreliable Narrator

**What it is.** A storyteller whose account the audience eventually cannot trust: they lie (The Usual Suspects), misremember (Memento), are deluded (Fight Club, A Beautiful Mind), are naive (Forrest Gump, mildly), or are protecting themselves (Gone Girl's diary). Wayne Booth's term (1961). On screen the device lives in the gap between the voice and the picture: what is said and what is shown stop agreeing, and the audience has to decide which to believe.

**Why it works on an audience.** Trust betrayed is a strong feeling, and the betrayal rewrites everything before it, which makes the whole piece worth a second look. Done fairly, it also flatters: the clues were there, and the audience half-saw them.

**Obligatory beats.**
1. The voice established as the audience's guide (10%).
2. Small disagreements between voice and picture, deniable (30%).
3. A detail the picture shows that the voice omits (15%).
4. The disagreement that cannot be denied (15%).
5. Re-reading: an earlier moment shown again, or recalled, with the truth visible (20%).
6. The voice continuing, now heard differently (10%).

**Canonical examples.** The Usual Suspects: the bulletin board. Fight Club: Tyler. Rashomon: four of them. Gone Girl: the diary entries against the second half. Shutter Island (2010). Atonement (2007): the ending as a confession about the story.

**In a 30-60 s short.** Voice over pictures that drift from it, then one picture that contradicts. At 45 s: 0 to 6 s, the voice and a picture that fits; 6 to 24 s, three pictures that fit less each time; 24 to 33 s, a picture that shows what the voice leaves out; 33 to 42 s, an earlier picture again, now readable; 42 to 45 s, the voice saying the same kind of thing, over black. The cut that matters is at 24 s.

**In our pipeline.** Clips: the actions the voice describes, rendered slightly wrong (a different hand, a second person in the background); the contradicting clip. Stitch: Kokoro voice with a warm, confident read; pictures timed to the cue sheet but each landing a half-beat late so the drift is felt (PRINCIPLES 2 inverted on purpose); the re-shown picture reused as a file with a different crop (Obstructed Frame lifted).

**Pairs well with / clashes with.** Pairs with The Con, Rashomon Structure, Epistolary, Frame Narrative, Twist Ending, Obstructed Frame. Clashes with Omniscient Narrator and with Found Footage, whose camera cannot lie about what it saw.

**Failure modes.** Clues absent, so the reveal is a cheat. The voice contradicted by a caption rather than a picture. A narrator unreliable about trivia and reliable about the plot, which is the reverse of useful.

**Sources.** `web/cdf422aad743bb1b` (Unreliable Narrator - TV Tropes, ref); `wikipedia/4f9b76dc242d4b53` (Unreliable narrator, cc); `web/4dd523271b965350` ("Rashomon"-Style - TV Tropes, ref); `wikipedia/7450fb21ad839003` (Plot twist, cc)

### Second-Person Narration

**What it is.** The story addresses "you": the narration puts the audience in the character's place (you wake, you open the door), or addresses a character as you, or addresses the viewer directly as a participant. Rare in film outside advertising and instructional forms, common in short-form (the "POV:" caption format is second person), in interactive fiction, and in song.

**Why it works on an audience.** Being addressed is hard to ignore; "you" recruits. It also flattens the distance between viewer and character, so the viewer is complicit in what the character does, which is powerful for guilt, desire and instruction. On a phone, where the viewer is alone with the frame, it reads as intimacy.

**Obligatory beats.**
1. The address established in the first line (5%).
2. Actions in second person matched by POV or near-POV pictures (60%).
3. A choice attributed to you (15%).
4. A consequence you did not choose (15%).
5. The address dropped or turned (5%).

**Canonical examples.** Bright Lights, Big City (novel 1984, film 1988) as the famous prose case. Fight Club's narration slips into it. Many advertisements and public-service films. The "POV: you are..." reel format. Choose Your Own Adventure books and Bandersnatch.

**In a 30-60 s short.** The native voice of the POV reel. At 45 s: 0 to 3 s, "you" and a POV frame; 3 to 27 s, actions in second person, hands in frame; 27 to 33 s, the choice; 33 to 42 s, the consequence; 42 to 45 s, a mirror or a face looking back. The cut that matters is at 42 s: the first shot that is not POV.

**In our pipeline.** Clips: POV frames with hands entering from the bottom edge, the model asked for hand actions only; the final face. Stitch: POV Shot plates throughout with a slight handheld sway, a mirror reveal or a Reaction Shot as the turn, the voice in Kokoro addressed close and low, on-screen "you" only if the look has captions.

**Pairs well with / clashes with.** Pairs with POV Shot, Breaking the Fourth Wall, Choose-Your-Path, Dramatic Irony, Screenlife. Clashes with Omniscient Narrator and Chorus.

**Failure modes.** Pictures in third person under second-person voice, which breaks the recruitment. Instructions rather than story. A "you" who never chooses anything.

**Sources.** none crawled yet

### Omniscient Narrator

**What it is.** A narrator who knows everything: every character's thoughts, the past, the future, the outcome. In fiction the Victorian default; on screen the voice of God (Barry Lyndon, The Royal Tenenbaums, Amélie, Arrested Development, Jane the Virgin). The omniscient narrator can tell the audience what the characters cannot know, and can tell them the ending, which makes the device a tool for irony and fate rather than suspense.

**Why it works on an audience.** Authority is restful; the audience can stop guessing and start watching. Irony becomes available for free: the narrator says one thing in a dry voice while the picture shows a person about to learn it. Foretelling (he would be dead within the year) turns every following scene into dramatic irony.

**Obligatory beats.**
1. The voice established, with a fact only it could know (5%).
2. Narration that compresses time and enters minds (40%).
3. A foretelling or a judgement (10%).
4. The picture doing something the voice did not predict, or confirming it exactly (30%).
5. The last word (15%).

**Canonical examples.** Barry Lyndon: the narrator announces deaths before they happen. The Royal Tenenbaums. Amélie (2001). Little Children (2006). Stranger than Fiction (2006), where the character hears it. Arrested Development, The Big Short.

**In a 30-60 s short.** The voice can carry a whole life in 45 s, and a short that needs much exposition should use it. At 45 s: 0 to 3 s, the voice over the first image with a fact; 3 to 30 s, compressed life, three or four ellipses narrated; 30 to 36 s, a foretelling; 36 to 42 s, the foretold thing, or its reversal; 42 to 45 s, the last line. The cut that matters is the one after the foretelling, where the picture confirms or refuses it.

**In our pipeline.** Clips: the people doing what the voice says, from above or from across a room (the narrator's distance); High Angle plates. Stitch: Kokoro voice dry and even with the picture timed exactly to cues (PRINCIPLES 2), High Angle or Bird's Eye for the narrator's view, ellipses as Match Cuts, the music under the voice and never over it.

**Pairs well with / clashes with.** Pairs with Dramatic Irony, Ellipsis, Picaresque, High Angle, Epilogue Montage, Contrapuntal Music. Clashes with Unreliable Narrator, Found Footage, Limited Third Person, Cliffhanger.

**Failure modes.** A narrator who only describes what is on screen. A voice that knows everything and says nothing interesting. Foretelling that spoils without irony.

**Sources.** none crawled yet

### Breaking the Fourth Wall

**What it is.** A character acknowledges the audience: looks at the camera, speaks to it, comments on the story they are in. The term is from theatre (the invisible wall at the front of the stage). From Groucho Marx through Ferris Bueller, House of Cards, Deadpool, Fleabag (2016 to 2019), where the looks become a relationship and, in the last episode, a goodbye.

**Why it works on an audience.** It creates a private channel: the character and the audience share something the other characters do not. Comedy gets a wink; drama gets complicity, and the withdrawal of the look (Fleabag's priest noticing it) can be devastating because the relationship was real to the viewer.

**Obligatory beats.**
1. The first look or line, early, so the rule is known (5%).
2. Looks as commentary on scenes (40%).
3. A look that confides something the character tells no one else (15%).
4. The look noticed, denied or refused (20%).
5. The last look (20%).

**Canonical examples.** Fleabag: the glance, then the priest asks where she went. Ferris Bueller's Day Off (1986). Annie Hall (1977): the cinema queue. Funny Games (1997): the villain's wink as menace. Deadpool. House of Cards.

**In a 30-60 s short.** One rule, three looks, one withdrawal. At 45 s: 0 to 3 s, a look to camera in the first shot; 3 to 27 s, two more, each after something said to another character; 27 to 36 s, a look that confides; 36 to 42 s, a look refused or interrupted; 42 to 45 s, the last. The cut that matters is at 36 s: the character about to look and not looking.

**In our pipeline.** Clips: the face turning to lens and holding; the i2v start frame can include eye contact with the camera, and the prompt asks for a glance away and back. Stitch: eye-level, slightly long lens plates for the looks (the same framing each time, PRINCIPLES 8 home base), everything else off that axis; room tone dropped during the look as a channel sound.

**Pairs well with / clashes with.** Pairs with Second-Person Narration, Dramatic Irony, Comedy of Errors, Reaction Shot, Eye Level. Clashes with Found Footage (the camera is already a character), Omniscient Narrator, Limited Third Person.

**Failure modes.** Looks with no information in them. Breaking the wall once as a gag in a piece that otherwise has no rule. Explaining the plot to camera instead of confiding.

**Sources.** `web/fbb59a8855427e45` (Breaking the Fourth Wall - TV Tropes, ref); `wikipedia/6ee9fbe61e097d8b` (Fourth wall, cc)

### Dramatic Irony

**What it is.** The audience knows something a character does not. The oldest engine of suspense and comedy: Oedipus hunts the killer who is himself; Juliet is not dead; the audience sees the bomb under the table. It is a condition the other devices produce (flash-forward, omniscient narrator, howcatchem, crosscutting) and the thing Hitchcock meant by suspense as opposed to surprise.

**Why it works on an audience.** Knowledge the character lacks turns the viewer into a participant with a stake: they want to warn, to laugh, to look away. Every ordinary line the character speaks is now doubled. Hitchcock's figure: a bomb that goes off unannounced gives fifteen seconds of surprise; a bomb the audience knows about gives fifteen minutes of suspense.

**Obligatory beats.**
1. The audience given the knowledge, plainly (5 to 10%).
2. The character acting in ignorance, with lines that mean more than they know (50%).
3. Near misses: the knowledge almost reaching them (20%).
4. The knowledge arrives, or does not and the consequence does (15%).
5. The reaction (5%).

**Canonical examples.** Oedipus Rex. Romeo and Juliet's tomb. Sabotage (1936): the boy with the film cans. Psycho (1960): the audience knows the shower's occupant is doomed by what they saw of the house. Columbo. The Truman Show (1998): the whole premise.

**In a 30-60 s short.** Give it away in the first 3 s. At 45 s: 0 to 3 s, the thing the character does not know, shown plainly; 3 to 30 s, the character going about things, two lines that double; 30 to 36 s, a near miss; 36 to 42 s, arrival; 42 to 45 s, the face. The cut that matters is the near miss, cut away just before the knowledge would reach them.

**In our pipeline.** Clips: the character's ordinary actions; the known thing as a separate clip or an insert, often in the same frame behind them (Foreground Layering with the threat in the back of frame). Stitch: Cross-Cutting between the known thing and the ignorant character, the known thing's sound as Sonic Foreshadowing under the ordinary scene, a Slow Creep on the near miss, a Reaction Shot held.

**Pairs well with / clashes with.** Pairs with Hitchcock's Bomb Under the Table, Howcatchem, Omniscient Narrator, Flash-forward, Cross-Cutting, Sonic Foreshadowing. Clashes with Twist Ending and Unreliable Narrator, which depend on the audience not knowing.

**Failure modes.** Knowledge the audience is given too late to use. Characters who are stupid rather than ignorant. Lines that wink at the irony instead of meaning something straight.

**Sources.** `web/ac6791ea1631f1e1` (Dramatic Irony - TV Tropes, ref); `wikipedia/5a2df4a6271a5ac7` (Irony, cc)

### Limited Third Person

**What it is.** The story is locked to one character's knowledge: the camera is not in their eyes (that would be POV) but it never knows more than they do, never leaves them, never shows a scene they are absent from. Son of Saul (2015), Rosemary's Baby (1968), the Dardennes' films, Victoria, Uncut Gems in effect. The default of most literary fiction; on screen it is a discipline, not a default, because cutting away is so easy.

**Why it works on an audience.** Shared ignorance is shared danger. The audience learns at the character's pace, which makes every doorway unknown and every arrival a surprise to both, and the long attachment to one body produces identification stronger than any amount of sympathetic writing.

**Obligatory beats.**
1. The character in the first shot and in every shot after (100%).
2. Information arriving only through what they see, hear or are told (throughout).
3. A moment where the audience wants the camera to leave and it does not (near the midpoint).
4. The thing they did not know arriving in frame (climax).

**Canonical examples.** Son of Saul: shallow focus, a camera on his shoulder for the whole film. Rosemary's Baby: the audience sees only what Rosemary sees, so the ambiguity holds. Elephant (2003) per segment. Victoria. Mother (2009).

**In a 30-60 s short.** The rule is cheap to keep and most shorts break it by accident with a cutaway. At 45 s: 0 to 45 s, one character in every frame; the one piece of knowledge arrives at 36 s in the back of frame. The cut that matters is the one that is refused: when something happens off frame at 27 s, the camera stays on the character listening.

**In our pipeline.** Clips: one figure in every clip, the world behind them soft; shallow depth in the prompt; the off-frame event as sound only. Stitch: Over-the-Shoulder and Dirty Single plates, Shallow Focus, Foreground Layering with the character always nearest, off-frame sound mixed louder than on-frame to mark what they cannot see, no insert that they are not looking at.

**Pairs well with / clashes with.** Pairs with Shallow Focus, Over-the-Shoulder, Monster in the House, Survival, Real-Time Narrative, Sonic Foreshadowing. Clashes with Omniscient Narrator, Hyperlink Cinema, Cross-Cutting, Dramatic Irony.

**Failure modes.** A single cutaway to something the character cannot see, which spends the whole discipline. Knowledge arriving by caption. A character who is never in doubt, so the limit costs nothing.

**Sources.** none crawled yet

### Multiple Narrators

**What it is.** Alternating narrators, each with a voice, telling parts of the same story or different stories that make one, often contradicting each other. Faulkner's As I Lay Dying is the model; on screen, Big Fish's two tellers, The Affair, Rashomon as the conflicting form, Gone Girl's two halves, the oral-history documentary, and the comment-section form of story reels where several people recount one event.

**Why it works on an audience.** Each voice colours the same facts differently, so character is revealed by how people tell rather than what they do. Handovers create rhythm, and contradiction creates a mystery with no detective, which the audience solves by weighing voices.

**Obligatory beats.**
1. Narrator one and their voice, clearly marked (10%).
2. Narrator two, marked differently, on an overlapping event (10%).
3. Alternation with the overlap growing (40%).
4. A fact they disagree about, flagged (15%).
5. A third voice or the picture settling it, or refusing to (15%).
6. The last voice (10%).

**Canonical examples.** Rashomon. Big Fish (2003). Gone Girl. The Affair (2014 to 2019). Vantage Point (2008). Documentary form: The Thin Blue Line (1988).

**In a 30-60 s short.** Two voices, one event, one disagreement. At 45 s: 0 to 6 s, voice A, marked by a colour or a frame; 6 to 12 s, voice B; 12 to 30 s, alternating in 3 s pieces over the same pictures; 30 to 36 s, the fact they disagree on, the picture showing one version; 36 to 42 s, the other; 42 to 45 s, the picture alone. The cut that matters is the handover at 30 s.

**In our pipeline.** Clips: the event once, from two sides (two start frames of one scene), plus each narrator's face if shown. Stitch: two Kokoro voices with different pitch and pace, a marker per narrator (grade, frame edge, side of frame), the same shot plan under each, a Split Screen at the disagreement if the look allows, the picture-alone ending with no voice.

**Pairs well with / clashes with.** Pairs with Rashomon Structure, Unreliable Narrator, Color-Coded Timelines, Split Screen, Shot / Reverse Shot. Clashes with Limited Third Person and Omniscient Narrator.

**Failure modes.** Voices that sound alike. Narrators who agree, which wastes the form. More than three voices in a short.

**Sources.** none crawled yet

### Posthumous Narrator

**What it is.** The story is told by someone already dead: Joe Gillis face down in the pool at the start of Sunset Boulevard (1950), Lester Burnham in American Beauty (1999), Susie in The Lovely Bones, Desperate Housewives' Mary Alice, the ghosts of A Ghost Story in a different register. The device tells the audience the ending (this narrator dies) and asks them to watch for how and what it meant.

**Why it works on an audience.** It is dramatic irony about the narrator's own fate, with an elegiac tone built in: the dead speak with a calm the living cannot, and every ordinary moment is seen as the last of its kind. It also licenses omniscience and judgment without arrogance.

**Obligatory beats.**
1. The death declared or shown in the first minute (5%).
2. The story told from before it, with the voice's calm against the character's agitation (70%).
3. The moment the character does not know is the last (10%).
4. The death arrived at, often from the opening's angle (10%).
5. What the dead can see that the living cannot (5%).

**Canonical examples.** Sunset Boulevard. American Beauty: "in less than a year I'll be dead". Double Indemnity (1944) nearly (dictating while bleeding). The Lovely Bones (2009). Our Town's third act on stage.

**In a 30-60 s short.** Declare the death in the first line and spend the piece on a day. At 45 s: 0 to 3 s, the body or the empty chair, the voice calm; 3 to 36 s, an ordinary day, three or four actions; 36 to 42 s, the last ordinary thing; 42 to 45 s, the opening image again. The cut that matters is at 36 s, where the voice names the moment as the last.

**In our pipeline.** Clips: ordinary actions, unhurried; the opening image as a plate or a still. Stitch: Bookending with the opening frame, Kokoro voice slow and low with long gaps, a warm grade for the day and a cool one for the two ends, no music until the return, a Ghost Focus style hold on the empty place at the end.

**Pairs well with / clashes with.** Pairs with Bookending, Dramatic Irony, Omniscient Narrator, Ghost Focus, Epilogue Montage, Coming of Age. Clashes with Cliffhanger, Twist Ending about the death, Found Footage.

**Failure modes.** A narrator who is dead but not interesting about it. The death as a twist, which spends the elegy. A voice that sounds alive.

**Sources.** none crawled yet

### Object Narrator

**What it is.** The story told by a non-human thing: a coin passing hand to hand (the eighteenth-century "it-narrative"), a house across decades, a car, a violin (The Red Violin, 1998), a bullet, a dog (The Art of Racing in the Rain), the island in Castaway on the Moon. The object cannot act, so it witnesses, and its passage through hands is the structure: an anthology joined by one thing.

**Why it works on an audience.** A witness with no stake is trusted, and an object outliving people makes time visible. The handovers between owners are ellipses with a built-in carrier, and the object's limits (it cannot see around corners, it is in a drawer for a decade) are a source of both comedy and grief.

**Obligatory beats.**
1. The object introduced in its first hands, the voice established (10%).
2. Handover one, by sale, gift, theft or loss (10%).
3. A second life with a second owner, the object altered (25%).
4. A long darkness: a drawer, a wreck, a shelf (10%).
5. A third owner and the object's meaning changed (25%).
6. Where it is now, and who is telling (20%).

**Canonical examples.** The Red Violin. Twenty Bucks (1993). The Yellow Rolls-Royce (1964). Toy Story (1995) in spirit. The LEGO Movie's reveal. Many Pixar shorts (Lava, Bao) use the object's or food's view. Winter's Bone's gun as silent witness.

**In a 30-60 s short.** Three hands, one object, one darkness. At 45 s: 0 to 6 s, the object and first hands; 6 to 15 s, handover and second owner; 15 to 21 s, the drawer; 21 to 36 s, third owner; 36 to 45 s, now. The cuts that matter are the handovers: the object held in the same position in frame across the cut (Match Cut).

**In our pipeline.** Clips: hands with the object, three sets of hands and sleeves prompted differently; the object as a consistent start-frame element (an i2v start frame with the object in the same place). Stitch: Match Cuts on the object, Insert Shots of the object alone to mark the darkness, a grade per owner, the voice in Kokoro with a texture (a slight reverb for a room, dry for a pocket).

**Pairs well with / clashes with.** Pairs with Anthology, Ellipsis, Match Cut, Insert Shot, Palimpsest Plot, The Witness Lens. Clashes with Limited Third Person (a person) and Real-Time Narrative.

**Failure modes.** An object that knows things it could not see. Owners with no life beyond the object. The object as a mascot that comments without witnessing.

**Sources.** none crawled yet

### Chorus

**What it is.** A group voice commenting on the action, from Greek tragedy: the citizens of Thebes who sing what the audience fears, warn, mourn and are ignored. On screen: the Greek chorus of the Muses in Hercules (1997), Little Shop of Horrors' street trio, Do the Right Thing's corner men, the gossiping neighbours of Edward Scissorhands, the Twitter or comment-section cutaways of modern comedy, the title cards of Dogville.

**Why it works on an audience.** The chorus says what the audience is thinking, which is a relief, and it says it in a voice that is both inside the world and above it. It also provides rhythm: a return to the chorus is a return to a known place and a known register, which lets the main action change tone without losing the viewer.

**Obligatory beats.**
1. The chorus established as a place and a voice (5%).
2. Returns at fixed intervals, commenting (throughout, 20% total).
3. A warning the protagonist ignores (10%).
4. The chorus silenced or wrong once (10%).
5. The last comment, which is a judgment or a lament (5%).

**Canonical examples.** Antigone and the Oresteia. Hercules' Muses. Little Shop of Horrors (1986). Do the Right Thing (1989). Dogville (2003). Mighty Aphrodite (1995) literally. Reality-TV talking heads as a degraded form.

**In a 30-60 s short.** Three returns to one place with two or three figures who say one line each. At 45 s: 0 to 3 s, the chorus; 3 to 15 s, action; 15 to 18 s, chorus, a warning; 18 to 33 s, action; 33 to 36 s, chorus, silent; 36 to 42 s, action; 42 to 45 s, chorus, the judgment. The cut that matters is the silent return at 33 s.

**In our pipeline.** Clips: two or three figures in one frame reacting (looking at each other, shaking heads); the main action separately. Stitch: the chorus plate fixed in composition and size for every return (PRINCIPLES 8 home base), the main action in a different look, Kokoro voices overlapped slightly for a group feel, the silent return with room tone only.

**Pairs well with / clashes with.** Pairs with Omniscient Narrator, Dramatic Irony, Anthology, Two-Shot, Center Framing. Clashes with Limited Third Person, Found Footage, Second-Person Narration.

**Failure modes.** A chorus that advances the plot. Returns at irregular intervals, which lose the rhythm. Comments that explain rather than feel.

**Sources.** `wikipedia/b13d92c4aa7ed67f` (Greek chorus, cc); `archive/ed13f2e24d293044` (Freytag's Technique of the drama : an exposition of dramatic, ref); `archive/da9fd9d77186a765` (Freytag's Technique of the drama, an exposition of dramatic , ref); `archive/41281c6104ea14a9` (Freytag's Technique of the drama : an exposition of dramatic, ref); `archive/399bb3b615bcd7a8` (Dramatic technique, ref)

## Combining time and POV

Eight pairings that are strong for 30 to 60 s pieces because each half supplies what the other lacks. One line each on why, and the cut that makes it work.

1. **Flash-forward + Limited Third Person.** The audience sees one second of the future that the character never will; the discipline of staying with them makes the glimpse unbearable. The cut: the glimpse at 0 s, then never leave the character.
2. **Reverse Chronology + Posthumous Narrator.** The dead tell it backward, so the piece moves from the body to the smile; the voice's calm makes the innocence at the end land as grief. The cut: frame-exact joins between scenes.
3. **Time Loop + Breaking the Fourth Wall.** Only the looper and the audience know it is repeating; the glance to camera at each reset is the channel. The cut: the reset frame identical, the glance one beat later each time.
4. **Ellipsis + Object Narrator.** The object carries every gap; years pass in a Match Cut on the thing in the same hands-position. The cut: the object does not move in frame while everything around it changes.
5. **Parallel Timelines + Multiple Narrators.** Each era has its own voice, and the rhyme between them is a line both say. The cut: the shared line spoken across the cut (a J-Cut).
6. **Real-Time Narrative + Second-Person Narration.** "You have four minutes" in POV; the clock is yours. The cut: none that skips; Cutting on Action only, and the first non-POV shot is the ending.
7. **Slow Burn + Dramatic Irony.** The audience is shown the thing in the first 3 s and then made to wait with a character who does not know; the longest holds in the library. The cut: the one refused when the character almost turns around.
8. **Bookending + Unreliable Narrator.** The same opening image at the end, with the voice saying the same sentence, now heard as a lie because of what the pictures showed in between. The cut: into the second bookend from the picture that contradicted the voice.
