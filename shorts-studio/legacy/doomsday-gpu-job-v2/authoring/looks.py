"""The seven looks of the Doomsday v2 series. One look per Short, so the user can pick the best one.

Each look is all a render needs to know about style:
    figure      how a character is drawn; put in front of every cast identity ("a blocky toy figure with a cube head, ...")
    base        the style words that end every start-frame prompt
    moods       extra light/colour words per shot mood (day, night, dark, epic, memory)
    hero        extra words for a 'hero' shot (the detailed money shot)
    clip        the style words that end every Wan clip prompt
    negative    extra negative words (added to the shared list)
    post        the stitch's finishing filter: none | film | anime | comic | pixel | facet | brick
    captions    how the words are drawn: mode pop (one word) | group (3 words, current one lit) | box (comic caption box)
    voice       Kokoro voice for the narrator
    bpm         the cut grid (24 fps; 80 -> 18 frames a beat, 90 -> 16, 96 -> 15, 120 -> 12)

L1 is the approved baseline (skill shorts-style-blocky-toy): its words are kept verbatim.

v3 (2026-11-29): the owner asked for the characters to stop being polygons and be rendered like the habits job.
V01 and V02 now use L1_live and L2_live (see live() below). L1_blocky and L2_faceted are kept, unused, so either
Short can go back by changing its look= in spec_v2.py.
    figure_line  optional: replaces the sentence "Every character is drawn as <figure>." in a start-frame prompt
    neg_base     optional: replaces NEG_BASE for this look
"""

NEG_CORE = ("real celebrity likeness, uncanny, deformed, extra limbs, extra fingers, "
            "bad anatomy, blurry, low quality, jpeg artifacts, watermark, logo, emblem, text, letters, subtitles, "
            "flickering, morphing, melting")
NEG_BASE = "photorealistic photo, realistic human skin, pores, " + NEG_CORE      # the stylized looks keep realism out
# v3: the live-action looks want realism in, and every drawn or modelled look out (the negative is the style lock).
# "real celebrity likeness" stays: the people are real-looking, never a real actor.
NEG_LIVE = NEG_CORE + (", bad hands, waxy skin, doll, mannequin, cartoon, 3d render, cgi animation, toy, plastic figure, "
                       "low poly, polygons, faceted, blocky, cube head, lego, voxel, anime, illustration, drawing, painting, "
                       "video game, oversaturated")
# The LEGO look is a photograph of real toys, so "photorealistic photo" must NOT be in its negative. What it keeps
# out is people and every other kind of figure.
NEG_BRICK = NEG_CORE + (", human, real person, human skin, human face, human proportions, long limbs, fingers, action figure, "
                        "doll, statue, video game character, minecraft, clay, cartoon, anime, 2d illustration, drawing, "
                        "smooth cgi render, melted plastic")

LOOKS = {
 "L1_blocky": dict(
    title="Blocky toy 3D (the approved baseline)",
    figure="a blocky toy figure with a cube head and simple painted face,",
    base="stylized low-poly 3D toy render, blocky toy characters with cube heads and simple painted faces, smooth matte plastic, shallow depth of field, clean vertical composition",
    moods={"day": "soft warm global illumination, pastel colours",
           "night": "at night, cool blue moonlight and warm window glow, soft shadows",
           "dark": "dark winter night, snow, deep green and charcoal palette, strong green rim light and volumetric green glow, high contrast, cinematic",
           "epic": "dramatic sky, warm explosions and cool rim light, cinematic contrast",
           "memory": "warm golden memory light, soft focus, gentle vignette"},
    hero="detailed stylized 3D character render, game-cinematic quality, heavy cloth and riveted metal, dramatic rim lighting, volumetric light",
    clip="Low-poly toy 3D animation, smooth motion.",
    negative="realistic human face",
    post="none",
    captions=dict(mode="pop", color=(255, 217, 59), hi=(255, 217, 59), stroke=(0, 0, 0), upper=False, y=0.73, size=96),
    tag=dict(bg=(255, 217, 59), fg=(0, 0, 0)), hookbox=dict(bg=(0, 0, 0), fg=(255, 255, 255)),
    voice=dict(kokoro="am_michael", speed=1.05), bpm=96),

 "L2_faceted": dict(
    title="Premium faceted low-poly (polygons, higher finish)",
    figure="a low poly 3D character model built from large visible flat triangular polygons, faceted geometric face and body, realistic proportions,",
    base="low poly 3D render, polygonal art, every surface made of large flat triangular facets with flat shading per facet, visible geometric polygon mesh, faceted low poly environment, clean polished game art, soft studio lighting, ambient occlusion, vertical composition",
    moods={"day": "bright soft studio global illumination, teal and warm orange accents",
           "night": "deep blue night, glowing windows, cyan rim light",
           "dark": "dark emerald and charcoal palette, green volumetric glow, strong rim light",
           "epic": "violet sky, glowing planets, hot orange rim light, epic scale",
           "memory": "warm sepia gradient light"},
    hero="hero shot, intricate faceted armour detail, dramatic god rays",
    clip="Faceted low-poly 3D animation, clean geometric shading, smooth motion.",
    negative="cube heads, toy, lego, voxel, minecraft, smooth shading, 2d illustration, drawing, cartoon outline",
    post="facet",
    captions=dict(mode="group", color=(255, 255, 255), hi=(64, 224, 208), stroke=(10, 14, 30), upper=True, y=0.72, size=84),
    tag=dict(bg=(64, 224, 208), fg=(8, 12, 28)), hookbox=dict(bg=(8, 12, 28), fg=(255, 255, 255)),
    voice=dict(kokoro="am_adam", speed=1.02), bpm=90),

 "L3_feature": dict(
    title="Feature-film stylized 3D (rendered nicely)",
    figure="a stylized 3D animated feature film character with expressive cartoon proportions,",
    base="high-end stylized 3D animated feature film still, hand-sculpted expressive characters, soft subsurface skin, rich fabric and metal textures, cinematic lighting, shallow depth of field, vertical composition",
    moods={"day": "warm sunlight, soft bounce light, vivid colour",
           "night": "moonlit blue night, warm candle and window light",
           "dark": "snowy night, deep green and charcoal, green magical glow, volumetric fog",
           "epic": "stormy sky, golden lightning, dramatic volumetric light",
           "memory": "warm golden storybook light, gentle vignette"},
    hero="hero shot, intricate riveted iron and heavy cloth detail, god rays",
    clip="Stylized 3D animated film, expressive acting, smooth cinematic motion.",
    negative="low poly, blocky, flat shading, anime",
    post="film",
    captions=dict(mode="group", color=(255, 255, 255), hi=(140, 255, 150), stroke=(0, 0, 0), upper=False, y=0.74, size=80),
    tag=dict(bg=(20, 60, 36), fg=(255, 255, 255)), hookbox=dict(bg=(0, 0, 0), fg=(140, 255, 150)),
    voice=dict(kokoro="bm_george", speed=0.97), bpm=80),

 "L4_gamecine": dict(
    title="Game-cinematic 3D (trailer quality, versus energy)",
    figure="a heroic stylized CG game character,",
    base="epic AAA game cinematic trailer still, Unreal Engine 5 render, stylized realism, detailed armour and cloth, dramatic rim light, volumetric smoke and sparks, high contrast, anamorphic lens flare, vertical composition",
    moods={"day": "harsh daylight, dust in the air",
           "night": "night, cold blue key light, orange fires",
           "dark": "dark green and steel palette, emerald energy glow, heavy shadows",
           "epic": "storm clouds, golden lightning, debris in the air, slow-motion feel",
           "memory": "desaturated flashback grade"},
    hero="hero shot, extreme detail, low angle, god rays",
    clip="AAA game cinematic, powerful dynamic action, debris and sparks, smooth motion.",
    negative="cartoon, toy, low poly, anime, flat colours",
    post="film",
    captions=dict(mode="pop", color=(255, 255, 255), hi=(255, 60, 60), stroke=(0, 0, 0), upper=True, y=0.74, size=104),
    tag=dict(bg=(200, 20, 30), fg=(255, 255, 255)), hookbox=dict(bg=(200, 20, 30), fg=(255, 255, 255)),
    voice=dict(kokoro="am_onyx", speed=1.0), bpm=96),

 "L5_anime": dict(
    title="2D anime (cel-shaded)",
    figure="an anime character drawn in clean cel-shaded 2D style,",
    base="2D anime key visual, cel-shaded, clean bold line art, flat colours with crisp hard shadows, detailed painted anime background, dynamic composition, studio anime quality, vertical composition",
    moods={"day": "bright blue sky, vivid colours",
           "night": "night city, neon glow, deep blue shadows",
           "dark": "dark green and black palette, glowing green magic, dramatic shadows",
           "epic": "speed lines, glowing energy, dramatic sky",
           "memory": "soft pastel watercolour flashback"},
    hero="hero shot, detailed anime illustration, glowing eyes, dramatic lighting",
    clip="2D anime animation, cel-shaded, smooth limited animation.",
    negative="3d render, cgi, photorealistic, low poly, plastic",
    post="anime",
    captions=dict(mode="pop", color=(255, 255, 255), hi=(255, 255, 255), stroke=(220, 30, 120), upper=True, y=0.74, size=96),
    tag=dict(bg=(220, 30, 120), fg=(255, 255, 255)), hookbox=dict(bg=(255, 255, 255), fg=(220, 30, 120)),
    voice=dict(kokoro="af_heart", speed=1.05), bpm=96),

 "L6_comic": dict(
    title="2D motion comic (ink, halftone, panels)",
    figure="a comic book character drawn with bold black ink outlines,",
    base="comic book panel illustration, bold black ink outlines, flat colours, halftone dot shading, dramatic comic composition, Jack Kirby energy, vertical composition",
    moods={"day": "bright primary colours",
           "night": "deep blue and purple night colours",
           "dark": "green and black palette, crackling green energy",
           "epic": "explosive energy bursts, Kirby crackle",
           "memory": "faded yellowed paper colours"},
    hero="splash page, highly detailed inking, dramatic foreshortening",
    clip="Motion comic, subtle animated comic panel, gentle movement.",
    negative="3d render, cgi, photorealistic, low poly, plastic, smooth gradients",
    post="comic",
    captions=dict(mode="box", color=(0, 0, 0), hi=(0, 0, 0), stroke=(0, 0, 0), upper=True, y=0.80, size=64),
    tag=dict(bg=(255, 230, 0), fg=(0, 0, 0)), hookbox=dict(bg=(255, 230, 0), fg=(0, 0, 0)),
    voice=dict(kokoro="bm_lewis", speed=1.0), bpm=90),

 "L7_pixel": dict(
    title="Pixel art (retro game)",
    figure="a 16-bit pixel art sprite character,",
    base="16-bit pixel art scene, retro video game style, crisp pixels, limited colour palette, detailed pixel background, vertical composition",
    moods={"day": "bright sunny palette",
           "night": "night palette, glowing windows",
           "dark": "dark green and black palette, glowing green pixels",
           "epic": "explosions, pixel lightning",
           "memory": "sepia palette"},
    hero="detailed pixel art boss sprite, big and imposing",
    clip="Pixel art game animation, simple sprite motion.",
    negative="3d render, cgi, photorealistic, smooth gradients, blurry, HUD, user interface, score counter, game text",
    post="pixel",
    captions=dict(mode="pop", color=(120, 255, 120), hi=(120, 255, 120), stroke=(0, 0, 0), upper=True, y=0.74, size=88),
    tag=dict(bg=(0, 0, 0), fg=(120, 255, 120)), hookbox=dict(bg=(0, 0, 0), fg=(255, 255, 255)),
    voice=dict(kokoro="am_puck", speed=1.08), bpm=96),
}


def live(base, title, film):
    """v3. The live-action film look: real people, real cloth and metal, the render look of the habits job
    (`habits-gpu-job`: "low-key lighting, deep shadows, shallow depth of field, 35mm film look, fine grain, cinematic",
    negative "cartoon, 3d render"). Same models, same sizes, same steps as before: only the words change.

    It keeps `base`'s captions, name tag, hook box, voice and tempo, so a Short's cut times do not move when its
    picture changes from a drawn look to this one."""
    keep = {k: v for k, v in LOOKS[base].items() if k not in ("step", "retime", "cast", "lead", "lead_empty")}   # never stepped, never minifigures
    return dict(
        keep, title=title,
        figure="a real person filmed in live action,",
        figure_line=("Everyone is a real live-action actor with natural skin and real hair in a practical costume; "
                     "robots, creatures and magic are photoreal visual effects."),       # short: 5B prompts stay near 160 words
        base=("photorealistic live-action film still, real actors, natural skin texture, real cloth and metal, "
              "shallow depth of field, %s, cinematic, vertical composition" % film),
        moods={"day": "soft natural daylight, gentle contrast, true-to-life colour",
               "night": "night, cool moonlight and warm practical lamps, low-key lighting, deep shadows",
               "dark": "low-key lighting, deep shadows, dark green and charcoal palette, green practical glow and green rim light, haze in the air",
               "epic": "stormy dramatic sky, warm firelight and cool rim light, dust and embers in the air, high contrast",
               "memory": "warm golden-hour light, soft focus, faded film colour, gentle vignette"},
        hero="hero shot, extreme costume detail, riveted iron and heavy woven cloth, dramatic rim light, volumetric light",
        clip="Realistic live-action film footage, natural motion, shallow depth of field, %s, cinematic." % film,
        neg_base=NEG_LIVE, negative="", post="film")


def live_id(look):
    """L3_feature -> L3_live (build_v2.py --live)."""
    return look if look.endswith("_live") else look.split("_")[0] + "_live"


# V08, added 2026-11-29: the owner asked for "lego charachters and lego set ... the stopmotion/animation style".
# A brickfilm: minifigures on a brick-built set, photographed like a tabletop miniature. Two keys are new and are
# read by the stitch (job/stitch.py):
#     step    hold every picture this many frames (2 = "on twos", 12 poses a second); the camera steps with it
#     retime  "nearest": bring the 16 fps clip to 24 with real model frames only, no motion-interpolated in-betweens
# Captions, name tags and the hook title are drawn after the step, so they stay smooth.
LOOKS["L8_brick"] = dict(
    title="LEGO stop-motion (brickfilm, shot on twos)",
    figure="a LEGO minifigure,",
    # 2026-11-29, second pass. The owner saw the first V08 frames: "this is horrible, i meant like lego", with a photo
    # of a real minifigure (grey printed mask face, dark green hood piece, cloth cape, green printed torso with a brown
    # belt, grey arms and legs, C-shaped hands). The first pass described people ("a towering man in an iron mask")
    # and only then said "LEGO minifigure", and its negative carried "photorealistic photo", which is what a picture
    # of a real toy is. Now: the prompt opens with `lead`, every character in the film has a minifigure of its own
    # written part by part (`cast`), and the negative keeps people out, not photographs.
    lead="Macro photograph of genuine LEGO minifigures on an official LEGO playset.",
    lead_empty="Macro photograph of a model built from genuine LEGO bricks.",     # a shot with no character in it
    cast={
     "DOOM":    ("a LEGO minifigure with a light grey head printed with a stern metal mask face, a dark green hood piece, a dark green cloth cape, a green printed tunic torso with a brown belt, light grey arms and legs", "the minifigure in the green hood and cape"),
     "SAM":     ("a LEGO minifigure with a brown head and a printed determined face, a short black hair piece, a white and blue printed flight suit torso, white wing pieces on its back, holding a round red, white and blue shield piece", "the minifigure with wings and a round shield"),
     "CYCLOPS": ("a LEGO minifigure with a brown hair piece, a red visor printed across its eyes, a dark blue printed suit torso and dark blue legs", "the minifigure with the red visor"),
     "CHARLES": ("a bald LEGO minifigure with a printed kind old face and a brown printed suit torso, seated in a small wheelchair built from LEGO pieces", "the bald minifigure in the wheelchair"),
     "MAGNETO": ("a LEGO minifigure with a dark red helmet piece, a printed stern old face, a dark red cloth cape and a red and purple printed torso", "the minifigure in the red helmet and cape"),
     "THOR":    ("a LEGO minifigure with a long blond hair piece, a printed bearded face, a silver and black printed armour torso and a red cloth cape, holding a LEGO axe piece", "the blond minifigure with the axe"),
     "SENTINEL": ("a giant robot built from purple and magenta LEGO bricks, many times taller than a minifigure, with a flat silver face and glowing eyes", "the giant purple brick-built robot"),
    },
    figure_line="All are genuine LEGO minifigures with cylindrical heads, C-shaped hands and short blocky legs.",
    base=("real LEGO toys, a set built from LEGO bricks with visible studs on a studded baseplate, glossy plastic, "
          "shallow depth of field, stop-motion brickfilm frame, vertical composition"),
    neg_base=NEG_BRICK,
    moods={"day": "bright soft daylight from a window, clean primary colours",
           "night": "night scene lit by small warm practical lights, deep blue shadows",
           "dark": "dark set, deep green and charcoal bricks, green glow from translucent green bricks, strong rim light",
           "epic": "dramatic backlight, orange glow from translucent orange bricks, loose bricks and studs in the air, high contrast",
           "memory": "warm golden light, soft focus, gentle vignette"},
    hero="hero macro shot, extreme close detail, tiny scratches and reflections on the plastic, dramatic rim light",
    clip="Stop-motion brickfilm animation of genuine LEGO minifigures and bricks, small jerky frame-by-frame movements, stiff plastic, nothing bends.",
    negative="smooth fluid motion, motion blur",
    post="brick", step=2, retime="nearest",
    captions=dict(mode="group", color=(255, 255, 255), hi=(255, 213, 0), stroke=(16, 24, 48), upper=True, y=0.73, size=88),
    tag=dict(bg=(218, 41, 28), fg=(255, 255, 255)), hookbox=dict(bg=(255, 213, 0), fg=(16, 16, 16)),
    voice=dict(kokoro="af_bella", speed=1.05), bpm=96)

FILM_35 = "35mm film look, fine grain"                                    # the habits job's words, verbatim
FILM_ANA = "anamorphic lens look, teal and amber colour grade, fine grain"
LOOKS["L1_live"] = live("L1_blocky", "Live-action film, 35mm (the habits job's render look)", FILM_35)
LOOKS["L2_live"] = live("L2_faceted", "Live-action film, anamorphic trailer grade", FILM_ANA)
for _k in ("L3_feature", "L4_gamecine", "L5_anime", "L6_comic", "L7_pixel", "L8_brick"):     # not used unless asked: build_v2.py --live
    LOOKS[live_id(_k)] = live(_k, "Live-action film, 35mm (%s's captions and tempo)" % _k, FILM_35)


def still_style(look, mood, hero=False):
    L = LOOKS[look]
    parts = [L["hero"]] if hero else []
    parts += [L["base"], L["moods"].get(mood, "")]
    return ", ".join(p for p in parts if p)


def negative(look, still=False):
    L = LOOKS[look]
    n = L.get("neg_base", NEG_BASE) + (", " + L["negative"] if L["negative"] else "")
    return n + (", collage, border, frame, split screen" if still else ", camera movement, zoom, pan")
