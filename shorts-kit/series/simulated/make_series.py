"""SIMULATED: 6 wordless "What if..." simulations for the sim kit (kit/sim.py + kit/sim_post.py), built to the measured
grammar of the top sims (simulator_universe 27.5M, man_ia_c 19.7M, whatifimpact 13.2M, simplysimulated 11.6M;
research/trend2026): NO narrator - a cinematic bed and sound design carry the audio; the story is short second-person
serif lines on screen, one per shot; a live readout (countdown / temperature / depth...) is the spine; ends on the black
'What should we simulate next?' card. Pacing upgraded per the user's rules: frame 1 is a flash-forward to the most
spectacular image + title slam + white flash + boom, and the picture changes every 3-4 s (the refs hold 20+ s).

    python series/simulated/make_series.py     -> shorts/W01_.. W06_/story.json
"""
import json
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]
VOICE = dict(engine='none')
MIX = dict(bed_db=0, duck_db=0, fx_db=7)
YOU = dict(who='you', outfit='navy', hair='#2a2018')


def you(do, at=(0, 0), **k):
    d = dict(YOU, at=list(at), do=list(do))
    d.update(k)
    return d


class Ep:
    def __init__(self, code, slug, title, hook, hud, endq, accent, music, part, tags):
        self.code, self.slug, self.title, self.hook, self.hud, self.endq, self.accent, self.music, self.part, self.tags = \
            code, slug, title, hook, hud, endq, accent, music, part, tags
        self.shots = []

    def s(self, line, sim=None, accent='', hud=None, sfx=None, **extra):
        sh = dict(line=line, instruct='', accent=accent, pause_after=0.0)
        if sim:
            sh['sim'] = sim
        if hud is not None:
            sh['hud'] = hud
        if sfx:
            sh['sfx'] = sfx
        sh.update(extra)
        self.shots.append(sh)

    def write(self):
        self.shots.append(dict(line='', instruct='', accent='', pause_after=0.0, endcard=True, hold=4.5, sfx=['swell@0']))
        for i, sh in enumerate(self.shots):
            sh['id'] = 's%02d' % (i + 1)
        n = len(self.shots)
        story = dict(id=self.code, series='SIMULATED', part=self.part, parts=6, min_sec=61.5, title=self.title, hook_title=self.hook,
                     hook_sec=2.2, look='sim (cinematic what-if simulation, wordless)', fps=24, size=[1080, 1920], pause_scale=0.0,
                     voice=VOICE, mix=MIX, hud=self.hud, tags=self.tags,
                     endcard=dict(q=self.title, accent=self.accent, ask='What should we simulate next?'),
                     music=dict(caption=self.music, bpm=96, key='D minor', lifts=[self.shots[n // 2]['id'], self.shots[n * 3 // 4]['id']],
                                drop_out=[self.shots[n * 3 // 4 + 1]['id']]),
                     shots=self.shots)
        d = KIT / 'shorts' / f'{self.code}_{self.slug}'
        d.mkdir(parents=True, exist_ok=True)
        (d / 'story.json').write_text(json.dumps(story, indent=1, ensure_ascii=False), encoding='utf-8')
        sec = sum(0.9 + 0.30 * len(s['line'].split()) if not s.get('hold') else s['hold'] for s in self.shots)
        print(f'{self.code}  {n} shots  ~{sec:.0f} s  {self.title}')


DARK = ('dark cinematic documentary score, deep sub-bass pulses, slow swelling strings, ticking percussion, tension rising, '
        'heartbeat-like low drum, epic but restrained, 96 bpm, instrumental, no vocals')
TAGS = '#whatif #simulation #science #animation #3danimation #physics #fyp #shorts #reels'

# ===================================================================== W01 gravity off for 10 s
e = Ep('W01', 'no_gravity', 'What if gravity vanished for 10 seconds?', 'WHAT IF GRAVITY|VANISHED?',
       dict(type='countdown', label='Gravity returns in'), 'What if gravity vanished for 10 seconds?', 'gravity', DARK, 1, TAGS)
e.s('Cars, people, coffee cups. All drifting into the sky.',
    dict(set='city', time='noon', frame='wide', cam='crane', cast=[{'crowd': 30, 'do': ['float:6']}], fx=['float_all@0.0', 'debris']),
    accent='sky', sfx=['boom@0', 'whoosh@0'])
e.s('Ten seconds earlier. Noon. A normal street.',
    dict(set='street', time='noon', frame='full', cam='push', angle=200, cast=[you(['walk:0,5']), {'crowd': 14, 'do': ['walk']}]),
    accent='normal', place='Noon. Downtown.', sfx=['crowd@0'])
e.s('Then gravity switches off.', dict(set='city', time='noon', frame='medium', cam='static', cast=[you(['idle'])]),
    accent='off', hud=10.0, flash='white', sfx=['hit_low@0', 'heartbeat@0.6'])
e.s('At first, almost nothing happens.', dict(set='city', time='noon', frame='full', cam='drift', cast=[you(['float:0.15'])]),
    accent='nothing', hud=9.4)
e.s('You just stop being pressed into the ground.', dict(set='street', time='noon', frame='close', cam='push', cast=[you(['float:0.2'])]),
    accent='pressed', hud=8.8)
e.s('Then you take one step. And you keep going up.', dict(set='city', time='noon', frame='full', cam='crane', cast=[you(['float:2.5'])]),
    accent='up', hud=8.0, sfx=['whoosh@0.3'])
e.s('Nothing pulls you back down.', dict(set='city', time='noon', frame='medium', cam='orbit', cast=[you(['float:1.5', 'panic@0.4'], z=2.5)]),
    accent='Nothing', hud=7.1, sfx=['heartbeat@0'])
e.s('Every jump, every bump, every braking car sends something up.',
    dict(set='city', time='noon', frame='wide', cam='push', cast=[{'crowd': 26, 'do': ['float:3']}], fx=['float_all@0.1']), accent='up', hud=6.2)
e.s('A jogger is three metres up, still running on nothing.',
    dict(set='street', time='noon', frame='full', cam='orbit', cast=[dict(who='jogger', at=[0, 0], outfit='red', hair='#c8a860', do=['run:0,4', 'float:3'])]),
    accent='nothing', hud=5.3)
e.s('In the park, benches and picnics lift like slow balloons.',
    dict(set='park', time='noon', frame='wide', cam='drift', cast=[{'crowd': 16, 'area': [24, 30], 'do': ['float:4']}], fx=['float_all@0.05']),
    accent='balloons', hud=4.4)
e.s('You look down.', dict(set='city', time='noon', frame='top', cam='push', cast=[{'crowd': 20, 'do': ['idle']}]), accent='down', hud=3.6,
    sfx=['heartbeat@0'])
e.s('Eleven metres. Two seconds left.', dict(set='city', time='noon', frame='medium', angle=160, cam='handheld', cast=[you(['panic'], z=11)]),
    accent='Eleven', hud=2.0, sfx=['riser@0'])
e.s('Gravity comes back.', dict(set='city', time='overcast', frame='wide', cam='static', shake='0.05', cast=[{'crowd': 20, 'do': ['fall']}],
                                 fx=['debris']), accent='back', hud=0.0, flash='white', sfx=['boom@0'])
e.s('You hit the ground at 53 km/h. Like being hit by a car.',
    dict(set='city', time='overcast', frame='full', cam='low_push', cast=[you(['fall'])]),
    accent='car', stat='53 KM/H|YOUR SPEED WHEN YOU LAND', sfx=['hit@0.2'])
e.s('And so does everyone who took a step. Billions of people.',
    dict(set='city', time='overcast', frame='aerial', cam='pull', cast=[{'crowd': 40, 'area': [30, 60], 'do': ['lie']}], fx=['debris', 'dust']),
    accent='Billions')
e.s("Ten seconds without gravity doesn't throw us into space.", dict(set='city', time='dusk', frame='epic', cam='crane'), accent='space')
e.s('It drops all of us at once.', dict(set='city', time='dusk', frame='aerial', cam='spin_down', cast=[{'crowd': 30, 'do': ['lie']}]),
    accent='drops', sfx=['drone_low@0'])
e.write()

# ===================================================================== W02 the Sun goes out
COLD = ('cold cinematic ambient score, icy synth pads, sparse low piano notes, distant wind, slow sub pulses, desolate and beautiful, '
        '80 bpm, instrumental, no vocals')
e = Ep('W02', 'sun_out', 'What if the Sun went out right now?', 'WHAT IF THE SUN|WENT OUT?',
       dict(type='readout', label='Surface temperature', fmt='{:.0f}°C'), 'What if the Sun went out right now?', 'Sun', COLD, 2, TAGS)
e.s('A frozen city. Under a black sky. Forever.', dict(set='city', time='blackout', frame='aerial', cam='spin_down', fx=['snow']),
    accent='Forever', hud=-73, sfx=['boom@0', 'wind@0.2'])
e.s('Right now, the Sun goes dark.', dict(set='park', time='noon', frame='wide', cam='push', cast=[{'crowd': 18, 'area': [24, 30], 'do': ['idle']}]),
    accent='dark', hud=21, place='12:00. Central Park, New York.')
e.s("But you won't know for eight minutes and twenty seconds.",
    dict(set='park', time='noon', frame='medium', cam='drift', cast=[you(['sit'], at=(-4, 3))]), accent='eight', hud=21, sfx=['tick@0', 'tick@1'])
e.s("That's how long the last sunlight takes to reach you.", dict(set='space', time='noon', frame='epic', cam='push'), accent='last', hud=21)
e.s('8:20. The sky switches off like a light.',
    dict(set='park', time='blackout', frame='wide', cam='static', cast=[{'crowd': 18, 'area': [24, 30], 'do': ['look_up']}]),
    accent='off', hud=21, flash='black', sfx=['hit_low@0', 'heartbeat@0.5'])
e.s('A second later, the Moon vanishes too.', dict(set='city', time='blackout', frame='street', cam='tilt_up', cast=[you(['look_up'])]),
    accent='Moon', hud=21)
e.s('Stars appear at noon.', dict(set='space', time='night', frame='epic', cam='drift'), accent='noon', hud=20)
e.s("Here's the strange part. Earth doesn't fly away.",
    dict(set='orbit', time='night', frame='epic', cam='push'), accent="doesn't", hud=19)
e.s("The Sun's gravity is still there. We keep circling a dead star.", dict(set='orbit', time='night', frame='epic', cam='orbit'),
    accent='dead', hud=18)
e.s('Every plant stops making food. Instantly.', dict(set='park', time='blackout', frame='close', cam='push', cast=[you(['kneel'])]),
    accent='Instantly', hud=15, stamp='+1 HOUR')
e.s('Day one. The cold creeps in.', dict(set='street', time='blackout', frame='full', cam='push', cast=[you(['shiver'])], fx=['snow']),
    accent='cold', hud=5, stamp='+1 DAY')
e.s('Power grids crash as everyone turns on the heat.',
    dict(set='city', time='blackout', frame='wide', cam='drift', fx=['lights_out@0.3']), accent='crash', hud=-2, sfx=['hit@0.3'])
e.s('One week. Minus 18 across the planet.',
    dict(set='city', time='blackout', frame='street', cam='push', cast=[{'crowd': 8, 'do': ['shiver']}], fx=['snow']),
    accent='18', hud=-18, stamp='+1 WEEK')
e.s('The oceans freeze over. But only on top.', dict(set='ocean', time='night', frame='wide', cam='drift', fx=['snow']), accent='top', hud=-40,
    stamp='+1 MONTH')
e.s('Under the ice, the deep sea stays liquid. For thousands of years.',
    dict(set='underwater', time='night', frame='wide', cam='push'), accent='thousands', hud=-55)
e.s('One year in. Minus 73. Colder than almost anywhere on Earth today.',
    dict(set='city', time='blackout', frame='aerial', cam='crane', fx=['snow']), accent='73', hud=-73, stamp='+1 YEAR', sfx=['drone_low@0'])
e.s('The only warm places left? Down by the volcanic vents.', dict(set='underwater', time='night', frame='medium', cam='push', fx=['embers', 'sub@0,6,3']),
    accent='warm', hud=-73)
e.s('Life would survive. Just not up here.', dict(set='space', time='night', frame='epic', cam='pull'), accent='survive', hud=-73)
e.write()

# ===================================================================== W03 the deepest point in the ocean
DEEP = ('deep ocean cinematic score, low whale-like drones, slow sonar pings, pressure creaks, dark strings, sense of crushing depth, '
        '70 bpm, instrumental, no vocals')
e = Ep('W03', 'mariana_trench', 'What if you sank to the bottom of the Mariana Trench?', 'WHAT IF YOU SANK|11 KM DOWN?',
       dict(type='readout', label='Depth', fmt='{:,.0f} m', sub='Pressure rising'), 'What if you sank to the bottom of the Mariana Trench?',
       'Mariana', DEEP, 3, TAGS)
e.s('Total darkness. 10,935 metres down. The deepest place on Earth.',
    dict(set='underwater', time='night', frame='medium', cam='push', fx=['sub@0,6,3']), accent='deepest', hud=10935, sfx=['boom@0', 'drone_low@0.2'])
e.s('Four hours earlier. You climb into a steel ball.',
    dict(set='ship_deck', time='morning', frame='full', cam='push', cast=[you(['walk:0,3'])]), accent='steel', hud=0, place='Pacific Ocean. 06:00.')
e.s('The hatch seals. The crane lets go.', dict(set='ocean', time='morning', frame='wide', cam='drift', fx=['sub@0,0,1']), accent='go', hud=0,
    sfx=['hit@0.4', 'splash@0.6'])
e.s('At 20 metres, red light is gone. Everything turns blue.', dict(set='underwater', time='noon', frame='wide', cam='push', fx=['sub@0,6,4', 'bubbles']),
    accent='blue', hud=20)
e.s('At 200 metres, the sunlight fades out.', dict(set='underwater', time='noon', frame='medium', cam='drift', fx=['sub@0,6,4']), accent='fades',
    hud=200)
e.s('At 1,000 metres, total darkness. Forever.', dict(set='underwater', time='night', frame='wide', cam='static', fx=['sub@0,6,4']),
    accent='darkness', hud=1000, sfx=['heartbeat@0'])
e.s('The only light now is the creatures making their own.', dict(set='underwater', time='night', frame='wide', cam='push', fx=['embers', 'sub@0,6,4']),
    accent='own', hud=2000)
e.s("Deeper than the Titanic. That's 3,800 metres.", dict(set='underwater', time='night', frame='medium', cam='orbit', fx=['sub@0,6,4']),
    accent='Titanic', hud=3800)
e.s('Every 10 metres adds the weight of a whole sky above you.',
    dict(set='underwater', time='night', frame='close', cam='push', fx=['sub@0,4,3']), accent='sky', hud=5000, sfx=['rumble@0'])
e.s('The hull creaks. The window shrinks, a little.', dict(set='underwater', time='night', frame='close', cam='handheld', fx=['sub@0,3,3']),
    accent='shrinks', hud=7000, sfx=['stomp@0.3'])
e.s('Four hours down. You touch the bottom.', dict(set='underwater', time='night', frame='full', cam='low_push', fx=['sub@0,6,2', 'dust']),
    accent='bottom', hud=10935, flash='white', sfx=['hit_low@0'])
e.s('Over a tonne pressing on every square centimetre.',
    dict(set='underwater', time='night', frame='close', cam='push', fx=['sub@0,4,2']), accent='tonne', hud=10935,
    stat='1,070 ATM|THE PRESSURE OUTSIDE YOUR WINDOW')
e.s('Like a small car balanced on every fingertip.', dict(set='underwater', time='night', frame='medium', cam='drift', fx=['sub@0,6,2']),
    accent='car', hud=10935)
e.s('One crack in the hull, and you would not even feel it.',
    dict(set='underwater', time='night', frame='ecu', cam='push', fx=['sub@0,3,2']), accent='feel', hud=10935, sfx=['heartbeat@0'])
e.s('Outside, something is still alive. Pale, slow, unbothered.', dict(set='underwater', time='night', frame='wide', cam='push', fx=['sub@0,8,2', 'dust']),
    accent='alive', hud=10935)
e.s('Fewer people have been here than have been to space.', dict(set='space', time='night', frame='epic', cam='push'), accent='space', hud=10935)
e.s('Then the weights drop. And you start the four hours back up.',
    dict(set='underwater', time='night', frame='wide', cam='tilt_up', fx=['sub@0,6,4', 'bubbles']), accent='up', hud=9000, sfx=['whoosh@0'])
e.write()

# ===================================================================== W04 a 300 m wave hits the city
WAVE = ('massive disaster movie score, pounding taiko drums, rising brass, roaring low strings, ticking clock, climactic and huge, '
        '110 bpm, instrumental, no vocals')
e = Ep('W04', 'mega_tsunami', 'What if a 300-metre wave hit your city?', 'WHAT IF A 300 M|WAVE HIT?',
       dict(type='countdown', label='Wave arrives in'), 'What if a 300-metre wave hit your city?', '300-metre', WAVE, 4, TAGS)
e.s('A wall of water taller than the Eiffel Tower.',
    dict(set='city', time='storm', frame='street', cam='low_push', cast=[{'crowd': 20, 'do': ['run:0,-20']}], fx=['wave_wall', 'storm_rain']),
    accent='taller', sfx=['boom@0', 'rumble@0.1'])
e.s('Twenty minutes earlier. A normal Tuesday by the sea.',
    dict(set='street', time='morning', frame='full', cam='push', cast=[you(['walk:0,5']), {'crowd': 12, 'do': ['walk']}]),
    accent='normal', hud=1200, place='09:40. A coastal city.')
e.s('Every phone screams at once.', dict(set='street', time='morning', frame='close', cam='handheld', cast=[you(['look_down'])]),
    accent='screams', hud=1140, sfx=['alarm@0'])
e.s('Far out at sea, a mountainside has slid into the ocean.', dict(set='ocean', time='overcast', frame='epic', cam='push'), accent='mountainside',
    hud=1080)
e.s('The wave crosses open ocean at 800 km/h. As fast as a jet.', dict(set='ocean', time='overcast', frame='wide', cam='fly'), accent='jet', hud=1000)
e.s('Then the sea does something strange. It pulls back.',
    dict(set='ocean', time='overcast', frame='wide', cam='crane'), accent='back', hud=780, sfx=['drone_in@0'])
e.s('Fish flap on dry sand. People walk out to look.',
    dict(set='desert_road', time='overcast', frame='full', cam='push', cast=[{'crowd': 10, 'do': ['walk']}]), accent='look', hud=620)
e.s("Don't. That water is coming back.", dict(set='desert_road', time='overcast', frame='close', cam='push', cast=[you(['look_up'])]),
    accent="Don't", hud=560, sfx=['heartbeat@0'])
e.s('You run. Uphill. Not up a building.', dict(set='street', time='overcast', frame='full', cam='handheld', cast=[you(['run:0,10'])]),
    accent='Uphill', hud=420)
e.s('Roads jam. Everyone had the same idea.',
    dict(set='city', time='overcast', frame='aerial', cam='push', cast=[{'crowd': 36, 'area': [20, 60], 'do': ['run']}]), accent='jam', hud=300)
e.s('Ten minutes. Near the coast, the wave slows down. And grows.',
    dict(set='ocean', time='storm', frame='epic', cam='push', fx=['wave_wall', 'storm_rain']), accent='grows', hud=200, sfx=['riser@0'])
e.s('You can hear it before you see it. Like a freight train.',
    dict(set='city', time='storm', frame='street', cam='tilt_up', fx=['wave_wall', 'storm_rain']), accent='train', hud=90, sfx=['rumble@0'])
e.s("Then it hits.", dict(set='city', time='storm', frame='wide', cam='static', shake='0.1,0.5', fx=['wave_wall', 'collapse@0.2', 'debris']),
    accent='hits', hud=0, flash='white', sfx=['boom@0'])
e.s("Water that tall doesn't break. It just keeps coming. For kilometres.",
    dict(set='city', time='storm', frame='aerial', cam='pull', fx=['wave_wall', 'debris', 'storm_rain']), accent='coming', hud=0)
e.s('Up on the hill, you watch the city disappear.', dict(set='park', time='storm', frame='wide', cam='push', cast=[you(['kneel'])], fx=['storm_rain']),
    accent='disappear')
e.s('Height saved you. Not speed.', dict(set='park', time='overcast', frame='close', cam='push', cast=[you(['idle'])]), accent='Height')
e.s('Scientists still argue whether a wave this big could ever happen.', dict(set='ocean', time='dusk', frame='epic', cam='pull'),
    accent='argue')
e.write()

# ===================================================================== W05 every other human vanished
ALONE = ('lonely ambient score, soft felt piano, distant reverb guitar, warm drones, wind, bittersweet and haunting, '
         '72 bpm, instrumental, no vocals')
e = Ep('W05', 'last_human', 'What if every other human vanished?', 'WHAT IF EVERYONE|ELSE VANISHED?',
       dict(type='readout', label='People on Earth', fmt='{:,.0f}'), 'What if every other human vanished?', 'vanished', ALONE, 5, TAGS)
e.s('Vines up every tower. A city with no one in it. Except you.',
    dict(set='city', time='dusk', frame='aerial', cam='spin_down', cast=[you(['walk:0,6'])], fx=['dust']), accent='you', hud=1,
    sfx=['boom@0', 'wind@0.3'])
e.s('Yesterday. 8.2 billion people.', dict(set='city', time='noon', frame='street', cam='push', cast=[you(['walk:0,5']), {'crowd': 30, 'do': ['walk']}]),
    accent='billion', hud=8_200_000_000, place='Monday. 08:30.', sfx=['crowd@0'])
e.s('You blink.', dict(set='street', time='noon', frame='close', cam='static', cast=[you(['idle'])]), accent='blink', hud=8_200_000_000)
e.s('Everyone is gone.', dict(set='street', time='noon', frame='full', cam='pull', cast=[you(['look_up'])]), accent='gone', hud=1,
    flash='white', sfx=['hit_low@0', 'heartbeat@0.5'])
e.s('Cars roll to a stop. Nobody is driving.', dict(set='city', time='noon', frame='wide', cam='drift'), accent='Nobody', hud=1)
e.s('Phones ring in empty pockets.', dict(set='street', time='noon', frame='close', cam='push', cast=[you(['look_down'])]), accent='empty', hud=1,
    sfx=['ding@0.3'])
e.s('For a few hours, the lights stay on. Power plants run themselves.',
    dict(set='city', time='dusk', frame='wide', cam='push'), accent='themselves', hud=1, stamp='+6 HOURS')
e.s('Then, one by one, they shut down.', dict(set='city', time='night', frame='aerial', cam='static', fx=['lights_out@0.4']), accent='down', hud=1,
    stamp='+2 DAYS', sfx=['hit@0.4'])
e.s('You have every shop. Every car. Every house. And no one to talk to.',
    dict(set='street', time='overcast', frame='full', cam='orbit', cast=[you(['idle'])]), accent='talk', hud=1)
e.s('Pets find their way outside. They stop waiting.', dict(set='park', time='overcast', frame='wide', cam='drift'), accent='waiting', hud=1,
    stamp='+1 MONTH')
e.s('Weeds split the roads.', dict(set='street', time='overcast', frame='street', cam='low_push'), accent='Weeds', hud=1,
    stamp='+1 YEAR')
e.s('Windows crack in the frost. Rain gets in.', dict(set='city', time='storm', frame='street', cam='push', fx=['rain']), accent='Rain', hud=1,
    stamp='+5 YEARS')
e.s('Deer walk down Main Street.', dict(set='street', time='morning', frame='street', cam='drift', fx=['dust']), accent='Deer', hud=1,
    stamp='+10 YEARS')
e.s('You learn to grow food. To fix things. To talk to yourself.',
    dict(set='park', time='morning', frame='medium', cam='push', cast=[you(['kneel'])]), accent='yourself', hud=1)
e.s('Then one day, a radio crackles.', dict(set='room', time='night', frame='close', cam='push', cast=[you(['look_up'])]), accent='crackles', hud=1,
    stamp='+25 YEARS', sfx=['heartbeat@0'])
e.s('A voice. Far away.', dict(set='room', time='night', frame='ecu', cam='push', cast=[you(['idle'])]), accent='voice', hud=1, sfx=['riser@0'])
e.s('People on Earth: two.', dict(set='desert_road', time='dusk', frame='wide', cam='fly', cast=[you(['walk:0,12'])]), accent='two', hud=2,
    flash='white')
e.write()

# ===================================================================== W06 you wake up 100 metres tall
GIANT = ('epic monster-movie score, booming low brass, huge drum hits, choir-free, earth-shaking footstep rhythm, playful-ominous, '
         '100 bpm, instrumental, no vocals')
e = Ep('W06', 'hundred_metres', 'What if you woke up 100 metres tall?', 'WHAT IF YOU WERE|100 M TALL?',
       dict(type='readout', label='Your height', fmt='{:.1f} m'), 'What if you woke up 100 metres tall?', '100', GIANT, 6, TAGS)
e.s('Taller than the buildings. For about three seconds.',
    dict(set='city', time='morning', frame='street', cam='low_push', giant=dict(at=[0, 40], height=100, outfit='navy', hair='#2a2018', do=['look_up']),
         cast=[{'crowd': 16, 'do': ['look_up']}]), accent='three', hud=100, sfx=['boom@0', 'stomp@0.4'])
e.s('Last night you were 1.8 metres tall.', dict(set='room', time='night', frame='medium', cam='push', cast=[you(['lie'])]), accent='1.8', hud=1.8,
    place='Your bedroom. 23:00.')
e.s('This morning, your head is in the clouds.',
    dict(set='city', time='morning', frame='wide', cam='tilt_up', giant=dict(at=[0, 40], height=100, outfit='navy', hair='#2a2018', do=['idle'])),
    accent='clouds', hud=100, flash='white', sfx=['hit_low@0'])
e.s("You're 55 times taller than yesterday.", dict(set='city', time='morning', frame='epic', cam='orbit',
    giant=dict(at=[0, 40], height=100, outfit='navy', hair='#2a2018', do=['look_up'])), accent='55', hud=100)
e.s('But you also weigh 166,000 times more.', dict(set='city', time='morning', frame='street', cam='low_push',
    giant=dict(at=[0, 40], height=100, outfit='navy', hair='#2a2018', do=['idle'])), accent='166,000', hud=100,
    stat='12,000 T|YOUR NEW WEIGHT')
e.s("And your bones? Only 3,000 times stronger.", dict(set='void', time='noon', frame='full', cam='push', cast=[you(['idle'])]), accent='3,000',
    hud=100, sfx=['heartbeat@0'])
e.s("Height grows. Weight grows faster. Way faster.", dict(set='void', time='night', frame='full', cam='orbit', wire=True, cast=[you(['idle'])]),
    accent='faster', hud=100)
e.s('You stand up.', dict(set='city', time='morning', frame='street', cam='low_push',
    giant=dict(at=[0, 40], height=100, outfit='navy', hair='#2a2018', do=['idle']), cast=[{'crowd': 12, 'do': ['run']}]), accent='stand',
    hud=100, sfx=['rumble@0'])
e.s('Your heart cannot push blood 100 metres up to your brain.', dict(set='city', time='overcast', frame='wide', cam='push',
    giant=dict(at=[0, 40], height=100, outfit='navy', hair='#2a2018', do=['shiver'])), accent='brain', hud=100, sfx=['heartbeat@0', 'heartbeat@1'])
e.s('You feel dizzy.', dict(set='city', time='overcast', frame='street', cam='handheld',
    giant=dict(at=[0, 40], height=100, outfit='navy', hair='#2a2018', do=['shiver'])), accent='dizzy', hud=100)
e.s('Then you try to take one step.', dict(set='city', time='overcast', frame='street', cam='low_push',
    giant=dict(at=[0, 40], height=100, outfit='navy', hair='#2a2018', do=['walk:0,46'])), accent='step', hud=100, sfx=['riser@0'])
e.s('Both legs snap under your own weight.', dict(set='city', time='overcast', frame='wide', cam='static', shake='0.2',
    giant=dict(at=[0, 40], height=100, outfit='navy', hair='#2a2018', do=['faint'])), accent='snap', hud=100, flash='white', sfx=['boom@0.1'])
e.s('Three streets flatten as you fall.', dict(set='city', time='overcast', frame='aerial', cam='pull', fx=['debris', 'collapse@0.1', 'dust']),
    accent='flatten', hud=100)
e.s("That's why the biggest land animal ever weighed about 70 tonnes.", dict(set='desert_road', time='dusk', frame='epic', cam='drift'),
    accent='70', hud=100)
e.s('Giants only work in the movies.', dict(set='city', time='dusk', frame='aerial', cam='crane'), accent='movies', hud=100)
e.s('Or underwater. Ask a blue whale.', dict(set='underwater', time='noon', frame='wide', cam='push', fx=['bubbles']), accent='whale', hud=100)
e.write()
