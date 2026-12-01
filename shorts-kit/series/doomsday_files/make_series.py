"""DOOMSDAY FILES - a 10-part series leading into Avengers: Doomsday (in theaters 2026-12-18).

Series bible (what stays the same every episode, so viewers recognise it):
  - narrator Qwen3 'Aiden', calm mid-low storyteller; one blocky-3D look; 'PART n/10' chip; series name top-left
  - the MULTIVERSE gauge: drains across the whole series (100% in part 1 -> 0% at the end of part 10)
  - every episode ends on ONE open question that the next episode answers (cliffhanger card 'NEXT: PART n')
What changes every episode (so it never feels like the same video twice):
  - the story, the setting, the characters, the format (POV life story, contrarian, visual explainer, underdog comedy,
    roll call, mystery in 3 clues, staccato, team assembly, ranking, speed-run finale) and the hook type.

    python series/doomsday_files/make_series.py      -> shorts/D01..D10/story.json
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERIES = 'DOOMSDAY FILES'
VOICE = {"engine": "qwen3", "speaker": "Aiden", "fallback_kokoro": "bm_lewis",
         "base_instruct": "A calm, low, confident male storyteller. Mid-low pitch, unhurried, warm, slightly dramatic, like a "
                          "movie-trailer narrator telling a secret. Clear emphasis on key words. Deep chest voice."}
MUSIC_BASE = "dark cinematic hybrid orchestral underscore, pulsing low synth bass, brooding strings, soft taiko, instrumental, no vocals"


def St(set_, cast=None, frame='medium', cam='push', mood='day', fx=None, **kw):
    d = dict(set=set_, mood=mood, cast=cast or [], frame=frame, cam=cam, fx=fx or [])
    d.update(kw)
    return d


def P(who, x=0, y=0, face='neutral', face_b=None, do=None, turn=0, z=None, **kw):
    d = dict(who=who, at=[x, y] + ([z] if z is not None else []), face=face, turn=turn, do=do or ['idle'])
    if face_b:
        d['face_b'] = face_b
    d.update(kw)
    return d


def shot(line, instruct, accent, stage=None, scene=None, hud=None, pause=0.25, **kw):
    d = dict(line=line, instruct=instruct, accent=accent, pause_after=pause)
    if stage:
        d['stage'] = stage
    if scene:
        d['scene'] = scene
    if hud is not None:
        d['hud'] = hud
    d.update(kw)
    return d


EP = []

# ---------------------------------------------------------------- 1  POV life story
EP.append(dict(slug='who_is_doom', title='Who is Doctor Doom?', hook_title='POV:|YOU ARE VICTOR VON DOOM', hud=(100, 95),
    music=dict(caption=MUSIC_BASE + ", old-world Eastern European melody on solo violin, a story being told by a fire", bpm=112, key='D minor'),
    next='NEXT: PART 2|THE DAY THE MULTIVERSE BROKE',
    shots=[
    shot("POV: you're the smartest kid alive... born in the poorest country in Europe.", "intimate, drawing the listener in, a small pause after 'alive'", 'smartest',
         St('latveria', [P('victor_kid', 0, 0, 'stern', do=['look_up@0.5'])], 'full', 'crane', 'dusk'), tag='LATVERIA'),
    shot("Your mother practices magic. One night, she never comes home.", "soft, sad, slower on the second sentence", 'magic',
         St('latveria', [P('cynthia', -1.2, 1.5, 'smile', 'worried', do=['glow_hands@0.25', 'face@0.6']), P('victor_kid', 1.4, 0, 'smile', 'worried', turn=-25, do=['face@0.7'])], 'full', 'push', 'night')),
    shot("So you make one promise: you'll bring her back.", "quiet determination", 'promise',
         St('latveria', [P('victor_kid', 0, 0, 'stern', do=['look_up@0.4'])], 'close', 'push', 'night', fx=['magic_circle@0,0'])),
    shot("You grow up and win a place at a top American university.", "lighter, things looking up", 'university',
         St('lab', [P('victor', 0, 0, 'smirk', do=['walk:0,3'])], 'full', 'drift', 'studio')),
    shot("Your roommate? Reed Richards. He thinks you're reckless.", "dry, a hint of rivalry", 'Reed',
         St('lab', [P('victor', -1.6, 0, 'stern', turn=20, do=['arms_cross']), P('reed', 1.6, 0.4, 'worried', turn=-20, do=['talk'])], 'full', 'orbit', 'studio'), tag='REED RICHARDS'),
    shot("You build a machine to reach your mother's soul.", "obsessive, hushed", 'soul',
         St('lab', [P('victor', -2.5, 0, 'stern', turn=25, do=['glow_hands@0.4'])], 'full', 'push', 'dark', fx=['machine@1.5,5'])),
    shot("Reed spots a mistake in your math. You ignore him.", "matter-of-fact, then cold on 'ignore'", 'ignore',
         St('lab', [P('reed', 1.8, 0.5, 'worried', turn=-25, do=['point@0.3']), P('victor', -1.6, 0, 'angry', turn=20, do=['shake_head@0.6'])], 'medium', 'push', 'studio')),
    shot("The machine explodes. It scars your face.", "sudden, heavy, a beat between the sentences", 'scars',
         St('lab', [P('victor', -2.5, 0, 'shock', do=['shocked@0.25'])], 'full', 'static', 'dark', fx=['machine@1.5,5', 'flash@0.2'], machine_blow=0.2), flash='white', sfx=['boom@0.3']),
    shot("You run to the mountains of Tibet, where monks forge you a suit of armor.", "travelling, mythic", 'armor',
         St('tibet', [P('victor_scar', 0, 0, 'stern', do=['look_up@0.5']), P('monk', -2.6, 1.6, turn=25), P('monk', 2.6, 1.6, turn=-25)], 'wide', 'crane', 'day'), tag='TIBET'),
    shot("You put the iron mask on while it's still burning hot.", "slow, almost a whisper", 'burning', scene='mask_close', sfx=['ignite@0.4']),
    shot("Then you go home... and take Latveria for yourself.", "rising, regal", 'Latveria',
         St('latveria', [P('doom', 0, 4, eyes=22, do=['walk:0,0']), P('civ_a', -3, -1, 'shock', turn=30, do=['kneel@0.5']), P('civ_b', 3, -1, 'worried', turn=-30, do=['kneel@0.55'])], 'full', 'low_push', 'dusk'), tag='DOCTOR DOOM'),
    shot("You're not a hero. You're not a villain. You're Doom.", "proud, staccato, each sentence landing", 'Doom', scene='balcony', pause=0.4),
    shot("And one day, reality itself starts to crack.", "ominous cliffhanger, slow", 'crack',
         St('nyc_street', [P('civ_c', -1.4, 0, 'shock', do=['look_up@0.3']), P('civ_d', 1.4, 0.5, 'shock', do=['look_up@0.35'])], 'full', 'tilt_up', 'night', fx=['rift']), hud=95, sfx=['rumble@0.3']),
    shot("Part two: the day the multiverse broke.", "low, a promise", 'broke', scene='card_secretwars', card='NEXT: PART 2|THE DAY THE MULTIVERSE BROKE', pause=1.0),
    ]))

# ---------------------------------------------------------------- 2  contrarian snapback
EP.append(dict(slug='loki_holds_it', title='Loki is holding up the multiverse', hook_title="LOKI'S ENDING|WASN'T SAD", hud=(95, 86),
    music=dict(caption=MUSIC_BASE + ", ticking clock percussion, lonely celesta motif, vast choir pad", bpm=118, key='E minor'),
    shots=[
    shot("Everyone thinks Loki's story ended sad.", "calm, setting up a common belief", 'sad',
         St('end_of_time', [P('loki', 0, 4, 'stern', do=['sit_throne'])], 'wide', 'pull', 'cosmic'), tag='LOKI'),
    shot("Look closer.", "a firm, quiet snap", 'closer', St('end_of_time', [P('loki', 0, 4, 'smirk', do=['sit_throne', 'look_down@0.5'])], 'close', 'punch', 'cosmic'), flash='green', pause=0.3),
    shot("He's the only thing holding the multiverse together.", "awe, slow", 'only',
         St('end_of_time', [P('loki', 0, 4, 'stern', do=['sit_throne', 'glow_hands@0.3'])], 'wide', 'crane', 'cosmic')),
    shot("It started at the TVA, an office that erases any timeline that goes off-script.", "brisk, explaining", 'erases',
         St('tva_office', [P('loki', -1.5, 0, 'smirk', turn=20, do=['talk']), P('mobius', 1.6, 0.4, 'smile', turn=-20, do=['arms_cross'])], 'medium', 'push', 'tva'), tag='THE TVA'),
    shot("Behind it was one man, He Who Remains, deleting every other reality.", "cold, ominous on 'deleting'", 'deleting',
         St('end_of_time', [P('hwr', 0, 4, 'smirk', do=['sit_throne'])], 'medium', 'push', 'cosmic'), tag='HE WHO REMAINS'),
    shot("Then Sylvie killed him.", "blunt, a beat before 'killed'", 'killed',
         St('end_of_time', [P('sylvie', -1.5, 0, 'angry', turn=20, do=['fight@0.3']), P('hwr', 1.6, 1, 'shock', turn=-20, do=['shocked@0.4'])], 'medium', 'punch', 'cosmic'), flash='white', sfx=['hit@0.4']),
    shot("Timelines exploded in every direction.", "big, fast", 'exploded',
         St('end_of_time', [], 'wide', 'pull', 'cosmic', fx=['flash@0.1']), hud=90, sfx=['boom@0.1']),
    shot("The machine built to hold them blew apart.", "tense", 'blew',
         St('tva_office', [P('mobius', 0, 0, 'shock', do=['shocked@0.3'])], 'full', 'static', 'tva', fx=['machine@0,6', 'flash@0.3'], machine_blow=0.3), sfx=['boom@0.4']),
    shot("So Loki grabbed every timeline with his bare hands...", "rising, heroic", 'grabbed',
         St('end_of_time', [P('loki', 0, 0, 'angry', do=['walk:0,3', 'glow_hands@0.5'])], 'full', 'low_push', 'cosmic', fx=['timeline_tree'])),
    shot("...and sat on a throne at the end of time. Forever.", "slow, bittersweet, weight on 'forever'", 'Forever',
         St('end_of_time', [P('loki', 0, 4, 'neutral', do=['sit_throne'])], 'epic', 'pull', 'cosmic'), pause=0.5),
    shot("Lonely? Yes. But every universe survives because of him.", "warm, proud", 'survives',
         St('end_of_time', [P('loki', 0, 4, 'smile', do=['sit_throne'])], 'close', 'push', 'cosmic')),
    shot("Surviving isn't the same as safe. Now, universes can crash.", "ominous cliffhanger", 'crash',
         St('space', [], 'wide', 'push', 'cosmic', fx=['earths_collide']), hud=86, sfx=['rumble@0.2']),
    shot("Part three: when two universes collide.", "low, a promise", 'collide', scene='card_secretwars', card='NEXT: PART 3|WHEN UNIVERSES COLLIDE', pause=1.0),
    ]))

# ---------------------------------------------------------------- 3  visual-hook explainer
EP.append(dict(slug='incursions', title='When universes collide', hook_title='WHEN THESE TWO TOUCH|BOTH DISAPPEAR', hud=(86, 76),
    music=dict(caption=MUSIC_BASE + ", deep sub pulses, rising tension, metallic hits, cosmic dread", bpm=120, key='C minor'),
    shots=[
    shot("When these two Earths touch, both universes die.", "calm, chilling", 'die', scene='earths_collide', sfx=['rumble@0.5']),
    shot("Marvel calls it an incursion.", "naming it, deliberate", 'incursion', St('space', [], 'wide', 'drift', 'cosmic', fx=['earths'])),
    shot("Picture every universe as a bubble.", "explaining to a friend", 'bubble',
         St('studio', [P('reed', 1.6, 0, 'smile', turn=-15, do=['talk'])], 'medium', 'push', 'studio', fx=['holo_table@-1.5,-0.5']), tag='REED RICHARDS'),
    shot("When two bubbles drift together, the spot where they touch is Earth.", "clear, a little ominous at the end", 'Earth',
         St('studio', [P('reed', 1.6, 0, 'worried', turn=-15, do=['point@0.4'])], 'close', 'push', 'studio', fx=['holo_table@-1.5,-0.5'])),
    shot("The sky cracks open. You can see the other Earth above you.", "awe and fear", 'other',
         St('nyc_street', [P('civ_a', -1.4, 0, 'shock', do=['look_up@0.2']), P('civ_b', 1.4, 0.5, 'shock', do=['look_up@0.25']), P('kid', 0, -1, 'worried', do=['look_up@0.3'])], 'full', 'tilt_up', 'night', fx=['rift'])),
    shot("Eight hours later, both worlds are gone.", "heavy, slow", 'gone', scene='earths_explode', hud=80, sfx=['boom@0.3']),
    shot("Unless... you destroy the other Earth first.", "a dark whisper after a pause", 'destroy',
         St('space', [], 'wide', 'push', 'red', fx=['earths']), pause=0.4),
    shot("In the comics, the smartest heroes alive faced that exact choice.", "serious", 'choice',
         St('castle_hall', [P('reed', -2.6, 0, 'worried', turn=20), P('strange', -0.9, 0.6, 'stern', turn=10), P('shuri', 0.9, 0.6, turn=-10), P('namor', 2.6, 0, 'stern', turn=-20, do=['arms_cross'])], 'full', 'orbit', 'dark', fx=['holo_table@0,-2']), tag='THE ILLUMINATI'),
    shot("Kill billions to save billions?", "quiet, letting it hang", 'Kill',
         St('castle_hall', [P('reed', -1.4, 0, 'worried', 'shock', turn=20, do=['face@0.4']), P('strange', 1.4, 0.5, 'stern', 'worried', turn=-20, do=['face@0.5'])], 'medium', 'push', 'dark')),
    shot("Some of them said yes.", "cold", 'yes',
         St('castle_hall', [P('namor', 0, 0, 'smirk', do=['arms_cross'])], 'close', 'push', 'red'), tag='NAMOR', sfx=['hit_low@0.2']),
    shot("In the MCU, it's already started. Doctor Strange caused one.", "conspiratorial", 'started', scene='nyc_rift', hud=76),
    shot("And one universe was dying before anyone noticed. The one with Deadpool in it.", "cliffhanger, the last words playful", 'Deadpool',
         St('void', [P('deadpool', 0, 0, do=['shrug@0.6'])], 'full', 'push', 'void')),
    shot("Part four: Deadpool's dying world.", "low, a promise", 'dying', scene='card_secretwars', card="NEXT: PART 4|DEADPOOL'S DYING WORLD", pause=1.0),
    ]))

# ---------------------------------------------------------------- 4  underdog / pain point, comic relief
EP.append(dict(slug='deadpool_world', title="Deadpool's dying world", hook_title='HIS WHOLE UNIVERSE|WAS DYING', hud=(76, 70),
    music=dict(caption="playful heist-movie funk bass and brass stabs over dark cinematic strings, cheeky, instrumental, no vocals", bpm=124, key='A minor'),
    shots=[
    shot("Deadpool was the only one who noticed his whole universe was dying.", "wry, a little sad", 'dying',
         St('plaza', [P('deadpool', 0, 0, do=['talk'])], 'full', 'push', 'dusk'), tag='DEADPOOL'),
    shot("Why? Because Wolverine was dead.", "deadpan, then heavy", 'dead',
         St('battlefield', [P('wolverine', 0, 0, 'stern', do=['kneel@0.1', 'look_down@0.2'])], 'full', 'push', 'dusk'), flash='white'),
    shot("Some universes have one hero holding everything up. An anchor.", "explaining", 'anchor',
         St('tva_office', [P('tva', 1.6, 0.4, 'smile', turn=-20, do=['talk']), P('deadpool', -1.5, 0, turn=20, do=['shrug@0.5'])], 'medium', 'push', 'tva'), tag='THE TVA'),
    shot("Lose the anchor, and the whole world slowly fades.", "quiet", 'fades', St('space', [], 'wide', 'pull', 'cosmic', fx=['earths']), hud=72),
    shot("And the TVA was planning to speed it up.", "outraged under the breath", 'speed',
         St('tva_office', [P('deadpool', 0, 0, do=['shocked@0.4'])], 'medium', 'punch', 'tva', fx=['machine@3,6'])),
    shot("So Wade went shopping... for a new Wolverine.", "comic timing, pause before the punchline", 'shopping',
         St('studio', [P('wolverine', -3, 0, 'smile'), P('wolverine', 0, 0, 'shock'), P('wolverine', 3, 0, 'stern'), P('deadpool', 0, -3, turn=180, do=['point@0.5'])], 'full', 'drift', 'studio'), pause=0.35),
    shot("He picked the worst one.", "dry punchline", 'worst',
         St('studio', [P('wolverine', 0, 0, 'angry', do=['arms_cross'])], 'close', 'punch', 'studio'), sfx=['hit_soft@0.1']),
    shot("They got dumped in the Void, a wasteland for everything the TVA throws away.", "grim adventure", 'Void',
         St('void', [P('deadpool', -1.4, 0, do=['walk:-1.4,4']), P('wolverine', 1.4, 0, 'angry', do=['walk:1.4,4'])], 'wide', 'crane', 'void'), tag='THE VOID'),
    shot("They fought their way back...", "building", 'fought',
         St('battlefield', [P('deadpool', -1.4, 0, do=['fight']), P('wolverine', 1.4, 0.4, 'shout', do=['fight'])], 'full', 'orbit', 'dusk', fx=['embers']), sfx=['hit@0.2', 'hit@0.6']),
    shot("...and saved their universe with seconds to spare.", "triumphant", 'saved',
         St('plaza', [P('deadpool', -1.4, 0, do=['cheer@0.3']), P('wolverine', 1.4, 0.4, 'smile', do=['arms_cross'])], 'full', 'crane', 'day', fx=['portal@0,8,6']), hud=74, sfx=['swell@0']),
    shot("But Deadpool's wasn't the only universe left over. The original X-Men are coming back.", "cliffhanger, intrigue", 'X-Men',
         St('mansion', [P('profx', 0, 0, 'smile')], 'full', 'push', 'day'), hud=70),
    shot("Part five: the X-Men return.", "low, a promise", 'return', scene='card_secretwars', card='NEXT: PART 5|THE X-MEN RETURN', pause=1.0),
    ]))

# ---------------------------------------------------------------- 5  roll call / benefit hook
EP.append(dict(slug='xmen_return', title='The X-Men return', hook_title="HAVEN'T SEEN X-MEN|SINCE 2006?", hud=(70, 63),
    music=dict(caption="heroic 2000s superhero orchestral theme, driving strings and brass, adventurous, instrumental, no vocals", bpm=126, key='G minor'),
    shots=[
    shot("Haven't seen an X-Men movie in twenty years? Here's the team in forty seconds.", "upbeat, helpful, fast", 'forty',
         St('mansion', [P('profx', 0, 0, 'smile'), P('magneto', -2.8, 0.8, 'stern', turn=15), P('cyclops', 2.8, 0.8, 'stern', turn=-15), P('beast', -5.4, 2, 'smile'), P('mystique', 5.4, 2, 'smirk')], 'wide', 'push', 'day')),
    shot("Professor X. The most powerful mind on Earth.", "respectful", 'mind',
         St('mansion', [P('profx', 0, 0, 'smile', do=['glow_hands@0.4#9ac8ff'])], 'close', 'push', 'day'), tag='PROFESSOR X'),
    shot("Magneto. His oldest friend, and his oldest enemy.", "weighty", 'enemy',
         St('battlefield', [P('magneto', 0, 0, 'stern', do=['glow_hands@0.4#c85aff', 'float'])], 'full', 'low_push', 'dusk'), tag='MAGNETO'),
    shot("Cyclops. Laser eyes he can't switch off.", "punchy", 'Laser',
         St('mansion', [P('cyclops', 0, 0, 'stern', do=['turn_cam@0.3'], turn=40)], 'close', 'punch', 'night'), tag='CYCLOPS'),
    shot("Beast. A genius in a blue fur coat.", "light, amused", 'genius',
         St('lab', [P('beast', 0, 0, 'smile', do=['talk'])], 'medium', 'push', 'studio'), tag='BEAST'),
    shot("Mystique. She can look like anyone, even you.", "sly", 'anyone',
         St('nyc_street', [P('mystique', 0, 0, 'smirk', do=['turn_cam@0.4'], turn=-40)], 'medium', 'push', 'night'), tag='MYSTIQUE', flash='blue'),
    shot("Nightcrawler. Blink, and he's behind you.", "playful whisper on 'behind you'", 'Blink',
         St('mansion', [P('nightcrawler', 0, 0, 'smirk')], 'medium', 'whip', 'night', fx=['flash@0.5']), tag='NIGHTCRAWLER', sfx=['whoosh@0.5']),
    shot("And Gambit, who finally got his big-screen moment in Deadpool and Wolverine.", "fun", 'Gambit',
         St('void', [P('gambit', 0, 0, 'smirk', do=['glow_hands@0.4#ff4fd0'])], 'full', 'orbit', 'void'), tag='GAMBIT'),
    shot("Why does this matter? They're from a different universe.", "turning serious", 'different',
         St('space', [], 'wide', 'push', 'cosmic', fx=['earths']), hud=66),
    shot("And when universes start crashing, nobody stays in their own lane.", "ominous", 'crashing',
         St('battlefield', [P('cyclops', -1.6, 0, 'angry', turn=20), P('magneto', 1.6, 0.5, 'stern', turn=-20, do=['glow_hands@0.3#c85aff'])], 'full', 'orbit', 'red')),
    shot("But the biggest shock in the trailer isn't the X-Men. It's a man who was supposed to be retired.", "cliffhanger, slow on 'retired'", 'retired',
         St('studio', [P('steve', 0, 0, 'neutral', turn=170, do=['turn_cam@0.6'])], 'medium', 'push', 'memory'), hud=63),
    shot("Part six: why is Steve Rogers back?", "low, a promise", 'Steve', scene='card_secretwars', card='NEXT: PART 6|WHY IS STEVE ROGERS BACK?', pause=1.0),
    ]))

# ---------------------------------------------------------------- 6  mystery in three clues
EP.append(dict(slug='steve_back', title='Why is Steve Rogers back?', hook_title='HE RETIRED IN 2019.|SO WHY IS HE BACK?', hud=(63, 55),
    music=dict(caption="nostalgic 1940s big-band brass motif turning into dark suspense strings, mystery, instrumental, no vocals", bpm=114, key='F minor'),
    shots=[
    shot("Steve Rogers retired in 2019. So why is he in the Doomsday trailer?", "curious, intrigued", 'why',
         St('studio', [P('steve', 0, 0, 'neutral', do=['look_up@0.6'])], 'medium', 'push', 'studio'), tag='STEVE ROGERS'),
    shot("Clue one. In Endgame, Steve went back in time to live his life with Peggy.", "warm, nostalgic", 'Peggy',
         St('studio', [P('steve', -1.2, 0, 'smile', turn=30, do=['dance']), P('peggy', 1.2, 0.3, 'smile', turn=-30, do=['dance'])], 'full', 'orbit', 'memory'), tag='CLUE 1'),
    shot("He grew old there, then handed his shield to Sam.", "bittersweet", 'shield',
         St('plaza', [P('steve_old', -1.4, 0, 'smile', turn=25, do=['point@0.4']), P('sam', 1.4, 0.4, 'worried', turn=-25)], 'full', 'push', 'dusk')),
    shot("That means there's a whole other timeline where Steve lived an entire life.", "thoughtful", 'timeline',
         St('end_of_time', [P('steve', 0, 2, 'neutral')], 'wide', 'pull', 'cosmic', fx=['timeline_tree'])),
    shot("Clue two. The first teaser shows Steve back home, holding a baby.", "softer, a reveal", 'baby',
         St('nursery', [P('steve', 1.6, 2.5, 'smile', turn=-30, do=['look_down@0.3'])], 'full', 'push', 'night', fx=['baby@0,3.4,2.2']), tag='CLUE 2'),
    shot("Steve has a family now. Something to lose.", "quiet, weight on 'lose'", 'lose',
         St('nursery', [P('steve', 0, 0, 'smile', 'worried', do=['face@0.5'])], 'close', 'push', 'night')),
    shot("Clue three. Doctor Doom.", "cold, a beat after 'three'", 'Doom', scene='doom_turn', tag='CLUE 3', sfx=['hit@0.1']),
    shot("The big fan theory? Doom takes Steve's family to build his new world.", "conspiratorial", 'family',
         St('castle_hall', [P('doom', 0, 2.6, eyes=22, do=['glow_hands@0.4'])], 'medium', 'push', 'dark', fx=['holo_table@0,-1.2']), tag='FAN THEORY'),
    shot("And a Steve Rogers with nothing left to lose is the most dangerous man alive.", "rising, intense", 'dangerous',
         St('battlefield', [P('cap_steve', 0, 0, 'angry', do=['walk:0,-2'])], 'full', 'low_push', 'red', fx=['embers']), hud=58),
    shot("But to get here, someone had to bring him across universes. And in the trailer, it's the Fantastic Four.", "cliffhanger", 'Fantastic',
         St('retro_city', [P('reed', -2.4, 0, 'smile'), P('sue', -0.8, 0.3, 'smile'), P('johnny', 0.8, 0.3, 'smirk'), P('ben', 2.8, 0.5)], 'full', 'push', 'day'), hud=55),
    shot("Part seven: the family Doom is hunting.", "low, a promise", 'hunting', scene='card_secretwars', card='NEXT: PART 7|THE FANTASTIC FOUR', pause=1.0),
    ]))

# ---------------------------------------------------------------- 7  staccato
EP.append(dict(slug='fantastic_four', title='The Fantastic Four and the baby Doom wants', hook_title='NEW EARTH. NEW TEAM.|ONE BABY.', hud=(55, 46),
    music=dict(caption="retro-futurist 1960s space-age orchestral, theremin melody, vibraphone, turning dark and tense, instrumental, no vocals", bpm=120, key='B minor'),
    shots=[
    shot("New Earth. New team. One baby. And Doom wants him.", "staccato, each phrase landing", 'Doom',
         St('retro_city', [P('reed', -2.4, 0, 'smile'), P('sue', -0.8, 0.3, 'smile'), P('johnny', 0.8, 0.3, 'smirk'), P('ben', 2.8, 0.5)], 'full', 'push', 'day'), flash='blue'),
    shot("Meet the Fantastic Four, from a retro-future Earth.", "bright, welcoming", 'retro',
         St('retro_city', [P('reed', -2.4, 0, 'smile', do=['wave@0.3']), P('sue', -0.8, 0.3, 'smile'), P('johnny', 0.8, 0.3, 'smirk', do=['arms_up@0.4']), P('ben', 2.8, 0.5, do=['arms_cross'])], 'wide', 'crane', 'day'), tag='EARTH-828'),
    shot("Reed stretches. Sue turns invisible.", "light, quick", 'invisible',
         St('retro_city', [P('reed', -1.4, 0, 'smirk', do=['arms_up@0.3']), P('sue', 1.4, 0.4, 'smile', do=['wave@0.5'])], 'medium', 'drift', 'day')),
    shot("Johnny bursts into flame. Ben is made of rock.", "light, quick, amused on 'rock'", 'rock',
         St('retro_city', [P('johnny', -1.4, 0, 'smirk', do=['glow_hands@0.2#ff7a2a']), P('ben', 1.6, 0.4, do=['arms_cross'])], 'medium', 'drift', 'dusk')),
    shot("Their first big fight? Galactus. A giant who eats planets.", "awe and menace", 'Galactus',
         St('space', [P('galactus', 0, 50, z=-15), P('surfer', 7, 8, 'stern', z=5, turn=-25, do=['float'])], 'epic', 'push', 'cosmic', fx=['earths']), tag='GALACTUS', sfx=['rumble@0.2']),
    shot("And in the middle of it, Sue has a baby. Franklin.", "tender", 'Franklin',
         St('nursery', [P('sue', 1.6, 2.5, 'smile', turn=-30, do=['look_down@0.3'])], 'full', 'push', 'night', fx=['baby@0,3.4,2.2']), tag='FRANKLIN RICHARDS'),
    shot("In the comics, Franklin can rewrite reality itself.", "hushed wonder", 'reality',
         St('nursery', [P('franklin', 0, 0, 'smile', do=['glow_hands@0.3#7ab8ff'])], 'close', 'push', 'night', fx=['magic_circle@0,0'])),
    shot("Galactus wanted him. The family said no. And they won.", "triumphant build", 'won',
         St('retro_city', [P('reed', -2.4, 0, 'smile', do=['cheer@0.6']), P('sue', -0.8, 0.3, 'smile', do=['cheer@0.6']), P('johnny', 0.8, 0.3, 'smirk', do=['cheer@0.6']), P('ben', 2.8, 0.5, do=['arms_up@0.6'])], 'full', 'crane', 'day'), sfx=['swell@0']),
    shot("Then, after the credits, Sue walks into the nursery.", "slowing, uneasy", 'nursery',
         St('nursery', [P('sue', -2.5, -2, 'smile', 'shock', turn=30, do=['face@0.8'])], 'full', 'push', 'night'), pause=0.4, hud=50),
    shot("Someone in a green cloak is kneeling by her son.", "a frightened whisper", 'green',
         St('nursery', [P('doom', 1.5, 5.5, turn=-30, eyes=25, do=['look_down@0.2'])], 'full', 'push', 'night', fx=['baby@0,4,2.2']), sfx=['drone_low@0']),
    shot("Doom doesn't want the baby. He wants what the baby can do.", "cold cliffhanger", 'do', scene='mask_split', hud=46),
    shot("So who's left to stop him? Part eight.", "low, a promise", 'stop', scene='card_secretwars', card="NEXT: PART 8|WHO'S LEFT TO STOP HIM?", pause=1.0),
    ]))

# ---------------------------------------------------------------- 8  contrarian + team assembly
EP.append(dict(slug='no_avengers', title="The Avengers don't exist anymore", hook_title="THE AVENGERS|DON'T EXIST ANYMORE", hud=(46, 37),
    music=dict(caption="gritty military snare and low brass, rebuilding-the-team montage, hopeful horn swell later, instrumental, no vocals", bpm=122, key='D minor'),
    shots=[
    shot("Right now, the Avengers don't exist.", "flat, stark", "don't",
         St('nyc_street', [], 'wide', 'drift', 'dusk'), pause=0.3),
    shot("No team. No tower. No Tony Stark.", "staccato, quieter each time", 'Tony',
         St('battlefield', [], 'wide', 'pull', 'dusk', fx=['embers'])),
    shot("Sam Wilson is Captain America now, and he's rebuilding the team from scratch.", "earnest", 'rebuilding',
         St('plaza', [P('sam', 0, 0, 'stern', do=['walk:0,-1.5'])], 'full', 'low_push', 'day'), tag='SAM WILSON'),
    shot("But the government beat him to it. They hired the Thunderbolts.", "wry", 'Thunderbolts',
         St('studio', [P('yelena', -2.4, 0, 'smirk', do=['arms_cross']), P('bucky', 0, 0.3, 'stern'), P('civ_d', 2.4, 0, 'smirk', do=['shrug@0.4'])], 'full', 'push', 'studio'), tag='THUNDERBOLTS'),
    shot("Ex-assassins and misfits, now branded 'The New Avengers'.", "dry, amused on the name", 'New',
         St('studio', [P('yelena', -2.4, 0, 'smile', do=['wave@0.4']), P('bucky', 0, 0.3, 'neutral'), P('civ_d', 2.4, 0, 'smile', do=['cheer@0.5'])], 'full', 'push', 'studio'), sfx=['hit_soft@0.3']),
    shot("Thor, who has lost almost everything.", "gentle, sad", 'lost',
         St('battlefield', [P('thor', 0, 0, 'worried', do=['look_down@0.3'])], 'full', 'push', 'dusk', fx=['lightning']), tag='THOR'),
    shot("Shuri, the new Black Panther.", "proud", 'Panther',
         St('wakanda', [P('shuri', 0, 0, do=['arms_cross'])], 'full', 'low_push', 'dusk'), tag='BLACK PANTHER'),
    shot("Namor, king of an underwater nation, who doesn't really like anyone.", "dry humour on the last part", 'anyone',
         St('wakanda', [P('namor', 0, 0, 'stern', do=['arms_cross'])], 'medium', 'push', 'dusk'), tag='NAMOR'),
    shot("And Ant-Man. Yes, still.", "comic deadpan", 'still',
         St('studio', [P('antman', 0, 0, do=['wave@0.3'])], 'medium', 'punch', 'studio'), tag='ANT-MAN', sfx=['hit_soft@0.1']),
    shot("Two teams. Zero trust. And Doom is coming.", "staccato, ominous", 'Doom',
         St('battlefield', [P('sam', -2.6, 0, 'stern', turn=-20), P('thor', -1.0, 0.6, 'angry'), P('yelena', 1.0, 0.6, 'smirk'), P('shuri', 2.6, 0)], 'wide', 'push', 'red', fx=['embers']), hud=40),
    shot("So could any of them actually beat him? I ranked every option.", "cliffhanger, inviting", 'ranked',
         St('castle_hall', [P('doom', 0, 2, eyes=22)], 'medium', 'push', 'dark'), hud=37),
    shot("Part nine: who can beat Doom?", "low, a promise", 'beat', scene='card_secretwars', card='NEXT: PART 9|WHO CAN BEAT DOOM?', pause=1.0),
    ]))

# ---------------------------------------------------------------- 9  ranking countdown
EP.append(dict(slug='who_beats_doom', title='Who could actually beat Doctor Doom?', hook_title='WHO CAN BEAT DOOM?|RANKED', hud=(37, 22),
    music=dict(caption="competitive countdown energy, punchy drums and staccato strings, each section building higher, instrumental, no vocals", bpm=128, key='E minor'),
    shots=[
    shot("Who could actually beat Doctor Doom? Ranked, from no chance to maybe.", "energetic, game-show confidence", 'Ranked',
         St('castle_hall', [P('doom', 0, 2, eyes=24, do=['arms_cross'])], 'medium', 'push', 'dark')),
    shot("Number five: the New Avengers. Brave. Totally outmatched.", "dry", 'outmatched',
         St('studio', [P('yelena', -1.6, 0, 'worried', do=['shrug@0.5']), P('bucky', 1.6, 0.3, 'worried')], 'full', 'push', 'studio'), stamp='#5', hud=34),
    shot("Number four: Thor. Pure power. But Doom has magic and science.", "measured", 'magic',
         St('battlefield', [P('thor', 0, 0, 'angry', do=['arms_up@0.3'])], 'full', 'low_push', 'dusk', fx=['lightning']), stamp='#4', sfx=['boom@0.4']),
    shot("Number three: the X-Men. Professor X could get inside his head... if Doom let him.", "intrigued, a dry turn at the end", 'head',
         St('mansion', [P('profx', 0, 0, 'stern', do=['glow_hands@0.3#9ac8ff'])], 'medium', 'push', 'night'), stamp='#3', hud=30),
    shot("Number two: Reed Richards. The only mind Doom sees as an equal.", "respectful", 'equal',
         St('lab', [P('reed', 0, 0, 'stern', do=['arms_cross'])], 'medium', 'push', 'studio', fx=['holo_table@-2,-0.5']), stamp='#2'),
    shot("And number one...", "a held breath", 'one', St('castle_hall', [P('doom', 0, 2, eyes=0)], 'close', 'push', 'dark'), pause=0.5),
    shot("Doom himself.", "cold, final", 'himself', scene='mask_red', stamp='#1', sfx=['hit@0.1']),
    shot("In Secret Wars, Doom becomes a god and rebuilds reality.", "epic", 'god', scene='battleworld', tag='SECRET WARS · 2015 COMIC'),
    shot("And in the end, he admits Reed would have done it better. That's what breaks him.", "quiet, devastating", 'breaks',
         St('castle_hall', [P('doom', -1.6, 1, eyes=10, turn=20, do=['look_down@0.4']), P('reed', 1.6, 1, 'worried', turn=-20)], 'medium', 'push', 'dark'), hud=25),
    shot("But that was the comics. In the movie, the clock is already ticking.", "cliffhanger", 'ticking',
         St('tva_office', [], 'wide', 'push', 'red'), hud=22, sfx=['drone_low@0']),
    shot("Final part: everything before Doomsday.", "low, a promise", 'Doomsday', scene='card_secretwars', card='FINAL PART 10|EVERYTHING BEFORE DOOMSDAY', pause=1.0),
    ]))

# ---------------------------------------------------------------- 10  speed-run finale, gauge hits zero
EP.append(dict(slug='finale', title='Everything before Doomsday', hook_title='EVERYTHING BEFORE|DOOMSDAY', hud=(22, 0),
    music=dict(caption=MUSIC_BASE + ", relentless driving ostinato, building to a huge final hit, epic finale", bpm=128, key='D minor'),
    shots=[
    shot("Everything you need before Doomsday. Ready?", "fast, excited", 'Ready',
         St('castle_hall', [P('doom', 0, 2, eyes=24)], 'medium', 'punch', 'dark'), flash='green'),
    shot("Doom: a genius from Latveria who never forgave the world.", "quick", 'genius', St('latveria', [P('victor_scar', 0, 0, 'angry')], 'full', 'push', 'dusk'), hud=20),
    shot("Loki holds every timeline together.", "quick", 'Loki', St('end_of_time', [P('loki', 0, 4, 'stern', do=['sit_throne'])], 'wide', 'pull', 'cosmic')),
    shot("But universes are crashing.", "quick, ominous", 'crashing', scene='earths_collide', hud=17),
    shot("Deadpool's world almost died.", "quick", 'Deadpool', St('void', [P('deadpool', 0, 0, do=['shrug@0.4'])], 'full', 'push', 'void')),
    shot("The X-Men are back.", "quick, hype", 'X-Men', St('mansion', [P('profx', 0, 0, 'smile'), P('magneto', -2.8, 0.8, 'stern', turn=15), P('cyclops', 2.8, 0.8, 'stern', turn=-15)], 'wide', 'push', 'day'), hud=13),
    shot("Steve Rogers came back with something to lose.", "quick, heavier", 'lose', St('nursery', [P('steve', 1.6, 2.5, 'smile', turn=-30)], 'full', 'push', 'night', fx=['baby@0,3.4,2.2'])),
    shot("Doom wants a baby who can rewrite reality.", "quick, cold", 'reality', St('nursery', [P('doom', 1.5, 5.5, turn=-30, eyes=25)], 'full', 'push', 'night', fx=['baby@0,4,2.2']), hud=9),
    shot("The Avengers are split. And Doom's only weakness is himself.", "quick", 'himself', scene='mask_split', hud=6),
    shot("Avengers: Doomsday. December eighteenth.", "big, slow, theatrical", 'December', scene='battleworld', hud=3, sfx=['swell@0']),
    shot("When this bar hits zero, so does the multiverse.", "low, final", 'zero', scene='earths_explode', hud=0, stamp='0%', sfx=['boom@0.5']),
    shot("Which part was your favorite? Tell me, and the next series is about it.", "warm, direct to the viewer", 'favorite', scene='card_secretwars',
         card='WHICH PART WAS BEST?|COMMENT 1 - 10', pause=1.2),
    ]))


# ---------------------------------------------------------------- extra beats so every episode runs past 60 s (monetisation)
# (episode index, insert after shot number in the ORIGINAL list, shot)
EXTRA = [
 (0, 5, shot("He's the only person who's ever been smarter than you. You hate him for it.", "bitter, low", 'hate',
     St('lab', [P('victor', 0, 0, 'angry', do=['arms_cross'])], 'close', 'push', 'studio'))),
 (0, 11, shot("People call you a tyrant. But under you, Latveria has never been richer or safer.", "proud, a little defiant", 'safer',
     St('latveria', [P('civ_a', -1.6, 0, 'smile', do=['cheer@0.4']), P('civ_b', 1.6, 0.4, 'smile', do=['wave@0.5'])], 'full', 'crane', 'day'))),
 (1, 4, shot("Loki got arrested there for stepping outside his own story.", "amused", 'arrested',
     St('tva_office', [P('loki', 0, 0, 'shock', do=['shocked@0.3']), P('tva', -2.2, 1, 'stern', turn=25), P('tva', 2.2, 1, 'stern', turn=-25)], 'full', 'push', 'tva'))),
 (1, 4, shot("And his partner, Mobius, became the first real friend he ever had.", "warm", 'friend',
     St('tva_office', [P('loki', -1.4, 0, 'smile', turn=20), P('mobius', 1.4, 0.3, 'smile', turn=-20, do=['talk'])], 'medium', 'orbit', 'tva'), tag='MOBIUS')),
 (1, 7, shot("Every branch was a brand-new universe, growing out of control.", "awe, unease", 'control',
     St('end_of_time', [], 'wide', 'crane', 'cosmic', fx=['timeline_tree']))),
 (1, 10, shot("He gave up his freedom, his friends, everything.", "quiet, moved", 'everything',
     St('end_of_time', [P('loki', 0, 4, 'worried', do=['sit_throne', 'look_down@0.4'])], 'close', 'push', 'cosmic'))),
 (2, 2, shot("It's the scariest idea in all of Marvel, and Doomsday is built on it.", "serious, leaning in", 'scariest',
     St('space', [], 'wide', 'push', 'red', fx=['earths']))),
 (2, 4, shot("Nothing can push them apart. Not a shield. Not a spell. Not a hammer.", "staccato", 'Nothing',
     St('studio', [P('reed', 0, 0, 'worried', do=['shake_head@0.3'])], 'medium', 'push', 'studio', fx=['holo_table@-1.5,-0.5']))),
 (2, 9, shot("In the comics, Captain America said no. And it tore the heroes apart.", "heavy", 'apart',
     St('castle_hall', [P('cap_steve', -1.6, 0, 'angry', turn=20, do=['point@0.3']), P('reed', 1.6, 0.4, 'worried', turn=-20)], 'medium', 'orbit', 'dark'))),
 (2, 11, shot("Which means our universe is already on the clock.", "ominous", 'clock',
     St('space', [], 'wide', 'pull', 'cosmic', fx=['earths_collide']))),
 (3, 2, shot("Not our Wolverine. His Wolverine, the one who died at the end of Logan.", "gentle", 'Logan',
     St('battlefield', [P('wolverine', 0, 0, 'worried', do=['look_down@0.2'])], 'close', 'push', 'dusk'))),
 (3, 5, shot("Wade's plan was simple: replace the anchor.", "confident, cheeky", 'replace',
     St('plaza', [P('deadpool', 0, 0, do=['point@0.4'])], 'medium', 'push', 'day'))),
 (3, 7, shot("This Wolverine had already failed his own world. He didn't want a second chance.", "sad, soft", 'failed',
     St('void', [P('wolverine', 0, 0, 'worried', do=['look_down@0.3'])], 'medium', 'push', 'void'))),
 (3, 9, shot("They faced Cassandra Nova, Professor X's twin sister, who ruled the Void.", "menacing", 'Cassandra',
     St('void', [P('cassandra', 0, 2, 'smirk', do=['glow_hands@0.4#ff5ad0'])], 'full', 'low_push', 'void'), tag='CASSANDRA NOVA')),
 (4, 3, shot("Back in 2000, these movies kicked off the whole superhero boom.", "nostalgic", 'boom',
     St('mansion', [P('profx', 0, 0, 'smile'), P('cyclops', 2.8, 0.8, 'smile', turn=-15), P('magneto', -2.8, 0.8, 'stern', turn=15)], 'wide', 'crane', 'memory'))),
 (4, 8, shot("And most of the original actors are back, twenty-five years later.", "delighted", 'back',
     St('mansion', [P('beast', -2.4, 0, 'smile', do=['wave@0.3']), P('nightcrawler', 0, 0.4, 'smile'), P('mystique', 2.4, 0, 'smirk')], 'full', 'push', 'day'))),
 (4, 10, shot("Picture two Magnetos in one room, and neither one backing down.", "playful, then tense", 'two',
     St('studio', [P('magneto', -1.6, 0, 'stern', turn=25), P('magneto', 1.6, 0.4, 'angry', turn=-25)], 'medium', 'orbit', 'red'))),
 (5, 3, shot("And Sam has carried that shield ever since.", "respectful", 'shield',
     St('plaza', [P('sam', 0, 0, 'stern', do=['arms_cross'])], 'full', 'low_push', 'day'), tag='SAM WILSON')),
 (5, 9, shot("Doom versus Captain America isn't a fistfight. It's a war of wills.", "intense", 'wills',
     St('battlefield', [P('cap_steve', -1.8, 0, 'angry', turn=25), P('doom', 1.8, 1, turn=-25, eyes=25)], 'full', 'orbit', 'red', fx=['embers']))),
 (6, 2, shot("On their Earth, they're celebrities. Everybody loves them.", "bright", 'celebrities',
     St('retro_city', [P('civ_a', -2.4, 0, 'smile', do=['cheer@0.2']), P('civ_b', 0, 0.4, 'smile', do=['cheer@0.3']), P('civ_c', 2.4, 0, 'smile', do=['wave@0.3'])], 'full', 'push', 'day'))),
 (6, 4, shot("But they're a family first and a team second.", "warm", 'family',
     St('retro_city', [P('reed', -1.2, 0, 'smile', turn=20), P('sue', 1.2, 0.3, 'smile', turn=-20)], 'medium', 'push', 'dusk'))),
 (6, 5, shot("The Silver Surfer arrives first, warning their world it's about to be eaten.", "ominous herald", 'eaten',
     St('space', [P('surfer', 0, 0, 'stern', do=['float'])], 'full', 'push', 'cosmic'), tag='SILVER SURFER')),
 (6, 9, shot("And soon, they cross into our universe.", "intrigue", 'cross',
     St('plaza', [P('reed', -1.4, 0, 'stern', do=['walk:-1.4,-2']), P('ben', 1.6, 0.4, do=['walk:1.6,-2'])], 'full', 'push', 'night', fx=['portal@0,6,5']))),
 (7, 2, shot("After Endgame, the team just fell apart.", "sad, simple", 'apart',
     St('plaza', [P('sam', -2.4, 0, 'worried', turn=-30, do=['walk:-4,2']), P('thor', 2.4, 0.4, 'worried', turn=30, do=['walk:4,2'])], 'wide', 'pull', 'dusk'))),
 (7, 5, shot("Their leader? Yelena, Black Widow's little sister.", "intrigued", 'Yelena',
     St('studio', [P('yelena', 0, 0, 'smirk', do=['arms_cross'])], 'medium', 'push', 'studio'), tag='YELENA BELOVA')),
 (7, 5, shot("Bucky's there too. Steve's best friend, finally on a team.", "warm", 'Bucky',
     St('studio', [P('bucky', 0, 0, 'stern')], 'medium', 'push', 'studio'), tag='BUCKY BARNES')),
 (7, 9, shot("And the Fantastic Four are arriving from another Earth.", "hopeful", 'Fantastic',
     St('retro_city', [P('reed', -2.4, 0, 'smile'), P('sue', -0.8, 0.3, 'smile'), P('johnny', 0.8, 0.3, 'smirk'), P('ben', 2.8, 0.5)], 'full', 'push', 'day'))),
 (7, 10, shot("They work together, or there won't be a universe left to save.", "serious", 'together',
     St('battlefield', [P('sam', -1.6, 0, 'stern', turn=20), P('yelena', 1.6, 0.4, 'stern', turn=-20)], 'medium', 'push', 'red'))),
 (8, 1, shot("Remember: Doom is a genius, a sorcerer, and a king with a robot army.", "listing, building", 'army',
     St('castle_hall', [P('doom', 0, 2, eyes=24, do=['glow_hands@0.4'])], 'full', 'low_push', 'dark'))),
 (8, 4, shot("Magneto could rip that armor apart... in theory.", "playful doubt", 'theory',
     St('battlefield', [P('magneto', 0, 0, 'stern', do=['glow_hands@0.3#c85aff', 'float'])], 'full', 'push', 'dusk'))),
 (8, 5, shot("They've been rivals since college. Reed is the reason Doom wears the mask.", "a callback, knowing", 'mask',
     St('lab', [P('reed', -1.6, 0.4, 'worried', turn=20), P('victor_scar', 1.6, 0, 'angry', turn=-20)], 'medium', 'orbit', 'dark'))),
 (8, 8, shot("He held infinite power, and still lost to his own jealousy.", "quiet, tragic", 'jealousy', scene='mask_split')),
 (9, 2, shot("Scarred by his own machine, hidden behind iron.", "quick", 'iron', scene='mask_close')),
 (9, 3, shot("The TVA can't fix it anymore.", "quick", 'TVA', St('tva_office', [], 'wide', 'push', 'red'))),
 (9, 5, shot("Gambit, Nightcrawler and the whole Fox team return.", "quick, hype", 'Fox',
     St('mansion', [P('gambit', -1.6, 0, 'smirk'), P('nightcrawler', 1.6, 0.4, 'smile')], 'full', 'push', 'night'))),
 (9, 7, shot("Sam leads a team nobody trusts.", "quick", 'trusts', St('plaza', [P('sam', 0, 0, 'stern')], 'full', 'low_push', 'day'))),
 (9, 9, shot("The Fantastic Four cross universes, and bring trouble with them.", "quick", 'trouble',
     St('retro_city', [P('reed', -1.4, 0, 'stern'), P('sue', 1.4, 0.3, 'worried')], 'full', 'push', 'dusk'))),
 (9, 10, shot("In theaters only. Go opening weekend, before the spoilers hit.", "friendly urgency", 'spoilers',
     St('studio', [P('deadpool', 0, 0, do=['point@0.3'])], 'medium', 'punch', 'studio'))),
]
for _ep, _after, _sh in sorted(EXTRA, key=lambda x: (x[0], -x[1])):
    EP[_ep]['shots'].insert(_after, _sh)


def build():
    for n, e in enumerate(EP, 1):
        d = ROOT / 'shorts' / f'D{n:02d}_{e["slug"]}'
        d.mkdir(parents=True, exist_ok=True)
        shots = []
        h0, h1 = e['hud']
        carry = h0
        for i, s in enumerate(e['shots']):
            s = dict(s)
            s['id'] = f's{i + 1:02d}'
            carry = s.setdefault('hud', carry)
            s.setdefault('sfx', [])
            if 'stage' not in s and 'scene' not in s:
                s['scene'] = 'card_secretwars'
            shots.append(s)
        shots[-1]['hud'] = h1
        last_hud = [s['hud'] for s in shots if 'hud' in s]
        ids = [s['id'] for s in shots]
        story = dict(id=f'D{n:02d}', min_sec=61.5, series=SERIES, part=n, parts=10, title=e['title'], hook_title=e['hook_title'],
                     look='blocky engine 3D (lightsaber reel)', fps=24, size=[1080, 1920], voice=VOICE,
                     hud=dict(type='gauge', label='MULTIVERSE', unit='%'),
                     music=dict(e['music'], lifts=[ids[len(ids) // 3], ids[2 * len(ids) // 3]], drop_out=[ids[-1]]),
                     shots=shots)
        (d / 'story.json').write_text(json.dumps(story, indent=1, ensure_ascii=False), encoding='utf-8')
        words = sum(len(s['line'].split()) for s in shots)
        print(f'D{n:02d} {e["title"]:<45} {len(shots):2d} shots {words:3d} words')


if __name__ == '__main__':
    build()
