"""Doomsday v2: seven Shorts, each a different LOOK (authoring/looks.py) and a different STORY STRUCTURE
(skill shorts-hooks-and-story). Real characters only, a name tag on first appearance, theories flagged.

S(beats, size, src, does, vo="", cam="push_s", tag="", sfx="", music="", mood="day")
    size    EWS WS MS MCU CU ECU INS CARD
    src     wan    start frame (Wan 5B) -> Wan 2.2 i2v 14B clip
            plate  start frame only; the stitch's camera move is all the motion
            hero   detailed start frame -> clip
            card   words on black made in the stitch (does = the words)
    does    what is on screen. CAPS ids are cast/sets below; their descriptions are filled in for the look.
    vo      narrator line. "[DOOM] ..." = said by Doom's voice.
    tag     on-screen name tag "NAME|one identifier" (first appearance), or "THEORY" for a flagged theory
    cam     push_s push_m push_f pull_s pull_m pull_f roll_l roll_r static
    mood    day | night | dark | epic | memory

Facts used (checked 2026-11-29; trailer = final trailer of 2026-11-23):
  CONFIRMED  Avengers: Doomsday, US release Dec 18 2026. Robert Downey Jr. plays Victor von Doom.
             Marvel's earlier plan was The Kang Dynasty; it became Doomsday.
             Loki S2: Loki ends at the end of time holding the timelines together.
             Doctor Strange in the Multiverse of Madness: incursions = two universes colliding, both destroyed.
             Fantastic Four: First Steps: Earth-828; Franklin Richards born; Doom appears with Franklin in the credits scene.
             Thunderbolts*: the team is rebranded the New Avengers; the post-credits scene shows the FF's ship arriving.
             Thor: Love and Thunder: Thor adopts Love.
             Cast includes Fox X-Men: Professor X, Magneto, Cyclops, Mystique, Nightcrawler, Beast, Gambit.
             Trailer shows: Steve Rogers with Peggy and their son, years later; Thor with golden lightning; Doom stopping
             Thor's weapon; Doom with masked witch-like women; Doom waking Sentinels; Sam's Captain America vs Cyclops;
             Thor asking the teams to put differences aside; two planets in the sky; Doom saying the heroes live
             "stolen lives" and must give them back.
             Comics: Doom = king of Latveria, scientist and sorcerer; mother a witch he lost young; Reed found the
             flaw in his machine at college; the blast scarred him; he put the mask on before it cooled; in Secret Wars
             (2015) he rebuilt the dead multiverse as Battleworld and ruled it as God Emperor Doom.
             The next film is Avengers: Secret Wars.
  THEORY     Steve staying with Peggy broke the timeline; the witches include Wanda; Thor's gold = Odinforce;
             Sentinels are aimed at the X-Men. These are said as theories.
"""

def S(beats, size, src, does, vo="", cam="push_s", tag="", sfx="", music="", mood="day"):
    return dict(beats=beats, size=size, source=src, does=does, vo=vo, cam=cam, tag=tag, sfx=sfx, music=music, look=mood)


# identity (look-neutral; the look puts its figure words in front)  |  short pointer for clip prompts
CAST = {
 "DOOM":     ("a towering man in a riveted dark grey iron mask with narrow eye slits, full iron plate armour and a heavy dark green hooded cloak", "the man in the iron mask and green cloak"),
 "VICTOR_KID": ("a small serious boy with neat black hair and a too-big dark green scarf", "the boy in the green scarf"),
 "VICTOR_YOUNG": ("a lean serious young man with black hair, a dark green scarf and a grey wool coat", "the young man in the green scarf"),
 "MOTHER":   ("a gentle woman with long dark hair in a dark green shawl, faint green magic glowing at her fingertips", "the woman in the green shawl"),
 "REED_YOUNG": ("a tall young man with neat brown hair, a blue sweater and glasses pushed up on his head, holding papers", "the tall young man in the blue sweater"),
 "REED":     ("a tall man with brown hair greying at the temples in a dark blue suit", "the tall man in the blue suit"),
 "SUE":      ("a woman with short blond hair in a dark blue suit, a faint shimmering force field around her hand", "the blond woman in the blue suit"),
 "JOHNNY":   ("a young blond man in a dark blue suit with flames flickering around his body", "the young man in flames"),
 "BEN":      ("a huge powerful man made entirely of orange rock in blue shorts", "the huge orange rock man"),
 "FRANKLIN": ("a small four-year-old boy with brown hair in a white shirt, eyes softly glowing", "the small boy"),
 "THOR":     ("a muscular man with long blond hair and beard in silver and black armour with a red cape, holding a large axe", "the blond man with the axe"),
 "LOVE":     ("a small girl with dark braided hair in a little silver tunic", "the little girl"),
 "SAM":      ("a strong man with a short black haircut in a white, blue and silver winged super suit holding a round red, white and blue shield", "the man with the winged suit and round shield"),
 "STEVE":    ("a blond man in his forties with a short beard in a plain brown leather jacket", "the bearded blond man"),
 "PEGGY":    ("a woman with brown 1940s curled hair in a navy dress", "the woman in the navy dress"),
 "SON":      ("a teenage boy with blond hair in a white t-shirt", "the blond teenage boy"),
 "LOKI":     ("a slim man with long black hair in a green coat and a gold crown with two long curved horns", "the man in the horned gold crown"),
 "STRANGE":  ("a man with black hair greying at the sides and a goatee, in a blue tunic and a red high-collared cape", "the man in the red cape"),
 "CLEA":     ("a woman with long dark purple hair in a dark cosmic cloak with a starry lining", "the woman in the starry cloak"),
 "KANG":     ("a man in a green and blue armoured suit with a curved helmet framing his face", "the man in the green and blue armour"),
 "CHARLES":  ("a bald old man in a tweed suit sitting in a wheelchair", "the bald man in the wheelchair"),
 "MAGNETO":  ("an old man in a long dark red cape and a dented purple-red helmet", "the old man in the red cape and helmet"),
 "CYCLOPS":  ("a man with brown hair in a dark tactical suit with a ruby-red visor across his eyes", "the man with the red visor"),
 "MYSTIQUE": ("a woman with blue scaly skin and slicked-back red hair", "the blue-skinned woman"),
 "NIGHTCRAWLER": ("a lean man with dark blue skin, yellow eyes and a long pointed tail", "the blue man with the tail"),
 "BEAST":    ("a big man covered in blue fur wearing small round glasses", "the big blue furry man"),
 "GAMBIT":   ("a man in a long brown trench coat holding a glowing pink playing card", "the man in the trench coat"),
 "YELENA":   ("a woman with blond hair in a low bun in a black tactical vest", "the blond woman in the black vest"),
 "BUCKY":    ("a man with short dark hair and stubble in a black jacket with a silver metal arm", "the man with the metal arm"),
 "RED_GUARDIAN": ("a big bearded man in a too-tight red suit with a gold star on the chest", "the bearded man in the red suit"),
 "WALKER":   ("a man with short blond hair in a dark blue and white tactical suit holding a round shield", "the blond man with the round shield"),
 "GHOST":    ("a woman in a grey hooded suit with a white mask, her body flickering like a bad signal", "the flickering masked woman"),
 "BOB":      ("a shy man with messy blond hair in a gold and white suit faintly glowing", "the glowing man in gold"),
 "WITCHES":  ("three tall women in long dark robes with ornate silver masks", "the masked women in robes"),
 "SENTINEL": ("a colossal purple and magenta robot with a blank silver face and glowing eyes", "the giant purple robot"),
}

SETS = {
 "CASTLE":     ("a dark gothic castle hall with green banners and tall stained windows", "castle hall"),
 "CASTLE_EXT": ("a dark gothic castle on a snowy mountain flying green banners", "castle on the mountain"),
 "LATVERIA":   ("a small snowy mountain village of old stone houses", "snowy village"),
 "COLLEGE":    ("a university science lab at night full of copper machines and chalkboards", "science lab"),
 "MONASTERY":  ("a remote snowy mountain monastery forge glowing orange", "mountain forge"),
 "CITY_SKY":   ("a big city at night with a second giant Earth hanging enormous in the sky", "city under a second Earth"),
 "SPACE":      ("deep space with two blue Earths drifting toward each other", "space"),
 "END_OF_TIME":("a vast void at the end of time with a glowing tree of green branching timelines", "end of time"),
 "RETRO_CITY": ("a retro-futurist 1960s city with chrome towers, a monorail and a rocket on a pad", "retro city"),
 "MANSION_RUINS": ("the ruins of a grand stone mansion school, smoke rising", "mansion ruins"),
 "BATTLEFIELD":("a ruined city battlefield under a stormy sky", "battlefield"),
 "HOME":       ("a cosy small-town kitchen with warm light", "kitchen"),
 "DANCE_1940s":("a 1940s living room with a record player, warm lamp light", "1940s living room"),
 "NYC":        ("a New York street with tall buildings", "city street"),
 "TVA":        ("a beige retro office full of filing cabinets and orange lamps", "retro time office"),
 "PORTALS":    ("a ruined plaza where glowing blue smoke portals open", "plaza of portals"),
 "STUDIO":     ("a dark stage with a single spotlight", "dark stage"),
}

# ---------------------------------------------------------------------------------------------------------------
EPISODES = []

# V1 ---- L1 blocky toy (baseline look) x FACT STACK -> SPEED-RUN -----------------------------------------------
EPISODES.append(dict(
 id="V01", slug="doomsday-in-60-seconds", look="L1_blocky", structure="fact-stack speed-run", order=1,
 title="Doomsday in 60 seconds", hook_title="DOOMSDAY IN 60 SECONDS",
 shots=[
  S(3,"MCU","wan","DOOM raises one hand in the CASTLE; behind him a SENTINEL's eyes light up", "Doctor Doom just woke up an army of giant robots.", "push_m", "DOCTOR DOOM|Robert Downey Jr.", "hum_rise@0", "drone", "dark"),
  S(3,"MS","wan","DOOM catches THOR's axe mid-swing with one bare hand on the BATTLEFIELD, sparks burst", "He stopped Thor's axe like it was nothing.", "push_f", "THOR", "clang@1", "", "epic"),
  S(3,"MS","wan","STEVE laughs with PEGGY and their SON at a table in the HOME", "And Captain America is back... with a family.", "push_s", "STEVE ROGERS|the original Cap", "", "", "day"),
  S(3,"CARD","card","6 YEARS OF MARVEL. 60 SECONDS.", "Here's everything you need, in sixty seconds.", "static", "", "whoosh@0", "build"),
  S(3,"EWS","wan","people on the street stare up at the CITY_SKY as the second Earth grows bigger", "First: the multiverse is breaking.", "push_s", "", "rumble@0", "", "night"),
  S(3,"WS","wan","two Earths in SPACE touch and both shatter in a huge white flash", "When two universes touch, both explode.", "static", "", "BOOM@1", "hit", "epic"),
  S(2,"CARD","card","INCURSION", "Marvel calls it an incursion.", "static"),
  S(4,"MS","wan","LOKI sits at the END_OF_TIME holding glowing green timelines together with both hands", "Loki is holding every timeline together at the end of time.", "push_s", "LOKI|God of Stories", "magic@0", "drone", "night"),
  S(2,"MCU","wan","LOKI strains as the glowing threads fray and snap", "It's not enough.", "push_f", "", "crack@1", "", "night"),
  S(3,"WS","wan","DOOM walks slowly down the stairs of the CASTLE", "Enter Victor von Doom: king, genius, sorcerer.", "pull_s", "", "steps@0", "", "dark"),
  S(3,"CU","plate","close on DOOM's iron mask, green light in the eye slits", "Played by Robert Downey Jr. Yes, Iron Man.", "push_s", "", "", "", "dark"),
  S(3,"MS","wan","REED, SUE, JOHNNY and BEN stand together in the RETRO_CITY", "He's the Fantastic Four's greatest enemy.", "push_s", "FANTASTIC FOUR|from another universe", "", "build", "day"),
  S(4,"MS","wan","DOOM kneels beside FRANKLIN in a quiet room, the boy's eyes glowing", "And he's already found their son, Franklin, a kid who can rewrite reality.", "push_s", "FRANKLIN RICHARDS", "shimmer@0", "", "dark"),
  S(2,"WS","wan","CHARLES, CYCLOPS and MAGNETO stand side by side in the MANSION_RUINS", "So every team is coming. The X-Men.", "push_s", "X-MEN|the original movie cast", "", "", "night"),
  S(2,"MS","wan","YELENA, BUCKY and RED_GUARDIAN walk forward together in the NYC", "The New Avengers.", "pull_s", "NEW AVENGERS|the Thunderbolts", "", "", "day"),
  S(2,"MS","wan","SAM raises his shield in the NYC", "Sam Wilson's Avengers.", "push_m", "CAPTAIN AMERICA|Sam Wilson", "", "", "day"),
  S(3,"MS","wan","THOR summons crackling golden lightning around his body on the BATTLEFIELD", "And Thor, with brand new golden lightning.", "push_m", "", "zap@0", "swell", "epic"),
  S(3,"CU","wan","DOOM points slowly at the camera in the CASTLE", "Doom says the heroes are living stolen lives.", "push_s", "", "", "drone", "dark"),
  S(2,"CARD","card","AND HE WANTS THEM BACK.", "And he wants them back.", "static", "", "BOOM_low@0"),
  S(4,"WS","wan","all the heroes charge across the BATTLEFIELD toward a line of SENTINELs", "December eighteenth, every universe fights for its life.", "push_f", "", "battle@0", "drop", "epic"),
  S(3,"CU","hero","DOOM's mask in green light, eyes glowing", "Follow for part two: who can actually beat him.", "push_s", "", "", "", "dark"),
 ]))

# V2 ---- L2 faceted low-poly x CONFUSION FIXER ----------------------------------------------------------------
EPISODES.append(dict(
 id="V02", slug="trailer-explained", look="L2_faceted", structure="confusion fixer", order=2,
 title="The Doomsday trailer, explained", hook_title="THE TRAILER, EXPLAINED",
 shots=[
  S(3,"EWS","wan","a second giant Earth fills the night sky over the CITY_SKY, cars stopped, people staring up", "If the Doomsday trailer confused you, here's what's actually going on.", "push_s", "", "rumble@0", "drone", "night"),
  S(3,"MS","wan","SAM stands at a tall window looking up at the second Earth in the CITY_SKY", "The trailer shows Captain America watching a second Earth in the sky.", "push_s", "CAPTAIN AMERICA|Sam Wilson", "", "", "night"),
  S(3,"WS","wan","two Earths in SPACE slowly grind together, cracks of light spreading", "That's an incursion: two universes colliding.", "push_s", "", "rumble@0", "build", "epic"),
  S(2,"WS","wan","both Earths in SPACE explode in white light", "When they touch, both worlds die.", "static", "", "BOOM@0", "hit", "epic"),
  S(3,"EWS","wan","more pairs of Earths drift together across SPACE, one after another", "And it keeps happening, world after world.", "pull_s", "", "", "drone", "epic"),
  S(2,"CARD","card","SO WHAT STARTED IT?", "So what started it?", "static"),
  S(3,"MS","wan","STEVE slow-dances with PEGGY in the DANCE_1940s room", "In Endgame, Steve went back in time to stay with Peggy.", "push_s", "STEVE ROGERS", "", "sad", "memory"),
  S(3,"MS","wan","STEVE, PEGGY and their SON eat breakfast together in the HOME", "The trailer shows them years later, with a son.", "push_s", "", "", "", "day"),
  S(3,"CU","plate","the SON smiling at the breakfast table in the HOME", "Fans think that choice broke the timeline.", "push_s", "THEORY", "", "", "day"),
  S(2,"CARD","card","NOW, WHERE DOES DOOM COME IN?", "Now, where does Doom come in?", "static", "", "whoosh@0", "build"),
  S(3,"WS","wan","DOOM descends the stairs of the CASTLE flanked by the WITCHES", "Doom doesn't want his world to die either.", "pull_s", "DOCTOR DOOM|Robert Downey Jr.", "steps@0", "", "dark"),
  S(4,"MCU","wan","DOOM speaks, raising one armoured hand in the CASTLE", "He tells the heroes they're living stolen lives, and they have to give them back.", "push_s", "", "", "drone", "dark"),
  S(3,"WS","wan","a row of SENTINELs rises out of the ground on the BATTLEFIELD, eyes igniting", "Then he wakes the Sentinels, giant robots built to hunt mutants.", "pull_m", "SENTINELS", "rumble@0,clank@2", "", "epic"),
  S(3,"MS","wan","CYCLOPS fires a huge red optic blast in the MANSION_RUINS", "Which is how the X-Men get dragged in.", "push_m", "CYCLOPS|X-Men", "zap@0", "", "night"),
  S(3,"MS","wan","SAM blocks a red optic blast from CYCLOPS with his round shield on the BATTLEFIELD", "And yes, Captain America and Cyclops fight first.", "push_f", "", "clang@1", "", "epic"),
  S(3,"MS","wan","DOOM stops THOR's axe in mid-air with one hand, golden lightning splashing off", "Even Thor can't touch him.", "push_f", "THOR", "clang@0,zap@0", "hit", "epic"),
  S(3,"MS","wan","THOR speaks to a crowd of heroes in the PORTALS plaza", "So Thor asks every team to put their differences aside.", "push_s", "", "", "swell", "day"),
  S(3,"WS","wan","heroes step out of glowing blue smoke portals one by one in the PORTALS plaza", "Avengers, X-Men and the Fantastic Four, on one side.", "push_s", "", "whoosh@0,whoosh@1,whoosh@2", "drop", "epic"),
  S(2,"CARD","card","DECEMBER 18", "Doomsday, December eighteenth.", "static"),
  S(3,"CU","hero","DOOM looks down, green light on the iron mask", "Comment which team you think wins.", "push_s", "", "", "", "dark"),
 ]))

# V3 ---- L3 feature-film 3D x POV LIFE STORY ------------------------------------------------------------------
EPISODES.append(dict(
 id="V03", slug="life-as-doctor-doom", look="L3_feature", structure="POV life story", order=3,
 title="Life as Doctor Doom", hook_title="LIFE AS DOCTOR DOOM",
 shots=[
  S(3,"MCU","hero","DOOM sits on an iron throne in the CASTLE, green fire in braziers", "You are Victor von Doom, and you're about to fight every hero in the multiverse.", "push_s", "DOCTOR DOOM|Robert Downey Jr.", "magic@0", "drone", "dark"),
  S(3,"WS","wan","VICTOR_KID walks through the snowy LATVERIA village holding his MOTHER's hand", "You're born in Latveria, a tiny kingdom in the mountains.", "push_s", "LATVERIA", "wind@0", "bed", "memory"),
  S(2,"MS","wan","MOTHER makes green light dance above her palm while VICTOR_KID watches amazed", "Your mother is a witch.", "push_s", "", "shimmer@0", "", "memory"),
  S(3,"WS","plate","VICTOR_KID stands alone in the snow in the LATVERIA village, an empty doorway behind him", "And you lose her when you're still a kid.", "pull_s", "", "wind@0", "sad", "night"),
  S(3,"MS","wan","VICTOR_YOUNG reads a spellbook by candlelight surrounded by machine parts", "So you teach yourself science and magic.", "push_s", "", "", "build", "night"),
  S(4,"MS","wan","REED_YOUNG frowns at VICTOR_YOUNG's blueprint in the COLLEGE lab", "At college, Reed Richards finds a mistake in your math.", "push_s", "REED RICHARDS|future Mr. Fantastic", "", "", "night"),
  S(2,"CU","wan","VICTOR_YOUNG turns away coldly", "You ignore him.", "push_f", "", "", "cut", "night"),
  S(2,"WS","wan","a copper machine in the COLLEGE lab overloads and explodes in a flash", "The machine explodes.", "static", "", "BOOM@0", "hit", "night"),
  S(3,"CU","plate","VICTOR_YOUNG hides his face with his hands in the smoking lab, light behind him", "It scars your face. You blame Reed. Forever.", "push_s", "", "ringing@0", "none", "night"),
  S(4,"MS","wan","in the MONASTERY forge, VICTOR_YOUNG lifts a glowing orange iron mask toward his face", "You forge an iron mask, and put it on while it's still burning hot.", "push_m", "", "hiss@0", "drone", "night"),
  S(3,"WS","wan","DOOM returns to the CASTLE_EXT as green banners unfurl and soldiers kneel", "You go home and take the throne.", "pull_s", "", "", "build", "dark"),
  S(2,"CARD","card","DOCTOR DOOM.", "Doctor Doom.", "static", "", "BOOM_low@0", "hit"),
  S(4,"MS","wan","DOOM kneels beside FRANKLIN in a quiet room of the RETRO_CITY, the boy's eyes glowing", "Now Marvel brings you to the big screen. First stop: the Fantastic Four's son.", "push_s", "FRANKLIN RICHARDS", "shimmer@0", "drone", "dark"),
  S(3,"MCU","wan","FRANKLIN's small hands glow and the room bends like water", "A boy who can rewrite reality.", "push_s", "", "magic@0", "", "dark"),
  S(3,"EWS","wan","two Earths hang close in the CITY_SKY, cracking", "Because the multiverse is dying.", "pull_s", "", "rumble@0", "swell", "epic"),
  S(3,"WS","wan","DOOM raises his hand and SENTINELs rise on the BATTLEFIELD", "And you plan to save it. Your way.", "push_m", "", "rumble@0", "drop", "epic"),
  S(3,"CU","hero","DOOM's eyes glow green behind the iron mask", "The heroes call you a villain. You call it being the only one smart enough.", "push_s", "", "", "", "dark"),
  S(3,"CARD","card","DOOMSDAY · DEC 18", "Next: life as Franklin Richards.", "static"),
 ]))

# V4 ---- L4 game-cinematic x RANKING / VERSUS -----------------------------------------------------------------
EPISODES.append(dict(
 id="V04", slug="who-can-beat-doom", look="L4_gamecine", structure="ranking 5 to 1", order=4,
 title="Who can actually beat Doctor Doom?", hook_title="WHO CAN BEAT DOOM?",
 shots=[
  S(3,"MS","hero","DOOM catches THOR's axe with one hand, golden lightning exploding around them on the BATTLEFIELD", "Doctor Doom stopped Thor's axe like it was nothing.", "push_f", "DOCTOR DOOM|Robert Downey Jr.", "clang@0,zap@0", "hit", "epic"),
  S(3,"CU","wan","DOOM turns his masked head toward camera in the CASTLE", "So who can actually beat him? Number one will surprise you.", "push_s", "", "", "drone", "dark"),
  S(2,"CARD","card","#5 SAM WILSON", "Number five: Sam Wilson.", "static", "", "whoosh@0", "build"),
  S(3,"MS","wan","SAM flies in with his wings spread and throws his shield on the BATTLEFIELD", "The new Captain America. A great leader with zero powers.", "push_m", "CAPTAIN AMERICA", "whoosh@0", "", "epic"),
  S(2,"MS","wan","the shield bounces harmlessly off DOOM's green force field", "Doom wins that one.", "static", "", "clang@0", "", "dark"),
  S(2,"CARD","card","#4 THE X-MEN", "Number four: the X-Men.", "static", "", "whoosh@0"),
  S(3,"MS","wan","CYCLOPS fires a massive red optic blast across the MANSION_RUINS", "Cyclops can level a building.", "push_m", "CYCLOPS|X-Men", "zap@0", "", "night"),
  S(3,"WS","wan","giant SENTINELs stomp through the smoke of the MANSION_RUINS", "But Doom just woke up the Sentinels, robots made to hunt mutants.", "pull_s", "SENTINELS", "rumble@0,clank@2", "", "night"),
  S(2,"CARD","card","#3 THOR", "Number three: Thor.", "static", "", "whoosh@0"),
  S(3,"MS","wan","THOR rises into the air wrapped in golden lightning on the BATTLEFIELD", "Brand new golden lightning. Fans think it's Odin's power.", "push_m", "THEORY", "zap@0", "swell", "epic"),
  S(2,"MS","wan","DOOM stops the crackling axe with one hand", "And the trailer still shows Doom stopping it.", "push_f", "", "clang@0", "", "epic"),
  S(2,"CARD","card","#2 REED RICHARDS", "Number two: Reed Richards.", "static", "", "whoosh@0"),
  S(3,"MS","wan","REED stretches his arm across a glowing control panel in the RETRO_CITY", "The smartest man alive, and Doom's oldest rival.", "push_s", "MR. FANTASTIC|Reed Richards", "", "", "day"),
  S(3,"MS","plate","REED and DOOM face each other across a table in the CASTLE", "Every Doom story ends up as Reed versus Victor.", "push_s", "", "", "drone", "dark"),
  S(2,"CARD","card","#1 FRANKLIN RICHARDS", "Number one: Franklin Richards.", "static", "", "BOOM_low@0", "hit"),
  S(3,"MS","wan","FRANKLIN stands small in a vast glowing room, reality bending around his raised hands", "A four-year-old who can rewrite reality.", "push_s", "FRANKLIN|Reed and Sue's son", "magic@0", "drop", "epic"),
  S(3,"MS","wan","DOOM kneels beside FRANKLIN, offering his armoured hand", "That's why Doom went to him first.", "push_s", "", "", "", "dark"),
  S(3,"CU","hero","DOOM's glowing eyes behind the mask, green light", "He doesn't need to beat the heroes. He needs the kid. Comment your number one.", "push_s", "", "", "", "dark"),
 ]))

# V5 ---- L5 anime x ROLL-CALL GUIDE ----------------------------------------------------------------------------
EPISODES.append(dict(
 id="V05", slug="every-team-in-doomsday", look="L5_anime", structure="roll-call guide", order=5,
 title="Stopped after Endgame? Every team in Doomsday", hook_title="STOPPED AFTER ENDGAME?",
 shots=[
  S(3,"WS","wan","a huge lineup of heroes stands facing DOOM across the BATTLEFIELD, wind blowing capes", "Stopped watching Marvel after Endgame? Here's every team in Doomsday.", "push_s", "", "wind@0", "build", "epic"),
  S(3,"MCU","hero","DOOM in the CASTLE, green magic in one hand", "The villain: Doctor Doom, a king, a genius and a sorcerer.", "push_s", "DOCTOR DOOM|Robert Downey Jr.", "magic@0", "drone", "dark"),
  S(2,"CARD","card","TEAM 1: THE AVENGERS", "Team one: the Avengers.", "static", "", "whoosh@0", "build"),
  S(3,"MS","wan","SAM lands and raises his shield in the NYC", "Sam Wilson is Captain America now.", "push_m", "CAPTAIN AMERICA|Sam Wilson", "whoosh@0", "", "day"),
  S(3,"MS","wan","THOR walks hand in hand with LOVE, golden sparks around his free hand", "Thor is back, now a dad to a girl named Love.", "push_s", "THOR + LOVE", "", "", "day"),
  S(3,"MS","wan","STEVE stands in a doorway of the HOME, older and bearded", "And the original Steve Rogers is back too.", "push_s", "STEVE ROGERS", "", "", "day"),
  S(2,"CARD","card","TEAM 2: THE NEW AVENGERS", "Team two: the New Avengers.", "static", "", "whoosh@0"),
  S(4,"WS","wan","YELENA, BUCKY, RED_GUARDIAN, WALKER, GHOST and BOB stand together on a rooftop of the NYC", "Former spies and screw-ups from Thunderbolts, now officially Avengers.", "pull_s", "NEW AVENGERS|Yelena, Bucky, Bob...", "", "", "day"),
  S(2,"CARD","card","TEAM 3: THE FANTASTIC FOUR", "Team three: the Fantastic Four.", "static", "", "whoosh@0"),
  S(3,"MS","wan","REED stretches his arm across the room in the RETRO_CITY", "Reed stretches.", "push_s", "MR. FANTASTIC", "", "", "day"),
  S(2,"MS","wan","SUE fades invisible behind a shimmering force field", "Sue turns invisible.", "push_s", "INVISIBLE WOMAN", "shimmer@0", "", "day"),
  S(2,"MS","wan","JOHNNY bursts into flames and flies upward", "Johnny bursts into flames.", "push_m", "HUMAN TORCH", "whoosh@0", "", "day"),
  S(2,"MS","wan","BEN cracks his rocky knuckles and grins", "Ben is made of rock.", "push_s", "THE THING", "crack@0", "", "day"),
  S(3,"MS","wan","FRANKLIN sits on the floor of the RETRO_CITY home, toys floating around him", "They come from another universe, with their son Franklin.", "push_s", "FRANKLIN", "shimmer@0", "", "day"),
  S(2,"CARD","card","TEAM 4: THE X-MEN", "Team four: the X-Men.", "static", "", "whoosh@0"),
  S(3,"WS","wan","CHARLES, MAGNETO and CYCLOPS together in the MANSION_RUINS", "The original movie cast is back.", "push_s", "PROFESSOR X · MAGNETO · CYCLOPS", "", "", "night"),
  S(3,"MS","wan","NIGHTCRAWLER teleports in a puff of blue smoke beside MYSTIQUE, BEAST and GAMBIT", "Nightcrawler, Mystique, Beast and Gambit too.", "push_s", "", "bamf@0", "", "night"),
  S(3,"MS","wan","LOKI on his throne at the END_OF_TIME holding glowing timelines", "And Loki is holding every timeline together.", "push_s", "LOKI", "magic@0", "drone", "night"),
  S(3,"WS","wan","all four teams step through blue smoke portals together in the PORTALS plaza", "Four teams, one villain.", "push_m", "", "whoosh@0,whoosh@1", "drop", "epic"),
  S(3,"CARD","card","SAVE THIS FOR DEC 18", "Save this before December eighteenth.", "static"),
 ]))

# V6 ---- L6 motion comic x HOT TAKE ---------------------------------------------------------------------------
EPISODES.append(dict(
 id="V06", slug="doom-might-be-right", look="L6_comic", structure="hot take", order=6,
 title="What if Doctor Doom is right?", hook_title="WHAT IF DOOM IS RIGHT?",
 shots=[
  S(3,"MCU","hero","DOOM stands on a balcony of the CASTLE_EXT, cloak blowing, looking at a cracked sky", "Doctor Doom might be the only one actually trying to save the multiverse.", "push_s", "DOCTOR DOOM", "wind@0", "drone", "dark"),
  S(3,"EWS","wan","two Earths in SPACE grind together and crack", "Here's the problem: universes are crashing into each other.", "push_s", "", "rumble@0", "build", "epic"),
  S(3,"MS","wan","CLEA warns STRANGE, pointing at a torn glowing sky over the NYC", "Doctor Strange was warned about it. It's called an incursion.", "push_s", "DOCTOR STRANGE + CLEA", "", "", "night"),
  S(2,"WS","wan","both Earths explode in white light in SPACE", "Every crash wipes out two worlds.", "static", "", "BOOM@0", "hit", "epic"),
  S(3,"WS","wan","the heroes argue loudly with each other in the PORTALS plaza", "The heroes' plan? They're still fighting each other.", "push_s", "", "", "", "day"),
  S(3,"MS","wan","DOOM studies a glowing map of many worlds in the CASTLE", "Doom's plan? Take control, so it never happens again.", "push_s", "", "magic@0", "drone", "dark"),
  S(2,"CARD","card","HE'S DONE IT BEFORE.", "And in the comics, it works.", "static", "", "whoosh@0", "swell"),
  S(4,"WS","wan","DOOM floats above a patchwork planet stitched from many worlds", "When the multiverse died, Doom stitched the pieces into one world, and ruled it like a god.", "push_s", "SECRET WARS · 2015 comic", "magic@0", "drop", "epic"),
  S(3,"CARD","card","NEXT MOVIE: SECRET WARS", "Marvel's very next Avengers movie? It's called Secret Wars.", "static", "", "BOOM_low@0"),
  S(3,"MCU","wan","DOOM speaks, pointing at the heroes in the CASTLE", "He says the heroes are living stolen lives.", "push_s", "", "", "drone", "dark"),
  S(3,"MS","wan","STEVE dances with PEGGY in the DANCE_1940s room", "Steve took a life in the past that wasn't his.", "push_s", "STEVE ROGERS", "", "sad", "memory"),
  S(3,"MS","wan","LOKI on his throne at the END_OF_TIME bends the glowing timelines", "Loki rewrote time itself.", "push_s", "LOKI", "magic@0", "", "night"),
  S(2,"CARD","card","TO DOOM, THAT'S THEFT.", "To Doom, that's theft.", "static", "", "", "hit"),
  S(3,"WS","wan","SENTINELs stomp through the MANSION_RUINS", "But he's also waking robots built to hunt mutants...", "pull_s", "", "rumble@0,clank@1", "drone", "night"),
  S(3,"MS","wan","DOOM holds out his hand to FRANKLIN, who looks up frightened", "...and going after a four-year-old's powers.", "push_s", "FRANKLIN RICHARDS", "", "", "dark"),
  S(3,"CU","hero","DOOM's mask, half in green light, half in shadow", "So: villain, or the only adult in the room? Comment.", "push_s", "", "", "", "dark"),
 ]))

# V7 ---- L7 pixel x COMEDY SPEED-RUN --------------------------------------------------------------------------
EPISODES.append(dict(
 id="V07", slug="doomsday-homework", look="L7_pixel", structure="comedy speed-run", order=7,
 title="All your Doomsday homework in 75 seconds", hook_title="ALL THE HOMEWORK. 75 SECONDS.",
 shots=[
  S(3,"MS","wan","a huge stack of glowing movie tapes towers over a tiny STEVE in the STUDIO", "Doomsday has like fourteen movies of homework. Lock in.", "push_s", "", "whoosh@0", "build", "day"),
  S(3,"MS","wan","STEVE slow-dances with PEGGY in the DANCE_1940s room, hearts floating", "Endgame: Steve goes back in time to live with Peggy. Romantic.", "push_s", "STEVE ROGERS", "ping@0", "", "memory"),
  S(2,"MCU","plate","a crack of light splits the wall behind STEVE and PEGGY", "Also, maybe, broke the universe.", "push_f", "THEORY", "crack@0", "cut", "memory"),
  S(3,"MS","wan","LOKI grabs a glowing blue cube and vanishes in a flash in the NYC", "Loki steals the Tesseract, gets arrested by literal time cops.", "push_m", "LOKI", "zap@0", "build", "day"),
  S(4,"MS","wan","LOKI sits alone on a throne at the END_OF_TIME holding glowing green timelines", "He ends up holding every timeline together. Forever. Alone. Normal Tuesday.", "push_s", "", "magic@0", "drone", "night"),
  S(3,"MS","wan","CLEA grabs STRANGE by the cape and points at a torn sky over the NYC", "Doctor Strange learns universes can crash into each other. Remember that.", "push_s", "DOCTOR STRANGE", "rip@0", "", "night"),
  S(3,"MS","wan","THOR carries LOVE on his shoulders, both laughing", "Thor adopts a kid named Love. Wholesome. Hold that thought.", "push_s", "THOR + LOVE", "", "bed", "day"),
  S(4,"WS","wan","YELENA, BUCKY and RED_GUARDIAN pose awkwardly as cameras flash in the NYC", "A team of misfits saves New York and gets renamed the New Avengers. Nobody asked them.", "push_s", "NEW AVENGERS", "click_fast@0", "", "day"),
  S(3,"MS","wan","REED, SUE, JOHNNY and BEN wave from a retro rocket in the RETRO_CITY", "The Fantastic Four live in a whole other universe.", "push_s", "FANTASTIC FOUR", "", "build", "day"),
  S(3,"MS","wan","SUE holds baby FRANKLIN, whose eyes glow and toys float", "They have a baby, Franklin. The baby can warp reality. Cool cool cool.", "push_s", "FRANKLIN", "shimmer@0", "", "day"),
  S(3,"MS","wan","DOOM looms in the doorway beside FRANKLIN in the RETRO_CITY home", "Then Doom shows up next to the baby. Not cool.", "push_m", "DOCTOR DOOM", "BOOM_low@0", "hit", "dark"),
  S(3,"WS","wan","CHARLES, MAGNETO and CYCLOPS walk out of smoke in the MANSION_RUINS", "Oh, and the old X-Men from the 2000s movies are back.", "push_s", "X-MEN", "", "build", "night"),
  S(3,"CU","plate","close on DOOM's mask", "Doom is played by Robert Downey Jr. Yes. Iron Man.", "push_s", "Robert Downey Jr.", "", "", "dark"),
  S(4,"WS","wan","two Earths crash in the CITY_SKY while DOOM reaches toward a glowing FRANKLIN", "Put it together: universes crashing, a kid who can fix reality, and Doom wants him.", "push_s", "", "rumble@0", "drop", "epic"),
  S(3,"CARD","card","THAT'S DOOMSDAY. DEC 18.", "That's Doomsday. You're welcome.", "static", "", "ping@0"),
 ]))

# V8, V9 ---- the partner's v3 looks, added 2026-11-29 as EXTRA Shorts after V07 (V01/V02 keep their polygon looks).
# Same scripts, lines, tags and cut times as V01 / V02; only the look is the live-action film look (looks.py L1_live, L2_live).
import copy as _copy
for _src, _id, _look, _order, _tag in ((0, "V08", "L1_live", 8, "35mm live action"), (1, "V09", "L2_live", 9, "anamorphic live action")):
    _e = _copy.deepcopy(EPISODES[_src])
    _e.update(id=_id, look=_look, order=_order, release="2026-12-01" + "ab"[_order - 8], slug=_e["slug"] + "-live", title=_e["title"] + " (" + _tag + ")")
    EPISODES.append(_e)

# V10 ---- L8 LEGO stop-motion (brickfilm) x THREE CLUES (the partner's add-on 2 'V08', renamed V10 here; renders right after V09) --------------------------------------
# The point: the heroes fighting each other are each saving their own world (a THEORY, flagged on screen).
# The loop: "who's the bad guy?" (shot 2) is closed twice: "neither team" (shot 12), "everyone against Doom" (18).
# The object: the two Earths (seen in the sky, colliding, one crumbling, then one behind each team at the turn, shot 11).
# Every line uses the facts list above, plus TWO things that are not in it and should be checked before posting:
#     FACT    the X-Men of the 2000s films live in a different universe from the Avengers (Deadpool & Wolverine, 2024).
#     THEORY  "if one Earth is destroyed, the other survives" is the comics' incursion rule (New Avengers, 2013);
#             the film has not said it. Shots 10 and 11 say "the theory" and carry the THEORY stamp.
# Three first-time readers who saw only the shots (2026-11-29) all gave the point back and scored it 4 of 5. They
# could not place the robot, the actor's name, the two older X-Men or Thor: hence the SENTINELS tag, "DOCTOR DOOM ·
# the villain" and the names on the X-MEN and AVENGERS tags. One read shot 10 as contradicting shot 6 (both Earths
# die): hence "destroy one Earth FIRST". "Stolen lives" is Doom's own line; the film has not explained it.
# The last two fixes (shot 10's line, the AVENGERS tag) were made after the third reading and were not read again.
EPISODES.append(dict(
 id="V10", slug="why-cap-fights-cyclops", look="L8_brick", structure="three clues", order=10, release="2026-12-01c",
 title="Why Captain America fights Cyclops", hook_title="WHY CAP FIGHTS CYCLOPS",
 shots=[
  S(4,"MS","wan","CYCLOPS fires a red beam from his visor and SAM blocks it with his shield on the BATTLEFIELD, sparks burst", "In the Avengers: Doomsday trailer, Captain America fights Cyclops from the X-Men.", "push_m", "CAPTAIN AMERICA|Sam Wilson", "clang@1", "drone", "epic"),
  S(3,"MCU","wan","CYCLOPS lowers his hand from his glowing red visor on the BATTLEFIELD", "Heroes against heroes. So who's the bad guy?", "push_s", "CYCLOPS|leader of the X-Men", "", "", "epic"),
  S(2,"CARD","card","THREE CLUES.", "Here are three clues.", "static", "", "whoosh@0", "build"),
  S(3,"EWS","wan","people on the street stare up at the CITY_SKY as the second Earth grows bigger", "Clue one: there's a second Earth in the sky.", "push_s", "", "rumble@0", "", "night"),
  S(3,"WS","wan","two Earths in SPACE drift slowly toward each other", "That's an incursion: two universes crashing into each other.", "push_s", "", "rumble@0", "build", "epic"),
  S(3,"WS","wan","two Earths in SPACE touch and both burst apart into thousands of loose plastic bricks", "When they touch, both worlds are destroyed.", "static", "", "BOOM@1", "hit", "epic"),
  S(3,"WS","wan","CHARLES, MAGNETO and CYCLOPS stand side by side in the MANSION_RUINS", "Clue two: these X-Men come from a different universe.", "push_s", "X-MEN|Professor X, Magneto, Cyclops", "", "drone", "night"),
  S(2,"MS","wan","SAM and THOR stand side by side in the NYC", "The Avengers come from this one.", "push_s", "AVENGERS|Captain America and Thor", "", "", "day"),
  S(3,"CARD","card","TWO EARTHS. TWO TEAMS.", "Now put those together: two Earths, two teams.", "static"),
  S(3,"WS","wan","two Earths in SPACE side by side: one cracks and crumbles into loose plastic bricks while the other stays whole", "The theory: destroy one Earth first, and the other one survives.", "push_s", "THEORY", "crack@1", "cut", "epic"),
  S(3,"MS","wan","SAM and CYCLOPS stand face to face on the BATTLEFIELD, a glowing Earth in the sky behind each of them", "So each team is fighting to save its own world.", "push_m", "THEORY", "BOOM_low@0", "hit", "epic"),
  S(3,"CARD","card","NOBODY IS THE BAD GUY?", "If that's right, neither team is the bad guy.", "static"),
  S(3,"WS","wan","DOOM walks slowly down the stairs of the CASTLE", "So who is? Clue three: Doctor Doom.", "pull_s", "DOCTOR DOOM|the villain", "steps@0", "drone", "dark"),
  S(4,"CU","wan","DOOM points slowly at the camera in the CASTLE", "He says the heroes live stolen lives, and must give them back.", "push_s", "", "", "", "dark"),
  S(3,"MCU","wan","DOOM raises one hand in the CASTLE; behind him the SENTINEL opens its glowing eyes", "And he's waking an army of giant robots.", "push_m", "SENTINELS|giant robots", "hum_rise@0", "build", "dark"),
  S(4,"MS","wan","THOR stands between SAM and CYCLOPS on the BATTLEFIELD, holding one open hand out to each of them", "That's why Thor asks the teams to put their differences aside.", "push_s", "THOR|God of Thunder", "zap@0", "swell", "epic"),
  S(3,"CARD","card","THE REAL FIGHT IS DOOM.", "Because the real fight isn't hero against hero.", "static", "", "BOOM_low@0"),
  S(2,"CU","hero","DOOM's mask in green light, eyes glowing", "It's everyone against Doom.", "push_s", "", "", "drone", "dark"),
  S(2,"CARD","card","DECEMBER 18", "Avengers: Doomsday, December eighteenth.", "static", "", "ping@0"),
  S(3,"MS","plate","SAM and CYCLOPS stand face to face on the BATTLEFIELD", "Would you save your world, or theirs? Comment.", "push_m", "", "", "drop", "epic"),
 ]))
