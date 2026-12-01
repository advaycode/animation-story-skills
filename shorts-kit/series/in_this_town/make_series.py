"""IN THIS TOWN: 6 episodes for the blocky kit (stage.py + town.py), written to the measured grammar of the viral
"In this town..." reels (synelite1 12.8M, jexario 9.9M, herrorbit 7.8M; research/trend2026):

  rule hook (frame 0, spoken + on screen) -> 4-6 funny examples of the rule on townsfolk -> "But me?" -> the hero's
  problem -> a goal/challenge + a rival -> attempt/escalation with a counter -> the rival cheats -> the win -> a twist
  that flips the rule (often a loop back to line 1). First person kid narrator, 3.0 words/s, ~0.35 s gaps, a new picture
  every ~2 s, one-word captions, a loud bouncy bed ~8 dB under the voice, comic SFX on the beats.

    python series/in_this_town/make_series.py      -> shorts/T01_.. T06_/story.json
"""
import json
from pathlib import Path

KIT = Path(__file__).resolve().parents[2]

VOICE = dict(engine='qwen3', speaker='ryan', fallback_kokoro='am_puck', wps=3.0,
             base_instruct=("An excited, playful 12-year-old boy telling a funny story to his friends. Bright, youthful, higher-pitched "
                            "voice, fast and bouncy, big energy, comic timing, punchy short sentences."))
MIX = dict(bed_db=-5, duck_db=-3.5, fx_db=5)
TAGS = '#inthistown #roblox #animation #story #funny #robloxstory #fyp #shorts #reels'

ME = 'me'


def c(who, x=0, y=0, face='neutral', do=('talk',), face_b=None, turn=0, scale=None, z=0):
    d = dict(who=who, at=[x, y, z], face=face, do=list(do), turn=turn)
    if face_b:
        d['face_b'] = face_b
    if scale:
        d['scale'] = scale
    return d


class Ep:
    def __init__(self, code, slug, title, hook_title, hud, music, part):
        self.code, self.slug, self.title, self.hook_title, self.hud, self.music, self.part = code, slug, title, hook_title, hud, music, part
        self.shots = []

    def s(self, line, set='town', cast=(), frame='medium', cam='push', mood='sunny', accent='', instruct='', sfx=None, hud=None,
          pause=0.3, angle=0, **extra):
        st = dict(set=set, mood=mood, cast=list(cast), frame=frame, cam=cam, angle=angle)
        for k in ('signs', 'board', 'crowd', 'money', 'confetti', 'balloons', 'fx', 'spotlight', 'focus', 'cuts', 'cut_every', 'exposure',
                  'ball', 'party', 'barbell'):
            if k in extra:
                st[k] = extra.pop(k)
        sh = dict(line=line, instruct=instruct or 'playful, quick', accent=accent, pause_after=pause, stage=st)
        if sfx:
            sh['sfx'] = sfx
        if hud is not None:
            sh['hud'] = hud
        sh.update(extra)
        self.shots.append(sh)
        return self

    def write(self):
        for i, sh in enumerate(self.shots):
            sh['id'] = 's%02d' % (i + 1)
        # variety pass: no set may own more than ~45% of an episode, and never 3 identical framings in a row
        ALT = dict(town_square=['town', 'street_shop'], school=['town', 'street_shop', 'hills'], town=['street_shop', 'hills'])
        from collections import Counter
        cnt = Counter(sh['stage']['set'] for sh in self.shots)
        for st_name, n in cnt.items():
            if n > len(self.shots) * 0.45 and st_name in ALT:
                k = 0
                for i, sh in enumerate(self.shots[1:-1], 1):
                    g = sh['stage']
                    if g['set'] == st_name and not any(x in g for x in ('signs', 'board', 'crowd')) and i % 3 == 1:
                        g['set'] = ALT[st_name][k % len(ALT[st_name])]
                        k += 1
        for i in range(2, len(self.shots)):
            a, b_, c_ = (self.shots[j]['stage'] for j in (i - 2, i - 1, i))
            if a['set'] == b_['set'] == c_['set'] and a['frame'] == b_['frame'] == c_['frame']:
                c_['frame'] = 'full' if c_['frame'] in ('close', 'ecu') else 'close'
        last_hud = next((sh['hud'] for sh in self.shots if 'hud' in sh), 0)   # counters hold their value between beats
        for sh in self.shots:
            last_hud = sh.setdefault('hud', last_hud)
        st1 = self.shots[0]['stage']
        st1['fx'] = list(st1.get('fx', [])) + ['flash@0.04']
        last = self.shots[-1]['id']
        story = dict(id=self.code, series='IN THIS TOWN', part=self.part, parts=9, min_sec=61.5, title=self.title,
                     hook_title=self.hook_title, hook_sec=2.2, look='blocky town (In This Town)', fps=24, size=[1080, 1920],
                     pause_scale=0.6, caption_mode='word', bloom=0.3, voice=VOICE, mix=MIX, hud=self.hud, tags=TAGS,
                     music=dict(caption=self.music, bpm=118, key='C major', lifts=[self.shots[len(self.shots) * 2 // 3]['id']], drop_out=[]),
                     shots=self.shots)
        d = KIT / 'shorts' / f'{self.code}_{self.slug}'
        d.mkdir(parents=True, exist_ok=True)
        (d / 'story.json').write_text(json.dumps(story, indent=1, ensure_ascii=False), encoding='utf-8')
        words = sum(len(s['line'].split()) for s in self.shots)
        print(f'{self.code}  {len(self.shots)} shots  {words} words  ~{words / 3.0 + len(self.shots) * 0.25:.0f} s  {self.title}')


BOUNCY = ('playful bouncy cartoon comedy score, pizzicato strings, ukulele, marimba and whistling, light claps, cheeky kids TV '
          'adventure, upbeat 118 bpm, bright and funny, instrumental, no vocals')

# ===================================================================== T01: every lie makes you shorter
e = Ep('T01', 'lies_shrink', 'In this town, every lie makes you shorter', 'IN THIS TOWN...|EVERY LIE = SHORTER',
       dict(type='counter', label='MY HEIGHT', unit=' CM'), BOUNCY, 1)
e.s("In this town, every lie shrinks you.", 'town_square',
    [c(ME, 0, 6, 'smile', ['wave'], scale=2.6), c('kid1', -6, -2, 'shock', ['look_up'], scale=0.25), c('man2', 5, -3, 'shock', ['look_up'], scale=0.2)],
    'wide', 'crane', accent='shorter', hud=248, confetti=True, instruct='excited, punchy, fast')
e.s("One centimetre per lie. The weatherman said sunny. Now he's ankle high.", 'town', [c('man1', 0, 0, 'smirk', ['talk', 'point'], scale=0.3)], 'close',
    accent='ankle', sfx=['pop@0.8'], signs=[dict(text='WEATHER: SUNNY!', at=[-5, 6, 5], w=7, h=2.2, bg='#5ac8f0')])
e.s("The car salesman lives in a shoebox.", 'street_shop', [c('man3', 0, 0, 'smile', ['wave'], scale=0.18)], 'medium', 'low_push', accent='shoebox')
e.s("Grandma says she loves my cooking.", 'kitchen', [c('granny', 0, 6, 'smile', ['talk'])], 'medium', accent='loves')
e.s("She's the size of a cat.", 'kitchen', [c('granny', 0, 6, 'smile', ['nod'], scale=0.22)], 'close', 'punch', accent='cat', sfx=['boing@0.2'])
e.s("And the mayor? He gives speeches standing on a pile of books.", 'town_square',
    [c('mayor', 0, 4, 'smirk', ['talk', 'arms_up@0.5'], scale=0.12)], 'full', accent='books',
    signs=[dict(text='VOTE FOR ME!|(I NEVER LIE)', at=[5, 8, 5], w=7, h=3)])
e.s("But me? I've never told a single lie.", 'town', [c(ME, 0, 0, 'smile', ['arms_cross'], scale=2.4)], 'full', 'tilt_up', accent='never', hud=248)
e.s("I'm twelve years old, and I'm taller than the school.", 'school', [c(ME, 0, 30, 'neutral', ['wave'], scale=3.2)], 'wide', 'crane',
    accent='school', sfx=['stomp@0.5'])
e.s("I don't fit on the bus.", 'town', [c(ME, 0, 4, 'worried', ['shrug'], scale=2.4)], 'medium', accent='bus', fx=[])
e.s("At birthday parties, I sit outside and wave through the window.", 'home', [c(ME, 0, 6, 'worried', ['wave'], scale=1.6)], 'medium',
    accent='outside', balloons=True)
e.s("Then the mayor made an announcement.", 'town_square', [c('mayor', 0, 2, 'stern', ['point'], scale=0.12)], 'close', 'punch',
    accent='announcement', sfx=['ding@0'])
e.s("Someone stole the golden key to the town vault.", 'bank', [c('cop', -4, 4, 'shock', ['shocked']), c('mayor', 3, 4, 'shout', ['arms_up'], scale=0.12)],
    'full', accent='golden', sfx=['hit@0.1'])
e.s("Whoever finds it gets one wish.", 'town_square', [c(ME, 0, 6, 'shock', ['look_down'], scale=2.4)], 'medium', 'low_push', accent='wish',
    crowd=dict(n=16, do=['cheer'], face='shock'))
e.s("Everyone looked for days.", 'town', [c('kid2', -4, 2, 'worried', ['walk:-4,8']), c('man4', 4, 4, 'worried', ['walk:3,10'], scale=0.4)],
    'wide', 'drift', accent='days')
e.s("But when you're this tall, you can see everything.", 'town', [c(ME, 0, 10, 'smile', ['look_down'], scale=3.0)], 'wide', 'crane',
    accent='everything')
e.s("And I saw it. In the mayor's back pocket.", 'town_square', [c('mayor', 0, 0, 'smirk', ['idle'], scale=0.12, turn=180)], 'ecu', 'push',
    accent='pocket', sfx=['ding@0.5'], instruct='hushed, then a gasp')
e.s("He saw me see it.", 'town_square', [c('mayor', 0, 0, 'shock', ['shocked'], scale=0.12)], 'close', 'punch', accent='saw', sfx=['record_stop@0.3'])
e.s("Kid, he whispered. Say you found it in the park.", 'town_square', [c('mayor', 0, 0, 'smirk', ['point'], scale=0.12)], 'close',
    accent='park', instruct='sly whisper')
e.s("One little lie, and I'll make you normal size.", 'town_square', [c('mayor', 0, 0, 'smirk', ['talk'], scale=0.12)], 'medium',
    accent='normal', money=True)
e.s("Normal size. No more sitting outside.", 'town', [c(ME, 0, 4, 'worried', ['look_down'], scale=2.4)], 'close', 'push', accent='Normal',
    instruct='dreamy, slower')
e.s("The whole town was watching. Live on TV.", 'town_square', [c(ME, 0, 10, 'worried', ['idle'], scale=2.4)], 'wide', 'drift',
    accent='TV', crowd=dict(n=22, do=['look_up'], face='neutral'), signs=[dict(text='LIVE', at=[10, 4, 6], w=4, h=1.6, bg='#e8452a', fg='#ffffff')])
e.s("I took a deep breath and said:", 'town_square', [c(ME, 0, 4, 'stern', ['idle'], scale=2.4)], 'close', 'push', accent='breath', pause=0.5)
e.s("It's in his back pocket.", 'town_square', [c(ME, 0, 4, 'stern', ['point'], scale=2.4)], 'medium', 'punch', accent='pocket',
    sfx=['hit@0.2'], instruct='firm, loud, proud')
e.s("That's a lie! the mayor screamed.", 'town_square', [c('mayor', 0, 0, 'shout', ['arms_up'], scale=0.12)], 'close', 'handheld',
    accent='lie', instruct='mocking scream')
e.s("And he shrank to the size of a pea.", 'town_square', [c('mayor', 0, 0, 'shock', ['shocked'], scale=0.03)], 'ecu', 'punch', accent='pea',
    sfx=['boing@0.1'])
e.s("After that, people got scared of lying.", 'town', [c('man1', -4, 2, 'worried', ['talk']), c('woman1', 4, 2, 'worried', ['nod'])], 'medium',
    accent='scared')
e.s("The weatherman said, honestly, I have no idea.", 'town', [c('man1', 0, 0, 'shrug', ['shrug'], scale=0.6)], 'close', accent='idea',
    face='neutral') if False else None
e.s("The weatherman said, honestly, I have no idea.", 'town', [c('man1', 0, 0, 'neutral', ['shrug'], scale=0.6)], 'close', accent='idea')
e.s("Grandma said my cooking is terrible.", 'kitchen', [c('granny', 0, 6, 'smile', ['talk'], scale=0.7)], 'medium', accent='terrible',
    sfx=['pop@0.6'])
e.s("Week by week, everyone grew back.", 'town', [c('man1', -5, 2, 'smile', ['arms_up']), c('granny', 0, 4, 'smile', ['cheer']),
                                                   c('man3', 5, 2, 'smile', ['cheer'])], 'wide', 'crane', accent='grew', confetti=True)
e.s("Then they kept growing. Truth makes you taller.", 'town', [c('man1', -6, 6, 'smile', ['wave'], scale=2.8), c('granny', 6, 6, 'smile', ['wave'], scale=2.6)],
    'wide', 'tilt_up', accent='taller', sfx=['stomp@0.3'])
e.s("So now everyone in town is a giant.", 'town_square', [c('man2', -8, 12, 'smile', ['wave'], scale=3.4), c('woman2', 8, 12, 'smile', ['wave'], scale=3.2)],
    'wide', 'crane', accent='giant', crowd=dict(n=0))
e.s("And for the first time in my life, I'm the short one.", 'town_square', [c(ME, 0, 0, 'shock', ['look_up'])], 'medium', 'low_push',
    accent='short', hud=148, instruct='deadpan, comic')
e.s("Comment the rule for our next town.", 'town', [c(ME, 0, 0, 'smile', ['wave'])], 'medium', 'push', accent='rule', instruct='cheerful sign-off',
    pause=0.8)
e.shots = [s for s in e.shots if s]
for i, sh in enumerate(e.shots[:-1]):          # the height readout: shrinks? no - the hero never lies until the twist, so it holds
    sh.setdefault('hud', 248 if i < len(e.shots) - 2 else 148)
e.write()

# ===================================================================== T02: 100 words a day
e = Ep('T02', 'hundred_words', 'In this town, you only get 100 words a day', 'ONLY 100 WORDS|A DAY',
       dict(type='counter', label='WORDS LEFT', unit=''), BOUNCY, 2)
e.s("In this town, you get 100 words.", 'town', [c(ME, 0, 0, 'shock', ['shocked'])], 'medium', 'punch', accent='hundred',
    hud=100, instruct='excited, punchy, fast', signs=[dict(text='100 WORDS|PER DAY', at=[-5, 8, 6], w=7, h=3, bg='#ffd23a')])
e.s("A day. Use them up, and your mouth zips shut till midnight.", 'town', [c('man2', 0, 0, 'shout', ['facepalm'])], 'close', accent='zips', sfx=['swish@0.6'])
e.s("So everybody talks like this.", 'town_square', [c('man1', -4, 2, 'neutral', ['talk']), c('woman1', 4, 2, 'neutral', ['nod'])], 'medium',
    accent='this')
e.s("Coffee. Black. Thanks.", 'street_shop', [c('man3', 0, 0, 'stern', ['point'])], 'close', 'punch', accent='Coffee', instruct='clipped, robotic')
e.s("Teachers point at the board all day.", 'school', [c('teacher', 0, 0, 'stern', ['point'])], 'medium', accent='point',
    signs=[dict(text='2 + 2 = ?', at=[0, 8, 7], w=8, h=3.2, bg='#2a5a3a', fg='#ffffff')])
e.s("Couples just hold up signs.", 'town', [c('man4', -3, 2, 'smile', ['idle']), c('woman2', 3, 2, 'smile', ['idle'])], 'medium',
    accent='signs', signs=[dict(text='I LOVE YOU', at=[-3, 0, 7], w=4.5, h=1.6, post=False), dict(text='SAME', at=[3, 0, 7], w=3, h=1.6, post=False)])
e.s("But me? I waste mine by eight a.m.", 'home', [c(ME, 0, 6, 'worried', ['shrug'])], 'medium', accent='eight', hud=100)
e.s("Good morning, Mom! Did you sleep well? What's for breakfast?", 'kitchen', [c(ME, -3, 6, 'smile', ['talk']), c('mom', 3, 6, 'shock', ['shocked'])],
    'medium', accent='breakfast', hud=88, instruct='rapid, chatty')
e.s("Twelve words. Gone.", 'kitchen', [c('mom', 0, 6, 'stern', ['facepalm'])], 'close', 'punch', accent='Gone', hud=76, sfx=['cash@0.2'])
e.s("And tomorrow is the school dance.", 'school', [c(ME, 0, 0, 'worried', ['look_up'])], 'full', 'push', accent='dance', balloons=True)
e.s("I want to ask Lily. But she never says anything.", 'school', [c('sis', 0, 4, 'smile', ['idle'])], 'medium', accent='Lily', hud=64,
    signs=[dict(text='SCHOOL DANCE|TOMORROW!', at=[6, 10, 6], w=7, h=3, bg='#e86aa0', fg='#ffffff')])
e.s("So I made a plan.", 'home', [c(ME, 0, 6, 'smirk', ['arms_cross'])], 'close', 'punch', accent='plan', sfx=['ding@0.2'])
e.s("Not one word all day. Save all hundred for her.", 'home', [c(ME, 0, 6, 'stern', ['nod'])], 'medium', accent='hundred', hud=100)
e.s("Brock found out. Brock ruins everything.", 'school', [c('bully', 0, 0, 'smirk', ['arms_cross'])], 'close', 'low_push', accent='Brock',
    sfx=['record_stop@0.2'])
e.s("Hey, what's two plus two?", 'school', [c('bully', -2, 0, 'smirk', ['point']), c(ME, 4, 0, 'worried', ['idle'])], 'medium', accent='two',
    instruct='mocking')
e.s("I held up four fingers.", 'school', [c(ME, 0, 0, 'stern', ['arms_up'])], 'close', 'punch', accent='four')
e.s("He stole my lunch. I didn't scream.", 'school', [c('bully', -2, 0, 'smirk', ['run:-8,6']), c(ME, 4, 0, 'angry', ['idle'])], 'full',
    accent='scream')
e.s("He threw me in the fountain. Nothing.", 'town_square', [c(ME, 0, 22, 'angry', ['shocked'])], 'medium', 'handheld', accent='Nothing',
    sfx=['splash@0.3'])
e.s("Then he did the worst thing possible.", 'school', [c('bully', 0, 0, 'smirk', ['point'])], 'ecu', 'push', accent='worst',
    instruct='dramatic, slower')
e.s("He told a joke.", 'school', [c('bully', 0, 0, 'smile', ['talk'])], 'close', 'punch', accent='joke', sfx=['boing@0.3'])
e.s("A really, really good one.", 'school', [c(ME, 0, 0, 'shock', ['facepalm'])], 'close', 'handheld', accent='good')
e.s("I laughed. Out loud. For a whole minute.", 'school', [c(ME, 0, 0, 'smile', ['arms_up'])], 'medium', 'handheld', accent='laughed',
    hud=3, sfx=['cash@0.3'])
e.s("Three words left.", 'school', [c(ME, 0, 0, 'worried', ['look_down'])], 'ecu', 'push', accent='Three', hud=3, instruct='quiet, panicked')
e.s("The dance started. There was Lily.", 'school', [c('sis', 0, 4, 'smile', ['dance'])], 'full', 'push', accent='Lily', balloons=True,
    spotlight=[0, 4])
e.s("Will. You.", 'school', [c(ME, 0, 0, 'worried', ['point'])], 'close', 'push', accent='You', hud=1, instruct='nervous, slow', pause=0.6)
e.s("One word left. And it's gone.", 'school', [c(ME, 0, 0, 'shock', ['shocked'])], 'ecu', 'punch', accent='gone', hud=0, sfx=['record_stop@0.4'])
e.s("Lily smiled. She hadn't said a word all day.", 'school', [c('sis', 0, 2, 'smile', ['idle'])], 'close', 'push', accent='all',
    instruct='warm, slower')
e.s("She'd been saving them. All hundred.", 'school', [c('sis', 0, 2, 'smile', ['nod'])], 'close', 'push', accent='hundred')
e.s("Yes. Yes, yes, yes, yes, yes!", 'school', [c('sis', 0, 2, 'smile', ['arms_up']), c(ME, 5, 2, 'smile', ['cheer'])], 'full', 'crane',
    accent='Yes', confetti=True, instruct='overjoyed', sfx=['cheer@0'])
e.s("Ninety-four left. She used them on me.", 'school', [c('sis', -3, 2, 'smile', ['dance']), c(ME, 3, 2, 'smile', ['dance'])], 'medium',
    'orbit', accent='me', balloons=True, instruct='happy, warm')
e.s("Comment what you'd do with one hundred words.", 'school', [c(ME, 0, 0, 'smile', ['wave'])], 'medium', accent='hundred', pause=0.8,
    instruct='cheerful sign-off')
e.write()

# ===================================================================== T03: the youngest person is in charge
e = Ep('T03', 'baby_mayor', 'In this town, the youngest person is in charge', 'THE YOUNGEST|IS IN CHARGE',
       dict(type='counter', label="MAYOR'S AGE", unit=' YRS'), BOUNCY, 3)
e.s("In this town, the youngest kid is boss.", 'town_square', [c('kid3', 0, 2, 'smile', ['arms_up'], scale=0.4)], 'full', 'crane',
    accent='youngest', hud=4, confetti=True, instruct='excited, punchy, fast', signs=[dict(text='MAYOR', at=[0, 8, 6], w=5, h=1.8)])
e.s("Our mayor is four. Her first law? Dessert first.", 'town_square', [c('kid3', 0, 2, 'smile', ['point'], scale=0.4)], 'close',
    accent='Dessert', signs=[dict(text='LAW #1:|DESSERT FIRST', at=[5, 6, 5], w=6, h=3)])
e.s("Law two: bedtime is cancelled.", 'home', [c('dad', 0, 6, 'shock', ['facepalm'])], 'medium', accent='cancelled', sfx=['pop@0.5'])
e.s("Law three: every Tuesday is pyjama day. For the police too.", 'town', [c('cop', 0, 0, 'stern', ['arms_cross'])], 'medium', accent='police',
    sfx=['boing@0.6'])
e.s("Grown-ups hate it. Kids love it.", 'town', [c('kid1', -6, 2, 'smile', ['cheer']), c('kid2', 0, 2, 'smile', ['dance']), c('kid4', 6, 2, 'smile', ['cheer'])],
    'wide', 'drift', accent='love', balloons=True)
e.s("But me? I'm twelve. I'm basically nobody.", 'town', [c(ME, 0, 0, 'neutral', ['shrug'])], 'medium', accent='nobody')
e.s("Then my little sister was born.", 'home', [c('mom', 0, 6, 'smile', ['idle']), c(ME, 5, 6, 'shock', ['shocked'])], 'medium', 'push',
    accent='sister', sfx=['ding@0.4'])
e.s("Youngest person in town. Brand new mayor.", 'town_square', [c(ME, 0, 0, 'shock', ['look_down'])], 'close', 'punch', accent='mayor',
    hud=0, confetti=True)
e.s("One problem. Babies can't talk.", 'home', [c(ME, 0, 6, 'worried', ['facepalm'])], 'close', accent="can't")
e.s("So the town needed a translator.", 'town_square', [c('mayor', 0, 2, 'stern', ['point'])], 'medium', accent='translator',
    crowd=dict(n=14, do=['look_up']))
e.s("Guess who.", 'town_square', [c(ME, 0, 0, 'smirk', ['arms_cross'])], 'close', 'punch', accent='who', sfx=['ding@0.2'])
e.s("She cried. I said that means free pizza.", 'town_square', [c(ME, 0, 2, 'smirk', ['talk'])], 'medium', accent='pizza',
    signs=[dict(text='FREE PIZZA!', at=[5, 8, 5], w=6, h=2.2, bg='#e8452a', fg='#ffffff')])
e.s("She burped. That means no homework. Ever.", 'school', [c(ME, 0, 0, 'smirk', ['point'])], 'medium', accent='homework', sfx=['boing@0.3'])
e.s("She sneezed. New skate park downtown.", 'town', [c('kid1', -3, 2, 'smile', ['cheer']), c('kid5', 3, 2, 'smile', ['cheer'])], 'wide', 'crane',
    accent='skate', confetti=True)
e.s("I was the most powerful kid in history.", 'town_square', [c(ME, 0, 2, 'smile', ['arms_up'], scale=1.4)], 'full', 'low_push',
    accent='powerful', money=True)
e.s("Until Brock noticed.", 'school', [c('bully', 0, 0, 'smirk', ['arms_cross'])], 'close', 'low_push', accent='Brock', sfx=['record_stop@0.2'])
e.s("He told everyone I was making it up.", 'town_square', [c('bully', -3, 2, 'shout', ['point']), c(ME, 4, 2, 'worried', ['idle'])], 'medium',
    accent='making', crowd=dict(n=14, do=['look_up'], face='stern'))
e.s("So the town made a test. Live on TV.", 'town_square', [c('mayor', 0, 2, 'stern', ['talk'])], 'medium', accent='test',
    signs=[dict(text='TRANSLATOR TEST', at=[0, 8, 7], w=8, h=2.4, bg='#ffd23a')])
e.s("Brock held up a lollipop and a vegetable.", 'town_square', [c('bully', 0, 2, 'smirk', ['arms_up'])], 'close', accent='vegetable')
e.s("Which one does the mayor want?", 'town_square', [c('bully', 0, 2, 'smirk', ['point'])], 'close', 'push', accent='want', instruct='mocking')
e.s("Easy. Every baby wants the lollipop.", 'town_square', [c(ME, 0, 0, 'smirk', ['talk'])], 'close', accent='lollipop')
e.s("She grabbed the broccoli.", 'town_square', [c(ME, 0, 0, 'shock', ['shocked'])], 'ecu', 'punch', accent='broccoli', sfx=['record_stop@0.2'])
e.s("The whole town gasped.", 'town_square', [c(ME, 0, 10, 'worried', ['idle'])], 'wide', 'pull', accent='gasped', crowd=dict(n=24, do=['shocked'], face='shock'),
    sfx=['crowd@0'])
e.s("Then she looked at Brock and said her first word ever.", 'town_square', [c('bully', 0, 2, 'smirk', ['idle'])], 'close', 'push', accent='first',
    instruct='slow, suspenseful', pause=0.5)
e.s("No.", 'town_square', [c('bully', 0, 2, 'shock', ['shocked'])], 'ecu', 'punch', accent='No', sfx=['hit@0'], instruct='a baby-like squeak')
e.s("Brock got banned from the skate park for life.", 'town', [c('bully', 0, 0, 'shout', ['facepalm'])], 'medium', accent='banned', sfx=['boing@0.3'])
e.s("And me? I'm still her translator.", 'home', [c(ME, 0, 6, 'smile', ['arms_cross'])], 'medium', accent='translator')
e.s("Today she cried. That means you follow for part four.", 'home', [c(ME, 0, 6, 'smirk', ['point'])], 'close', 'push', accent='follow',
    pause=0.8, instruct='cheeky sign-off')
e.write()

# ===================================================================== T04: every sneeze teleports something to you
e = Ep('T04', 'sneeze_teleport', 'In this town, every sneeze teleports something random to you', 'SNEEZE =|TELEPORT',
       dict(type='counter', label='SNEEZES TODAY', unit=''), BOUNCY, 4)
e.s("In this town, sneezes teleport stuff to you.", 'town', [c(ME, 0, 0, 'shock', ['shocked'])], 'medium', 'punch',
    accent='teleports', hud=0, money=True, instruct='excited, punchy, fast')
e.s("Something random. The baker sneezed and got a bathtub.", 'street_shop', [c('man1', 0, 0, 'shock', ['shocked'])], 'medium', accent='bathtub', sfx=['pop@0.4'])
e.s("Grandma sneezed and got a motorbike. She kept it.", 'town', [c('granny', 0, 0, 'smirk', ['arms_up'])], 'medium', accent='kept', sfx=['boing@0.5'])
e.s("The mayor sneezed during a speech and got a whole cow.", 'town_square', [c('mayor', 0, 2, 'shock', ['shocked'])], 'full',
    accent='cow', sfx=['pop@0.6'], crowd=dict(n=12, do=['shocked'], face='shock'))
e.s("Nobody here sells pepper. It's illegal.", 'street_shop', [c('cop', 0, 0, 'stern', ['point'])], 'close', accent='illegal',
    signs=[dict(text='NO PEPPER', at=[5, 6, 5], w=5, h=2, bg='#e8452a', fg='#ffffff')])
e.s("But me? I'm allergic to everything.", 'home', [c(ME, 0, 6, 'worried', ['shrug'])], 'medium', accent='everything', hud=0)
e.s("Dust. Cats. Flowers. Spring.", 'hills', [c(ME, 0, 0, 'worried', ['look_up'])], 'medium', 'handheld', accent='Spring', mood='golden')
e.s("I sneeze two hundred times a day.", 'home', [c(ME, 0, 6, 'shout', ['shocked'])], 'close', 'punch', accent='hundred', hud=200,
    sfx=['pop@0.3'])
e.s("My room is full of other people's stuff.", 'home', [c(ME, 0, 6, 'worried', ['facepalm'])], 'medium', 'pull', accent='stuff',
    balloons=True, money=True)
e.s("A piano. A stop sign. Somebody's grandpa.", 'home', [c('grandpa', -3, 6, 'shock', ['shocked']), c(ME, 3, 6, 'worried', ['shrug'])],
    'medium', accent='grandpa', sfx=['boing@0.6'], signs=[dict(text='STOP', at=[8, 10, 4], w=3, h=3, bg='#e8452a', fg='#ffffff')])
e.s("Then the bank got robbed.", 'bank', [c('cop', 0, 4, 'shock', ['shocked'])], 'full', 'handheld', accent='robbed', sfx=['alarm@0'])
e.s("A guy in a mask, a giant bag of money, a getaway car.", 'town', [c('man3', 0, 0, 'smirk', ['run:0,10'])], 'full', 'push',
    accent='money', money=True)
e.s("Every cop in town was chasing him. And losing.", 'town', [c('cop', -3, 0, 'shout', ['run:-3,10']), c('man2', 3, 0, 'shout', ['run:3,10'])],
    'wide', 'fly', accent='losing')
e.s("Then he drove past the flower shop.", 'street_shop', [c(ME, 0, 0, 'worried', ['idle'])], 'medium', accent='flower', mood='golden')
e.s("Where I was standing.", 'street_shop', [c(ME, 0, 0, 'shock', ['look_up'])], 'close', 'push', accent='standing')
e.s("My nose started to tickle.", 'street_shop', [c(ME, 0, 0, 'worried', ['idle'])], 'ecu', 'push', accent='tickle', instruct='slow, building',
    sfx=['riser@0'])
e.s("Ah. Ah. Ah.", 'street_shop', [c(ME, 0, 0, 'shout', ['look_up'])], 'ecu', 'push', accent='Ah', instruct='building sneeze', pause=0.2)
e.s("Achoo!", 'street_shop', [c(ME, 0, 0, 'shout', ['shocked'])], 'close', 'punch', accent='Achoo', hud=201, sfx=['boom@0'], instruct='huge sneeze')
e.s("The money bag landed right in my arms.", 'street_shop', [c(ME, 0, 0, 'shock', ['arms_up'])], 'medium', 'push', accent='money', money=True)
e.s("The robber kept driving, with no money.", 'town', [c('man3', 0, 0, 'shock', ['shocked'])], 'full', 'fly', accent='no')
e.s("Achoo! Now he had no car either.", 'town', [c('man3', 0, 0, 'shout', ['run:0,6'])], 'full', 'handheld', accent='car', hud=202, sfx=['pop@0.2'])
e.s("He was running down the road, sitting in nothing.", 'town', [c('man3', 0, 0, 'shout', ['run:0,12'])], 'wide', 'push', accent='nothing',
    sfx=['boing@0.4'])
e.s("Achoo! And now he was in my bedroom.", 'home', [c('man3', -3, 6, 'shock', ['shocked']), c('grandpa', 4, 6, 'stern', ['arms_cross'])], 'medium',
    'punch', accent='bedroom', hud=203, sfx=['pop@0.1'])
e.s("Grandpa had him in a headlock.", 'home', [c('grandpa', 0, 6, 'stern', ['fight'])], 'close', accent='headlock', sfx=['hit@0.3'])
e.s("The town gave me a medal. And a lifetime supply of tissues.", 'town_square', [c(ME, 0, 2, 'smile', ['arms_up'])], 'full', 'crane',
    accent='tissues', confetti=True, crowd=dict(n=18, do=['cheer'], face='smile'), sfx=['cheer@0'])
e.s("Achoo. I'm keeping the piano.", 'home', [c(ME, 0, 6, 'smirk', ['shrug'])], 'close', 'push', accent='piano', hud=204)
e.s("Comment what you'd want to sneeze up.", 'town', [c(ME, 0, 0, 'smile', ['wave'])], 'medium', accent='sneeze', pause=0.8, instruct='cheerful sign-off')
e.write()

# ===================================================================== T05: night horror - the lights go out one by one
CREEPY = ('creepy suspense score, music box melody, low drones, ticking clock, soft heartbeat pulses, eerie kids horror, '
          'builds to a tense climax then a warm resolve, 90 bpm, instrumental, no vocals')
e = Ep('T05', 'last_light', 'In this town, never be outside when the last light goes out', 'NEVER BE OUT|WHEN THE LIGHTS DIE',
       dict(type='counter', label='LIGHTS LEFT', unit=''), CREEPY, 5)
e.s("In this town, never be out after dark.", 'night_town', [c(ME, 0, 0, 'worried', ['look_up'])], 'full', 'low_push',
    'night_red', accent='out', hud=12, instruct='hushed, tense, fast', sfx=['boom@0', 'heartbeat@0.5'])
e.s("Every night, the streetlights die one by one. Never be outside for the last.", 'night_town', [c(ME, 0, 0, 'shock', ['look_down'])], 'close', 'push', 'night_red',
    accent='never', instruct='whisper, serious')
e.s("Nobody knows why. Everyone just runs home.", 'night_town', [c('man1', -3, 2, 'worried', ['run:-3,12']), c('woman1', 3, 2, 'worried', ['run:3,12'])],
    'wide', 'fly', 'night_red', accent='runs')
e.s("Shops shut at dusk. Doors get three locks.", 'street_shop', [c('man2', 0, 0, 'worried', ['idle'])], 'medium', 'push', 'golden', accent='three',
    signs=[dict(text='CLOSED|BEFORE DARK', at=[5, 6, 5], w=6, h=3)])
e.s("Even the dogs go inside.", 'town', [c('kid2', 0, 0, 'worried', ['run:0,8'])], 'full', 'push', 'golden', accent='dogs')
e.s("But me? My bike chain snapped three streets from home.", 'night_town', [c(ME, 0, 0, 'shock', ['kneel'])], 'medium', 'handheld',
    'night_red', accent='snapped', hud=9, sfx=['hit_soft@0.5'])
e.s("Nine lights left.", 'night_town', [c(ME, 0, 4, 'worried', ['look_up'])], 'close', 'push', 'night_red', accent='Nine', hud=9, sfx=['tick@0', 'tick@0.5'])
e.s("I ran.", 'night_town', [c(ME, 0, 0, 'worried', ['run:0,10'])], 'full', 'fly', 'night_red', accent='ran', instruct='breathless')
e.s("Eight. Seven. Something was walking behind me.", 'night_town', [c(ME, 0, 0, 'shock', ['run:0,8'])], 'medium', 'handheld', 'night_red',
    accent='behind', hud=7, sfx=['heartbeat@0'])
e.s("Every time a light died, the footsteps got closer.", 'night_town', [], 'wide', 'push', 'night_red', accent='closer', hud=6,
    sfx=['stomp@0.2', 'stomp@0.6'])
e.s("Six. Five. Our street.", 'night_town', [c(ME, 0, 0, 'worried', ['run:0,6'])], 'full', 'push', 'night_red', accent='street', hud=5)
e.s("Four. Three. My porch.", 'night_town', [c(ME, 0, 0, 'shout', ['run:0,4'])], 'medium', 'handheld', 'night_red', accent='porch', hud=3,
    sfx=['heartbeat@0'])
e.s("The door was locked. Mom was asleep.", 'night_town', [c(ME, 0, 0, 'shock', ['facepalm'])], 'close', 'punch', 'night_red', accent='locked',
    sfx=['hit@0.3'])
e.s("Two.", 'night_town', [c(ME, 0, 0, 'shock', ['look_up'])], 'ecu', 'push', 'night_red', accent='Two', hud=2, instruct='whisper', pause=0.6)
e.s("One.", 'night_town', [c(ME, 0, 0, 'shock', ['shocked'])], 'ecu', 'push', 'night_red', accent='One', hud=1, instruct='whisper', pause=0.6)
e.s("A hand landed on my shoulder.", 'night_town', [c(ME, 3, 0, 'shock', ['shocked']), c('grandpa', -3, 1, 'stern', ['point'])], 'medium', 'punch',
    'night_red', accent='hand', sfx=['boom@0'], instruct='gasp')
e.s("It was old Mr. Hollis, holding a lantern.", 'night_town', [c('grandpa', 0, 0, 'smile', ['idle'])], 'medium', 'push', 'night_red',
    accent='lantern', hud=1)
e.s("Kid, he said. The lights don't go out by themselves.", 'night_town', [c('grandpa', 0, 0, 'stern', ['talk'])], 'close', 'push', 'night_red',
    accent='themselves', instruct='low, wise')
e.s("I turn them off. So the town stays inside.", 'night_town', [c('grandpa', 0, 0, 'stern', ['point'])], 'close', 'push', 'night_red', accent='I')
e.s("Because out there, past the hills, something hates the light.", 'hills', [c('grandpa', 0, 0, 'worried', ['point'])], 'wide', 'crane', 'night_red',
    accent='hates', sfx=['drone_low@0'])
e.s("Those footsteps? That was me. Keeping you safe.", 'night_town', [c('grandpa', 0, 0, 'smile', ['nod'])], 'close', 'push', 'night_red',
    accent='safe', instruct='warm')
e.s("He walked me inside and handed me his lantern.", 'home', [c('grandpa', -3, 6, 'smile', ['talk']), c(ME, 3, 6, 'shock', ['idle'])], 'medium',
    accent='lantern', mood='sunny')
e.s("I'm getting old, kid. Tomorrow night, it's your turn.", 'home', [c('grandpa', 0, 6, 'smile', ['point'])], 'close', 'push', accent='turn',
    instruct='low, serious', pause=0.5)
e.s("So now I'm the one who turns off the lights.", 'night_town', [c(ME, 0, 0, 'stern', ['walk:0,6'])], 'full', 'low_push', 'night_red',
    accent='lights', hud=0)
e.s("And if you hear footsteps behind you... it's probably me.", 'night_town', [c(ME, 0, 0, 'smirk', ['turn_cam'])], 'close', 'push', 'night_red',
    accent='me', instruct='creepy whisper', sfx=['heartbeat@0.2'])
e.s("Probably.", 'night_town', [], 'wide', 'pull', 'night_red', accent='Probably', instruct='whisper', pause=1.0, sfx=['stomp@0.4'])
e.write()

# ===================================================================== T06: your wish comes true for the person next to you
e = Ep('T06', 'wish_neighbour', 'In this town, every wish comes true... for the person next to you', 'YOUR WISH|GOES NEXT DOOR',
       dict(type='counter', label='WISHES WASTED', unit=''), BOUNCY, 6)
e.s("In this town, your wishes go next door.", 'town_square', [c(ME, -3, 2, 'shock', ['shocked']),
    c('bully', 3, 2, 'smirk', ['arms_up'])], 'medium', 'punch', accent='next', hud=0, money=True, instruct='excited, punchy, fast')
e.s("Dad wished for a sports car. The neighbour got it.", 'town', [c('dad', -4, 2, 'shock', ['facepalm']), c('man3', 4, 2, 'smile', ['cheer'])],
    'medium', accent='neighbour', sfx=['ding@0.6'])
e.s("Mom wished for a holiday. The mailman went to Hawaii.", 'town', [c('mom', 0, 0, 'angry', ['arms_cross'])], 'medium', accent='Hawaii',
    sfx=['pop@0.7'])
e.s("So here, people choose who they stand next to very carefully.", 'town_square', [c('man1', -6, 2, 'stern', ['arms_cross']),
    c('woman2', 6, 2, 'stern', ['arms_cross'])], 'wide', 'drift', accent='carefully')
e.s("Best friends are worth a fortune.", 'town', [c('kid2', -2, 0, 'smile', ['wave']), c('kid4', 3, 0, 'smile', ['wave'])], 'medium',
    accent='fortune', money=True)
e.s("But me? I sit next to Brock. Every single day.", 'school', [c(ME, -3, 0, 'neutral', ['shrug']), c('bully', 3, 0, 'smirk', ['arms_cross'])],
    'medium', accent='Brock')
e.s("I wished for a dog. Brock got a dog.", 'school', [c('bully', 0, 0, 'smirk', ['arms_up'])], 'close', 'punch', accent='dog', hud=1, sfx=['pop@0.4'])
e.s("I wished for an A in maths. Brock got an A.", 'school', [c('bully', 0, 0, 'smirk', ['point'])], 'close', accent='maths', hud=2,
    signs=[dict(text='A+', at=[4, 4, 6], w=3, h=3, bg='#3ac85a', fg='#ffffff')])
e.s("I wished for Brock to move away. I moved away.", 'town', [c(ME, 0, 0, 'shock', ['facepalm'])], 'full', 'pull', accent='I', hud=3,
    sfx=['boing@0.6'])
e.s("For a week. Long story.", 'town', [c(ME, 0, 0, 'neutral', ['shrug'])], 'close', 'punch', accent='week', instruct='deadpan')
e.s("Then the town's wishing well started to crack.", 'town_square', [c('mayor', 0, 4, 'shock', ['shocked'])], 'full', 'handheld', accent='crack',
    sfx=['rumble@0'], crowd=dict(n=14, do=['shocked'], face='shock'))
e.s("One wish left in it. Ever.", 'town_square', [c('mayor', 0, 2, 'stern', ['point'])], 'close', 'push', accent='One',
    signs=[dict(text='1 WISH LEFT', at=[5, 8, 5], w=6, h=2.2, bg='#ffd23a')])
e.s("And the mayor picked who gets to make it. Me.", 'town_square', [c(ME, 0, 2, 'shock', ['look_down'])], 'medium', 'push', accent='Me',
    sfx=['ding@0.6'])
e.s("Because I'd wasted more wishes than anyone.", 'town_square', [c(ME, 0, 2, 'neutral', ['shrug'])], 'close', accent='wasted', hud=99)
e.s("The whole town lined up to stand next to me.", 'town_square', [c(ME, 0, 0, 'shock', ['idle'])], 'wide', 'crane', accent='whole',
    crowd=dict(n=26, do=['arms_up'], face='smile'), money=True)
e.s("People offered me cash. Cars. A castle.", 'town_square', [c('man2', -3, 2, 'smile', ['point']), c('woman1', 3, 2, 'smile', ['wave'])],
    'medium', accent='castle', money=True, sfx=['cash@0.3'])
e.s("Brock just stood there. Alone. For once.", 'school', [c('bully', 0, 0, 'worried', ['look_down'])], 'close', 'push', accent='Alone',
    instruct='softer')
e.s("His mom had moved away. His dog ran off.", 'school', [c('bully', 0, 0, 'worried', ['idle'])], 'medium', 'push', accent='alone',
    instruct='soft, slow')
e.s("So I walked over and stood next to Brock.", 'town_square', [c(ME, -3, 0, 'neutral', ['walk:2,0']), c('bully', 4, 0, 'worried', ['idle'])],
    'full', 'push', accent='Brock', sfx=['crowd@0'])
e.s("And I wished that he had a real friend.", 'town_square', [c(ME, 0, 0, 'smile', ['look_up'])], 'close', 'push', accent='friend',
    instruct='warm, slow', pause=0.5)
e.s("The well glowed. Brock looked around.", 'town_square', [c('bully', 0, 0, 'shock', ['shocked'])], 'medium', 'punch', accent='glowed',
    sfx=['magic@0'], confetti=True)
e.s("Then he looked at me.", 'town_square', [c('bully', 0, 0, 'smile', ['turn_cam'])], 'close', 'push', accent='me')
e.s("Turns out, wishes come true for the person next to you.", 'town_square', [c(ME, -3, 0, 'smile', ['wave']), c('bully', 3, 0, 'smile', ['wave'])],
    'medium', 'orbit', accent='next', instruct='warm, smiling')
e.s("And that person was me.", 'town', [c(ME, -2, 0, 'smile', ['dance']), c('bully', 3, 0, 'smile', ['dance'])], 'full', 'crane', accent='me',
    confetti=True, balloons=True, sfx=['cheer@0'])
e.s("Comment the rule for our next town. Season two.", 'town', [c(ME, 0, 0, 'smile', ['wave'])], 'medium', accent='Season', pause=0.8,
    instruct='cheerful sign-off')
e.write()


exec(open(Path(__file__).with_name("huss_eps.py"), encoding="utf-8").read())   # T07-T09: the huss huss huss trend episodes
