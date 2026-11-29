# 14. Video-model prompting: what a Wan 2.2 clip obeys, and the 5060 Ti recipe

This is the layer between a shot written in film language (docs 06 to 12) and the request sent to
ComfyUI. Everything here was either proven on the habits block renders (v2, 2026-11-24) or read
from the model authors' own files in `corpus/web/` (Wan 2.2 README and `system_prompt.py`, the
lightx2v README, the ComfyUI Wan 2.2 tutorial, Runway's Gen-4 guide, Google's Veo guide,
Hunyuan's and CogVideo's prompt-rewrite system prompts). Where other models differ it says so,
because the same film.json may one day be rendered elsewhere.

## 1. Two kinds of request

**Still (first frame).** Text to image with the 5B TI2V model at one frame, or a real photograph,
or a rendered plate. This is where composition, lens, light and the whole look are decided. Full
cinematic vocabulary belongs here. 60 to 200 words.

**Clip (image to video).** The 14B i2v MoE pair with the 4-step lightx2v LoRAs, from the still.
This is where motion is decided and nothing else. Under 100 words, dynamics only. The still is
part of the prompt: anything already visible must not be described again (Runway: "reiterating
elements that exist within the image ... can lead to reduced motion"; Wan's own i2v rewriter:
"if the user's input already describes elements visible in the image, remove those descriptions").

Splitting the two is why the habits renders looked right: the look was settled on one frame that
could be judged before the GPU spent 20 minutes on it, and the clip was asked for one thing.

## 2. The Wan 2.2 vocabulary (from `wan/utils/system_prompt.py`)

The official T2V prompt rewriter picks at most four of these and puts them FIRST, before the
subject. Use the same words and the same order; they are what the model was tuned to read.

| Slot | Values |
|---|---|
| Time | Day time, Night time, Dawn time, Sunrise time (default Day) |
| Light source | Daylight, Artificial lighting, Moonlight, Practical lighting, Firelight, Fluorescent lighting, Overcast lighting, Sunny lighting (name the source in the scene: window, lamp, screen) |
| Light intensity | Soft lighting, Hard lighting |
| Light angle | Top lighting, Side lighting, Underlighting, Edge lighting |
| Tone | Warm colors, Cool colors, Mixed colors |
| Shot size | Extreme wide shot, Wide shot, Medium wide shot, Medium shot, Medium close-up shot, Close-up shot, Extreme close-up shot (default Medium or Wide) |
| Camera angle | Over-the-shoulder shot, Low angle shot, High angle shot, Dutch angle shot, Aerial shot, Overhead shot (the rewriter drops this slot when the prompt describes a camera move) |
| Composition | Center composition, Balanced composition, Right-heavy composition, Left-heavy composition, Symmetrical composition, Short-side composition (default Center) |

Other rules in that file worth obeying: elaborate the subject (appearance, expression, count,
posture) but never add a subject that was not asked for; no literary mood sentences ("the scene is
full of tension" does nothing); describe how an action unfolds; if there is no action, add a small
one (hair moving, cloth, leaves) and background motion (clouds, wind); if a style is named it goes
first, and for 2D/anime styles drop the cinematic slots; skies become "clear blue sky" to avoid
blown highlights.

The i2v rewriter's rules: keep the dynamic part, simplify the subject to a pointer ("the man", "the
person"), keep and emphasise camera-move phrases exactly as written ("the camera pans up", "the
camera moves from left to right", "the camera pulls back"), and cap at 100 words. Its examples are
one or two sentences: "A black squirrel focuses on eating, occasionally looking around." "A man
speaks, his expressions and gestures changing with the conversation, while the overall scene
remains constant."

## 3. Writing the clip prompt (the recipe that worked)

Derive it from the shot's `verb`, `does`, `action` and `live` fields (doc 15), in this order:

1. **The action, first, as a physical sequence.** "The person slowly raises the cigarette, takes a
   drag and exhales a long cloud of smoke that curls and glows in the warm backlight, their body
   swaying slightly." Physical verbs, a beginning and an end inside the clip's seconds. Never a
   feeling ("he looks regretful"): translate it into what the body does (Runway's "the woman
   smiles and waves" rule).
2. **Secondary motion** that sells the frame: steam, breath, condensation, a flicker, cloth,
   hair, background figures moving slowly. One clause.
3. **Light behaviour**, only if it moves: "the lamp flickers very faintly", "headlights sweep
   across the wall once".
4. **Camera**: "Static camera." or "No camera movement." as the last sentence, every time, unless
   the move is one the model is trusted with (section 5). Note that Wan accepts the negative
   phrasing because it is also in the negative prompt; Runway and Veo want positive phrasing
   ("locked camera, the camera remains still") and Runway does not support negatives at all.
5. **The look tail**: the film's `clip_style` string, short ("Low-key lighting, deep shadows,
   shallow depth of field, 35mm film look, fine grain, cinematic.").

Under 100 words. Pointers not descriptions for the subject. Positional language for two subjects
("the woman on the left nods; the man on the right keeps still"). One scene per clip; no scene
changes, no transformations, no "then the camera cuts to".

The still prompt is the opposite: full description, the Wan slots first, then the subject with
`{character}` substituted, the set, the practicals, then `{style}`. Example that worked (KF_S2A):
"Overhead top-down flat-lay of a messy wooden desk at night lit by one warm desk lamp: an open
bag of potato chips spilling crumbs, a soda can beaded with condensation, crumpled candy wrappers,
and a hand in a charcoal hoodie sleeve resting at the edge of the chip bag. Hard amber light, long
shadows. {style}".

## 4. The negative prompt is the style lock

Wan 2.2 at cfg 1.0 with the lightx2v LoRAs still reads the negative through the low-noise expert
(ComfyUI passes it; the effect is weaker than at cfg 5 but real). The habits negative:

    blurry, low quality, deformed, extra fingers, bad hands, bad anatomy, watermark, text,
    subtitles, daylight, white light, cheerful, oversaturated, cartoon, 3d render,
    flickering, morphing, camera movement, zoom, pan

Three groups, keep all three: quality and anatomy words; the look's opposites (whatever would
break the film's light and mood: here daylight, white light, cheerful); and the two behaviours the
stitch owns (flicker, morph, camera moves). Derive the middle group from `style` by negation for
every new film. For the 5B stills the same negative minus the camera words, plus "collage, border,
frame" when the still is a single photograph.

## 5. What the model can be trusted with

Proven good (v2 renders, his verdict "wonderful"): a seated person breathing and shifting; hands
on objects (chips, a can, a phone), with a second take needed about one time in four; smoke that
curls and glows in backlight; liquid pouring and condensation; a face turning; cloth; a lamp's
faint flicker; slow sway.

Unreliable, do in the stitch instead: any camera move that must land somewhere; holding a wall of
small photographs still (they shimmer or melt; v3 added a fallback for exactly this); digits on a
display (the stitch writes 4:00 AM over whatever the clock shows); text; an exact count of objects;
anything that must match another shot; fast action (hands blur into paddles); slow motion of
people (looks like a frame-rate bug); more than one distinct action per clip.

Camera moves the model does acceptably when asked plainly, in Wan's own phrasing: "the camera
slowly pushes in", "the camera pulls back slowly", "the camera pans slowly to the right", "the
camera slowly circles the subject" (quarter turn at most, single centred subject), "handheld".
Never: dolly zoom, whip pan, crash zoom, roll, a pan that must end on a particular object, a
tracking shot through doorways. Doc 08 has the full table.

## 6. The settings (from `job/models.json`, proven 2026-11-24)

| | 14B i2v (clips, default) | 5B TI2V (stills, fallback clips) |
|---|---|---|
| diffusion models | `wan2.2_i2v_high_noise_14B_fp8_scaled` + `wan2.2_i2v_low_noise_14B_fp8_scaled` (14.3 GB each) | `wan2.2_ti2v_5B_fp16` (10 GB) |
| LoRAs | `wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise` + `..._low_noise` | none |
| VAE / text encoder | `wan_2.1_vae`, `umt5_xxl_fp8_e4m3fn_scaled` | `wan2.2_vae`, same umt5 |
| steps, cfg, shift | 4 (2 high + 2 low), 1.0, 5.0 | 20 (draft 14), 5.0, 8.0 |
| sampler, scheduler | euler, simple | uni_pc, simple |
| fps, size | 16; 1024x576 default, 832x480 draft, 1280x720 hq | 24; 1280x704 (720p for 5B is 1280x704 or 704x1280) |
| frames per clip | up to 81; `(length-1) % 4 == 0` | up to 121 |
| ComfyUI build | portable Nvidia build with Python 3.13 and CUDA 13.0 (RTX 50 series needs it) | same |
| memory | both 14B models swap on a 16 GB card; under 32 GB RAM it runs but slowly | fits 8 GB |

16 fps clips become 24 fps in the stitch with `ffmpeg minterpolate` (`mi_mode=mci`). The 5B model
makes every still and every wall photograph in a few seconds each. Seeds live in film.json per
still and per clip; a bad picture gets a new seed in `picks.json`, never a reworded time.

Why 4 steps works: lightx2v is a step-distillation of Wan (the README calls it a 4-step
distillation with cfg folded in), which is why cfg is 1.0 and the two LoRAs are paired with the
two experts. Quality matched the 20-step 5B renders on people and beat them on hands and smoke.

## 7. Other models, when the same film.json is rendered elsewhere

- **Runway Gen-4** (5 or 10 s from an image): simplicity first, add one element at a time (subject
  motion, camera motion, scene motion, style); positive phrasing only; "the subject" as pointer;
  one scene per generation. Our clip prompt already fits; drop the negative.
- **Veo (Gemini / Vertex)**: a long structured prompt is fine: subject, action, scene, camera angle,
  camera movement, lens/optical effects, style, temporal elements, audio in separate sentences,
  then a negative-prompt field (describe what to avoid as nouns, not "no X"). It names the same
  angles and moves as the spine (eye-level, low-angle, high-angle, bird's-eye, worm's-eye, Dutch;
  static, pan, tilt, dolly, truck, pedestal, zoom, crane, aerial, handheld). Audio can be prompted,
  which this pipeline never relies on.
- **Luma Dream Machine**: camera moves as fixed strings from its camera-motions endpoint ("camera
  orbit left" etc.); language-controlled camera.
- **Hunyuan / CogVideo**: their rewriters add style, lighting and atmosphere when absent and want a
  single flowing paragraph; CogVideo's wants about 100 words in one sentence set.
- **LTX-Video**: wants long, literal, chronological prose describing the clip second by second.
- **Kling, Seedance, Hailuo, Sora**: closed; follow the same split (still decides look, prompt
  decides motion) and test the camera-move vocabulary on one clip before trusting it.

Whatever the model, the stitch still owns cuts, exact-frame events, text and sound. Only the
request builder (`mmb_comfy.py`'s graph functions) changes.

## 8. Related local tooling in the corpus

`corpus/web/`: Wan 2.2 and 2.1 READMEs and system prompts; lightx2v README and quickstart;
ComfyUI Wan tutorials including first-last-frame (`WanFirstLastFrameToVideo`: a clip that starts
on one still and ends on another, the right tool for a match cut or for Inherited Frame), Fun
inpaint, VACE (reference-guided editing and extension), ATI (trajectory-drawn motion); kijai's
WanVideoWrapper README; VideoX-Fun camera control; SkyReels V2 (longer clips); MMAudio (video to
sound effects, royalty-free by construction); Wan2GP (low-VRAM runner). Read the file before
depending on a node: `grep -l '"comfy wan first-last-frame"' corpus/web/*.md`.
