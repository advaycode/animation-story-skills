# 10. Colour and grade: 11 looks as numbers, and the grade pass in the stitch

A grade is a stitch pass applied to every frame after compositing, so model clips, plates and
stills match (`15_scene_code_grammar.md` section 4.5). The still prompt sets the colour of the
light; the grade sets the colour of the film. Each entry below gives the operations (lift, gamma,
gain, hue shifts, saturation, split toning) with representative hex values, the audience reading,
real examples, and how the pipeline gets it: words for the still (`14_video_model_prompting.md`
section 2), whether a clip may change colour inside itself (almost never), and the stitch recipe.

### Teal and Orange

**What it is.** A complementary grade that pushes shadows and backgrounds toward teal (hue about
180 to 195 degrees) and leaves skin in the orange range (hue 20 to 40 degrees), where it already
sits, so faces separate from everything behind them. Operations: lift and gamma hue-shifted toward
1e5a63, highlights and skin protected by a hue-range or luminance mask, saturation 1.1 to 1.3 on
the two poles and 0.8 elsewhere. Representative values: shadows 10343a, mids 2f6f73 (backgrounds)
and c98a5a (skin), highlights f2d2a8, accent 00c2cc. It is a grade, not a light; the light in the
scene can be anything.

**What it reads as.** "Blockbuster", expensive, legible at a glance. Since about 2004 it is the
default of action and trailer grading, so it also reads as generic; used with restraint (a cool
background, warm skin, nothing neon) it simply reads as pleasing because the two hues are opposite
on the wheel and skin is never muddied.

**Canonical examples.** Transformers and the Michael Bay school (the look's reputation). Mad Max:
Fury Road pushes it to saturation as a statement (Eric Whipp's grade). The Martian. Most Marvel
films. Done quietly: Collateral, Drive's night exteriors.

**On set.** Warm practicals and skin, cool ambient (sodium streetlights against a blue dusk, a
tungsten lamp in a room with daylight windows) give the grade something true to lean on; a grade
with no cool source in the scene looks pasted.

**In our pipeline.**
- *Still prompt*: do not ask the model for "teal and orange"; it gives cyan skin. Ask for the light
  that motivates it: "Mixed colors, warm practical light on the face, cool blue ambient light in the
  background". Negative: "monochrome, sepia".
- *Clip*: nothing about colour.
- *Stitch*: grade pass: hue-rotate shadows and mids toward 1e5a63 with a luminance mask (below
  0.45), keep highlights neutral, protect skin with a hue-range mask (15 to 45 degrees) at full
  saturation, saturation 1.15 global, 0.85 on greens and magentas. ffmpeg approximation:
  `colorbalance=rs=-0.08:gs=0.02:bs=0.12:rm=-0.04:bm=0.06:rh=0.04:bh=-0.04,eq=saturation=1.1`.
  Apply at 60% strength first; full strength is the trailer look.

**Pairs well with / clashes with.** Pairs with Golden Hour (its origin), Rim Light, Neon Noir's
cousin palettes, Dude with a Problem, Heist. Clashes with Analogous Palette, Monochrome, Pastel
Diorama, Candlelight Naturalism.

**Failure modes.** Cyan skin (no skin mask). Teal in places that have no cool source (a candlelit
room graded teal reads as a mistake). Over-saturation that breaks the taste doctrine's "one
accent": in this grade the accent IS the teal, so nothing else may be saturated.

**Sources.** `web/2a6a421407b2f0f7` (Orange/Blue Contrast - TV Tropes, ref)

### Monochrome / Black and White

**What it is.** Luminance only. The conversion is a weighted mix of channels and the weights are
the creative decision: a red-heavy mix (0.6 R, 0.3 G, 0.1 B) darkens skies and lightens skin like
an orthochromatic filter; a green-heavy mix is neutral and flat; a blue-heavy mix darkens skin and
lightens skies (the look of 1920s film stock). After conversion the tone curve does the rest:
deep S-curve for noir (blacks at 0, whites at 1, mids crushed), flat for documentary. Grain scales
with the stock being quoted (fine for 35 mm, coarse for 16 mm or pushed stock). Representative
values: shadows 0a0a0a to 141414, mids 6e6e6e, highlights ededed (never pure white; the doctrine
says so), optional toning toward 2a2622 (warm) or 1f2630 (cool).

**What it reads as.** Timelessness, the past, moral starkness, memory, art. Removing colour removes
the time stamp and the commercial; the audience reads form and light instead. It also reads as a
frame around the film: "this is composed".

**Canonical examples.** Roma (Cuarón, digital 65 mm monochrome). Schindler's List (Janusz
Kaminski) with the red coat exception. The Lighthouse (Blaschke, orthochromatic filtration). Raging
Bull. Modern: Oppenheimer's Strauss sections, Poor Things' opening, Ida.

**On set.** Light for luminance contrast, not colour contrast: separate the subject from the
background by brightness or by texture, since hue separation will vanish. Monitor in monochrome.

**In our pipeline.**
- *Still prompt*: "black and white photograph, monochrome, high contrast, 35mm film" at the FRONT
  of the prompt (style goes first in Wan's rules), then the slots. Negative: "color, colorful,
  saturated". The model is good at this; it is a stylistic token it knows.
- *Clip*: `clip_style` must also say "black and white" or the clip drifts toward colour over its
  length. Do not add colour words anywhere in the clip prompt.
- *Stitch*: convert in the stitch even if the stills are already grey, with the chosen channel mix
  (`colorchannelmixer=.6:.3:.1:0:.6:.3:.1:0:.6:.3:.1` for the red-heavy look) so every frame uses
  one mix; then the tone curve, then optional toning (a 4% warm or cool tint via `colorbalance`),
  then grain 2.5 to 4%. Selective colour (Schindler) is Selective Desaturation below.

**Pairs well with / clashes with.** Pairs with Chiaroscuro, Venetian Blind Shadows, Hard Light,
Rashomon Structure, Posthumous Narrator, Tragedy. Clashes with Day-Glo, Teal and Orange, Neon
Noir (unless deliberately drained).

**Failure modes.** Grey mush (no true black, no near-white): set the curve's end points. Hue
collisions that were invisible in colour (two different-coloured objects of equal luminance
merge): check the storyboard sheet in mono. A model clip that reintroduces colour at frame 40.

**Sources.** `web/5ab882543cd0d989` (Splash of Color - TV Tropes, ref); `wikipedia/e7f82c3318f96d78` (Monochrome, cc); `wikipedia/c561a573aa0a7ab8` (Black and white, cc); `wikipedia/328b014f0b14c075` (Film colorization, cc); `youtube/3a32eb132c38cedf` (The Spielberg Look - Janusz Kamiński Cinematography Style Ex, ref)

### Bleach Bypass

**What it is.** Originally a lab process (skipping the bleach step so silver stays in the print) that
gives a desaturated, high-contrast, slightly metallic image with crushed blacks and chalky
highlights. Digitally: overlay a desaturated copy of the image on itself (luminance blend at 50 to
80%), raise contrast (gain 1.15, lift -0.04), drop saturation to 0.4 to 0.6, add a cool-grey cast
in the shadows (2a2c2e) and let highlights go chalky (e6e3dd). Grain is part of the look, 3% or
more.

**What it reads as.** War, grime, exhaustion, the heroic-grim, the 1990s and 2000s war film; also
institutional memory and the recent-past documentary. It removes pleasure from colour.

**Canonical examples.** Saving Private Ryan (Kaminski, with the 45 degree shutter). Se7en (Khondji,
on the prints). Minority Report. 1984 (Roger Deakins's first bleach bypass). Children of Men
(Lubezki) is a digital cousin.

**On set.** Light with hard contrast and keep colours muted in art direction; the process will
exaggerate both. Skin needs care or it goes grey-green.

**In our pipeline.**
- *Still prompt*: "desaturated, high contrast, bleach bypass look, muted colours, gritty, war film
  texture" at the front, then slots. Negative: "saturated, colorful, warm, soft lighting". The model
  understands "bleach bypass" as a style token.
- *Clip*: `clip_style` carries "desaturated, high contrast, gritty"; nothing else.
- *Stitch*: PIL: blend(image, greyscale(image), 0.6) then contrast 1.15, lift -0.04, saturation
  0.5, shadow tint 2a2c2e; ffmpeg: `split[a][b];[b]hue=s=0[g];[a][g]blend=all_mode=overlay:
  all_opacity=0.6,eq=contrast=1.15:saturation=0.55`. Grain 3.5%, last.

**Pairs well with / clashes with.** Pairs with Hard Light, Shutter Angle 45, Handheld, Survival,
Revenge, Downer Ending, Overcoming the Monster (grim register). Clashes with Golden Hour, Pastel
Diorama, Comedy of Errors, Day-Glo.

**Failure modes.** Grey-green skin (protect skin hue or pull the tint off faces). Blacks crushed to
zero (doctrine: keep a floor at 0.03). Applying it to a warmly lit still, which fights the light;
light cool or neutral when this grade is planned.

**Sources.** `wikipedia/c57c2774347e6e2b` (Bleach bypass, cc)

### Color-Coded Timelines

**What it is.** Each timeline, era, location or point of view gets its own palette and the grade
switches with the cut, so the audience knows where they are before anyone speaks. Traffic
(Soderbergh, Peter Andrews) is the textbook: Mexico in tobacco yellow (filtered, overexposed, grain:
mids about b8923f), San Diego in cool neutral daylight, Washington in steel blue (mids 3b5068).
The rule is that each palette must be readable in a single frame and that no palette may be the
grade of another line's emotion by accident.

**What it reads as.** Orientation without exposition. Beyond orientation, each palette carries its
line's mood (warm past, cold present), and when the lines converge the palettes can merge, which is
a structural event the audience feels.

**Canonical examples.** Traffic. The Godfather Part II (Willis: amber 1950s Vito sections against
cooler, darker Michael sections). Memento (colour forward, monochrome backward). Hero (Zhang Yimou
and Christopher Doyle, one colour per retelling). Arrival's grey present and warm memories.

**On set.** Light each line consistently with its palette (warm practicals and gels for one, cool
ambient for another) so the grade confirms rather than imposes; art direction and wardrobe carry
the palette too.

**In our pipeline.**
- *Still prompt*: each line gets its own `style` string (two or three `style` variants in
  film.json, selected per shot by `line: "A"`), with its slot words (Warm colors / Cool colors,
  Daylight / Artificial) and its negative (the other line's palette words). Keep `character`
  constant.
- *Clip*: `clip_style` per line.
- *Stitch*: per-line `grade` presets in film.json; the stitch applies the preset of each shot's
  `line` and can crossfade presets over a convergence sequence (interpolate lift/gamma/gain and
  tint over N shots). Rashomon Structure and Parallel Timelines use exactly this.

**Pairs well with / clashes with.** Pairs with Parallel Timelines, Rashomon, Hyperlink Cinema,
Palimpsest Plot (original: three eras, three palettes), Nested Structure. Clashes with Analogous
Palette for the whole film (there must be at least two palettes).

**Failure modes.** Palettes too close to tell apart on a phone screen (test on the storyboard sheet
at thumbnail size). A palette that also means "flashback" in the audience's grammar used for the
present. Changing palette inside a line because a still came back wrong; fix the still.

**Sources.** none crawled yet

### Color Arc

**What it is.** The palette changes across the film in step with the character: warm to cold as a
hero hardens, grey to colour as a mourner returns to life, saturated to drained as a lie consumes a
world. Technically a set of grade keyframes (lift, gamma, gain, saturation, tint) at story beats
with interpolation between them, so no single cut reveals the shift; the audience notices only at
the end, if at all. A typical arc is 20 to 30% of saturation and a 20 to 40 degree hue drift in the
mids over the runtime. Example: open at mids c9a27a (warm) saturation 1.0, end at mids 7a8aa0
(cold) saturation 0.7.

**What it reads as.** Felt rather than seen: the world "goes cold" with the character. When the
arc is paired with a return (Full Circle) the restored colour reads as grace. the author's Fracture Grade
(original) is a Color Arc driven by discrete events (each lie one notch) rather than by time.

**Canonical examples.** Breaking Bad's seasons (greens and warm yellows draining as Walt hardens;
a known plan of the show's cinematographers). Her (Hoyte van Hoytema: warm reds that cool). The
Godfather trilogy across films. Pleasantville (colour arriving with feeling). Amélie's deepening
greens and reds.

**On set.** Plan the arc in the lighting plan: practicals and wardrobe shift with the story (warmer
bulbs early, cooler later), so the grade has truth to amplify.

**In our pipeline.**
- *Still prompt*: the light words move with the arc in the still prompts (`style` variants keyed to
  story position, e.g. "Warm colors" for the first third, "Mixed colors" for the second, "Cool
  colors" for the last), so the model's light agrees with the grade.
- *Clip*: nothing; a clip is too short to carry an arc.
- *Stitch*: `grade.keys: [{at_ms, lift, gamma, gain, sat, tint}]` interpolated per frame (ease
  over the whole film or stepped at cuts for Fracture Grade: `grade.steps: [{at_ms, delta}]`); the
  stitch report prints the grade at each cut so the arc is auditable. Check the first and last
  frames side by side; the difference should be obvious there and nowhere else.

**Pairs well with / clashes with.** Pairs with Corruption Arc, Redemption Arc, Rebirth, Full Circle,
Echo Composition (original), Debt Lighting (original), Slow Burn. Clashes with Color-Coded Timelines
(two systems of meaning on one axis) and with Day-Glo (nowhere to go).

**Failure modes.** An arc the audience sees as a grading mistake because it jumps at one cut: the
keyframes are too few. An arc that fights the stills' light (warm lamps graded cold look sick;
move the light with the arc). Forgetting to protect skin at the cold end.

**Sources.** none crawled yet

### Complementary Palette

**What it is.** Two hues opposite on the wheel (red and green, blue and orange, violet and yellow)
carrying the frame, usually one dominant and one as the accent at 10 to 20% of the area. In grade
terms the shadows take one hue and the highlights the other (a split tone), or the set and
wardrobe carry them and the grade only keeps them pure (saturation 1.0 on the pair, 0.7 on the
rest). Teal and Orange is the industrial case. Representative pairs: 1c3f6e against d98a3c; 7a1f2e
against 2f6b4a; 4b2a7a against d9c35a.

**What it reads as.** Tension held in balance, vibrancy, the feeling that two forces share the
frame. It is the most energetic palette and the most legible at thumbnail size, which is why it
owns posters and thumbnails.

**Canonical examples.** Amélie (red and green). Vertigo (red and green, Hitchcock and Robert
Burks). The Grand Budapest Hotel's pink against the blue-grey alpine exteriors. Her (red and cool
white). Nearly every Spielberg Amblin frame (warm interior, blue night window).

**On set.** Art direction first: paint, wardrobe and practicals carry the two hues; light to keep
them pure (no mixed-colour spill onto the accent).

**In our pipeline.**
- *Still prompt*: name both hues on objects, not as a grade: "a red coat in a green-tiled kitchen",
  "warm amber lamp against blue window light"; slots "Mixed colors". Negative: the third hue you
  do not want ("yellow, purple" etc.). The model obeys object colours well and palette words badly.
- *Clip*: nothing about colour.
- *Stitch*: split tone shadows toward hue A and highlights toward hue B at 8 to 15% strength;
  saturation mask to keep the pair at 1.0 and everything else at 0.7; grain 2%.

**Pairs well with / clashes with.** Pairs with Color Contrast Isolation, Juxtaposition Framing,
Forbidden Love, Mirror Antagonist (one hue each), Center Framing. Clashes with Analogous Palette and
Monochrome.

**Failure modes.** Three or more saturated hues (the doctrine's one accent breaks: pick the pair).
Both hues at equal area, which cancels the energy; make one dominant. Skin caught between the two
(a green-shadowed face): protect skin.

**Sources.** none crawled yet

### Analogous Palette

**What it is.** Three to four neighbouring hues on the wheel (blue, blue-green, green; or red,
orange, yellow), one dominant, the others as support, often with one small neutral or near-
complement for a point of focus. In grade: a global tint toward the family (shadows and mids
shifted 10 to 20 degrees toward the dominant), saturation moderate (0.8 to 1.0), highlights kept
near neutral so the frame does not go monochrome. Representative family: 1b2a41, 24474f, 3d6b5a
(cool); or 4a1e14, 8a3a1e, c9772b (warm).

**What it reads as.** Harmony, immersion, a single mood, a place with its own weather. Cool families
read as calm, cold, underwater, night; warm families as memory, heat, intimacy. It is the palette of
atmosphere rather than conflict.

**Canonical examples.** The Matrix (greens). Blade Runner 2049's Las Vegas (oranges). Moonlight's
blues. Drive My Car's greens and greys. Most of The Revenant (cold blues and greens). Many
single-location shorts.

**On set.** Gel practicals and choose wardrobe within the family; a single neutral object (a white
cup, a face) gives the eye a landing place.

**In our pipeline.**
- *Still prompt*: name the family as light and set ("cool blue-green light, teal walls, dark
  green shadows", slots "Cool colors"); add the one neutral object. Negative: the complement
  ("orange, red" for a cool family).
- *Clip*: nothing about colour.
- *Stitch*: global tint toward the dominant hue (colorbalance on shadows and mids, 0.06 to 0.12),
  saturation 0.9, highlights neutral by luminance mask; grain 2%.

**Pairs well with / clashes with.** Pairs with Slow Burn, Bottle Episode, Kishōtenketsu, Analogous
light setups (Blue Hour, Candlelight), Negative Space. Clashes with Complementary and Day-Glo; with
Color-Coded Timelines unless each line has its own family.

**Failure modes.** Monochrome by accident (keep highlights neutral). A face tinted into the family
so it reads as ill (Sickly Green when not intended): protect skin at 50%. Boredom over 60 s without
a neutral anchor or a single accent event.

**Sources.** none crawled yet

### Pastel Diorama

**What it is.** Low-saturation, high-value colours (pinks, mints, butter yellows, powder blues),
flat even light, deep focus, symmetrical framing, so the frame reads as a model or a storybook
page. In grade: lift raised (+0.06 to +0.1 so blacks become charcoal, 2b2b2b or lighter), gamma
up slightly, saturation 0.75 to 0.9 with hue purity kept (no muddy mixing), highlights soft
(no clipping), tiny grain or none. Representative values: shadows 3a3540, mids e8c9c2 and bfd8cf,
highlights fbf4e8, accent d9646a.

**What it reads as.** Whimsy, control, nostalgia, a world arranged by one mind, melancholy under
sweetness. The diorama feeling comes from the flatness and symmetry as much as the colours; the
pastel softness lets dark stories play as fables.

**Canonical examples.** The Grand Budapest Hotel and Moonrise Kingdom (Robert Yeoman). Edward
Scissorhands' suburb. Pleasantville. The Umbrellas of Cherbourg. Isle of Dogs and Fantastic Mr Fox
in stop motion. The claymation Shorts register in FruitStories leans this way when the story is
gentle.

**On set.** Paint and dress the set in the palette; light with large soft top and front sources,
high-key ratios (2:1), no hard shadows; shoot square-on with a wide-normal lens.

**In our pipeline.**
- *Still prompt*: "Day time, Daylight (or Soft Artificial lighting), Soft lighting, Top lighting,
  Mixed colors, Symmetrical composition, Center composition" plus "pastel colours, storybook
  diorama, flat even light, pink and mint, deep focus". Negative: "dark, moody, high contrast,
  neon, saturated, chiaroscuro". The model knows this register well (the Anderson token).
- *Clip*: small, precise, deadpan actions suit it ("the person turns their head exactly to camera
  and blinks once"). Static camera, always.
- *Stitch*: lift +0.08, gamma 1.03, saturation 0.85, highlights soft-clipped at 0.96; no vignette
  (vignette breaks the diorama flatness); grain 1% or none; lateral stitched moves (whip pan,
  parallax slide) suit it.

**Pairs well with / clashes with.** Pairs with Center Framing / Symmetry, Deep Focus, Whip Pan,
Comedy of Errors, Fish Out of Water, Frame Narrative, Overhead Soft Toplight. Clashes with Low-Key,
Neon Noir, Handheld, Bleach Bypass.

**Failure modes.** Muddy pastels (saturation dropped without keeping hue purity: lower saturation
in a perceptual space or lift instead). A vignette or a dark corner that breaks the page. Copying
Anderson's actual palette and type; derive a new pastel family from the subject (memory
`feedback_reference_style`).

**Sources.** none crawled yet

### Sickly Green / Matrix Tint

**What it is.** A green cast in the mids and shadows (hue 100 to 140 degrees), as if the scene were
lit by old fluorescent tubes or seen on a monochrome monitor: mids shifted toward 3f5a3a, shadows
toward 14201a, highlights kept near neutral with a faint yellow-green (e9efd8), saturation 0.7 to
0.85 overall but green held at 1.0, skin pulled toward olive (a8a06a). Often paired with a slight
magenta-cyan loss so reds die. Grain moderate.

**What it reads as.** Digital unreality, institution, sickness, surveillance, the inside of a
machine or a system; also the recent past of offices and hospitals. Audiences associate it with
The Matrix so strongly that it now also means "this world is false".

**Canonical examples.** The Matrix (Bill Pope; the inside-the-Matrix scenes against the blue of
the real). Se7en's apartments. Fight Club's office. Joker's stairwells and clinic. The Lighthouse's
interiors in a monochrome cousin. Requiem for a Dream's late scenes.

**On set.** Fluorescent practicals left uncorrected (about 4000 K with a green spike), cool-white
tubes in frame, no warm sources; or gel the key with plus-green.

**In our pipeline.**
- *Still prompt*: "Fluorescent lighting, Hard lighting (or Soft), Top lighting, Cool colors" plus
  "sickly green tint, old fluorescent tubes, institutional, washed-out, slightly desaturated".
  Negative: "warm light, golden, saturated reds, cheerful".
- *Clip*: a fluorescent tube's faint buzz-flicker is a stitch op, not a model ask (see doc 09,
  Strobing). Nothing about colour.
- *Stitch*: colorbalance toward green in shadows and mids (gs +0.08, rs -0.04, bs -0.03), saturation
  0.8, reds reduced by hue mask to 0.6; a `light_map` from the tube's position; grain 2.5%. ffmpeg:
  `colorbalance=gs=0.08:rs=-0.04:bs=-0.03:gm=0.06:rm=-0.03,eq=saturation=0.8`.

**Pairs well with / clashes with.** Pairs with Institutionalized, Screenlife, Under Lighting (a
screen), Strobing, Dutch Angle, Corruption Arc, Unreliable Narrator. Clashes with Golden Hour,
Pastel Diorama, Candlelight, Teal and Orange.

**Failure modes.** Green skin that reads as a grading error instead of a choice: give it a
motivated tube in frame. Mixing with a warm practical with no plan (the practical becomes the
"real" and the green the "false": fine if intended). Over-use into cliché.

**Sources.** none crawled yet

### Day-Glo Saturation

**What it is.** Saturation pushed past naturalism (1.3 to 1.8) with hue purity preserved and
highlights allowed to bloom, often with halftone or print textures, chromatic aberration and
misregistration as a style (Spider-Verse), or with neon and UV practicals (Enter the Void, Climax,
Euphoria). In grade: saturation 1.4, gain 1.05, highlights soft-clipped high (0.98), a per-hue
vibrance that boosts the least saturated colours most, tints kept clean. Representative values:
magenta ff2fa8, cyan 1ee7ff, yellow ffe03a, violet shadows 2a1150, no neutral greys anywhere.

**What it reads as.** Energy, youth, the comic page, the club, hallucination, hyperreality. It has
no restraint and that is its message; it reads as "more alive than life" or as overload.

**Canonical examples.** Spider-Man: Into the Spider-Verse and Across the Spider-Verse. Speed Racer.
Enter the Void. Climax and Euphoria's party scenes. The Fall (Tarsem). Everything Everywhere All at
Once's multiverse jumps.

**On set.** Saturated practicals (neon, UV, coloured LEDs), saturated wardrobe, black backgrounds to
keep the hues pure; expose so highlights bloom.

**In our pipeline.**
- *Still prompt*: "vivid saturated colours, neon magenta and cyan, comic-book colour, high
  contrast, bold" at the front, slots "Night time, Artificial lighting, Hard lighting, Mixed colors".
  Negative: "muted, desaturated, pastel, beige, grey". The model saturates eagerly; the risk is
  banding, so render stills large.
- *Clip*: fast motion plus heavy saturation strains the i2v model; keep actions simple and let the
  stitch supply the energy (stutter edits, speed ramps, whip pans).
- *Stitch*: saturation 1.4 with a vibrance curve (boost low-sat pixels more), gain 1.05, halation
  strong and tinted, optional chromatic aberration (shift R and B by 1 to 2 px outward),
  optional halftone overlay at 15%; grain 2%. Beware the taste doctrine's one-accent rule: Day-Glo
  is the stated exception and must be declared as the look, not drifted into.

**Pairs well with / clashes with.** Pairs with Stutter Edit, Speed Ramp, Whip Pan, Split Screen,
Comedy registers, Superhero / Chosen One, Mickey Mousing. Clashes with Analogous Palette, Candlelight
Naturalism, Slow Burn, Bleach Bypass.

**Failure modes.** Banding in gradients (render at higher bit depth or add grain before the grade).
Skin going orange-magenta: protect skin hue, allow it only to go warm. Fatigue past 30 s without a
desaturated beat to rest the eye.

**Sources.** none crawled yet

### Selective Desaturation

**What it is.** Everything desaturated (0 to 0.2) except one element kept in colour (saturation
1.0), by a matte: a hue-range key (the Schindler red coat), a roto or GrabCut matte on an object,
or a hand-tracked region. Variants: everything grey but skin; everything grey but light sources;
colour only inside a frame-within-a-frame. Representative: greys 1a1a1a to e6e6e6, the kept colour
at full chroma (c81d25 for the classic red).

**What it reads as.** Attention and meaning at their most literal: "this one thing matters".
Because it is literal it is either devastating once or kitsch twice. It is also the grammar of
memory objects and of a point of view that sees one thing.

**Canonical examples.** Schindler's List (the red coat, the candle flame). Sin City (eyes, blood,
a dress). Pleasantville's structural version. Rumble Fish (the Siamese fighting fish in colour).
Many music videos of the 2000s, which is why it carries a kitsch risk.

**On set.** Make the kept object a colour nothing else in the set shares, so the hue key is clean;
light it a touch brighter.

**In our pipeline.**
- *Still prompt*: generate in full colour with the kept object named and its colour unique ("a
  single red umbrella, everything else grey and brown"); do not ask the model for "selective colour"
  (it renders the effect inconsistently across stills). Negative: other objects of the kept hue.
- *Clip*: full colour; the effect is applied in the stitch so it survives motion.
- *Stitch*: desaturate globally (saturation 0.05 to 0.15, keep a hint so it is not dead), then
  restore chroma inside a matte: a hue-range key (hue 350 to 15 degrees for red, with a soft 8
  degree feather and a saturation threshold) or an object matte (GrabCut from a polygon per shot,
  tracked by the drift follower used for the wall in v4). Feather 4 to 8 px. Grain after.

**Pairs well with / clashes with.** Pairs with Color Contrast Isolation (its composition twin),
Chekhov's Gun, MacGuffin, Countdown in Objects (original), Monochrome, Gravity Character (original:
the one coloured empty chair). Clashes with Day-Glo, Complementary Palette, anything with many
accents.

**Failure modes.** The kept hue appearing elsewhere (lips, a sign) and keying through: tighten the
hue range or use an object matte. Grey that is pure grey (keep 5 to 10% saturation so skin is
grey-warm, not corpse). Using it more than once per film.

**Sources.** none crawled yet

## Palette table

Four values per grade: shadows, mids, highlights, accent. Starting points for the stitch's
`grade` block and for LOOKS.md; derive the real palette from the subject, do not ship these as is.

| Grade | Shadows | Mids | Highlights | Accent |
|---|---|---|---|---|
| Teal and Orange | 10343a | 2f6f73 (set), c98a5a (skin) | f2d2a8 | 00c2cc |
| Monochrome (warm toned) | 141414 | 6e6e6e | ededed | 2a2622 tint |
| Monochrome (cool toned) | 0f1114 | 6a6e74 | e9ecef | 1f2630 tint |
| Bleach Bypass | 2a2c2e | 7b7a74 | e6e3dd | none |
| Color-Coded (Traffic yellow) | 3a2d12 | b8923f | f3e3b0 | none |
| Color-Coded (steel blue) | 161d2a | 3b5068 | c9d3df | none |
| Color Arc (warm start) | 2b2118 | c9a27a | f5e2c4 | d2663a |
| Color Arc (cold end) | 141a24 | 7a8aa0 | d8dde6 | 5a7fa6 |
| Complementary (blue/orange) | 1c3f6e | 6f8099 | f0e2cc | d98a3c |
| Complementary (red/green) | 2f6b4a | 7f8f7a | ecebe0 | 7a1f2e |
| Analogous (cool) | 1b2a41 | 24474f | cfe0dc | 3d6b5a |
| Analogous (warm) | 4a1e14 | 8a3a1e | f1d9b8 | c9772b |
| Pastel Diorama | 3a3540 | e8c9c2, bfd8cf | fbf4e8 | d9646a |
| Sickly Green | 14201a | 3f5a3a | e9efd8 | a8a06a (skin) |
| Day-Glo | 2a1150 | ff2fa8, 1ee7ff | fff2a8 | ffe03a |
| Selective Desaturation | 1a1a1a | 808080 | e6e6e6 | c81d25 (kept) |

Doctrine check on every row: no pure black (000000) and no pure white (ffffff); one accent.

## The grade pass in the stitch

Order of passes, per frame, after the model clip or plate has been composited with every stitched
element (falls, mattes, text-free overlays):

1. **Composite.** Clip or plate, stitched objects, `light_map` multiply, `light.dim`. Everything
   that belongs to the scene's light happens here, in linear-ish float (numpy, 0 to 1).
2. **Grade.** Lift, gamma, gain (`out = gain * (in + lift) ** (1/gamma)` per channel), then the
   tint or split tone (shadows and highlights hue shifts by luminance mask), then saturation (and
   the skin or object masks that protect or restore chroma), then the per-shot overrides and the
   Color Arc interpolation. PIL/numpy for anything with a matte or a per-frame curve; ffmpeg filters
   for the global constant part when speed matters.
3. **Vignette.** Radial falloff, 10 to 20% at the corners, centre offset toward the subject; none for
   Pastel Diorama and High-Key.
4. **Halation.** Threshold the highlights (0.8 to 0.9), blur 12 to 18 px, tint warm (e8a060) or
   toward the dominant neon, screen-blend at 0.3 to 0.6.
5. **Grain.** Last, always, seeded, 1 to 4% by look, slightly larger grain in shadows; it hides
   banding and the encoder's blocks and makes model clips and plates match.
6. **Encode.** x264 crf 15 to 18 for the master (grain costs bits; v4 learned that 18 s at crf 15
   with grain is 71 MB), a crf 26 copy to send.

Example ffmpeg strings for the global constant part of step 2 (apply on the composited frames
sequence before vignette, halation and grain, which stay in PIL for masking):

```
teal and orange:  colorbalance=rs=-0.08:gs=0.02:bs=0.12:rm=-0.04:bm=0.06:rh=0.04:bh=-0.04,eq=saturation=1.1
monochrome (red-heavy): colorchannelmixer=.6:.3:.1:0:.6:.3:.1:0:.6:.3:.1,curves=all='0/0.02 0.5/0.47 1/0.95'
bleach bypass:    split[a][b];[b]hue=s=0[g];[a][g]blend=all_mode=overlay:all_opacity=0.6,eq=contrast=1.15:saturation=0.55
day for night:    eq=brightness=-0.25:saturation=0.6,colorbalance=rs=-0.1:gs=-0.05:bs=0.2
sickly green:     colorbalance=gs=0.08:rs=-0.04:bs=-0.03:gm=0.06:rm=-0.03,eq=saturation=0.8
LUT (any look):   lut3d=file=looks/<name>.cube:interp=tetrahedral
```

A LUT is the right carrier when the same look must travel between the stitch and another tool;
export one from the PIL grade by pushing a 33x33x33 identity cube through the same functions.
Grain, vignette and halation are never baked into the LUT.
