# 18. the author's original visual techniques, worked out for the stitch

The ten visual devices he invented (2026-11-27). They have no canonical examples and no sources
because they are new; what they have here is a precise definition, the rules that make each one
read, the exact stitch operation that executes it on this pipeline, a worked shot example, and
the ways each can fail. They are ours: use them freely, never attribute them to anyone else, and
name them in `device` when a shot uses one so the choice is reviewable.

Shared mechanics: every one of these is a stitch operation on clips the model rendered static
(doc 14 section 5), driven by a per-shot or per-film field in `film.json` (doc 15 section 2), so it
is exact to the frame and reproducible from the JSON. None of them is ever asked of the model.

### The Breath Frame (original)

**What it is.** The frame expands and contracts with a character's breathing: a slow push-pull
micro-zoom whose period is the character's breath, so the audience's own breathing entrains to it.
Zoom amplitude 1.0 to 1.015 (never above 1.02, where it reads as a pump), period 4 to 5 s for calm,
shortening to 2.5 s for panic, with a sinusoidal ease so there is no stop at either end.

**Rules of the device.** It only works if the character is actually breathing in the clip (ask the
model for "breathing slowly, chest rising" and judge it on the sheet) and the zoom's phase matches
the chest: in on the inhale, out on the exhale. Hold it for at least three cycles before any cut
or it is noise. Panic is written as a change of period across the shot, not as a bigger amplitude.

**Stitch.** `breath: {period_s: 4.5, to_period_s: 2.6, amp: 0.012, phase_frame: 7}` on the shot;
the stitch multiplies `push.zoom` by `1 + amp * sin(2 pi t / period(t))` with `period` interpolated
across the shot. Overscan 2%. Sound: the breath itself at minus 24 dB, same phase; optionally the
heartbeat event locked to the same clock.

**Worked example.** A 6 s medium close-up, "the person sits on the edge of the bed in the dark,
breathing, hands on knees, static camera". Beats 0 to 8 at 4.5 s period; the phone on the bed
lights up at frame 96; the period slides to 2.6 s over the remaining frames without a cut. The
audience notices their own breathing before they notice the zoom.

**Pairs well with / clashes with.** Slow Creep, Silence Drop, Choker, Tinnitus Ring. Clashes with
handheld noise (two rhythms) and with any cut shorter than three breaths.

**Failure modes.** Amplitude over 1.02 (pumping); phase against the chest (seasick); a cut that
resets the phase; applying it to a wide shot where no chest is visible to carry it.

### Debt Lighting (original)

**What it is.** The character's key light dims a little in every scene in which they lie, so by the
climax they are in shadow and the audience only then realises they have been watching the light
go. Step size 3 to 5% per lie; after six lies the face is at 70 to 80% of its opening level, which
is the threshold where a viewer notices without being told.

**Rules of the device.** The steps are tied to lies on the page, listed in the JSON, never to mood.
Nothing else in the frame dims (the room stays lit; only the key on that face), so the audience
reads it as the person, not the place. The first and last shots of the character are composed the
same so the comparison is available. Truth can repay the debt: one step back up per confession,
which gives the device an ending.

**Stitch.** `debt: {character: "A", step: 0.04, lies: ["S3", "S5", "S8", "S11"], repay: ["S14"]}`
at film level; the stitch computes a per-shot `key_gain` for that character and applies it through
a face matte (GrabCut polygon as in `author4.py`) feathered 24 px, as a multiply on luminance only
so colour does not shift. The still prompts for that character carry no light words that would
fight it.

**Worked example.** A 45 s two-hander about a borrowed car. Four lies, one confession at 39 s. The
liar's face goes 100, 96, 92, 88, 84% and comes back to 88% on the confession; the listener's light
never moves. On the sheet the first and last stills of the liar sit side by side.

**Pairs well with / clashes with.** Fracture Grade (one or the other, not both on the same
character), Unreliable Narrator, Mirror Antagonist, Low-Key lighting. Clashes with Strobing and
with Day for Night grades that already move luminance.

**Failure modes.** Steps too big (reads as a lamp failing); dimming the whole frame; a matte that
breathes at the hairline; forgetting the repayment so the device has no ending.

### Gravity Pan (original)

**What it is.** The camera drifts toward whoever holds power in the scene, even mid-dialogue, so the
blocking reports who is in control without a word. Drift speed 6 to 12 px per second at 1080p
(far below a pan), direction toward the powerful character's position, re-targeted when power
shifts.

**Rules of the device.** Power must be defined per beat in the JSON (who holds it, from which frame)
so the drift is a decision, not an accident. The drift is continuous and slow; the moment it
re-targets is the moment the audience learns the scene turned, so it lands on the line that turns
it. Shot sizes stay wide enough for both characters to be in frame for the drift to mean anything.

**Stitch.** `gravity: [{from_f: 0, to: "A"}, {from_f: 150, to: "B"}]` on a two-shot; the stitch
moves `push.cx` toward the named character's x (from the still's `positions`) at the drift speed,
with a 24-frame ease at each re-target. Overscan 8% so the drift never reaches an edge. The same
field drives the stereo pan of the dialogue mix, a few percent.

**Worked example.** A 9 s two-shot across a kitchen table. The parent holds power to frame 150;
the drift moves 60 px toward them. At frame 150 the child says the one fact the parent did not
know; the drift reverses and arrives 90 px toward the child by the end. No cut.

**Pairs well with / clashes with.** Two-Shot, Short Siding (the loser gets short-sided as the drift
goes the other way), Blocking, The Lie the Character Believes. Clashes with handheld noise and
with any designed pan in the same shot.

**Failure modes.** Drift fast enough to read as a pan; re-targeting between lines instead of on
the turning line; using it in singles where there is no second position to drift toward.

### Ghost Focus (original)

**What it is.** Focus holds on an empty chair, doorway or place where an absent character used to
be, while the people present stay soft. The living are out of focus and the absence is sharp.

**Rules of the device.** The empty place must have been occupied earlier in the film, in the same
composition, so the audience knows whose absence it is. The people in frame keep acting; their
softness is the point. The device runs for whole shots, not a rack; a rack focus to the chair is
a different, weaker move. Use it at most twice in a short, the second time with one change (a
coat on the chair, the door now closed).

**Stitch.** Two stills from one seed with a changed focus phrase ("sharp focus on the empty chair,
the people in the foreground softly out of focus" versus the normal one) and a depth matte from
the plate geometry; the clip is rendered from the soft-people still so the model animates soft
figures; the stitch comps the sharp chair region from the sharp still with a 40 px feather.
`ghost: {anchor: "chair", feather_px: 40}`.

**Worked example.** Shot 3 of a family dinner: four at the table, the fifth chair empty, sharp;
the four pass dishes in soft focus. Shot 11 repeats the frame at the end of the meal: three chairs
sharp and empty now, one person left, soft.

**Pairs well with / clashes with.** Gravity Character, Negative Space, Frame Within a Frame,
Room Tone shifts, Echo Composition. Clashes with Deep Focus and with Shallow Focus on a face.

**Failure modes.** The chair was never shown occupied; the model sharpens the faces anyway (judge
the still before rendering); a feather that halos the chair; using it in a shot too short to read.

### Inherited Frame (original)

**What it is.** When a character dies or leaves, the next scene reuses their signature framing,
lens and angle for whoever carries their goal, so the audience feels the hand-over before the plot
states it.

**Rules of the device.** Every principal has a signature frame declared in the JSON (size, angle,
composition slot, lens words, `push` parameters) and is introduced in it. After the death event the
inheritor's first shot copies that frame exactly; the inheritor's own signature is never used again.
One inheritance per film reads; two can work in an ensemble; three is a gimmick.

**Stitch and stills.** `signature: {size, angle, composition, lens, push}` per character;
`events: [{type: "death", who: "A", at_shot: "S9", heir: "B"}]`. The still prompt builder for the
heir's next shot takes A's signature fields; the stitch copies A's `push`. The self-test asserts
the copy and flags any later use of B's old signature.

**Worked example.** The lighthouse keeper is always framed low-angle, medium wide, left-heavy,
with a 1.04 push toward the lamp. He dies at shot 9. Shot 10 opens on his daughter in that exact
frame, climbing to the lamp.

**Pairs well with / clashes with.** Inheritance Structure (its story twin), Mentor's Death, Flat
Arc, Leitmotif (the motif moves with the frame). Clashes with Rashomon structure, where frames
belong to tellers, not to goals.

**Failure modes.** Signatures that were not distinct enough to be recognised; the inheritor's first
shot delayed past a scene so the link is lost; copying the frame but not the light.

### Fracture Grade (original)

**What it is.** Each lie a character tells shifts the colour grade one notch toward the palette of
their opposite (their antagonist, or the world they are betraying), until their world is visually
unrecognisable. The character's scenes migrate across the palette table (doc 10) one step per lie.

**Rules of the device.** Define the two palettes first and the number of steps (five to eight)
between them; a step is a fixed fraction of the hue, saturation and tone distance. Steps are tied
to lies in the JSON. Only that character's scenes shift; scenes without them hold the origin grade,
so the audience can compare. No step is larger than a viewer will accept as a grade (about 12% of
the distance), which is why it needs several lies.

**Stitch.** `fracture: {character: "A", from_grade: "warm_tungsten", to_grade: "clinical_cyan",
steps: 6, lies: [...]}`; the stitch interpolates the two `grade` blocks (lift, gamma, gain,
saturation, split-tone) and applies the current step to shots listing A. Grade before vignette and
grain (doc 10's pass order) so the texture does not shift with the colour.

**Worked example.** A 60 s short: a courier who skims from deliveries. Palette A is the warm
depot; palette B is the client's cold showroom. Six lies over the film; by the last scene the depot
reads as the showroom. The honest co-worker's single scene at 40 s holds the warm grade and is the
moment the audience sees how far the courier has gone.

**Pairs well with / clashes with.** Color Arc (this is a Color Arc with a cause), Corruption Arc,
Color-Coded Timelines (use the same machinery), Debt Lighting (pick one per character). Clashes
with Monochrome and with Selective Desaturation.

**Failure modes.** Palettes too close to read; steps so large the grade looks like an error; shifting
the whole film instead of one character's scenes; grain and vignette applied before the grade.

### The Witness Lens (original)

**What it is.** Every scene is shot from where one specific background object sits (a clock, a
painting, a dog's bed), and that object turns out to matter to the ending. The camera position is
the object's position; the object is never in frame because the camera is it.

**Rules of the device.** The object's position must be plausible for every scene (a wall clock
gives high, slightly down angles; a dog gives low angles from the floor); the positions should be
consistent in the set geometry. One reveal shot near the end shows the object from the outside,
in the place the camera has been all along. The object must do something in the plot (the clock
stopped at the time that matters; the dog carried the key).

**Stitch and stills.** `witness: {object: "wall clock", height_m: 2.1, position: [x, z]}` at film
level; `scene3d.py` places the virtual camera there for plates, and every still prompt carries the
derived angle words ("high angle shot, looking slightly down"). The reveal shot is the only still
that breaks the rule and is marked `witness_reveal: true`.

**Worked example.** A 45 s kitchen argument shot entirely from the clock's place above the door,
high and slightly down, both characters small and the table between them. The last shot is from
the table: the clock, stopped at 3:10, the time the first line mentioned and nobody heard.

**Pairs well with / clashes with.** High Angle, Chekhov's Gun, Countdown in Objects, Object
Narrator (the lens can be the narrator). Clashes with Shot / Reverse Shot coverage, which needs
two positions.

**Failure modes.** Angles that wander between scenes; the object revealed without having mattered;
a camera height that makes every face a forehead.

### Clock Parallax (original)

**What it is.** Foreground and background move at different speeds to show that two characters
experience time differently: a grieving parent in a frame where the city behind them runs fast.
Background rate 4x to 12x the foreground; the foreground at 1x or 0.8x.

**Rules of the device.** The two layers must be separable (a window, a doorway, a depth matte) and
the background must contain readable motion (traffic, crowds, clouds, a clock). The rate ratio is a
story value, declared per shot, and it can change within the film as the characters' times converge.
The foreground character does something slow and continuous so their rate is visible.

**Stitch.** Two clips from two stills: the foreground character on a plate-coloured background
(static camera, slow action) and the background scene asked for as "time-lapse, crowds and
traffic stream past" at the model's fastest acceptable rate; the stitch comps foreground over
background with the matte and plays the background at `rate` by frame skipping plus minterpolate.
`parallax: {fg_rate: 1.0, bg_rate: 8.0, matte: "window"}`.

**Worked example.** A 6 s medium shot: a father at a bus-stop bench, turning a child's shoe over in
his hands at 1x; through the shelter glass the street runs at 8x, headlights streaking. A later
shot at 1.5x as he stands up.

**Pairs well with / clashes with.** Time Dilation, Hyperlapse, Frame Within a Frame, Room Tone
shifts (the background's sound is pitched up and thinned). Clashes with handheld (the layers would
need matched shake) and with Deep Focus (the layers want a focus difference to sit apart).

**Failure modes.** A matte edge that crawls; a background without enough motion to read as fast;
rates so close the device is invisible; forgetting to speed the background sound.

### Reverse Bokeh Reveal (original)

**What it is.** The shot opens fully defocused into abstract light shapes, and as focus resolves
the pretty lights turn out to be something threatening: police lights, fire, a hospital corridor.
Resolve over 36 to 72 frames; hold the abstract stage at least 24 frames so it is enjoyed before it
is understood.

**Rules of the device.** The lights must be beautiful out of focus and legible in focus; choose
sources with strong colour and clear shape (red and blue bars, orange flame, a green exit sign).
The sound leads the picture by a second (a siren rising under the pretty lights) so the dread
arrives before the image. One per film; it is an opening device or a turn device, not a texture.

**Stitch.** From the sharp still, the stitch builds a defocus ramp: a disc-kernel blur from 48 px
to 0 with the highlights isolated and bloomed (threshold 0.85, bloom 1.6x) so the out-of-focus
stage has true bokeh discs, not mush; eased quintic. `reveal_focus: {frames: 54, start_blur_px: 48,
bloom: 1.6, hold_frames: 24}`. The clip itself is rendered sharp and static.

**Worked example.** Open on soft red and blue discs sliding over a wet black field, a siren under
them; focus resolves to a police cruiser's light bar reflected in a flooded road, a shoe in the
water in the foreground.

**Pairs well with / clashes with.** Cold Open, Sonic Foreshadowing, Bokeh and Anamorphic Bokeh,
Neon Noir. Clashes with Deep Focus and with any cut inside the resolve.

**Failure modes.** A gaussian blur instead of a disc kernel (no discs, so no beauty); resolving too
fast; a subject that was never ambiguous; sound that arrives after the picture.

### Echo Composition (original)

**What it is.** The final shot copies the opening shot's composition exactly, with one element
removed, so the audience feels the loss before naming it. Same size, angle, lens, light, push; one
listed element absent.

**Rules of the device.** The element removed must have been doing something in the first frame
(not furniture) and its removal must be the story's answer. Everything else is held identical to
the pixel where possible, so the only difference is the absence. The push direction can be reversed
(the opening pushed in, the ending pulls out) if the film's time has reversed; otherwise match it.

**Stitch and stills.** `echo: {opening: "S0", closing: "S14", remove: "the second cup"}`; the
closing still is generated from the opening still's seed and prompt with the element's phrase
deleted, then the stitch aligns the two by the plate geometry and reports the pixel difference
outside the removed region (should be small). The self-test checks the two shots' `size, camera,
push` match.

**Worked example.** Opening: two coffee cups on a window sill, steam, a hand reaching for the left
one, slow push in. Closing: the sill, one cup, no steam, the same push in, the hand does not come.

**Pairs well with / clashes with.** Full Circle, Bookending, Ghost Focus, Gravity Character,
Bittersweet Ending. Clashes with Epilogue Montage (which wants many frames, not one) and with
Twist Ending (which wants a new image, not an old one).

**Failure modes.** More than one thing changed; a removed element that was decorative; a seed that
drifts so the frames do not match and the device reads as a different place.
