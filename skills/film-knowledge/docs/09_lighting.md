# 09. Lighting: 22 setups, what each reads as, and how the pipeline gets them

Light is the one thing a diffusion still gets right or wrong before anything moves, so this is the
doc to read when a storyboard sheet looks "AI". Each setup below gives the real numbers (ratios,
kelvin, angles, stops), the audience reading, how a crew would rig it, and then the three places it
lives in our pipeline: the still prompt (Wan 2.2 slot words, see `14_video_model_prompting.md`
section 2), the clip (only when the light moves), and the stitch (`light_map`, `light.dim`, grade
passes; see `15_scene_code_grammar.md` section 4.4). Light that must change on a cue is never asked
of the model.

### Three-Point Lighting

**What it is.** The default portrait rig: a key light about 45 degrees off the camera axis and 45
degrees above the subject's eyeline, a fill on the opposite side at or near camera height and 1 to
3 stops dimmer, and a back light (hair light) behind and above the subject, often 1 stop over the
key, to carve the head off the background. The key-to-fill ratio names the mood: 2:1 (1 stop) is
flat and friendly, 4:1 (2 stops) is normal drama, 8:1 (3 stops) and beyond is noir. Keys are
usually softened (a 4x4 diffusion frame or a softbox); the back light is left hard so it reads as
an edge. Colour temperature is whatever the scene says: 3200 K tungsten for interiors, 5600 K for
daylight balance, mixed on purpose when a window and a lamp both exist.

**What it reads as.** Legible, dimensional, "lit": the viewer is not aware of light at all, only of
a face with shape. The fill ratio does the emotional work; the back light does the clarity work.
It reads as television or interview when the ratio stays under 4:1 and the back light is bright.

**Canonical examples.** Almost every studio-era close-up (Casablanca's Bergman close-ups are
three-point with a strong eye light). Any talking-head documentary interview. Deakins's rule in
interviews that he "rarely uses a fill" is the modern reaction against it: let the shadow side fall
off instead.

**On set.** Key through a 4x4 of 250 diffusion at 45/45, meter the key side of the face; fill with
a bounce card or a second soft source two stops down on the other side; a small hard unit behind
on a boom or stand just out of frame, flagged off the lens. Check the nose shadow lands beside the
mouth, not into it.

**In our pipeline.**
- *Still prompt*: "Artificial lighting, Soft lighting, Side lighting, Warm colors" plus "soft key
  light from the left, gentle fill, thin rim light on the hair, 3200K". Negative: "flat lighting,
  harsh shadows, overexposed, daylight" (when the scene is interior).
- *Clip*: nothing about light unless the key is a practical that moves (a lamp knocked, a door
  opened). The model keeps the still's light if the prompt does not mention light at all.
- *Stitch*: nothing special. A `light_map` with floor 0.6 and radius 0.9 centred on the face gives
  the gentle falloff a soft key has when the still came back too even. Grade: neutral, saturation
  1.0.

**Pairs well with / clashes with.** Pairs with Medium Shot, Over-the-Shoulder, Eye Level, High-Key.
Clashes with Chiaroscuro, Silhouette Shot, Candlelight Naturalism, Neon Noir (all of which are
defined by refusing the fill or the back light).

**Failure modes.** The "interview look" in a drama (fill too bright, back light too hot). A nose
shadow crossing the lip line. In AI stills: the model adds a second key on the fill side and the
face goes flat; cure with "one key light, deep fill shadow" in the prompt and "flat lighting" in
the negative.

**Sources.** `wikipedia/c1ecc9d34e477a7c` (Three-point lighting, cc); `youtube/dd78b5da91d08bbb` (What is three point lighting and WHY do we use it? (Call you, ref); `youtube/600a96456ddd235b` (Lighting 101: Intro to Light Placement, ref)

### High-Key

**What it is.** A lighting scheme with low overall contrast: fill close to the key (1:1 to 2:1),
large soft sources, bright backgrounds, few deep shadows anywhere in the frame, exposure placed so
skin sits half a stop above middle grey. It is a scheme, not a brightness: a high-key frame can be
dim, but its tonal range is compressed toward the highlights. Typical fixtures: book lights or big
silks overhead, white walls as fill, 5600 K daylight balance or clean 4300 K.

**What it reads as.** Safety, comedy, commerce, daytime, honesty. Nothing hides in a high-key
frame, so the audience relaxes; it is why sitcoms, commercials and musicals live here. Pushed
further (overexposed, white sets) it reads as heaven, hospital, or dissociation.

**Canonical examples.** Classic three-camera sitcoms (Friends, Seinfeld). Apple product ads. The
white-on-white dream sequences in THX 1138. Spielberg's interior day scenes in E.T. are high-key
with a soft key and bright windows. The hospital in Punch-Drunk Love's opening is high-key pushed
toward unease.

**On set.** A 12x12 silk or a grid of spacelights overhead, white bounce everywhere, backgrounds lit
to within a stop of the faces, key-to-fill 1.5:1. Keep one small shadow somewhere or the picture
loses its floor.

**In our pipeline.**
- *Still prompt*: "Day time, Daylight (or Fluorescent lighting), Soft lighting, Top lighting,
  Cool colors (or Mixed)" plus "bright, even, low contrast, white walls, airy". Negative: "low-key,
  deep shadows, chiaroscuro, dark, moody, vignette".
- *Clip*: nothing. High-key frames survive i2v well because there is no shadow for the model to
  invent in.
- *Stitch*: lift the shadows (lift +0.04), gamma 1.05, saturation 0.95, no vignette, grain 1%.
  A `light_map` is wrong here; skip it.

**Pairs well with / clashes with.** Pairs with Comedy of Errors, Fish Out of Water, Center Framing,
Pastel Diorama, Undercranking. Clashes with Low-Key, Neon Noir, Dark Night of the Soul beats,
Venetian Blind Shadows.

**Failure modes.** Blown highlights on white walls (the model will clip them and lose texture; ask
for "soft white, textured plaster"). A frame with no anchor shadow reads as a render. Mixing a
high-key still with a low-key `clip_style` tail makes the clip drift darker over its length.

**Sources.** `wikipedia/759ba8159859cddb` (High-key lighting, cc); `wikipedia/0fbd10575b1da845` (Analogous colors, cc)

### Low-Key / Chiaroscuro

**What it is.** The opposite scheme: one dominant source, little or no fill, ratios from 8:1
(3 stops) to 32:1 (5 stops) and beyond, most of the frame below middle grey, highlights small and
placed. Chiaroscuro is the painters' word (Caravaggio, Rembrandt): shape made by the boundary of
light and dark rather than by colour. Typical rig: a single hard or medium-soft key from 60 to 90
degrees off axis, black flags and negative fill on the other side, background allowed to go to
black or lit by one practical.

**What it reads as.** Secrecy, moral weight, interiority, danger. Because the eye is given one
lit thing, attention is total. It is the grammar of noir, horror and prestige drama, and of the
habits block ("Warm 2700K tungsten lamplight only, low-key lighting, deep shadows").

**Canonical examples.** The Godfather's opening office (Gordon Willis: top light, eyes in shadow).
Blade Runner 2049's Wallace scenes (Deakins: one moving source through water). Barry Lyndon's
candle scenes (Alcott). The Night of the Hunter's bedroom with the slanted wall of light.

**On set.** One 1K or 2K through light diffusion at 70 degrees, a 4x4 floppy on the fill side,
background flagged; expose for the lit side of the face and let the rest fall. A small eye light
(a 1x1 LED at 10% near the lens) stops the eyes going dead.

**In our pipeline.**
- *Still prompt*: "Night time, Practical lighting (or Artificial lighting), Hard lighting (or Soft
  lighting for a Rembrandt variant), Side lighting, Warm colors" plus "low-key lighting, deep
  shadows, chiaroscuro, a single lamp, most of the room in darkness". Negative: "daylight, white
  light, flat lighting, bright, cheerful, fill light".
- *Clip*: the proven habits recipe: no light words except the `clip_style` tail ("Low-key lighting,
  deep shadows..."). The model respects a dark still as long as nothing invites it to brighten.
- *Stitch*: `light_map` pool centred on the practical, radius 0.6 to 0.75, floor 0.07 to 0.3
  (v2 used 0.30 to 0.34); `light.dim` for the dying-light arc; grade lift -0.02 so blacks stay
  black after the model's slight lift; grain 2.5%.

**Pairs well with / clashes with.** Pairs with Rembrandt, Split Lighting, Motivated Lighting,
Practical Lights, Negative Fill, Silhouette Shot, Slow Creep, Monster in the House, Corruption Arc.
Clashes with High-Key, Pastel Diorama, Day-Glo Saturation.

**Failure modes.** The model "rescues" a dark face with an invented fill or a second practical
(cure: name the one source, add "fill light, second lamp" to the negative). Shadow noise that the
encoder turns to blocks (keep crf 15 to 18, add grain before encoding so the noise is yours).
Faces in a dim still that the i2v model smooths into masks; render those shots a size larger.

**Sources.** `wikipedia/d3f98fe1b09125a9` (Chiaroscuro, cc); `wikipedia/a5f2ce800788c640` (Low-key lighting, cc); `youtube/d23dbe4a6f4c4720` (How Lighting Ratios Change Moods in Filmmaking, ref); `wikipedia/6c03e1c26d7e495f` (Film noir, cc); `youtube/45a4dbfaf30976cd` (Ultimate Guide to Cinematic Lighting - Types of Light & Gear, ref)

### Rembrandt Lighting

**What it is.** A portrait key placed about 45 degrees off axis and 45 degrees above, so the nose
shadow joins the cheek shadow and leaves a small lit triangle under the far eye, no wider than the
eye and no longer than the nose. Fill is low, 4:1 to 8:1. Named for the painter's self-portraits.
It works at any colour temperature; the geometry is the point.

**What it reads as.** Thought, dignity, a person with an interior. The lit triangle keeps the
shadow side alive, so the face is dark without being hidden. It is the "serious portrait" default
of cinema and of every DP's lighting test.

**Canonical examples.** Most of Gordon Willis's close-ups in The Godfather Part II. Deakins's
single-source interiors in Skyfall's Macau and Shanghai scenes (modern variants). Vermeer-style
window keys in Girl with a Pearl Earring (Eduardo Serra).

**On set.** Key through diffusion at 45/45, raise it until the nose shadow meets the cheek shadow;
move the fill until the triangle is just visible; a small back light optional.

**In our pipeline.**
- *Still prompt*: "Artificial lighting, Soft lighting, Side lighting, Warm colors" plus "Rembrandt
  lighting, a small triangle of light on the shadowed cheek, 45 degree key". The word Rembrandt
  is understood by the text encoder. Negative: "flat lighting, frontal flash, ring light".
- *Clip*: nothing; a turning head will break the triangle and that is correct behaviour.
- *Stitch*: `light_map` floor 0.35 centred slightly off the face toward the key side; grade warm
  split tone (shadows toward 2a1f1a, highlights toward f0d9b5).

**Pairs well with / clashes with.** Pairs with Close-Up, Choker, Low-Key, Motivated Lighting, The
Lie the Character Believes beats. Clashes with Butterfly lighting, High-Key, Under Lighting.

**Failure modes.** Triangle too large (key too frontal: it is just loop lighting). The model
mirroring the key side between two stills of the same scene (fix with "key light from the left"
in every still of that scene and `facing`).

**Sources.** `wikipedia/786f2c46ddc2595c` (Rembrandt lighting, cc); `youtube/fcb86d6930fdc7d4` (The Director of Photography Prompt  Mastering AI Lighting fo, ref)

### Butterfly / Paramount Lighting

**What it is.** The key placed directly on the camera axis and high, 45 to 60 degrees above the
eyeline, so the nose casts a small butterfly-shaped shadow under itself and the cheekbones are
modelled from above. Fill comes from below (a reflector at chest height) so the ratio stays gentle,
2:1 to 3:1. Named for the Paramount glamour portraits of the 1930s. Usually soft, often with a
beauty-dish quality: a hard core with a soft wrap.

**What it reads as.** Glamour, symmetry, a face presented rather than caught. It flatters
cheekbones and hides neck shadow, so it reads as fashion, old Hollywood, or an idol on a stage.
Pushed harder (no under-fill) it becomes an interrogation lamp.

**Canonical examples.** George Hurrell's Paramount stills of Marlene Dietrich. The glamour
close-ups in Sunset Boulevard. Modern beauty commercials. Used deliberately as a cruel light in
Black Swan's mirror scenes (Matthew Libatique).

**On set.** A soft source on a boom directly over the lens, tilted down at 45 to 60 degrees; a
white reflector flat under the chin; back light optional. Watch the eye sockets: if they go dark the
key is too high.

**In our pipeline.**
- *Still prompt*: "Artificial lighting, Soft lighting, Top lighting, Warm colors" plus "butterfly
  lighting, key light high and centred above the camera, soft shadow under the nose, glamour
  portrait". Negative: "side lighting, split lighting, harsh shadows".
- *Clip*: nothing. Centred keys survive head turns well.
- *Stitch*: a centred `light_map` with floor 0.5; grade with lifted mids (gamma 1.08) and a slight
  warm highlight; vignette 15%.

**Pairs well with / clashes with.** Pairs with Center Framing, Close-Up, Secret Identity (the
public face), Pastel Diorama. Clashes with Rembrandt, Split Lighting, handheld documentary looks.

**Failure modes.** Raccoon eyes from a key too high. The model turning a beauty key into a ring
light (flat, catchlight circles): add "ring light" to the negative.

**Sources.** `wikipedia/64b8638a2549779c` (Butterfly (lighting), cc); `web/ac6791ea1631f1e1` (Dramatic Irony - TV Tropes, ref); `web/cdf422aad743bb1b` (Unreliable Narrator - TV Tropes, ref); `youtube/26b94ccd5d5689ca` (THE TREE OF LIFE - Emmanuel Lubezki Cinematography: Finding , ref); `youtube/220881d377fd162d` (Ultimate Guide to Cinematic Lighting Pt. 2 - How to Light Su, ref)

### Split Lighting

**What it is.** The key at 90 degrees to the camera axis, at eye height or slightly above, with no
fill, so a vertical line down the nose divides the face into a lit half and a dark half. Ratio
16:1 or more. It is the extreme of side lighting.

**What it reads as.** Division: two selves, a decision not yet made, a hidden half. It is the most
literal lighting metaphor cinema has, and audiences read it instantly, which is also its danger.

**Canonical examples.** Travis Bickle in Taxi Driver. Vito Corleone's study in The Godfather at
moments. Darth Vader's unmasking in Return of the Jedi. The interrogation scenes in Zodiac
(Harris Savides) use a softer version.

**On set.** A medium-hard source at 90 degrees, flagged so no spill reaches the far side; negative
fill on the dark side; a very faint eye light if the dark eye must still read.

**In our pipeline.**
- *Still prompt*: "Night time, Artificial lighting, Hard lighting, Side lighting, Cool colors (or
  Warm)" plus "split lighting, half the face in darkness, a single source from the side". Negative:
  "fill light, frontal lighting, flat lighting, two light sources".
- *Clip*: a turn toward or away from the light is a strong beat and the model does it well: "the
  person slowly turns their head toward the light". The split will move with the head; that is the
  effect.
- *Stitch*: a `light_map` offset toward the lit side (cx 0.3 or 0.7) with floor 0.1; for Debt
  Lighting (original) step the lit side's gain down per shot.

**Pairs well with / clashes with.** Pairs with Mirror Antagonist, Corruption Arc, Secret Identity,
Reflection Shot, Low-Key. Clashes with High-Key, Butterfly, Comedy of Errors.

**Failure modes.** Over-used, it is a cliché; one shot per film. The model softening the line into
a Rembrandt (add "hard shadow edge" to the prompt). Two singles in a dialogue both split from the
same side, which breaks the 180 logic of the light: mirror the key with the eyeline.

**Sources.** none crawled yet

### Rim / Edge Light

**What it is.** A source behind the subject, usually 135 to 180 degrees from the camera and above,
that lights only the edges: hair, shoulders, the line of a cheek. It is 1 to 2 stops over the key
so the edge reads as a bright line. Often hard, often cooler than the key (5600 K rim against a
3200 K key) so the line separates by colour as well as brightness. Wan's slot word is "Edge
lighting".

**What it reads as.** Separation and presence: the figure is cut out from the dark. On its own,
with no key, it is a silhouette with a halo and reads as mystery or iconography; with a weak key it
reads as night, rain, a doorway behind.

**Canonical examples.** Every backlit smoke shot in Blade Runner. The hallway in Alien. The
rain-soaked rim lights of Se7en (Darius Khondji). Michael Mann's night exteriors in Collateral.

**On set.** A hard unit on a stand behind the subject, flagged off the lens (a lens flare is the
usual mistake), 1 stop over key. Smoke or haze makes the rim visible in the air as well.

**In our pipeline.**
- *Still prompt*: "Edge lighting" as the slot word, plus "rim light outlining the hair and
  shoulders, backlight, cool rim against a warm key". Negative: "frontal lighting, flat lighting".
- *Clip*: the strongest light move the model does well: smoke, breath, steam and hair catch an
  edge light and animate it. The habits smoking shot ("exhales a long cloud of smoke that curls and
  glows in the warm backlight") is this device.
- *Stitch*: none needed; optionally halation 0.6 on the bright edges (threshold 0.85, blur 12 px,
  tint e8a060) in the grade pass.

**Pairs well with / clashes with.** Pairs with Silhouette Shot, Volumetric Light, Low-Key, Neon
Noir, Reveal Move. Clashes with High-Key and Overhead Soft Toplight (which have no edge to make).

**Failure modes.** Rim spilling onto the nose tip (ugly: flag it or ask for "rim light only on the
hair"). The model inventing a light source for the rim and putting a lamp in frame behind the
head. An edge that is in the still but not in the clip because the clip prompt said "backlight
fades"; never mention the rim in the clip.

**Sources.** `archive/c44daeb8adfb71e8` (Notes on the Paranormal, ref); `archive/5339ebaa8f115bea` (Visual Thinking, ref); `archive/f69728fefd6509a8` (Vladimir Propp and the structural analysis of folktales: an , ref); `archive/097d2f6b37115c69` (The thirty-six dramatic situations, ref); `archive/bcef1fa66be9db30` (The Thirty Six Dramatic Situations, ref)

### Motivated Lighting

**What it is.** The rule that every light in the frame appears to come from a source the audience
can see or infer: a window, a lamp, a screen, a fire, a street light. The actual fixture may be a
2K through a window frame or an LED panel coloured to match a phone screen (6500 K bluish), but
its direction, colour and quality agree with the visible cause. The ratio and hardness follow the
source: a bare bulb is hard and warm (2700 K), an overcast window is soft and cool (6500 K+), a
phone is soft, small and blue.

**What it reads as.** Belief. Motivated light is why a frame feels like a place rather than a set.
The audience never names it; they just stop doubting.

**Canonical examples.** Deakins throughout (the single window in Prisoners, the lantern in No
Country for Old Men). Lubezki's natural-light rule on The Revenant. The TV glow scenes in Poltergeist
and in Mr. Robot. The habits block: "Warm 2700K tungsten lamplight only" with the lamp in frame.

**On set.** Put the practical in the frame first, then add the real source from the same direction
and colour, 2 to 3 stops over the practical so the practical reads as the cause without being the
exposure.

**In our pipeline.**
- *Still prompt*: always name the source in the scene: "lit by one warm desk lamp", "a laptop
  screen lights the face from below", "moonlight through a window", then the matching slot words
  ("Practical lighting, Warm colors" / "Moonlight, Cool colors, Soft lighting"). Negative: the
  unmotivated opposite ("studio lighting, daylight" in a night room).
- *Clip*: when the source changes, say so as an action: "the lamp is switched off and the room
  falls to the blue of the screen". The model handles one such change per clip.
- *Stitch*: `light_map` centred on the practical's position (v2: `light_map(W, H, 0.42, 0.40,
  0.72, 0.34)` for the wall-wide plate); the pool's centre must sit where the lamp is in the still.

**Pairs well with / clashes with.** Pairs with everything; it is the ground rule. Clashes only with
deliberately stylised schemes (Neon Noir, Day-Glo) where the source is the style itself.

**Failure modes.** A lamp in frame and a shadow that says the light comes from camera-left (the
model does this; re-seed, or put "light from the lamp on the right" in the prompt). A source colour
that does not match: tungsten lamp, blue light on the face. Two practicals of different colour with
no plan: pick which one keys the face.

**Sources.** `youtube/94036612f26b6770` (Motivated Lighting Examples by Roger Deakins - Cinematograph, ref); `youtube/76d6b6989a45b951` (What is Two-Tone Lighting? | Cinematography Techniques, ref)

### Practical Lights

**What it is.** Light fixtures that are part of the set and visible in frame: table lamps, neon
signs, candles, TV and phone screens, car headlights, string lights. A practical can be the actual
key (the habits block: one desk lamp) or a motivating decoy for a hidden fixture. Dimmers bring
household bulbs to about 2200 to 2700 K; LED practicals are tuned to taste.

**What it reads as.** Place and hour. A practical in frame tells the audience where the light
comes from, what time it is and what kind of room this is, in one object. It also gives the eye a
bright point to rest on and a composition anchor.

**Canonical examples.** The desk lamp in the habits block. The green-shaded lamps of Deakins's
Shawshank library. The neon of Drive (Newton Thomas Sigel) and Enter the Void. Candle flames as
practicals in Barry Lyndon (also the key).

**On set.** Choose bulbs by kelvin, dim to taste, and let the practical be a stop or two under the
face exposure so it glows without clipping; add the hidden source from the same direction.

**In our pipeline.**
- *Still prompt*: "Practical lighting" is the slot word; name and place the object: "a single
  brass desk lamp on the right, its warm pool on the desk", "a neon sign reading nothing, magenta,
  outside the window". Avoid text on signs (the model cannot spell; ask for "an unreadable neon
  sign" or shapes).
- *Clip*: practicals can act: "the lamp flickers very faintly" worked in v2 (S1). A screen may
  "change from white to blue". Never ask for a practical to be switched on precisely at a time;
  that is a stitch gain event.
- *Stitch*: the practical's glow is the `light_map` centre; `light.dim` can take it down to floor
  0.07 (the dying lamp of v2, 16.7 to 17.9 s). A flicker is a per-frame gain curve on the pool
  only, not the whole frame (section on Strobing below).

**Pairs well with / clashes with.** Pairs with Motivated Lighting, Low-Key, Neon Noir, Candlelight
Naturalism, Countdown in Objects (original: a candle practical as the timer). Clashes with Overhead
Soft Toplight when both try to key the face.

**Failure modes.** Clipped bulbs with no glow around them (ask for "soft glow, warm bloom around
the bulb" and add halation in the grade). A practical that moves between stills of the same room
(fix its position in words and keep it in `character`-like reusable text, e.g. `{set}`). Text on a
practical that reads as nonsense.

**Sources.** `youtube/a1abc0fb776b3c17` (Shooting with Practicals | Motivating Light, ref)

### Overhead Soft Toplight (the canopy-style setup)

**What it is.** A large diffused source hung over the whole playing area: a 12x12 or 20x20 silk
with fixtures above it, or a grid of spacelights or LED tubes, so the set is lit from above at
roughly 90 degrees with the diffusion acting as an artificial overcast sky. Ratios on faces are
soft (3:1 to 5:1 from top to under-chin) and the DP then adds negative fill or small keys for
shape. Kelvin as the scene wants; often 4300 to 5600 K to feel like daylight through a skylight.

**What it reads as.** Natural, unlit, "available light": the look of a room with a skylight or a
cloudy day. It frees the actors to move anywhere. On its own it can read as flat and institutional
(supermarkets, offices), which is also a usable meaning.

**Canonical examples.** Lubezki and Terrence Malick's interior approach (Tree of Life) relies on
soft top sources and windows. Deakins's book-light-over-the-set in Fargo interiors. Most modern
streaming dramas use a canopy as the base layer and then sculpt.

**On set.** Rig the silk above the set edge to edge, light it from above with 2 to 6 units, then
cut with floppies on stands around the actors to restore direction; add a soft key where a face
needs a side.

**In our pipeline.**
- *Still prompt*: "Overcast lighting (or Daylight), Soft lighting, Top lighting, Mixed colors"
  plus "soft even light from above, like a skylight, gentle shadows under the brows". Negative:
  "hard shadows, spotlight, dramatic lighting".
- *Clip*: nothing; the most i2v-friendly light there is because there is no shadow geometry to
  break.
- *Stitch*: no `light_map`; a mild vignette (12%) and a soft S-curve (lift -0.01, gain 1.03) so
  the flatness does not read as a render. Grain 1.5%.

**Pairs well with / clashes with.** Pairs with Blocking-heavy scenes, Oner / Long Take, Ensemble
Dynamics, Kishōtenketsu's quiet registers, Pastel Diorama. Clashes with Chiaroscuro, Split
Lighting, Rim Light.

**Failure modes.** Dead eyes (top light leaves the sockets dark: add "catchlight in the eyes").
The model turning "from above" into a visible ceiling fixture in frame. Flat frames that need a
foreground element for depth (doc 07, Foreground Layering).

**Sources.** none crawled yet

### Book Light

**What it is.** A key built by bouncing a hard unit into a white surface (a bounce board, a
muslin) and then passing that bounced light through a diffusion frame in front of it, so the light
is softened twice; the bounce and the diffusion form an open "book". The result is the softest
directional source there is, with a wrap that leaves almost no shadow edge, yet it still has a
direction. Ratios on a face around 2:1 to 3:1 without any fill. Kelvin follows the unit (tungsten
3200 K or daylight 5600 K).

**What it reads as.** Skin, intimacy, closeness: faces look touched rather than lit. It is the
default beauty key in prestige drama and the reason many "natural" interiors look better than
nature.

**Canonical examples.** Deakins is the name most associated with the book light (Skyfall, Sicario
interiors). Bradford Young's close-ups in Arrival. Most Fincher interiors (Jeff Cronenweth) use a
soft wrapped key with heavy negative fill.

**On set.** A 2K or LED bounced into 4x4 foam core, a 4x4 of 216 or grid cloth 1 m in front of
the bounce, the subject 1 to 2 m from the diffusion; add negative fill opposite to bring the ratio
back up if the wrap is too even.

**In our pipeline.**
- *Still prompt*: "Artificial lighting (or Daylight through a window), Soft lighting, Side
  lighting, Warm colors" plus "very soft wrapped key light, gentle gradient across the face, no
  hard shadow edge". Negative: "hard lighting, harsh shadows, flash".
- *Clip*: nothing.
- *Stitch*: a wide `light_map` (radius 1.0, floor 0.55) toward the key side; grade with slightly
  lifted shadows and a warm mid tone.

**Pairs well with / clashes with.** Pairs with Close-Up, Choker, Shallow Focus, Forbidden Love
beats, Negative Fill. Clashes with Hard Light, Venetian Blind Shadows, Strobing.

**Failure modes.** Too soft and the face loses its bones: add Negative Fill. The model reading
"soft" as blur; keep "sharp focus on the eyes" in the still prompt.

**Sources.** none crawled yet

### Hard Light

**What it is.** Light from a small source relative to its distance: the sun, a bare bulb, an open
fresnel, a par. Shadows have crisp edges, specular highlights are small and bright, texture is
exaggerated. Ratios run high unless fill is added. Shadow edge width is a function of source size
over distance; a 15 cm fresnel at 4 m is hard, a 1 m softbox at 1 m is not. Kelvin: noon sun about
5500 K, bare tungsten 2800 K.

**What it reads as.** Heat, exposure, interrogation, truth with no mercy, the desert at noon, a
cell, a stage. Hard light shows every pore and every line; it reads as harsh and honest at once.
Hard light from a low sun also reads as morning or evening.

**Canonical examples.** No Country for Old Men's desert daylight (Deakins). The interrogation room
in The Dark Knight. Sergio Leone's noon standoffs. Wong Kar-wai's bare bulbs in Chungking Express
(Christopher Doyle). The v2 KF_S2A desk still: "Hard amber light, long shadows".

**On set.** An open-face unit or a fresnel at distance, no diffusion, flags to shape; a bounce for
fill if faces must survive. Watch the shadows of the boom and the camera.

**In our pipeline.**
- *Still prompt*: "Hard lighting" as the slot word plus "crisp shadows, strong specular highlights,
  a single bare bulb (or noon sun), long shadows". Negative: "soft lighting, diffused, overcast".
- *Clip*: hard shadows move with the subject convincingly; "the shadow of the hand slides across
  the table" is a workable clause. Do not ask for the light itself to move.
- *Stitch*: contrast up (gain 1.08, lift -0.03), saturation 0.95, no vignette; grain 2%.

**Pairs well with / clashes with.** Pairs with Venetian Blind Shadows, Under Lighting, Survival,
Revenge, Italian Shot, Cowboy Shot, Bleach Bypass. Clashes with Book Light, Butterfly glamour, Pastel
Diorama.

**Failure modes.** Clipped highlights on skin (ask for "textured skin, no blown highlights").
Double shadows (the model adds a second hard source; negative "two shadows, double shadow").
A hard still followed by a clip whose `clip_style` says "soft": keep the tails consistent per film.

**Sources.** `wikipedia/62472258f891be3c` (Hard and soft light, cc); `youtube/b5507d02c422e532` (Director Vs Cinematographer: Who Does What?, ref)

### Negative Fill

**What it is.** Removing light rather than adding it: black flags, floppies, duvetyne or a black
wall placed on the fill side of a subject so the ambient bounce is absorbed and the shadow side
drops 1 to 2 stops. It is how a soft key keeps a high ratio (a book light with negative fill can
reach 8:1 with no visible hardness). It has no kelvin; it is the absence of a source.

**What it reads as.** Shape and seriousness in a soft world. Audiences read it as "well shot"
without knowing why: the face has a dark side even though the light is gentle.

**Canonical examples.** Fincher's whole method (Gone Girl, The Social Network): soft tops, black
sides. Deakins's interiors. Most modern commercial beauty work that still looks dimensional.

**On set.** A 4x4 floppy on the fill side at 1 m, a second one overhead if the ceiling bounces,
black cloth on the opposite wall; meter the shadow side and move the flag until the ratio reads.

**In our pipeline.**
- *Still prompt*: there is no slot word; describe the effect: "the shadow side of the face falls
  into soft darkness, no fill light, deep but soft shadows". Combine with "Soft lighting, Side
  lighting". Negative: "fill light, flat lighting, bright shadows".
- *Clip*: nothing.
- *Stitch*: a `light_map` with cx offset toward the key and floor 0.25 reproduces negative fill on
  a too-even still better than any prompt word. This is the cheapest "cinematic" fix in the kit.

**Pairs well with / clashes with.** Pairs with Book Light, Low-Key, Rembrandt, Overhead Soft
Toplight. Clashes with High-Key by definition.

**Failure modes.** Over-done, the dark side goes to pure black and the taste doctrine (no pure
black) is broken: keep floor at or above 0.07. The model ignoring "no fill" because the still's
room is white; describe dark walls or a dark side of the room.

**Sources.** `youtube/fcb86d6930fdc7d4` (The Director of Photography Prompt  Mastering AI Lighting fo, ref)

### Venetian Blind Shadows

**What it is.** A hard source thrown through a slatted blind (or a cucoloris cut to the pattern) so
parallel bands of light and shadow fall across the face, wall or floor. The bands are hardest when
the source is small and far (a 5K or the sun) and the blind is close to the subject; band spacing
in frame follows the blind's slat pitch times the throw geometry. Often paired with haze so the
bands also show in the air. Kelvin: daylight 5600 K, or sodium orange 2000 K for a street light
version.

**What it reads as.** Entrapment, surveillance, noir, the private office with a secret. The bars
across the face are the oldest visual metaphor for a cage, and the diagonal stripes break the frame
into tension.

**Canonical examples.** Double Indemnity (John Seitz). Blade Runner's Tyrell office and Deckard's
apartment. The Killers (1946). Modern uses in Sin City and in the Mr. Robot apartment scenes.

**On set.** A hard unit outside a real blind, blind slats half open and angled so the bands land
on the face at a diagonal; a little haze (a hazer at low output) to show the beams.

**In our pipeline.**
- *Still prompt*: "Night time (or Day time for a sunlit office), Hard lighting, Side lighting"
  plus "venetian blind shadows across the face and wall, parallel bands of light and shadow, noir,
  slight haze". Negative: "soft lighting, even lighting". The model does this pattern well on walls
  and acceptably on faces; check the storyboard sheet for bands that bend around a nose wrongly.
- *Clip*: the bands move only if the person moves through them, which is a strong beat ("the
  person leans forward into a band of light"). Never ask the blind or the light to move.
- *Stitch*: for a moving pattern (a car passing, a blind swinging) composite a stripe matte over
  the frame: a repeating gradient at the band angle, multiplied at 0.35 to 0.6, translated 2 to 4
  px per frame, gated by the wall matte so it does not cross the actor unless intended.

**Pairs well with / clashes with.** Pairs with Low-Key, Hard Light, Dutch Angle, Monochrome,
Institutionalized, Howcatchem. Clashes with High-Key, Pastel Diorama, Golden Hour.

**Failure modes.** Bands that are soft (source too big; ask for "sharp-edged bands"). Bands on the
face but not on the wall behind, or the reverse, in different stills of one room. Over-use: one or
two shots, or it becomes wallpaper.

**Sources.** none crawled yet

### Neon Noir

**What it is.** Low-key night lighting where the sources are saturated coloured practicals, real
or faked: magenta and cyan tubes, red signs, sodium orange streetlights (around 2000 K), with faces
keyed by one colour and rimmed by its complement. Ratios are noir ratios (8:1 and up) but the
shadows are coloured rather than black because the fill, where it exists, is the second hue. In
grade terms the shadows sit around 1a1030 (deep violet) and the highlights clip toward ff4fd8 or
40e0ff. Haze and wet ground multiply every source.

**What it reads as.** The city at night, desire, danger with style, the 1980s and their revivals,
synthwave. It is noir with the moral blackness replaced by electric colour: still lonely, but lit
by other people's advertising.

**Canonical examples.** Blade Runner (Jordan Cronenweth) and 2049 (Deakins). Drive (Sigel). Only
God Forgives and The Neon Demon (Larry Smith). Enter the Void. John Wick's club scenes. Mr. Robot's
Coney Island scenes.

**On set.** LED tubes gelled or dialled to saturated hues placed as practicals, one hue keying the
face and the complement as rim; a hazer; wet the street; expose for the face and let the practicals
bloom a stop over.

**In our pipeline.**
- *Still prompt*: "Night time, Artificial lighting, Hard lighting (or Soft), Side lighting (and
  Edge lighting), Mixed colors" plus "neon noir, magenta and cyan neon light, wet asphalt
  reflections, haze, deep shadows, cinematic". Negative: "daylight, white light, flat lighting,
  pastel, warm tungsten".
- *Clip*: neon flicker is a legitimate model ask ("the neon sign buzzes and flickers faintly") and
  reflections on wet ground animate well. Keep text off signs.
- *Stitch*: grade split tone, shadows toward 1a1030, highlights toward the dominant hue; halation
  strong (threshold 0.8, blur 18 px, tinted toward the neon hue); vignette 20%; grain 2%.

**Pairs well with / clashes with.** Pairs with Rim Light, Reflection Shot, Complementary Palette,
Slow Burn, Forbidden Love, Dude with a Problem. Clashes with Golden Hour, Candlelight Naturalism,
Pastel Diorama, Analogous Palette (unless the whole piece is one hue).

**Failure modes.** Skin that goes to a flat magenta slab (ask for "skin tones preserved", lower
saturation on skin in the grade with a hue-range mask). The model adding readable signage. A rim
and key of the same hue, which loses the separation: name both hues and which side each sits.

**Sources.** none crawled yet

### Golden Hour / Magic Hour

**What it is.** The hour after sunrise and before sunset when the sun is under about 10 degrees
above the horizon: light is warm (2500 to 3500 K), low, directional, soft-edged by the long
atmospheric path, with long shadows and a sky that acts as a blue fill (so the ratio stays moderate,
about 3:1, with warm key and cool shadow). "Magic hour" in the Malick sense also includes the
twenty minutes after the sun is gone (see Blue Hour).

**What it reads as.** Nostalgia, memory, grace, an ending that is also a gift, romance, the
American pastoral. The warm-cool split flatters every skin tone, which is why it is also the
default of commercials.

**Canonical examples.** Days of Heaven (Néstor Almendros, Haskell Wexler), shot almost entirely at
magic hour. The Tree of Life. Call Me by Your Name. Mad Max: Fury Road's exteriors are graded
toward a permanent golden hour. The v2 tile prompt "slightly faded warm colors" is a photographic
cousin.

**On set.** Schedule the scene for the real hour and rehearse before; or fake it with a 2 K through
CTO (full orange) low and far, a cool bounce from the opposite side, and a long-lens haze. You get
about 40 minutes a day.

**In our pipeline.**
- *Still prompt*: "Sunrise time (or Day time), Sunny lighting, Soft lighting, Side lighting (or
  Edge lighting for backlit hair), Warm colors" plus "golden hour, low warm sun, long shadows, cool
  blue shadows, lens flare". Negative: "overcast, flat lighting, midday, cool white light".
- *Clip*: wind in hair and grass, dust in the light, lens flare drifting as the subject moves: all
  fine. Do not ask the sun to set inside a clip.
- *Stitch*: grade shadows toward 2b3a55 (cool), highlights toward ffd9a0 (warm), saturation 1.05;
  halation mild; a slow `light.dim` over a sequence can fake the sun going down across shots.

**Pairs well with / clashes with.** Pairs with Coming of Age, Voyage and Return, Epilogue Montage,
Full Circle, Wide Shot, Lens Flare, Teal and Orange (its studio cousin). Clashes with Neon Noir,
Fluorescent anything, Monster in the House.

**Failure modes.** Orange skin with no cool shadow (the model saturates; keep "cool blue shadows"
in the prompt). Inconsistent sun direction across stills of one scene (fix "sun low on the left"
in every still). Overuse as a default beauty filter; it means something, so spend it.

**Sources.** `wikipedia/37ba5124b3ffa66e` (Golden hour (photography), cc); `youtube/52139cdefd52db89` (Interview Lighting & Golden Hour!, ref); `web/45b6f0b598d8a8a3` (Video generation prompt guide  |  Gemini Enterprise Agent Pl, ref)

### Blue Hour

**What it is.** Civil twilight: the sun below the horizon, the sky lit by scattered light at
8000 to 12000 K, no direct source, very soft and very cool, with practicals (windows, street lamps
at 2000 to 3000 K) reading as warm points against the blue. Exposure is low; ratios on faces are
flat (1.5:1) unless a practical keys them. It lasts about 20 to 40 minutes.

**What it reads as.** Melancholy, between-states, the end of something, waiting, loneliness in a
city, the moment before a decision. The warm windows against the blue say "other people are home".

**Canonical examples.** Michael Mann's Collateral and Heat exteriors. Moonlight's beach (James
Laxton). Lost in Translation's hotel windows. Blade Runner 2049's opening farm.

**On set.** Shoot during the real window with fast lenses; or fake with a large soft 10000 K
source (LED tubes dialled cool) overhead and warm practicals, and grade the sky.

**In our pipeline.**
- *Still prompt*: "Dawn time, Overcast lighting (or Moonlight), Soft lighting, Top lighting, Cool
  colors" plus "blue hour, deep blue twilight sky, warm lit windows, soft shadowless light, a
  street lamp glowing orange". Negative: "sunlight, warm daylight, golden hour, hard shadows".
- *Clip*: practicals coming on ("one by one, windows light up in the building") is a strong clip
  beat the model does acceptably; cars passing with headlights are fine.
- *Stitch*: grade toward a cool mid (gamma shifted to 24364f), warm highlights preserved on
  practicals by a luminance mask; `light_map` not needed; grain 2.5% (twilight is grainy and
  should look it).

**Pairs well with / clashes with.** Pairs with Slow Burn, Bittersweet Ending, Negative Space,
Scale Contrast, Blue-hour variants of Teal and Orange, Rebirth's lowest point. Clashes with High-Key,
Day-Glo, Comedy of Errors.

**Failure modes.** The model making it night (black sky): insist on "deep blue, not black sky".
Warm practicals turned cool by the grade: mask them. A blue-hour still followed by a clip that
brightens as if dawn is coming; keep "the light does not change" in the clip.

**Sources.** `wikipedia/db62cd7edc6de838` (Blue hour, cc); `wikipedia/37ba5124b3ffa66e` (Golden hour (photography), cc)

### Day for Night

**What it is.** Shooting in daylight and making it read as night: underexposing 1.5 to 3 stops,
filtering or grading toward blue (the convention, not the physics: real moonlight is as warm as
sunlight and only looks blue to our eyes), keeping the sky out of frame or replacing it, and
making sure no shadows say "noon". Modern digital day for night (The Revenant, Fury Road, Nope)
uses infrared-sensitive cameras or heavy grades with the sun as a hard "moon".

**What it reads as.** Night with detail: the audience accepts it when the blacks are deep, the sky
is absent or dark and there is one bright "moon" source; it fails the instant a cloud or a
shadow-free sky is visible. In older films it reads as "old film", a texture of its own.

**Canonical examples.** Fury Road's blue night chase (John Seale, graded from day). Nope's night
scenes (Hoytema, dual-camera infrared). Countless westerns of the 1940s and 50s. The Revenant's
cave and river nights (Lubezki, partly dusk).

**On set.** Shoot with the sun as backlight, underexpose, avoid the sky, add a practical for the
"moon" direction and a warm practical for contrast; finish in the grade.

**In our pipeline.**
- *Still prompt*: easier to ask for night directly: "Night time, Moonlight, Hard lighting, Edge
  lighting, Cool colors" plus "moonlit, deep blue night, strong moon backlight, dark sky". If a
  real daylight photograph must become night (a team's footage), use the stitch, not the model.
- *Clip*: nothing about light.
- *Stitch*: the day-for-night grade: exposure -1.5 to -2.5 stops (gain 0.35 to 0.5), lift -0.05,
  blue shift in mids and shadows (toward 142238), saturation 0.6, highlights clamped to 0.8, add
  a soft `light_map` as the moon pool; sky region masked darker. ffmpeg: `eq=brightness=-0.25:
  saturation=0.6,colorbalance=rs=-0.1:gs=-0.05:bs=0.2`. Grain 3%.

**Pairs well with / clashes with.** Pairs with Survival, Quest exteriors, Wide Shot, Silhouette.
Clashes with anything that needs a visible sky or soft overcast.

**Failure modes.** A visible bright sky (the single give-away). Shadows too short for a moon.
Blue skin: keep a touch of warm on faces with a mask. The model adding stars or a visible moon as
an object when asked for "moonlight": negative "moon in frame, stars".

**Sources.** `wikipedia/c9049eed5c917922` (Day for night, cc)

### Volumetric Light / God Rays

**What it is.** Light made visible in the air by particles: haze, smoke, dust, mist, rain. A hard
source behind or beside the camera axis throws beams that the particles scatter toward the lens;
the beams are brightest when the source is behind the subject (forward scatter), so volumetric
light is almost always a backlight. Beam edges come from whatever interrupts the source: window
mullions, trees, blinds, a doorway. Haze density is measured by how many stops the background
drops; 0.5 to 1 stop is "cinematic haze", 2 stops is fog. Kelvin as the source.

**What it reads as.** The sacred, the remembered, the dusty and the abandoned, depth. God rays in
a church, a forest or a ruin say "something larger than the people"; haze alone says "this is a
film" because it separates planes and softens contrast the way lenses used to.

**Canonical examples.** Deakins's shafts through the barn in Skyfall's Skyfall lodge and in the
Blade Runner 2049 orphanage. Lubezki's forest light in The Revenant and The New World. Gladiator's
wheat field. Every Spielberg flashlight beam (Close Encounters, E.T.).

**On set.** A hazer run until the background drops half a stop, a hard unit behind the subject
aimed toward (not into) the lens, flagged so the direct source is just out of frame; beams need
the haze to be even, so close the doors.

**In our pipeline.**
- *Still prompt*: "Edge lighting" or "Top lighting" plus "volumetric light, god rays through the
  window, visible light beams in haze, dust motes in the light, atmospheric". The model does this
  very well on stills; it is one of its signature competences. Negative: "clear air, flat lighting".
- *Clip*: dust motes drifting and haze slowly moving are excellent i2v asks ("dust drifts slowly
  through the beams of light"). Breath and smoke in a beam, likewise.
- *Stitch*: beams can be added or strengthened as a composite: a soft radial or parallel gradient
  mask from the source position, screen-blended at 0.15 to 0.3 with 20 px blur, gated by the
  window matte; halation on the beams' bright end.

**Pairs well with / clashes with.** Pairs with Rim Light, Low-Key, Wide Shot, Frame Within a Frame,
Rebirth, Reverse Bokeh Reveal (original). Clashes with High-Key, Fluorescent, Screenlife.

**Failure modes.** Haze without a source direction (just milky): name where the beams come from.
Beams that pass through solid objects in the still. Overuse as decoration; the taste doctrine says
one atmospheric effect per piece.

**Sources.** `wikipedia/c2d723b5f48c6561` (Volumetric lighting, cc)

### Under Lighting

**What it is.** The key placed below the subject's eyeline, pointing up: shadows fall upward
(nose shadow on the brow, chin shadow on the cheeks), the pattern the face never has in nature
except by a fire, a pool, a screen or a torch held low. Wan's slot word is "Underlighting". Ratios
are usually high with no fill; the source colour tells the motivation (orange fire 1900 K, blue
screen 6500 K, green dashboard).

**What it reads as.** Wrongness, menace, the campfire ghost story, a face lit by something it is
looking down at. Because the shadows are inverted the brain flags the face as not-quite-human; it
is the cheapest horror light and, motivated by a screen, the modern loneliness light.

**Canonical examples.** Nosferatu and the Universal horrors. Jack Nicholson in The Shining's
bathroom scene (lit from the sink). Every phone-screen close-up in Searching and Unfriended
(screenlife). The dashboard glow on faces in Drive and Collateral.

**On set.** A small source at chest height or lower, aimed up, usually a practical or an LED
coloured to match it; nothing from above; a little edge light if the hair must separate.

**In our pipeline.**
- *Still prompt*: "Night time, Practical lighting (or Firelight), Hard lighting (or Soft for a
  screen), Underlighting, Cool colors (screen) or Warm colors (fire)" plus "lit from below by the
  phone screen, inverted shadows, the rest of the face in darkness". Negative: "top lighting,
  soft fill, daylight".
- *Clip*: a screen's light may change as the clip plays ("the screen light shifts as the person
  scrolls") and firelight may flicker; both are good asks. The habits v4 scrolling-in-bed shot is
  this device.
- *Stitch*: `light_map` centred low (cy 0.75) with floor 0.1; for screen flicker, a per-frame gain
  curve on the pool at 1 to 3 Hz, amplitude 10 to 15%.

**Pairs well with / clashes with.** Pairs with Monster in the House, Screenlife, Dutch Angle,
Choker, Sickly Green, Corruption Arc. Clashes with Butterfly, Golden Hour, High-Key.

**Failure modes.** Monster-face when the scene only wanted loneliness: soften ("Soft lighting") and
lower the ratio. The model putting the source in frame as a lamp on the floor. Blue screen light
on a face in a room whose practicals are warm with no explanation; motivate it.

**Sources.** none crawled yet

### Strobing / Flicker

**What it is.** Light that changes intensity in time: lightning (single flashes of 1 to 3 frames
at 24 fps, random intervals, 6000 to 7000 K blue-white), police lights (alternating red and blue
at 1 to 2 Hz), a failing fluorescent (irregular bursts, greenish 4000 K), a strobe (regular, 4 to
12 Hz), a projector (24 Hz, below perception but felt as shimmer), fire (random 3 to 8 Hz, warm).
The depth of the flicker (how far it drops) and its waveform (square for strobe, sawtooth for a
failing tube, random walk for fire) are the whole vocabulary.

**What it reads as.** Instability, emergency, a mind under strain, violence about to happen,
something electrical that is wrong. Lightning adds the beat of waiting between flashes; police
lights add the two colours of guilt; a failing tube says institution and neglect.

**Canonical examples.** The lightning in Psycho's house and in Frankenstein. The club strobes in
Irreversible and Climax. The fluorescent flicker in Fight Club's office and Joker's stairwell.
Police lights across a face in Heat and in Prisoners.

**On set.** A dimmer board or a flicker box driving a tungsten or LED unit; lightning from a strobe
or a shuttered 5K; police lights from gelled units on a rotator; fire from a flicker box on a warm
LED. Frame rate matters: film at 24 fps aliases with anything near 24 Hz.

**In our pipeline.**
- *Still prompt*: light the still at the flicker's OFF or MID state, never its flash ("a dim
  stairwell under a failing fluorescent tube, greenish light"). Negative: nothing special.
- *Clip*: never ask for flicker; the model's flicker is uncontrolled and reads as a render fault
  ("flickering" is in the standard negative). The one exception is a faint practical flicker on a
  lamp that stays mostly steady (v2 S1: "flickers very faintly").
- *Stitch*: this is a stitch device. A per-frame gain curve applied to the frame or to the
  `light_map` pool: lightning = frames at gain 2.5 to 4 for 1 to 2 frames with a 1-frame tail at
  1.6, intervals random 2 to 6 s (seeded); police = two coloured `light_map` pools alternating at
  1.5 Hz, each gain 1.0 to 1.6, hue tint red (ff3030) and blue (3060ff); failing tube = gain
  random walk between 0.55 and 1.0 with bursts, slight green shift; strobe = square wave at the
  tempo (a 120 bpm strobe is 2 Hz; sync to the beat grid). Keep everything `rand(seed)`.

**Pairs well with / clashes with.** Pairs with Ticking Clock, Hitchcock's Bomb, Dude with a
Problem, Stutter Edit, Smash Cut, Tinnitus Ring, Sickly Green. Clashes with Golden Hour, Book
Light, Kishōtenketsu calm.

**Failure modes.** Flicker that fights the beat grid (sync it or make it clearly random). A flash
that clips the whole frame to white (clamp at 0.95 and add halation instead). Photosensitivity:
keep strobes under 3 Hz and under 10 s unless the piece is for a venue that warns.

**Sources.** `wikipedia/8c5fae8b9c7e96cd` (Flicker fusion threshold, cc); `wikibooks/9debe1492150d4e8` (Movie Making Manual/Post-production/Telecine, cc); `youtube/27ef7694264ab005` (Why Blade Runner still looks like a Billion Bucks, ref); `wikipedia/a0c4ba731f71734e` (Frame rate, cc); `wikipedia/5e066bdd544120b8` (Motion interpolation, cc)

### Candlelight Naturalism

**What it is.** Scenes lit only by flame: candles, oil lamps, a hearth. Candle flame is about
1850 K, very warm; a single candle at 1 m gives roughly 1 lux, so real candlelight needs very fast
lenses (Kubrick's f/0.7 Zeiss on Barry Lyndon), high ISO, or many candles grouped as a soft source
(a three-wick candle cluster was Alcott's trick). Light falls off with the inverse square law, so a
face at 50 cm from the flame is four times brighter than one at 1 m: the geometry of who sits where
is the lighting plan. Ratios are extreme; backgrounds go to black fast.

**What it reads as.** The pre-electric world, intimacy, the painterly (Georges de La Tour,
Rembrandt), the confessional. The unsteadiness of the flame is felt as breath in the frame.

**Canonical examples.** Barry Lyndon (John Alcott): the candle scenes, f/0.7, no fill. The Favourite
(Robbie Ryan) with natural and candle light. Wolf Hall (BBC) lit by candles on fast digital
cameras. The Witch (Jarin Blaschke).

**On set.** Real flames as the key, clustered and placed as blocking demands; a very faint warm
LED fill from the same direction to lift the exposure half a stop if the camera cannot do it;
nothing cool anywhere.

**In our pipeline.**
- *Still prompt*: "Night time, Firelight, Soft lighting, Side lighting (or Underlighting when the
  candle is low), Warm colors" plus "lit only by candlelight, deep warm shadows, painterly, the
  rest of the room in darkness, no electric light". Negative: "electric light, daylight, cool
  light, white light, bright". The model renders candlelit stills beautifully.
- *Clip*: flame movement and its soft flicker on the face is a good i2v ask when phrased as the
  flame's action: "the candle flames sway gently and the light on the face breathes". This is the
  one flicker the model can own, because it is slow and continuous.
- *Stitch*: `light_map` with a small radius (0.4) centred on the candle, floor 0.05 to 0.08
  (the deepest allowed); a slow random-walk gain on the pool (0.9 to 1.0, 1 to 2 Hz) if the model's
  own flicker is too still; grade warm throughout, highlights toward ffd089; grain 3%. Countdown in
  Objects (original): the candle's height is a composited state per shot.

**Pairs well with / clashes with.** Pairs with Low-Key, Rembrandt, Under Lighting, Chiaroscuro,
Forbidden Love, Palimpsest Plot (original, for the oldest era), Analogous Palette. Clashes with
Neon Noir, Fluorescent, High-Key, Teal and Orange.

**Failure modes.** A candle in frame and a face lit from elsewhere (the commonest AI fault:
"lit only by the candle" and negative "second light source"). Clean, noiseless shadows that read
as digital; add grain. Flames with no glow or halo; add halation at threshold 0.9.

**Sources.** none crawled yet

## Lighting plan template

A lighting plan is data in film.json so the stills, the clips and the stitch agree, and so a
reviewer can see the choice. One block per shot, or one default block plus per-shot overrides:

```json
"light_plan": {
  "default": {
    "setup": "Low-Key / Chiaroscuro",
    "source": "one brass desk lamp, right of frame, 2700K",
    "slots": ["Night time", "Practical lighting", "Soft lighting", "Side lighting", "Warm colors"],
    "ratio": "8:1",
    "key_side": "right",
    "practicals": ["desk lamp (in frame)", "phone screen (S3 only, 6500K, Underlighting)"],
    "negative": "daylight, white light, flat lighting, fill light, second lamp, cheerful",
    "stitch": {"light_map": {"cx": 0.62, "cy": 0.45, "radius": 0.7, "floor": 0.3}, "grain": 0.025}
  },
  "overrides": {
    "S3":  {"setup": "Under Lighting", "slots": ["Night time", "Practical lighting", "Soft lighting", "Underlighting", "Cool colors"],
            "source": "the phone screen", "stitch": {"light_map": {"cx": 0.5, "cy": 0.75, "radius": 0.5, "floor": 0.1}, "flicker": {"hz": 2, "depth": 0.12}}},
    "S6":  {"stitch": {"dim": {"from_ms": 16700, "to_ms": 17900, "floor": 0.07}}}
  }
}
```

The still-prompt builder reads `slots` and `source` and puts them first; the negative builder
appends `negative`; the stitch reads `stitch`. `key_side` is checked against each shot's `facing`
so the light does not jump sides across a cut without a reason.

## Matching light across shots

Ten stills from one `style` string will not match on their own; the model re-decides the light
every time. What keeps them together:

1. **Fixed phrases, not synonyms.** The light sentence is written once (`style`) and pasted; every
   still also names the source and its side in the same words ("one brass desk lamp on the right").
   Changing "lamp" to "light" between stills changes the picture.
2. **The slot words first, every time**, in the same order (section 2 of doc 14). Models weight the
   front of the prompt.
3. **Seeds are per still and recorded.** A good still's seed is kept in film.json; a bad one is
   re-rolled in `picks.json`, never by editing the prompt first. Change one thing at a time.
4. **The negative carries the look's opposites** and does not change between stills of one film.
5. **Judge on the storyboard sheet**, all stills side by side at the same size: check key side,
   colour temperature (hold a white object mentally against each), shadow depth, and whether any
   still has a second source. One wrong still is re-seeded; three wrong stills mean the `style`
   string is ambiguous and gets a word added.
6. **Grade last, globally.** The stitch's grade pass pulls the survivors together: same lift and
   gain, same split tone, same grain. A still that is still off after the grade is wrong, not
   "different".
7. **Light arcs are written as data** (`light.dim`, per-shot overrides, Debt Lighting steps), never
   as different prompts, so a change of mind is one number.
