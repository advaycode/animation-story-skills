"""Doomsday Shorts: every episode, shot by shot. This file is the source of truth.

tools/build.py expands it into frame-exact GPU jobs (jobs/<id>/film.json), shot lists,
voice-over scripts and captions. Edit here, rebuild, never hand-edit the generated files.

STYLE A  "In this town" blocky 3D fable. 80 BPM, 1 beat = 0.75 s = 18 frames at 24 fps.
  A(beats, size, source, does, cam, vo="", sfx="", music="", look="day", note="")
    size    EWS WS MS MCU CU ECU INS CARD
    source  wan    Blender still -> Wan 2.2 i2v 14B clip (performance, cloth, snow, light)
            plate  Blender still only; all motion is the stitch's camera move
            hero   Wan 2.2 TI2V 5B still (detailed final form) -> Wan i2v clip
            card   white all-caps words on black, made in the stitch
    does    what is on screen and what moves. CAPS words are cast/set ids from the tables below.
    cam     push_s push_m push_f pull_s pull_m pull_f roll_l roll_r static  (stitch ops on overscan)
    vo      the narrator's words in this shot (word-by-word captions are made from it)
    sfx     "name@beat" list, beat offset inside the shot (0 = first frame)
    music   cue tag (see MUSIC in the bible): bed, build, cut, drop, swell, sad, drone, hit, none
    look    day | night | dark (the reveal palette) | memory (warm vignette)

STYLE B  "in 1 minute" chibi 2D, wordless, 120 BPM, 1 beat = 0.5 s = 12 frames.
  B(beats, cast, bg, action, fx="", cam="static", music="", trans="cut", note="")
    cast    chibi rig ids; poses are written into action
    fx      comic stickers and sound, "STICKER@beat" (stickers are drawn, sound is from soundkit)
    trans   cut | whip_l | whip_r | walk_in | flash
"""

def A(beats, size, source, does, cam, vo="", sfx="", music="", look="day", note=""):
    return dict(style="A", beats=beats, size=size, source=source, does=does, cam=cam,
                vo=vo, sfx=sfx, music=music, look=look, note=note)

def B(beats, cast, bg, action, fx="", cam="static", music="", trans="cut", note=""):
    return dict(style="B", beats=beats, cast=cast, bg=bg, action=action, fx=fx, cam=cam,
                music=music, trans=trans, note=note)

# ---------------------------------------------------------------------------------------------
# STYLE A cast: blocky toy people. Every description is used verbatim in still and clip prompts.
# Shared body: cube head, short box torso, block arms and legs, simple painted face (dot eyes,
# line brows, swap mouths). No logos, no emblems, no real actor likeness anywhere.
# ---------------------------------------------------------------------------------------------
CAST_A = {
 # the recurring town kids: our running gag (Gus always gets the joke)
 "PRIYA":  "a blocky toy girl with a cube head, two black hair puffs, a yellow raincoat",
 "MARCUS": "a blocky toy boy with a cube head, a short afro block, round glasses and a red sweater",
 "GUS":    "a small round-faced blocky toy boy with a cube head, messy orange hair block, a striped green shirt two sizes too big",
 # E01 Doom
 "VICTOR_KID":  "a small blocky toy boy with a cube head, neat black hair block, pale face, serious eyes, a too-big dark green scarf",
 "VICTOR_TEEN": "a lanky blocky toy teenager with a cube head, black hair block, serious eyes, a dark green scarf and a grey coat",
 "VICTOR_HOOD": "a lanky blocky toy figure in a deep dark green hood pulled low, face hidden in shadow, grey coat",
 "MOTHER":      "a gentle blocky toy woman with a cube head, long dark hair block, a dark green shawl, kind smile",
 "REED_TEEN":   "a tall blocky toy teenager with a cube head, neat brown hair block, a blue sweater, holding papers",
 "REED_ADULT":  "a tall blocky toy man with a cube head, brown hair with grey temples, a plain blue jumpsuit with no emblem",
 "DOOM":        "a towering armoured figure in a riveted dark grey iron mask with narrow eye slits and full iron plate armour, under a heavy dark green hooded cloak",
 # E02 Snap
 "TONY":        "a blocky toy man with a cube head, a dark goatee block, in chunky red-and-gold armour with a glowing round chest light",
 "PETER_KID":   "a small blocky toy boy with a cube head, brown hair block, a red hoodie and a backpack",
 "PETER_TEEN":  "a blocky toy teenager in a red-and-blue suit with a simple web pattern and a full mask with white eyes",
 "THANOS":      "a giant blocky purple toy man with a ridged square chin, gold armour pieces and a golden glove set with six coloured stones",
 # E03 Loki
 "LOKI":        "a slim blocky toy man with a cube head, long black hair block, a long green coat and a gold headband with two small horns",
 "LOKI_KING":   "a slim figure in a flowing dark green robe and a tall golden crown with two long curved horns, regal and calm",
 "MOBIUS":      "a blocky toy man with a cube head, grey hair and grey moustache blocks, a brown suit and tie",
 "CLERK":       "a blocky toy office clerk in a grey uniform with an orange baton",
 "PURPLE_MAN":  "a smiling blocky toy man in a long purple robe, sitting at a desk with an apple",
 "SYLVIE":      "a blocky toy woman with a blond hair block, small broken horns and a dark cape",
 # E04 Incursions
 "STRANGE":     "a blocky toy man with a cube head, black hair with grey sides, a small goatee, a blue tunic and a red high-collared cape",
 "STRANGE_DARK":"a blocky toy man like STRANGE but in a black cape with a pale face and dark eye shadows",
 "CLEA":        "a blocky toy woman with long purple-black hair, a dark cosmic cloak with starry lining, holding a short violet glowing blade",
 # E05 Fantastic Four
 "REED":        "a tall blocky toy man with a cube head, brown hair with grey temples, a blue suit, an arm that stretches like rubber",
 "SUE":         "a blocky toy woman with a cube head, short blond hair block, a blue suit",
 "JOHNNY":      "a blocky toy young man with a cube head, blond hair block, a blue suit, flames dancing on his shoulders",
 "BEN":         "a huge blocky toy man built from orange rock bricks, a heavy brow, blue shorts",
 "FRANKLIN":    "a tiny blocky toy toddler with a round head block and a white onesie",
 "SURFER":      "a sleek silver blocky figure standing on a silver surfboard, mirror-smooth",
 "GALACTUS":    "a colossal blocky giant in purple and dark blue armour with a tall two-horned helmet, eyes glowing",
 # E06 Thunderbolts
 "VALENTINA":   "a sharp blocky toy woman with a black bob hair block, a white blazer and dark sunglasses",
 "YELENA":      "a blocky toy woman with a cube head, blond hair in a low bun, a black tactical vest",
 "RED_GUARDIAN":"a big bearded blocky toy man in a too-tight red suit with a gold star on the chest",
 "WALKER":      "a blocky toy man with short blond hair, a dark blue and white tactical suit and a round shield",
 "GHOST":       "a blocky toy figure in a grey hooded suit with a mask, flickering like a bad signal",
 "BUCKY":       "a blocky toy man with long dark hair, stubble, a black jacket and a silver metal arm",
 "BOB":         "a shy blocky toy man with messy blond hair, a pale hospital gown",
 "SENTRY":      "a blocky toy man with blond hair in a gold-and-white suit, glowing with golden light",
 # E07 X-Men
 "CHARLES":     "a bald blocky toy man in a tweed jacket sitting in a wheelchair, warm smile",
 "ERIK":        "an older blocky toy man in a dark red cape and a dented purple-red helmet",
 "CYCLOPS":     "a blocky toy man with brown hair and a ruby-red visor across his eyes",
 "MYSTIQUE":    "a blocky toy woman with blue scaly skin and slicked red hair",
 "NIGHTCRAWLER":"a blocky toy man with dark blue skin, yellow eyes and a long pointed tail",
 "BEAST":       "a big blocky toy man covered in blue fur, small glasses",
 "GAMBIT":      "a blocky toy man in a brown trench coat holding a glowing pink playing card",
 "DEADPOOL":    "a blocky toy man in a red suit with a black-and-red mask with white eyes, two swords on his back",
 "WOLVERINE":   "a stocky blocky toy man in a yellow-and-blue suit with metal claws, big hair",
}

SETS_A = {
 "TOWN_SQUARE":  "Sixteen Hills town square: cobblestones, pastel blocky houses with flower boxes, a fountain, bunting between lamp posts",
 "RADIO_TOWER":  "an old iron radio tower on a grassy hill above the town, a small wooden phone booth with a brass telephone at its foot",
 "BOOTH":        "inside a small wooden phone booth with a brass candlestick telephone and a little window",
 "VICTOR_ROOM":  "a small bare bedroom at night, one candle, a framed photo on a bedside table",
 "WORKSHOP":     "a cramped attic workshop full of copper coils, wires, pinned blueprints and a tall copper antenna machine",
 "STAGE":        "a small school stage with red curtains, a podium and a crowd of blocky townsfolk",
 "GATE":         "the iron town gate in a stone wall at the edge of town",
 "SNOW_ROAD":    "a snowy road leading away from the town toward dark mountains",
 "RIDGE_CASTLE": "a snowy ridge above the town at dusk with a dark stone castle flying green banners",
 "WALL_STARS":   "a long brick wall in the square painted with gold stars of every size",
 "BATTLEFIELD":  "a ruined field of rubble under a purple sky",
 "CLOCK_TOWER":  "a tall green-and-gold clock tower over the square, brass gears visible behind the glass clock face",
 "TIME_OFFICE":  "a beige retro office full of filing cabinets, orange lamps and pneumatic tubes",
 "END_CASTLE":   "a lonely castle at the end of a long bridge in a starry void",
 "LOOM":         "a gigantic glowing machine of gears and golden threads in a vast hall",
 "RIVER":        "a wide river at dusk with a stone bridge, identical blocky towns mirrored on both banks",
 "RETRO_TOWN":   "a retro-futurist 1960s town with chrome fins, a monorail, round buildings and a rocket on a launch pad",
 "RETRO_HOME":   "a cosy retro 1960s living room with an orange couch, round lamps and a big window",
 "CITY":         "a big blocky city with a tall glass tower and a torn empty billboard",
 "DARK_ROOM":    "a tiny dark room with one dim lamp",
 "SCHOOL_HILL":  "a big old stone mansion school on a green hill above a small town, autumn trees",
 "VOID":         "a vast desert of forgotten things: sand dunes, a giant skull, broken signs, wrecked cars",
}

# ---------------------------------------------------------------------------------------------
# STYLE A EPISODES
# ---------------------------------------------------------------------------------------------
A01 = dict(
 id="A01", slug="doom-calling", style="A",
 title="Who is Doctor Doom? (the boy the town turned away)",
 hook_line="In this town, once a year, the old radio tower lets you call someone you lost.",
 narrator="VICTOR", voice=dict(kokoro="bm_george", speed=0.95, pitch=1.0, chatterbox_exaggeration=0.55),
 second_voices={"REED": dict(kokoro="am_adam", speed=1.0)},
 release="2026-12-03",
 facts=[
  "Doom's origin here follows the COMICS (Victor von Doom: lost his mother young, built a machine to reach her, "
  "Reed Richards warned his numbers were wrong, the explosion scarred his face, he returned to rule Latveria). "
  "The MCU has not shown Doom's origin; the description must say 'the comics version'.",
  "The Fantastic Four: First Steps mid-credits scene shows Doom with Sue's son Franklin, four years after the film. "
  "Franklin is the 'boy who can rewrite the world' (a reality-warper in the comics).",
  "Avengers: Doomsday, December 18, 2026.",
 ],
 shots=[
  # --- the rule (0-6 s)
  A(3,"EWS","plate","TOWN_SQUARE at golden afternoon; RADIO_TOWER on the hill behind; townsfolk queue at the booth","push_s",
    vo="In this town, once a year,", sfx="wind@0,birds@0", music="bed"),
  A(4,"MS","wan","an old blocky toy woman in the BOOTH lifts the brass receiver to her ear; a soft gold glow pulses from the earpiece; she smiles","push_m",
    vo="the radio tower lets you call someone you lost.", sfx="phone_ring@0.5"),
  # --- three examples, the third is the joke (6-13 s)
  A(2,"MCU","wan","PRIYA in the BOOTH laughs and wipes a happy tear, receiver at her ear","push_s",
    vo="Priya talked to her grandad."),
  A(2,"MCU","wan","MARCUS in the BOOTH holds the receiver out; tiny gold sparks puff out of it in time with a bark; he grins","push_s",
    vo="Marcus talked to his dog.", sfx="bark_soft@1"),
  A(2,"MCU","wan","GUS in the BOOTH holds a fishbowl under one arm and presses the receiver to the glass, waiting hopefully","push_s",
    vo="Gus called his goldfish."),
  A(2,"CU","plate","GUS's face: flat, disappointed eyes; the receiver silent; one bubble rises in the empty bowl","static",
    vo="It didn't pick up.", sfx="bubble@1", music="cut"),
  # --- who (13-15 s)
  A(3,"MCU","wan","VICTOR_KID stands alone at the back of the queue in the TOWN_SQUARE, looking up at the tower, perfectly still while others chatter","push_s",
    vo="My name is Victor.", music="bed"),
  # --- the want (15-22 s)
  A(3,"INS","plate","VICTOR_ROOM: a framed photo of MOTHER beside a candle; VICTOR_KID's small hand rests on the frame","push_s",
    vo="Mum was taken when I was small.", look="night"),
  A(4,"MS","wan","VICTOR_KID alone in the BOOTH at night presses the hook again and again; the earpiece stays dark; frost on the window","push_m",
    vo="The tower never once put me through.", sfx="click@0.5,click@1.5,click@2.5,static_hiss@0", look="night"),
  A(2,"CU","plate","VICTOR_KID's face lit by a cold blue streetlamp, jaw set, eyes narrowing","push_f",
    vo="So I built my own.", look="night", music="build"),
  # --- the build (22-30 s)
  A(2,"INS","wan","blocky toy hands twist copper wire round a coil on the WORKSHOP bench; sparks spit","static",
    sfx="spark@0.2,spark@1.2", look="night"),
  A(2,"MS","wan","VICTOR_TEEN bolts a tall copper antenna machine together in the WORKSHOP, blueprints everywhere","pull_m",
    vo="Bigger than the tower.", look="night"),
  A(3,"MS","wan","REED_TEEN in the WORKSHOP doorway holds VICTOR's blueprint and points at one line of numbers, worried","push_m",
    vo="Reed, the genius, checked my numbers.", look="night"),
  A(2,"CU","wan","REED_TEEN looks up from the page and shakes his head slowly","push_s",
    vo="[REED] Victor, this will blow.", look="night"),
  A(2,"CU","plate","VICTOR_TEEN snatches the blueprint back, eyes hard","push_f",
    vo="I didn't listen.", look="night", music="cut"),
  # --- the explosion (30-36 s): silence, then the first big hit
  A(2,"MS","wan","VICTOR_TEEN pulls a big brass lever; the copper machine hums and its coils light up green one by one","static",
    sfx="hum_rise@0", look="night", music="none"),
  A(1,"ECU","wan","the machine's green core flickers and turns white-hot","push_f",
    sfx="crackle@0", look="night", music="none"),
  A(2,"WS","plate","exterior: the attic window blows out in a burst of green-white light over the sleeping town, shingles flying (stitch: 2-frame white flash at the cut)","pull_f",
    sfx="BOOM@0,debris@0.5", look="night", music="hit"),
  A(3,"CU","plate","VICTOR_TEEN on the WORKSHOP floor in smoke, one hand over half his face, embers floating","push_s",
    vo="It burned my face.", sfx="ringing@0", look="night", music="none"),
  # --- shunned (36-47 s)
  A(3,"WS","wan","TOWN_SQUARE by day: townsfolk stop and stare as VICTOR_HOOD walks through; a child steps behind a parent","push_s",
    vo="The whole town stared.", music="sad"),
  A(2,"MCU","plate","VICTOR_HOOD tugs the green hood lower over his face","push_s",
    vo="So I hid it."),
  A(3,"MS","wan","STAGE: the mayor hangs a gold medal on REED_TEEN, confetti falls, the crowd claps; VICTOR_HOOD stands alone at the very back","pull_m",
    vo="Reed got a medal.", sfx="applause@0"),
  A(3,"WS","wan","the GATE creaks shut in falling snow; VICTOR_HOOD stands outside it with a small bag as two guards turn away","push_s",
    vo="I got the gate.", sfx="gate_clang@2", look="night", music="drone"),
  # --- the motto (47-52 s)
  A(3,"MCU","plate","memory: MOTHER ties the green scarf around VICTOR_KID's neck and smiles","push_s",
    vo="Mum said, the world forgets those who kneel.", look="memory"),
  A(3,"WS","wan","VICTOR_HOOD walks away down the SNOW_ROAD toward dark mountains, scarf blowing, town lights behind him","pull_m",
    vo="So I never knelt.", sfx="steps_snow@0", look="night"),
  # --- time skip (52-56 s)
  A(2,"CARD","card","20 YEARS LATER","static",
    vo="Twenty years later,", music="swell"),
  A(3,"EWS","wan","RIDGE_CASTLE at dusk: a tall cloaked silhouette stands on the ridge above the town; rows of blocky iron soldiers behind him; snow falling","push_m",
    vo="I came home.", look="dark"),
  # --- the reveal (56-67 s): the look switches to the detailed final form
  A(2,"WS","wan","the GATE bursts open inward in a gust of snow and green light","static",
    sfx="BOOM@0", look="dark", music="drop"),
  A(4,"MS","hero","DOOM walks slowly through the open GATE toward camera, cloak heavy with snow, green light behind him","push_s",
    look="dark"),
  A(2,"CARD","card","YOU SAW A SCAR","static", vo="You saw a scar,", look="dark"),
  A(2,"MCU","hero","DOOM raises one armoured hand; green energy crackles between his fingers","push_m",
    vo="and shut the gate.", sfx="crackle@0", look="dark"),
  A(2,"CARD","card","DOOM RETURNS","static", vo="Doom returns.", look="dark"),
  A(2,"WS","wan","TOWN_SQUARE at night in snow: townsfolk drop to their knees one after another in a wave toward camera","pull_m",
    vo="Now you kneel.", sfx="kneel@0,kneel@0.5,kneel@1,kneel@1.5", look="dark"),
  # --- the callback (67-71 s)
  A(3,"MS","wan","REED_ADULT stands alone among the kneeling crowd, not kneeling, staring up","push_s",
    vo="Reed was right about the numbers.", look="dark", music="drone"),
  A(2,"CU","hero","DOOM's iron mask fills the frame; green light flickers behind the eye slits","push_f",
    vo="He was wrong about me.", look="dark"),
  # --- tease + loop (71-78 s)
  A(4,"INS","wan","inside the BOOTH at night: an armoured green-gloved hand lifts the brass receiver; the earpiece glows green","push_m",
    vo="Now I'm calling a boy who can rewrite the world.", sfx="phone_ring_low@1", look="dark"),
  A(3,"EWS","plate","RADIO_TOWER glowing green at night above the snowy town, every window dark","pull_m",
    vo="In this town, once a year, you get one call.", look="dark"),
  A(2,"CARD","card","THIS YEAR, DOOM IS CALLING","static",
    vo="This year, Doom's calling.", sfx="ring_cut@1.5", look="dark", music="none"),
 ])

A02 = dict(
 id="A02", slug="the-snap", style="A",
 title="The Snap, explained (Infinity War + Endgame)",
 hook_line="In this town, every hero gets a star on the old wall.",
 narrator="PETER", voice=dict(kokoro="am_puck", speed=1.0, pitch=1.04, chatterbox_exaggeration=0.6),
 release="2026-12-06",
 facts=[
  "Infinity War (2018): Thanos collects the six Infinity Stones and snaps; half of all life turns to dust, Peter Parker included.",
  "Endgame (2019): five years later the Avengers reverse it; Tony Stark takes the stones and snaps, ending Thanos's army, and dies.",
 ],
 shots=[
  A(3,"EWS","plate","WALL_STARS on a sunny day, kids playing in front","push_s",
    vo="In this town, every hero gets a star on the wall.", sfx="birds@0", music="bed"),
  A(2,"MCU","wan","PRIYA paints a small gold star on the wall with a brush, proud","push_s", vo="Priya got one for saving a cat."),
  A(2,"MCU","wan","MARCUS stands beside a medium star holding up a small trophy","push_s", vo="Marcus, for the spelling bee."),
  A(2,"MCU","wan","GUS paints his own star, tongue out in concentration, paint everywhere","push_s", vo="Gus painted his own."),
  A(2,"CU","plate","a lopsided dripping gold star with GUS's name scrawled under it","static", vo="Doesn't count.", sfx="drip@1", music="cut"),
  A(3,"WS","plate","the biggest star on WALL_STARS, glowing red-gold, the size of a door; TONY stands under it, arms crossed, smirking","push_m",
    vo="Mr. Stark's was the biggest.", music="bed"),
  A(3,"MS","wan","TONY ruffles PETER_KID's hair in front of the wall; both grin","push_s",
    vo="My name is Peter. He was teaching me to earn one."),
  A(3,"EWS","wan","the sky over TOWN_SQUARE turns purple; THANOS stands on the hill, the golden glove raised","push_m",
    vo="Then a giant came for six shiny stones.", music="build", look="dark"),
  A(3,"WS","wan","BATTLEFIELD: blocky heroes charge toward the purple giant, dust and sparks","pull_m",
    vo="Everyone fought.", sfx="battle@0", look="dark"),
  A(2,"CU","wan","THANOS's golden glove; the fingers press together","push_f",
    vo="We lost.", look="dark", music="cut"),
  A(1,"ECU","plate","the glove's fingers snap; white flash (stitch: 2-frame flash)","static", sfx="SNAP@0", look="dark", music="none"),
  A(3,"MS","wan","PETER_KID stares at his hands as they crumble into gold dust from the fingertips; TONY reaches for him","push_s",
    vo="Half the town turned to dust.", look="dark", music="none"),
  A(2,"CU","plate","PETER_KID's face half-faded into drifting dust, eyes wet","push_s", vo="Me too.", look="dark"),
  A(3,"WS","plate","WALL_STARS grey and half dark, the square empty, leaves blowing","pull_m",
    vo="For five years, half the stars went dark.", sfx="wind@0", music="sad"),
  A(3,"WS","wan","the grey stars on WALL_STARS light back up gold one by one, left to right","push_m",
    vo="Then they brought us back.", sfx="chimes@0", music="swell"),
  A(2,"MS","wan","PETER_KID re-forms out of swirling gold dust on the grass, blinking","push_s", sfx="whoosh@0"),
  A(3,"EWS","wan","BATTLEFIELD: two blocky armies collide; glowing portals open behind the heroes","pull_f",
    vo="And everyone came home to fight.", sfx="battle@0", music="drop", look="dark"),
  A(2,"MS","wan","TONY, armour scorched, holds up his own red-gold glove set with six glowing stones","push_m",
    vo="But only one of us could end it.", look="dark", music="cut"),
  A(1,"ECU","plate","TONY's glove fingers snap; gold flash","static", sfx="SNAP_DEEP@0,BOOM@0.3", look="dark", music="none"),
  A(3,"MS","plate","TONY sits against a rock, smiling tiredly; PETER_KID kneels beside him","push_s",
    vo="Mr. Stark snapped back.", look="dark", music="sad"),
  A(3,"CU","plate","PETER_KID holds TONY's still hand, crying","push_s", vo="And he never got up.", look="dark"),
  A(3,"WS","wan","night: PETER_TEEN sits on top of WALL_STARS beside the biggest star, which glows softly","push_s",
    vo="His star's still the biggest on the wall.", look="night", music="drone"),
  A(2,"MS","wan","PETER_TEEN looks out over the dark town; the mask fabric ripples in the wind","push_m", vo="But tonight,", look="night"),
  A(3,"EWS","wan","on a far hill a green light burns; the silhouette of a cloaked, masked figure stands against it","push_f",
    vo="someone new is coming.", look="dark"),
  A(2,"CARD","card","AND NO MR. STARK","static", vo="And there's no Mr. Stark this time.", look="dark"),
  A(2,"EWS","plate","WALL_STARS on a sunny day (the opening frame, for the loop)","push_s",
    vo="In this town, every hero gets a star.", music="none"),
 ])

A03 = dict(
 id="A03", slug="loki-holds-time", style="A",
 title="Why Loki is holding the multiverse (Loki S1 + S2)",
 hook_line="In this town, the clock tower keeps everyone's story on time.",
 narrator="LOKI", voice=dict(kokoro="bm_lewis", speed=0.97, pitch=1.0, chatterbox_exaggeration=0.5),
 release="2026-12-09",
 facts=[
  "Loki S1: the TVA arrests a Loki variant; Sylvie kills He Who Remains at the end of time and the timeline branches into a multiverse.",
  "Loki S2: the Temporal Loom cannot hold the branches; Loki takes the timelines in his hands and sits at the end of time holding them together.",
 ],
 shots=[
  A(3,"EWS","plate","CLOCK_TOWER over the TOWN_SQUARE on a bright morning","push_s",
    vo="In this town, the clock tower keeps everyone's story on time.", sfx="tick@0,bell@2", music="bed"),
  A(2,"MCU","wan","PRIYA checks a pocket watch, smiles and hurries off with her school books","push_s", vo="Priya's never late."),
  A(2,"MCU","wan","MARCUS jogs past checking a pocket watch, out of breath","push_s", vo="Marcus is always early."),
  A(2,"MCU","wan","GUS shakes his pocket watch and holds it to his ear, puzzled","push_s", vo="Gus's watch runs backwards.", sfx="tick_reverse@0"),
  A(2,"CU","plate","GUS's pocket watch, hands spinning the wrong way","static", vo="He's fine.", music="cut"),
  A(3,"MS","wan","LOKI on a ladder nudges the big CLOCK_TOWER hands forward with a long pole, grinning","push_m",
    vo="My name is Loki. I used to steal minutes.", music="bed"),
  A(3,"MS","wan","TIME_OFFICE: two CLERK figures grab LOKI by the arms and march him past the filing cabinets","pull_m",
    vo="So the Time Office arrested me.", sfx="stamp@1"),
  A(2,"MCU","wan","MOBIUS slides a thick file across a desk, eyebrows raised","push_s", vo="They showed me every ending I'd ever had."),
  A(2,"CU","plate","LOKI reading the file; his grin falls","push_s", vo="None of them were good."),
  A(3,"MS","wan","END_CASTLE: PURPLE_MAN sits at a desk eating an apple, smiling, a single gold thread running through his hands","push_m",
    vo="At the end of time, one man kept every story on one road.", look="night"),
  A(2,"WS","wan","SYLVIE strikes; a green flash knocks the desk over and the thread snaps","static",
    vo="Then somebody let go.", sfx="zap@0", look="night", music="cut"),
  A(3,"EWS","wan","golden threads burst out of END_CASTLE in every direction and split into branches across the stars","pull_f",
    vo="And every story split into a thousand.", sfx="BOOM@0", music="build", look="night"),
  A(3,"MS","wan","LOOM overheating: red light, sparks, CLERK figures running","push_m",
    vo="The old machine couldn't hold them.", sfx="alarm@0", look="dark"),
  A(2,"MS","wan","LOKI flickers between three spots in a blur, stumbling","static", vo="I tried to fix it.", sfx="slip@0,slip@1", look="dark"),
  A(2,"CU","plate","LOKI's face, sweating, resolve forming","push_f", vo="Again and again.", look="dark", music="cut"),
  A(3,"WS","wan","LOKI walks alone down a long glowing bridge toward the exploding LOOM, threads swirling around him","push_s",
    vo="So I stopped running.", look="dark", music="none"),
  A(2,"MS","wan","LOKI raises both hands; the broken golden threads stream into his palms and turn green","push_m",
    sfx="BOOM@0", look="dark", music="drop"),
  A(4,"WS","hero","LOKI_KING sits on a throne at the end of time; glowing green threads spread out from him like the branches of an enormous tree into the stars","pull_m",
    look="dark"),
  A(2,"CARD","card","I HOLD EVERY THREAD","static", vo="I hold every thread,", look="dark"),
  A(2,"CARD","card","SO YOU GET YOUR STORY","static", vo="so you get your story.", look="dark"),
  A(2,"MCU","wan","MOBIUS on a park bench on a sunny day looks up at the sky, half smiling","push_s",
    vo="Mobius doesn't even know.", look="day", music="sad"),
  A(3,"CU","hero","LOKI_KING's face on the throne, alone; a single tear catches green light","push_s",
    vo="It's lonely, holding up a world.", look="dark"),
  A(2,"ECU","wan","one glowing green thread in the dark turns black from its tip","push_f", vo="But lately,", sfx="creak@0", look="dark", music="drone"),
  A(3,"WS","wan","dozens of green threads are pulled taut toward one point where a green-cloaked masked figure stands in shadow","push_m",
    vo="something is pulling the threads together.", look="dark"),
  A(2,"EWS","plate","CLOCK_TOWER, its hands spinning fast","push_s",
    vo="In this town, the clock keeps your story on time.", sfx="tick_fast@0"),
  A(2,"CARD","card","FOR NOW","static", vo="For now.", music="none"),
 ])

A04 = dict(
 id="A04", slug="incursions", style="A",
 title="What is an Incursion? (Doctor Strange + the multiverse)",
 hook_line="In this town, every house has a twin across the river.",
 narrator="STRANGE", voice=dict(kokoro="am_michael", speed=0.97, pitch=0.98, chatterbox_exaggeration=0.5),
 release="2026-12-10",
 facts=[
  "Multiverse of Madness: Strange meets his variants; Earth-838's Illuminati explain that universes collide.",
  "Mid-credits: Clea tears into Strange's world and tells him he caused an incursion (two universes colliding and destroying each other), and he follows her.",
 ],
 shots=[
  A(3,"EWS","plate","RIVER at dusk, the stone bridge in the middle, mirrored towns on both banks","push_s",
    vo="In this town, every house has a twin across the river.", sfx="water@0", music="bed"),
  A(2,"MCU","wan","PRIYA waves across the water; a PRIYA with pink hair waves back from the far bank","push_s", vo="Priya's twin has pink hair."),
  A(2,"MCU","wan","MARCUS stares across at a MARCUS wearing a gold crown who waves regally","push_s", vo="Marcus's twin is a king."),
  A(2,"MCU","wan","GUS waves at his twin: an upright goldfish in a tiny suit waving a fin","push_s", vo="Gus's twin is a fish."),
  A(2,"CU","plate","GUS shrugs","static", vo="Still taller.", music="cut"),
  A(3,"MS","plate","a wooden sign at the bridge showing two little houses touching, crossed out in red (stitch draws the sign art)","push_m",
    vo="One rule. Twins must never touch.", music="bed"),
  A(3,"MS","wan","STRANGE steps onto the bridge, hands glowing orange","push_m",
    vo="My name is Stephen. I'm a wizard. I broke that rule.", sfx="magic_hum@0"),
  A(3,"WS","wan","on the bridge STRANGE meets STRANGE_DARK; both glow; they circle each other","static",
    vo="I met my other selves. A lot of them.", sfx="magic_hum@0"),
  A(2,"MS","wan","STRANGE opens an orange ring portal and pulls something through it","push_s", vo="I kept crossing to fix things.", sfx="portal@0"),
  A(3,"EWS","wan","across the RIVER a twin house leans over the water until its roof touches its twin; where they touch the sky cracks red","push_f",
    sfx="crack@1", music="none", look="dark"),
  A(2,"ECU","plate","red cracks spread across the sky like broken glass","static", sfx="glass@0", look="dark"),
  A(3,"WS","wan","both towns fall toward each other and crumble into red light and dust","pull_m",
    vo="When twins touch, both towns die.", sfx="BOOM@0", music="hit", look="dark"),
  A(2,"CARD","card","AN INCURSION","static", vo="They call it an incursion.", look="dark"),
  A(3,"MS","wan","CLEA steps out of a tear in the air in front of STRANGE, her violet blade glowing","push_m",
    vo="Then a woman tore through the sky and told me,", sfx="tear@0", music="drone", look="night"),
  A(2,"CU","plate","CLEA's face, stern, pointing at STRANGE","push_s", vo="you caused one.", look="night"),
  A(2,"CU","plate","STRANGE's face, stunned","push_f", look="night", music="none"),
  A(3,"WS","wan","STRANGE and CLEA step together into a swirling purple portal","pull_m",
    vo="So now I'm fixing it.", sfx="whoosh@0", look="night", music="swell"),
  A(3,"EWS","wan","the RIVER between the twin towns is narrower, the banks creeping together; green light on the horizon","push_s",
    vo="But the river's getting narrower.", look="dark", music="drone"),
  A(2,"WS","wan","at the river's source in the mountains a cloaked masked figure stands in green light, the water bending toward him","push_f",
    vo="Someone is pulling every town together.", look="dark"),
  A(2,"EWS","plate","RIVER at dusk (the opening frame, for the loop)","push_s", vo="In this town, your twin is across the river."),
  A(2,"CARD","card","STAY ON YOUR SIDE","static", vo="Stay on your side.", music="none"),
 ])

A05 = dict(
 id="A05", slug="fantastic-four", style="A",
 title="The Fantastic Four, explained by the guy made of rocks",
 hook_line="In my town, four friends flew a rocket into space.",
 narrator="BEN", voice=dict(kokoro="am_fenrir", speed=0.95, pitch=0.92, chatterbox_exaggeration=0.65),
 release="2026-12-12",
 facts=[
  "The Fantastic Four: First Steps (2025) is set on another Earth (Earth-828) with a retro-futurist look.",
  "Galactus, announced by the Silver Surfer, offers to spare Earth in exchange for Sue and Reed's son Franklin; they refuse. Sue pushes Galactus out through a portal, seems to die, and baby Franklin revives her.",
  "Mid-credits: four years later, Doctor Doom (face unseen) is with Franklin. Thunderbolts* post-credits: the Fantastic Four's ship arrives near our Earth.",
 ],
 shots=[
  A(3,"EWS","plate","RETRO_TOWN at sunset, the rocket on its launch pad","push_s",
    vo="In my town, four friends flew a rocket into space.", music="bed"),
  A(2,"MS","wan","the rocket glides through a shimmering rainbow cosmic storm","static", vo="And came back different.", sfx="whoosh@0"),
  A(2,"MCU","wan","REED in RETRO_HOME stretches his arm across the room to grab a coffee mug","push_s", vo="Reed stretches."),
  A(2,"MCU","wan","SUE fades invisible from the feet up, smiling","push_s", vo="Sue disappears.", sfx="shimmer@0"),
  A(2,"MCU","wan","JOHNNY bursts into flame and does a backflip in the air","push_s", vo="Johnny's on fire. A lot.", sfx="whoosh_fire@0"),
  A(3,"MS","wan","BEN sits on a bench in RETRO_TOWN; the bench cracks under him","push_s",
    vo="And me? Ben. I turned into a pile of bricks.", sfx="crack@1.5"),
  A(2,"CU","plate","BEN's rocky face, deadpan","static", vo="Best day of my life.", music="cut"),
  A(3,"MS","wan","RETRO_HOME: SUE, expecting a baby, smiles as REED rests a hand on her belly","push_s",
    vo="Then Sue and Reed were having a baby.", music="bed"),
  A(3,"EWS","wan","SURFER glides across the night sky over RETRO_TOWN leaving a silver trail","pull_m",
    vo="Then a silver man on a surfboard said our world was dinner.", sfx="shimmer@0", look="night", music="build"),
  A(3,"EWS","wan","GALACTUS looms over the planet from space, eyes glowing","push_f",
    vo="For a giant called Galactus.", sfx="BOOM_LOW@0", look="dark"),
  A(2,"MS","wan","GALACTUS lowers one enormous hand toward the tiny rocket","push_m",
    vo="He said he'd leave if we gave him the baby.", look="dark"),
  A(2,"CU","plate","REED's face, firm","push_f", vo="We said no.", look="dark", music="cut"),
  A(3,"WS","wan","RETRO_TOWN: crowds link arms in the streets as GALACTUS steps into the city; buildings shake","pull_m",
    vo="The whole world stood with us.", sfx="rumble@0", look="dark", music="drop"),
  A(3,"MS","wan","SUE holds both hands out and strains to push open a giant blue glowing portal; light blazes","push_m",
    vo="Sue pushed him right out of our world.", sfx="BOOM@2", look="dark"),
  A(3,"MS","plate","SUE lies still on the ground; REED holds her; BEN and JOHNNY kneel close","push_s",
    vo="It cost her everything.", look="dark", music="none"),
  A(2,"INS","wan","a baby's tiny hand touches SUE's cheek and glows white-gold","static", sfx="chime@0", look="dark"),
  A(2,"MCU","wan","SUE's eyes open; she gasps and smiles","push_s", vo="Our baby, Franklin, brought her back.", music="swell"),
  A(2,"CU","plate","BEN wipes a rocky tear","static", vo="I didn't cry. Rocks don't cry."),
  A(3,"MS","wan","RETRO_HOME at night, years later: FRANKLIN plays with toy blocks on a rug; a tall green-cloaked masked figure kneels beside him, back to camera","push_s",
    vo="Four years later, a man in a green cloak visited Franklin.", look="night", music="drone"),
  A(2,"CU","plate","a green-gloved armoured hand picks up one of FRANKLIN's toy blocks","push_f",
    vo="We still don't know what he wants.", look="night"),
  A(3,"EWS","wan","the four's sleek rocket flies through a shimmering tear into a different sky over a modern city","pull_m",
    vo="So we're coming to your world to find out.", sfx="whoosh@0", look="night"),
  A(2,"EWS","plate","RETRO_TOWN at sunset (the opening frame, for the loop)","push_s", vo="In my town, four friends flew a rocket into space."),
  A(2,"CARD","card","NOW WE'RE IN YOURS","static", vo="Now we're in yours.", music="none"),
 ])

A06 = dict(
 id="A06", slug="new-avengers", style="A",
 title="Thunderbolts*: how the leftovers became the New Avengers",
 hook_line="In this town, the heroes left.",
 narrator="YELENA", voice=dict(kokoro="af_nicole", speed=0.97, pitch=0.98, chatterbox_exaggeration=0.45),
 release="2026-12-13",
 facts=[
  "Thunderbolts* (2025): Valentina de Fontaine's leftovers (Yelena, Red Guardian, John Walker, Ghost, Bucky) and Bob, who becomes the Sentry and then the Void.",
  "The Void swallows New York in shadow; Yelena reaches Bob inside his memories and the team brings him back. Valentina announces them as the New Avengers.",
  "Post-credits, fourteen months later: the Fantastic Four's ship appears near Earth.",
 ],
 shots=[
  A(3,"EWS","plate","CITY: a torn, empty billboard where a heroes' poster used to be","push_s",
    vo="In this town, the heroes left.", sfx="wind@0", music="bed"),
  A(3,"MS","wan","VALENTINA behind a glossy desk smiles and slides a contract forward","push_m", vo="So the boss hired the leftovers."),
  A(2,"MCU","wan","YELENA eats dumplings alone, staring blankly","push_s", vo="Me. Yelena. I'm fine."),
  A(2,"MCU","wan","RED_GUARDIAN flexes in his too-tight suit; a seam pops","push_s", vo="My dad. Not fine.", sfx="rip@1"),
  A(2,"MCU","wan","WALKER spins his round shield and smirks","push_s", vo="A guy who lost the real shield."),
  A(2,"MCU","wan","GHOST flickers in and out like a bad signal","push_s", vo="A girl who glitches.", sfx="glitch@0"),
  A(2,"MCU","wan","BUCKY steps through a hole in a wall, brushing dust off his metal arm","push_s", vo="Bucky. He uses doors sometimes.", sfx="crumble@0"),
  A(3,"MS","wan","BOB stands confused in a white room in his hospital gown","push_s", vo="And Bob. Nobody knew why Bob was there.", music="cut"),
  A(3,"WS","wan","BOB floats up and becomes SENTRY, blazing golden, smiling","pull_f",
    vo="Turns out, Bob was the strongest man alive.", sfx="whoosh@0", music="build"),
  A(2,"CU","plate","SENTRY's eyes flicker from gold to black","push_f", vo="And the saddest.", music="cut"),
  A(3,"EWS","wan","black shadow spreads across the CITY streets; people turn into dark stains on the walls","pull_m",
    vo="His sadness swallowed the city.", sfx="wind_dark@0", look="dark", music="drone"),
  A(3,"MS","wan","YELENA walks alone into total darkness holding a small lamp","push_s",
    vo="So I walked into the dark.", look="dark", music="none"),
  A(2,"MS","wan","DARK_ROOM: BOB sits alone in a corner, knees up","push_s", vo="I found him in the worst room of his life.", look="dark"),
  A(3,"MS","wan","DARK_ROOM: YELENA sits down beside BOB and puts an arm around him","push_s",
    vo="I didn't fight him. I sat with him.", look="dark"),
  A(2,"MS","wan","RED_GUARDIAN, WALKER, GHOST and BUCKY squeeze into the DARK_ROOM and pile into a hug around them","static",
    vo="Then the leftovers all showed up.", look="dark", music="swell"),
  A(3,"EWS","wan","golden light pours back over the CITY as the shadows peel off the buildings","pull_m", sfx="chimes@0", music="drop"),
  A(3,"MS","wan","VALENTINA at a podium with the team awkward behind her; camera flashes","push_m",
    vo="The boss told the world we were the New Avengers.", sfx="flash@0,flash@1,flash@2"),
  A(2,"CU","plate","YELENA's face: wide eyes, mouth open","static", vo="Nobody asked us.", music="cut"),
  A(3,"EWS","wan","fourteen months later: a sleek retro rocket ship slides out of a shimmer in orbit above Earth","push_m",
    vo="Then a strange ship showed up in the sky.", look="night", music="drone"),
  A(2,"EWS","plate","CITY at night; the billboard now reads NEW AVENGERS (stitch draws the text)","push_s",
    vo="In this town, the leftovers are the heroes now.", look="night"),
  A(2,"CARD","card","GOOD LUCK","static", vo="Good luck.", music="none"),
 ])

A07 = dict(
 id="A07", slug="x-men-return", style="A",
 title="Why the X-Men are in Doomsday",
 hook_line="In my town, children born different went to one school on the hill.",
 narrator="CHARLES", voice=dict(kokoro="bm_daniel", speed=0.94, pitch=0.97, chatterbox_exaggeration=0.45),
 release="2026-12-15",
 facts=[
  "Confirmed for Avengers: Doomsday (Marvel cast list): Professor X, Magneto, Cyclops, Nightcrawler, Mystique, Beast and Gambit, played by the actors from the Fox X-Men films.",
  "Deadpool & Wolverine (2024): the Fox world was about to be erased; Gambit was among the forgotten in the Void. SIMPLIFIED here as one 'forgotten town'; whether Doomsday's X-Men come from that same world is not confirmed, so the episode never says so.",
 ],
 shots=[
  A(3,"EWS","plate","SCHOOL_HILL on an autumn afternoon","push_s",
    vo="In my town, kids born different went to the school on the hill.", sfx="birds@0", music="bed"),
  A(2,"MCU","wan","PRIYA floats a pencil in front of her face with her mind, tongue out","push_s", vo="Priya moves pencils with her mind."),
  A(2,"MCU","wan","MARCUS, covered in blue fur, reads a giant book","push_s", vo="Marcus has blue fur and reads too much."),
  A(2,"MCU","wan","GUS sneezes and vanishes in a puff of smoke, reappearing one step to the left","static", vo="Gus teleports when he sneezes.", sfx="sneeze@0,bamf@0.4"),
  A(2,"CU","plate","GUS upside down in a hedge","static", vo="Not far.", music="cut"),
  A(3,"MS","wan","CHARLES in his wheelchair on the school steps, smiling at the kids","push_s",
    vo="My name is Charles. I ran the school.", music="bed"),
  A(3,"MS","wan","ERIK makes a dozen metal spoons float in a ring around his head","push_m",
    vo="Erik, my oldest friend, ran the other side.", sfx="metal_hum@0"),
  A(3,"WS","wan","CYCLOPS fires a red beam, MYSTIQUE shifts shape, NIGHTCRAWLER teleports mid-jump, BEAST leaps, GAMBIT throws a glowing card","pull_m",
    vo="Together we raised a family.", sfx="beam@0,bamf@1", music="build"),
  A(3,"WS","wan","the same team defends SCHOOL_HILL from flying robots amid storm and debris","static",
    vo="We fought for a world that feared us.", sfx="battle@0"),
  A(2,"MS","wan","the same team, older and grey, sitting on the school steps","push_s", vo="Then we got old.", music="sad"),
  A(3,"EWS","wan","SCHOOL_HILL and the town turn grey and fade at the edges into nothing; pages blow away","push_m",
    vo="And our whole world started to be forgotten.", sfx="wind@0", music="none"),
  A(3,"WS","wan","VOID: GAMBIT walks alone across the desert of forgotten things","pull_m",
    vo="Forgotten things go to the Void.", sfx="wind@0", look="dark"),
  A(3,"MS","wan","VOID: DEADPOOL and WOLVERINE stand back to back, bickering, swords and claws out","push_s",
    vo="Two loudmouths proved forgotten worlds still matter.", sfx="snikt@1", look="dark"),
  A(2,"CU","plate","CHARLES's eyes open, glowing faintly","push_f", vo="We're still here.", look="dark", music="drop"),
  A(3,"EWS","wan","the faded SCHOOL_HILL snaps back into full colour, lights on in every window","pull_m", sfx="BOOM@0"),
  A(2,"CARD","card","THE X-MEN","static", vo="And now,"),
  A(3,"WS","wan","CHARLES, ERIK, CYCLOPS, MYSTIQUE, NIGHTCRAWLER, BEAST and GAMBIT move in a line toward camera across a misty field, green light ahead","push_s",
    vo="something has called us into your world.", look="dark"),
  A(2,"CU","plate","ERIK smiles and puts on his helmet","push_m", vo="Erik's excited. That's never good.", look="dark"),
  A(2,"EWS","plate","SCHOOL_HILL (the opening frame, for the loop)","push_s", vo="In my town, the different kids went to one school."),
  A(2,"CARD","card","NOW THEY'RE COMING TO YOURS","static", vo="Now they're coming to yours.", music="none"),
 ])

# ---------------------------------------------------------------------------------------------
# STYLE B chibi rigs (code-drawn 2D). One rig per character, big head (head = 0.55 of height).
# ---------------------------------------------------------------------------------------------
CAST_B = {
 "TONY_C":"chibi man, dark goatee; outfits: tank top, red-gold armour", "STEVE_C":"chibi blond man; star-shield, blue suit; old-man variant",
 "THOR_C":"chibi blond giant, red cape, hammer", "HULK_C":"chibi green giant, purple shorts", "NAT_C":"chibi red-haired woman, black suit",
 "CLINT_C":"chibi archer", "LOKI_C":"chibi, black hair, green coat, small horns; king variant", "THANOS_C":"chibi purple giant, gold glove",
 "SPIDEY_C":"chibi red-blue suit; unmasked brown-haired teen variant", "PANTHER_C":"chibi black panther suit", "STRANGE_C":"chibi wizard, red cape",
 "CAPMARVEL_C":"chibi woman, red-blue suit", "QUILL_C":"chibi man, red jacket, mask", "GROOT_C":"chibi tree", "ROCKET_C":"chibi raccoon",
 "ANTMAN_C":"chibi red-silver suit", "SAM_C":"chibi man, wings, white-blue-red suit, shield", "BUCKY_C":"chibi, long hair, metal arm",
 "SYLVIE_C":"chibi blond woman, broken horns", "PURPLE_C":"chibi man in purple robe", "WANDA_C":"chibi woman, red", "SHANG_C":"chibi man, ten glowing rings",
 "MJ_C":"chibi woman, curly hair", "CLEA_C":"chibi woman, dark cosmic cloak", "KANG_C":"chibi man, green-purple armour, blue face",
 "REDHULK_C":"chibi red giant in a suit", "DEADPOOL_C":"chibi red mask, two swords", "WOLVIE_C":"chibi yellow suit, claws",
 "YELENA_C":"chibi blond woman, black vest", "REDG_C":"chibi bearded man, red suit", "WALKER_C":"chibi, shield", "GHOST_C":"chibi grey hooded",
 "BOB_C":"chibi blond man, gown; gold Sentry variant", "REED_C":"chibi stretchy man", "SUE_C":"chibi blond woman", "JOHNNY_C":"chibi flame man",
 "BEN_C":"chibi orange rock man", "FRANKLIN_C":"chibi baby", "GALACTUS_C":"giant horned helmet (only feet/hand in frame)",
 "DOOM_C":"chibi iron mask, green hood and cloak", "SHURI_C":"chibi black panther (female)", "MBAKU_C":"chibi big man, fur",
 "NAMOR_C":"chibi, pointed ears, ankle wings", "NAMORA_C":"chibi woman, water-blue", "CHARLES_C":"chibi bald, wheelchair",
 "ERIK_C":"chibi red cape, helmet", "CYCLOPS_C":"chibi red visor", "NIGHTC_C":"chibi blue, tail", "MYSTIQUE_C":"chibi blue woman",
 "BEAST_C":"chibi blue fur", "GAMBIT_C":"chibi trench coat, card", "TORRES_C":"chibi winged man, red-black", "PEGGY_C":"chibi woman, 1940s hair",
 "GUS_C":"our mascot: chibi GUS with a clipboard",
}

B01 = dict(
 id="B01", slug="infinity-saga-1min", style="B",
 title="The Infinity Saga in 1 minute", release="2026-12-07",
 facts=["Iron Man (2008) to Endgame (2019). Wordless; the order of events is the fact to check."],
 shots=[
  B(4,"TONY_C","cave sketch","TONY_C hammers glowing armour at a bench, then pops on the helmet","SPARK@0,CLANK@3","static","intro hit"),
  B(4,"TONY_C","sky sketch","TONY_C in red-gold armour blasts upward out of frame","WHOOSH!@0","static","main riff","whip_l"),
  B(4,"STEVE_C","ice sketch","STEVE_C frozen in an ice block; the ice cracks; he blinks","CRACK@2","static",""),
  B(4,"THOR_C,LOKI_C","desert sketch","THOR_C drops from the sky and lands hammer-first; LOKI_C waves from a portal behind","THUD!@0","static","","whip_r"),
  B(4,"HULK_C","city sketch","HULK_C smashes the ground; little rocks bounce","SMASH!@0","push_s",""),
  B(4,"TONY_C,STEVE_C,THOR_C,HULK_C,NAT_C,CLINT_C","city skyline sketch","all six pop into a line-up one per beat, pose together; aliens fall from a portal above","POP@0,POP@0.5,POP@1,POP@1.5,POP@2,POP@2.5","static","chorus"),
  B(3,"THANOS_C","purple space","THANOS_C on a floating throne smiles at an empty gold glove","?@1","push_s","drone"),
  B(4,"STEVE_C,TONY_C","airport sketch","STEVE_C and TONY_C stand back to back, arms crossed, a lightning bolt sticker between them","ZAP@0","static","main riff"),
  B(3,"SPIDEY_C,STEVE_C","airport sketch","SPIDEY_C swings in and yanks the shield out of STEVE_C's hands","THWIP!@0","static","","whip_l"),
  B(4,"PANTHER_C,STRANGE_C,CAPMARVEL_C","plain paper","three new heroes pop in one by one and wave","POP@0,POP@1,POP@2","static",""),
  B(4,"QUILL_C,GROOT_C,ROCKET_C","space sketch","the space crew dance in a row; music notes float","♪@0","static",""),
  B(4,"THANOS_C","purple space","six coloured stones fly into the glove one per half-beat","PING@0,PING@0.5,PING@1,PING@1.5,PING@2,PING@2.5","push_m","build"),
  B(2,"THANOS_C","white","the glove's fingers snap","SNAP!@0","static","silence then hit","flash"),
  B(4,"SPIDEY_C,TONY_C","grey paper","SPIDEY_C crumbles into dust in TONY_C's arms (dust drifts up)","","push_s","sad piano"),
  B(4,"STEVE_C,NAT_C,THOR_C","grey paper","the survivors sit slumped on a bench in silence","","static","sad piano"),
  B(3,"ANTMAN_C","van sketch","ANTMAN_C bursts out of the back of a van, waving: 'I have an idea'","!@0","static","lift"),
  B(4,"TONY_C,STEVE_C,ANTMAN_C,HULK_C","quantum swirl","the team in white suits jump into a swirling tunnel","SWOOSH@0","static","main riff"),
  B(4,"HULK_C","plain paper","HULK_C wears a giant glove and snaps; portals open; everyone steps out","SNAP!@1,SPARKLE@2","pull_m","big chorus"),
  B(4,"all","battlefield sketch","everyone charges; impact stickers everywhere","PEEW!@0,BOOM@1,PEEW!@2","static","big chorus"),
  B(3,"THANOS_C,TONY_C","battlefield sketch","THANOS_C reaches; the stones hop into TONY_C's hand","PING@1","push_m","stop"),
  B(2,"TONY_C","white","TONY_C snaps","SNAP!@0","static","hit","flash"),
  B(4,"TONY_C,SPIDEY_C","battlefield sketch","TONY_C sits against a rock; SPIDEY_C hugs him; a small picture frame reading IN MEMORY appears","","push_s","sad piano"),
  B(4,"STEVE_C,SAM_C","lake sketch","old STEVE_C on a bench hands the shield to SAM_C","SPARKLE@2","static","warm"),
  B(8,"SAM_C","plain paper","SAM_C holds up the shield and looks at camera; a stamp lands: INFINITY SAGA ✓, then small text: next, the Multiverse Saga","STAMP@2","push_s","outro"),
 ])

B02 = dict(
 id="B02", slug="multiverse-saga-1min", style="B",
 title="The Multiverse Saga in 1 minute (everything after Endgame)", release="2026-12-04",
 facts=[
  "Loki (TVA, He Who Remains, branching), WandaVision, Shang-Chi, No Way Home (everyone forgets Peter), Multiverse of Madness (incursions, Clea),",
  "Quantumania (Kang), Loki S2 (Loki holds the timelines), Brave New World (Sam as Captain America, Red Hulk), Deadpool & Wolverine (the Void),",
  "Thunderbolts* (New Avengers, FF ship), First Steps (Galactus, Franklin, Doom), Brand New Day (Peter alone; keep it to that).",
 ],
 shots=[
  B(4,"LOKI_C","office sketch","LOKI_C grabs a glowing blue cube; two clerks bonk him with batons","BONK!@2","static","intro hit"),
  B(4,"LOKI_C,SYLVIE_C,PURPLE_C","castle sketch","SYLVIE_C zaps PURPLE_C; golden threads burst into branches","ZAP!@1,SPARKLE@2","pull_m","main riff","whip_l"),
  B(4,"WANDA_C","old TV frame","WANDA_C in a black-and-white sitcom; the screen flips to colour","STATIC@2","static",""),
  B(4,"SHANG_C","plain paper","SHANG_C spins ten glowing rings","WHOOSH@0","static","","whip_r"),
  B(4,"SPIDEY_C,STRANGE_C","street sketch","SPIDEY_C unmasked; STRANGE_C casts a spell; two more SPIDEY_C pop in and all three point at each other","POP@2,?!@3","static",""),
  B(4,"SPIDEY_C,MJ_C","coffee shop sketch","MJ_C walks past SPIDEY_C without recognising him; he waves weakly","","push_s","sad"),
  B(4,"STRANGE_C,CLEA_C","cracked sky","STRANGE_C meets two other STRANGE_C variants; CLEA_C tears the sky open","RIP@2,INCURSION!@3","static","build"),
  B(4,"ANTMAN_C,KANG_C","quantum sketch","ANTMAN_C ducks as KANG_C fires a blast","PEEW!@1","static","main riff"),
  B(4,"LOKI_C","starry void","LOKI_C (king variant) sits on a throne holding glowing green threads like tree branches","SPARKLE@1","push_m","choir"),
  B(4,"SAM_C,REDHULK_C","city sketch","SAM_C with the shield and wings dodges REDHULK_C","SMASH!@1","static","main riff","whip_l"),
  B(4,"DEADPOOL_C,WOLVIE_C","desert sketch","DEADPOOL_C and WOLVIE_C fight each other in the Void","SNIKT@0,PEEW!@2","static",""),
  B(4,"YELENA_C,REDG_C,WALKER_C,GHOST_C,BUCKY_C,BOB_C","city sketch","the team piles into a hug around BOB_C as shadows clear; a sticker reads NEW AVENGERS?","SPARKLE@2","static","warm"),
  B(4,"REED_C,SUE_C,JOHNNY_C,BEN_C,GALACTUS_C","retro city sketch","SUE_C pushes a portal open as GALACTUS_C's giant foot steps in","WHOOSH!@2","static","big"),
  B(4,"DOOM_C,FRANKLIN_C","retro living room sketch","DOOM_C kneels beside FRANKLIN_C and picks up a toy block","!@2","push_m","silence then drone"),
  B(4,"REED_C,SUE_C,JOHNNY_C,BEN_C","night sky","the four's rocket flies through a shimmer into a new sky","SPARKLE@1","static","drone"),
  B(4,"SPIDEY_C","rooftop sketch","SPIDEY_C swings alone across the skyline at night","THWIP@0","static","sad"),
  B(4,"CHARLES_C,ERIK_C","doorway sketch","CHARLES_C and ERIK_C appear as silhouettes in a doorway","?@2","push_s","drone"),
  B(8,"DOOM_C,all","plain paper","DOOM_C steps to centre and raises a hand; every chibi turns to look; stamp: DOOMSDAY • DEC 18","DUN DUN DUN@2,STAMP@5","push_s","hit"),
 ])

B03 = dict(
 id="B03", slug="whos-in-doomsday", style="B",
 title="Who's in Avengers: Doomsday (every confirmed team)", release="2026-12-16",
 facts=[
  "Use ONLY Marvel's official cast list (Disney+ cast page / Deadline gallery, checked 2026-11-28).",
  "Not on the official list as of 2026-11-24: Spider-Man, Wolverine, Deadpool, Doctor Strange. Do not show them. Recheck before render.",
 ],
 shots=[
  B(4,"GUS_C","plain paper","GUS_C walks in with a clipboard and taps it; title sticker: WHO'S IN DOOMSDAY?","POP@1","static","intro","walk_in"),
  B(4,"SAM_C,BUCKY_C,THOR_C,SHANG_C,ANTMAN_C","plain paper","the Avengers pop in one per beat; sticker: AVENGERS","POP@0,POP@0.5,POP@1,POP@1.5,POP@2","static","main riff"),
  B(4,"STEVE_C,GUS_C","plain paper","STEVE_C pops in; GUS_C drops the clipboard","WAIT WHAT?!@1","push_m",""),
  B(4,"YELENA_C,REDG_C,WALKER_C,GHOST_C,BOB_C","plain paper","the New Avengers pop in; sticker: NEW AVENGERS","POP@0,POP@0.5,POP@1,POP@1.5,POP@2","static",""),
  B(4,"SHURI_C,MBAKU_C,NAMOR_C,NAMORA_C","plain paper","Wakanda and Talokan pop in; sticker: WAKANDA + TALOKAN","POP@0,POP@0.5,POP@1,POP@1.5","static",""),
  B(4,"REED_C,SUE_C,JOHNNY_C,BEN_C","plain paper","the Fantastic Four pop in; sticker: FANTASTIC FOUR","POP@0,POP@0.5,POP@1,POP@1.5","static",""),
  B(4,"CHARLES_C,ERIK_C,CYCLOPS_C,NIGHTC_C,MYSTIQUE_C,BEAST_C,GAMBIT_C","plain paper","the X-Men pop in; sticker: X-MEN","POP@0,POP@0.5,POP@1,POP@1.5,POP@2,POP@2.5,POP@3","static","big"),
  B(4,"LOKI_C","plain paper","LOKI_C pops in late, waving","LATE@1","static",""),
  B(4,"TORRES_C,PEGGY_C","plain paper","two more pop in; sticker: + MORE","POP@0,POP@1","static",""),
  B(4,"all","plain paper","everyone squeezed into one frame, wobbling","","pull_m","big chorus"),
  B(4,"all","darkening paper","a shadow covers everyone; the light dims","","static","silence"),
  B(6,"DOOM_C","plain paper","DOOM_C steps in front, tiny, casting a huge shadow; stamp: VS DOOM • DEC 18","DUN DUN DUN@1,STAMP@3","push_s","hit"),
  B(2,"GUS_C","plain paper","GUS_C faints","THUD@0","static","button"),
 ])

EPISODES = [A01, B02, A02, B01, A03, A04, A05, A06, A07, B03]

# After December 18 (written once the film is out, so nothing is guessed):
LATER = [
 dict(id="B04", title="Avengers: Doomsday in 1 minute", release="2026-12-20", status="write after release"),
 dict(id="A08", title="Doomsday ending, as an 'In this town' fable", release="2026-12-22", status="write after release"),
]
