---
name: shorts-kit
description: Technical reference for the blocky-3D Shorts kit - the story.json schema, the JSON stage director (sets, cast, actions, cameras, fx, moods), the character library, the HUD types, the finish and mix rules, and how to add characters, sets and bespoke scenes or debug a render. Use whenever writing a story.json, adding to the kit, running RUN_SHORT/RUN_BATCH, or fixing a render problem.
---

# Shorts kit reference (blocky engine look)

Kit root holds `RUN_SHORT.ps1`, `RUN_BATCH.ps1`, `config.json` (this PC's paths), `kit\`, `shorts\<ID>\story.json`, `series\`, `out\`.
Look = the saved "lightsaber at 18" reel: R6 toy people (cube head with a 2D face sticker, box limbs), Eevee raytracing, emissive glow, bounded fog, DOF; bloom/grade/grain added in post.

## story.json
```json
{"id": "D03", "series": "DOOMSDAY FILES", "part": 3, "parts": 10, "min_sec": 61.5,
 "title": "...", "hook_title": "LINE 1|LINE 2 (green)", "fps": 24, "size": [1080, 1920],
 "voice": {"engine": "qwen3", "speaker": "Aiden", "base_instruct": "...", "fallback_kokoro": "bm_lewis"},
 "hud": {"type": "gauge", "label": "MULTIVERSE", "unit": "%"},
 "music": {"caption": "...", "bpm": 120, "key": "C minor", "lifts": ["s05", "s11"], "drop_out": ["s17"]},
 "shots": [ {"id": "s01", "line": "...", "instruct": "delivery note", "accent": "word",
             "stage": {...} | "scene": "bespoke_name", "hud": 86, "pause_after": 0.25,
             "tag": "NAME LABEL", "stamp": "#1", "card": "TOP|BIG", "flash": "green|red|white|blue",
             "sfx": ["boom@0.3", "whoosh@0"]} ]}
```
- `hud.type`: `meter` (VILLAIN<->HERO, values -1..1), `gauge` (labelled draining bar, 0..100), `counter` (LABEL + number), `none`. Value per shot in `hud` (carry forward).
- `card` on a shot blurs the frame and puts text over it; the last shot's card is the cliffhanger ("NEXT: PART 4|TITLE").
- `accent` words turn green, or red if they are villain words (villain, wrong, catch, hunt, crashing...).
- SFX names: hit hit_low hit_soft whoosh boom rumble magic ignite wind crowd riser swell record_stop stomp drone_in drone_low.
- `min_sec`: timing pads the final card so the video is never shorter (61.5 for monetisation).

## Stage director (`kit/stage.py`): a shot with no new code
```json
{"set": "tva_office", "mood": "tva", "frame": "medium", "cam": "push", "angle": 0, "lens": 35,
 "cast": [{"who": "loki", "at": [-1.4, 0], "turn": 20, "face": "smirk", "face_b": "angry", "do": ["talk", "face@0.6"]}],
 "fx": ["portal@0,8,6"], "focus": 0, "key": 1400, "rim": 900}
```
- **sets:** studio latveria lab tibet tva_office end_of_time void mansion retro_city nursery battlefield wakanda nyc_street plaza space battleworld castle_hall
- **moods:** day dusk night dark cosmic memory tva void red studio
- **frame:** ecu close medium full wide epic (camera distance comes from cast size and spread). **cam:** static push pull orbit crane tilt_up drift punch low_push whip
- **actions** (`name@t`, t = 0..1 of the shot; `#rrggbb` colour for glow): idle talk point wave arms_up cheer arms_cross look_up look_down turn_cam shocked fight float fly walk:x,y run:x,y kneel sit_throne glow_hands nod shake_head facepalm shrug dance face (swap to face_b)
- **fx:** portal@x,y,z snow embers rift earths earths_collide explosion@t timeline_tree magic_circle@x,y beam@6 numbers throne crib machine (+ `machine_blow: t`) holo_table@x,y baby@x,y,z flash@t lightning
- Characters face -Y toward a camera at negative Y; `turn` rotates them (positive = their left).
- **cast** (`kit/cast.py`): victor victor_kid victor_scar cynthia monk doom reed sue johnny ben franklin galactus surfer loki sylvie hwr mobius tva steve steve_old peggy cap_steve sam bucky yelena thor shuri namor antman deadpool wolverine cassandra profx magneto cyclops beast mystique nightcrawler gambit strange clea sentinel civ_a..d kid
- **faces:** neutral angry shout worried shock smirk smile stern (+ `_goatee`, `_kid` variants picked automatically).

## Bespoke scenes (`kit/scenes.py`, used via `"scene"`)
mask_close mask_red mask_split doom_turn balcony earths_collide earths_explode nyc_rift heroes_argue hall_map battleworld_reveal battleworld card_secretwars sentinel franklin end_card. Write one when a shot needs choreography the director can't express; signature `def name(N):` builds and animates over N frames.

## Adding to the kit
- **Character:** one entry in `CHARS` (shirt, pants, skin, hair short|long|swept|grey_sides, hair_color, cape, belt, sash, scale, kid) plus an `EXTRAS` function for props (helmet, horns, shield, visor...). Face style: '' normal, 'goatee', 'kid', None = masked.
- **Set:** a `set_<name>(mood)` function in stage.py added to `SETS`. Keep sets around the origin, characters stand near y=0..6.
- **Always look-test** before a long render: `python kit/stage_test.py specs.json [frame]` (env RES=270x480 SAMP=6 for speed) -> work/stagetest/sheet.jpg, or `python kit/look_test.py` for bespoke scenes.

## Motion, cuts and sets (defaults added 2026-11-30 after user feedback)
- **In-shot cuts:** any stage shot longer than `cut_every` (50 frames, ~2 s) is split into 2-3 camera angles via
  timeline markers: main framing -> single on the `focus` character -> wider low angle. `"cuts": false` turns it off
  (use for a deliberate long hold). Bespoke scenes must do their own cuts.
- **Motion defaults:** the focus character gets `talk` if the writer only gave `idle`; drifting light motes in every
  set without particles (`mote_color`); handheld camera on every move. `"motion": false` turns these off.
  Still, give every shot a real action (point, fight, walk, glow_hands, shocked, look_up...) and/or an fx event.
  Aim for 2+ things moving in every frame: a character, the camera, and the world (particles, flicker, a prop).
- **Sets need foreground, midground and background inside the narrow 9:16 slice:** something big straight behind
  the cast (a building, a machine, a throne, a portal), lights or glows that move, and a few props near the feet.
  Change the location every 2-4 shots; a set in more than 1/3 of the shots loses the viewer.
- **Hook defaults:** shot 1 gets a white flash, the hook title slams in (1.5x -> 1x in 0.15 s, shown 2.0 s,
  `hook_sec`), and `boom` + `whoosh` hit on frame 1 unless the shot has its own `sfx`. Every other cut gets a soft
  tick (`"cut_sfx": false` in the story to disable).
- **Pacing defaults:** `LEAD` 0.06 s before the line, `pause_scale` 0.6, voice target `wps` 3.3.

## Why D01-D10 came out worse than K01 (read before writing any story.json)
K01 was 12 hand-built `scenes.py` shots, each composed for its line and look-tested one by one. D01-D10 were ~160 shots
written in one pass through the generic stage director and batch-rendered with no look test. Result: bland script,
empty settings, glitchy overlaps. The code now guards against the mechanical part; the rest is on the writer:
- **Spacing:** characters need >= 5 units between them (arms out are ~4 wide). `stage.py` now slides anyone closer
  sideways and stops walks short of others (it prints `stage: moved ...`), but place them right in the first place.
  Group shots of 4+: use `wide`, or stagger depth (y) so they do not form one tight row.
- **Framing:** `close`/`ecu` are for ONE person. The camera now fits every cast member across the 9:16 width plus
  10 % headroom; `push` moves 6 %, not 20 %.
- **Settings read only straight behind the cast.** A vertical frame sees a narrow slice (about +-6 units at the cast,
  +-20 at 60 units back). Put the set's big shapes there, not off to the sides. Fog <= 0.007 (0.015 turned every
  red/dark set into a flat coloured room). f-stop is now 4-8 for close..wide so the set stays sharp.
- **Every line gets an image, not a person standing.** Use a prop/fx, a bespoke scene, a location change or a shot-size
  change. No set in more than ~1/3 of the shots; never 3 shots in a row with the same set + frame.
- **Gate before any batch:** `python kit/preview.py <SHORT>` renders one frame of every shot (~2-3 min) into
  `shorts/<SHORT>/preview.jpg` and prints the lint (`kit/lint_story.py`). K01 lints at 0 warnings; ship nothing over
  ~3 warnings, and look at the sheet for empty backgrounds, cropped heads and overlaps.
- Power cuts: a resumed shot deletes its last frame first (it may be half-written). `RESUME_ON_BOOT.ps1` reopens an
  unfinished batch at logon when it is in the Startup folder.

## Hard-won rules
- Eevee: never a world-wide volume (kills sun and sky). Fog is a bounded box (`sky(..., volume=, vol_box=, vol_center=)`). Sky gradient = Geometry Incoming x -1.
- Sun `rot=(60,0,-35)` lights the camera side; Z near 180 backlights everything.
- Blender output path needs a trailing separator (`render.filepath = dir + '\\'`) or frames land in the parent folder.
- Stage cameras use `sensor_fit='VERTICAL'`, 36 mm, so the framing math holds.
- Emission > ~8 on large objects washes out under bloom; big glowing spheres must shrink back fast.
- Qwen voice: check pitch with librosa.pyin; target ~115-130 Hz for the calm story narrator ("Aiden").
- Speech ~2.55 words/s inside lines; trim `pause_after` (x0.6) if a Short feels slow overall.
- Render cost on a 5060 Ti: ~1 s/frame at 1080x1920, 48 samples; voice ~1 min/line (2 takes); music ~1 min.
