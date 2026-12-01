# HUSS episodes (T07-T09), executed at the end of make_series.py (shares Ep, c, ME).
# Built on the "huss huss huss" trend (research/trend2026/huss, 2026-11-30): origin @larpniverse "While they are out
# partying" (Roblox, 13 Nov, 90.9M views) - a blue-hoodie kid grinding alone, panting "huss, huss, huss" over a phonk beat.
# Top spin-offs make "huss" the town rule (11.8M "my name is Huss", 9.6M "every huss makes your head bigger") and land on
# the catchphrase "When did you get so good?" - "While you were out partying." Grammar: rule hook -> townsfolk montage ->
# "But me?" -> chanted huss training montages -> the big contest -> the town fails -> I win -> the catchphrase -> the town
# flips -> an ironic loop. Our hero: the blue-hoodie kid ('hoodie'), first person, the same 'ryan' kid voice.
H = 'hoodie'
PANT = 'heavy breathy exhales on every huss, panting mid-workout, rhythmic and hype, like gym grunts on the beat'
PHONK = ('hard phonk beat, cowbell melody, heavy distorted 808 bass, jersey club kicks, drift phonk energy, aggressive but '
         'playful gym montage, 130 bpm, instrumental, no vocals')


def huss(e, n=3, set_='court', who=H, do=('idle',), frame='full', cam='push', mood='sunny', **k):
    line = ', '.join(['Huss'] * n) + '.'
    e.s(line, set_, [c(who, 0, 4, 'stern', list(do))], frame, cam, mood, accent='Huss', instruct=PANT,
        sfx=['stomp@%.2f' % (0.1 + i * 0.75 / n) for i in range(n)], **k)


# --------------------------------------------------------------------- T07 everybody goes out partying except me
e = Ep('T07', 'out_partying', 'In this town, everybody goes out partying except me', 'EVERYBODY PARTIES|EXCEPT ME',
       dict(type='counter', label='SHOTS TONIGHT', unit=''), PHONK, 7)
e.s("In this town, everybody goes out partying except me.", 'town', [c(H, 0, 0, 'stern', ['idle'])], 'full', 'push', 'party',
    accent='partying', hud=0, party=True, ball=dict(dribble=[1.4, 1]), instruct='excited, punchy, fast')
huss(e, 3, 'town', do=['idle'], mood='party', ball=dict(dribble=[1.4, 5]))
e.s("Every night, the whole town is at the block party.", 'town_square', [c('man2', 0, 2, 'smile', ['dance'])], 'wide', 'crane', 'party',
    accent='party', party=True, crowd=dict(n=22, do=['dance'], face='smile'), sfx=['cheer@0'])
e.s("The baker is the DJ.", 'town_square', [c('man1', 0, 2, 'smile', ['dance'])], 'medium', 'push', 'party', accent='DJ', party=True,
    signs=[dict(text='DJ BAKER', at=[0, 6, 4], w=5, h=1.6, bg='#ff3ac8', fg='#ffffff')])
e.s("Grandma breakdances. The mayor is in a hot tub. On the roof.", 'town_square', [c('granny', 0, 2, 'smile', ['dance'])], 'medium', 'orbit',
    'party', accent='roof', party=True, sfx=['boing@0.6'])
e.s("But me? I'm on the court. Every night.", 'court', [c(H, 0, 4, 'stern', ['idle'])], 'full', 'push', 'night_red', accent='court',
    ball=dict(dribble=[1.4, 5]))
e.s("Bro, come to the party, my friends text me.", 'home', [c('bff', 0, 6, 'smile', ['talk'])], 'close', 'push', 'party', accent='party',
    instruct='mocking friend voice', signs=[dict(text='PARTY @ MAYOR 9PM', at=[4, 10, 6], w=6, h=1.8, bg='#7a3aff', fg='#ffffff')])
huss(e, 3, mood='night_red', ball=dict(**{'from': [0, 4, 3], 't0': 0.1, 't1': 0.7}), hud=150)
e.s("Five hundred shots. Then five hundred more.", 'court', [c(H, 0, 4, 'stern', ['idle'])], 'medium', 'orbit', 'night_red', accent='five',
    hud=1000, ball=dict(**{'from': [0, 4, 3]}), sfx=['swish@0.7'])
e.s("Then a letter came from the town next door.", 'town_square', [c('mayor', 0, 2, 'shock', ['shocked'])], 'close', 'punch', accent='letter',
    sfx=['ding@0'], signs=[dict(text='CHALLENGE:|5 v 5 BASKETBALL', at=[5, 8, 6], w=7, h=3)])
e.s("Basketball. Winner gets the town's party budget. For a year.", 'town_square', [c('mayor', 0, 2, 'stern', ['point'])], 'medium',
    accent='year', crowd=dict(n=16, do=['shocked'], face='shock'))
e.s("The mayor picked the five best partiers in town.", 'town_square', [c('man1', -6, 4, 'smile', ['dance']), c('man2', 0, 4, 'smile', ['dance']),
    c('granny', 6, 4, 'smile', ['dance'])], 'wide', 'push', accent='partiers')
e.s("Game day. Our team showed up in sunglasses.", 'court', [c('man1', -4, 2, 'neutral', ['idle']), c('man2', 4, 2, 'neutral', ['idle'])],
    'full', 'push', accent='sunglasses', crowd=dict(n=22, area=[-30, -10, -22, 34], turn=-90, do=['cheer']))
e.s("Grandma tried to dance the ball down the court.", 'court', [c('granny', 0, 6, 'smile', ['dance'])], 'medium', 'handheld', accent='dance',
    sfx=['boing@0.4'])
e.s("Down by thirty. Nobody had slept.", 'court', [c('coach', 0, 0, 'shout', ['facepalm'])], 'close', 'punch', accent='thirty', hud=0,
    board=dict(title='HALFTIME', left='HOME', right='AWAY', a=8, b=38, at=[10, 20, 9]))
e.s("Coach looked down the bench. At the kid in the blue hoodie.", 'court', [c('coach', -3, 0, 'stern', ['point']), c(H, 4, 0, 'stern', ['idle'])],
    'medium', 'push', accent='hoodie', instruct='slow, dramatic')
huss(e, 3, ball=dict(**{'from': [0, 4, 3], 't0': 0.05, 't1': 0.55}), hud=3)
huss(e, 4, frame='wide', cam='orbit', ball=dict(**{'from': [0, 4, 3], 't0': 0.05, 't1': 0.55, 'arc': 9}), hud=24)
e.s("Last second. Down by one.", 'court', [c(H, 0, 0, 'stern', ['idle'])], 'medium', 'push', accent='one', instruct='tense, clipped',
    board=dict(title='0:01', left='HOME', right='AWAY', a=37, b=38, at=[10, 20, 9]), sfx=['heartbeat@0'], hud=37)
e.s("Swish.", 'court', [c(H, 0, 0, 'smile', ['arms_up'])], 'wide', 'crane', accent='Swish', instruct='cool, quiet', hud=40,
    sfx=['swish@0.6', 'cheer@0.8'], ball=dict(**{'from': [0, 0, 3], 't0': 0.05, 't1': 0.7, 'arc': 10}), confetti=True)
e.s("The mayor ran up to me. When did you get so good?", 'court', [c('mayor', 0, 2, 'shock', ['talk'])], 'close', 'push', accent='good',
    instruct='amazed, out of breath')
e.s("While you were out partying.", 'court', [c(H, 0, 2, 'smirk', ['arms_cross'])], 'close', 'punch', accent='partying',
    instruct='cool, slow, iconic', pause=0.6, sfx=['record_stop@0.9'])
e.s("The next night, nobody partied. The whole town trained.", 'town', [c('man1', -5, 0, 'stern', ['idle']), c('granny', 0, 0, 'stern', ['idle']),
    c('mayor', 5, 0, 'stern', ['idle'])], 'wide', 'crane', 'night_red', accent='trained')
huss(e, 3, 'town', who='granny', mood='night_red')
e.s("So now, in this town, everybody trains. Except me.", 'town_square', [c(H, 0, 2, 'smile', ['dance'])], 'full', 'push', 'party',
    accent='me', party=True)
e.s("I finally went to a party. I'm the only one here.", 'town_square', [c(H, 0, 2, 'neutral', ['shrug'])], 'wide', 'pull', 'party',
    accent='only', party=True, instruct='deadpan', pause=0.8)
e.write()

# --------------------------------------------------------------------- T08 saying huss is illegal
e = Ep('T08', 'huss_illegal', 'In this town, saying huss is illegal', 'SAYING HUSS|IS ILLEGAL',
       dict(type='counter', label='HUSS FINES', unit='$'), PHONK, 8)
e.s("In this town, saying huss is illegal.", 'town_square', [c('cop', 0, 2, 'stern', ['point'])], 'full', 'punch', accent='illegal', hud=0,
    signs=[dict(text='NO HUSSING|$50 FINE', at=[5, 8, 6], w=7, h=3, bg='#e8452a', fg='#ffffff')], instruct='excited, punchy, fast')
e.s("Last year, the whole town hussed at once. Every window broke.", 'town', [c('man3', 0, 0, 'shock', ['shocked'])], 'wide', 'crane',
    accent='window', sfx=['boom@0.5'])
e.s("So the mayor banned it.", 'town_square', [c('mayor', 0, 2, 'stern', ['arms_cross'])], 'close', 'punch', accent='banned')
e.s("Now the gym is silent. People lift weights and whisper, ow.", 'bank', [c('man2', 0, 6, 'worried', ['idle'])], 'medium', 'push', accent='ow',
    barbell=dict(at=[0, 4]), signs=[dict(text='GYM - SILENCE', at=[0, 18, 8], w=7, h=2, post=False)])
e.s("The huss police listen at every door.", 'town', [c('cop', 0, 0, 'stern', ['look_up'])], 'medium', 'low_push', accent='police')
e.s("But me? I can't train without hussing. It's physically impossible.", 'home', [c(H, 0, 6, 'worried', ['shrug'])], 'medium', accent='impossible')
e.s("So I trained in secret. Into a pillow.", 'home', [c(H, 0, 6, 'stern', ['kneel'])], 'close', 'push', 'night_red', accent='pillow')
e.s("Huss, huss, huss.", 'home', [c(H, 0, 6, 'stern', ['kneel'])], 'medium', 'handheld', 'night_red', accent='Huss',
    instruct='muffled into a pillow, heavy breathy exhales', sfx=['stomp@0.2', 'stomp@0.45', 'stomp@0.7'])
e.s("Push-ups. Sit-ups. Five hundred stairs. Every night.", 'town', [c(H, 0, 0, 'stern', ['run:0,10'])], 'full', 'fly', 'night_red', accent='Every')
e.s("Then, knock knock. Huss police.", 'home', [c('cop', 0, 6, 'stern', ['point'])], 'close', 'punch', accent='police', sfx=['hit@0.1', 'hit@0.3'],
    hud=50)
e.s("Fifty dollar fine. My whole allowance.", 'home', [c(H, 0, 6, 'worried', ['facepalm'])], 'close', accent='Fifty', hud=50, sfx=['cash@0.3'])
e.s("Then the big day. Tug of war against the next town.", 'stadium_town', [c('mayor', 0, 0, 'stern', ['talk'])], 'wide', 'crane', accent='Tug',
    crowd=dict(n=22, do=['cheer']), sfx=['cheer@0'], signs=[dict(text='TUG OF WAR|FINAL', at=[0, 14, 8], w=8, h=3, bg='#ffd23a')])
e.s("Their team hussed so hard the ground shook.", 'stadium_town', [c('rival1', -4, 6, 'shout', ['arms_up'], scale=1.2), c('rival2', 4, 6, 'shout', ['arms_up'], scale=1.2)],
    'full', 'handheld', accent='shook', sfx=['rumble@0'])
e.s("Our team pulled. In total silence.", 'stadium_town', [c('man1', -4, 0, 'worried', ['fight']), c('man3', 4, 0, 'worried', ['fight'])], 'medium',
    'push', accent='silence')
e.s("We slid forward. One metre from losing.", 'stadium_town', [c('mayor', 0, 0, 'shock', ['shocked'])], 'close', 'punch', accent='losing',
    sfx=['heartbeat@0'])
e.s("I grabbed the rope. I looked at the mayor.", 'stadium_town', [c(H, 0, 0, 'stern', ['fight'])], 'close', 'push', accent='mayor', instruct='slow, intense')
e.s("Do it, he whispered.", 'stadium_town', [c('mayor', 0, 2, 'stern', ['nod'])], 'ecu', 'push', accent='Do', instruct='whisper', pause=0.4)
huss(e, 3, 'stadium_town', do=['fight'], frame='medium', cam='handheld', hud=50)
e.s("Then the whole town joined in.", 'stadium_town', [c(H, 0, 0, 'shout', ['fight'])], 'wide', 'crane', accent='whole',
    crowd=dict(n=24, do=['fight'], face='shout'))
huss(e, 4, 'stadium_town', do=['fight'], frame='wide', cam='orbit', hud=50)
e.s("We pulled them right across the line. Every window in town broke again.", 'stadium_town', [c(H, 0, 0, 'smile', ['arms_up'])], 'wide', 'crane',
    accent='window', confetti=True, sfx=['boom@0.4', 'cheer@0.6'])
e.s("The mayor asked, when did you get so strong?", 'stadium_town', [c('mayor', 0, 2, 'shock', ['talk'])], 'close', 'push', accent='strong',
    instruct='amazed')
e.s("While you were out whispering.", 'stadium_town', [c(H, 0, 2, 'smirk', ['arms_cross'])], 'close', 'punch', accent='whispering',
    instruct='cool, slow, iconic', pause=0.5)
e.s("Hussing is legal again. Just not near windows.", 'town_square', [c(H, 0, 2, 'smile', ['shrug'])], 'medium', 'push', accent='windows',
    signs=[dict(text='HUSSING OK|(NOT NEAR WINDOWS)', at=[5, 8, 6], w=7, h=3, bg='#3ac85a', fg='#ffffff')], hud=0)
e.s("Comment huss if you train while they party.", 'court', [c(H, 0, 4, 'smile', ['wave'])], 'medium', accent='huss', pause=0.8,
    instruct='cheerful sign-off')
e.write()

# --------------------------------------------------------------------- T09 every huss counts as a push-up
e = Ep('T09', 'huss_pushup', 'In this town, every huss counts as one push-up', 'EVERY HUSS =|ONE PUSH-UP',
       dict(type='counter', label='REAL PUSH-UPS', unit=''), PHONK, 9)
e.s("In this town, every huss is a push-up.", 'town', [c('man2', 0, 0, 'smirk', ['arms_up'], scale=1.6)], 'full', 'tilt_up',
    accent='push-up', hud=0, instruct='excited, punchy, fast', signs=[dict(text='1 HUSS =|1 PUSH-UP', at=[-6, 8, 6], w=6, h=3, bg='#ffd23a')])
huss(e, 3, 'town', who='man2', do=['arms_up'])
e.s("So everyone is huge. Nobody has ever lifted anything.", 'town_square', [c('man1', -5, 4, 'smirk', ['arms_up'], scale=1.8),
    c('woman1', 5, 4, 'smirk', ['arms_up'], scale=1.7)], 'wide', 'push', accent='huge')
e.s("The mailman hussed through breakfast. Now he can't fit in his van.", 'town', [c('man3', 0, 0, 'smirk', ['idle'], scale=2.2)], 'full', 'low_push',
    accent='van', sfx=['boing@0.6'])
e.s("Grandma hussed through a movie. She's the size of a fridge.", 'home', [c('granny', 0, 6, 'smile', ['arms_up'], scale=1.8)], 'medium',
    accent='fridge')
e.s("But me? I do real push-ups. I'm the smallest kid in town.", 'home', [c(H, 0, 6, 'neutral', ['shrug'])], 'medium', accent='real', hud=0)
e.s("Everyone laughs. Bro, just huss.", 'school', [c('bully', 0, 2, 'smirk', ['point'], scale=1.5)], 'close', 'push', accent='huss',
    instruct='mocking')
e.s("I don't huss. I count.", 'home', [c(H, 0, 6, 'stern', ['kneel'])], 'close', 'punch', accent='count', instruct='quiet, determined')
e.s("One. Two. Three. Every morning at five.", 'home', [c(H, 0, 6, 'stern', ['kneel'])], 'medium', 'handheld', accent='five', hud=300)
e.s("Then the strongman contest came to town.", 'stadium_town', [c('mayor', 0, 0, 'smile', ['arms_up'])], 'wide', 'crane', accent='strongman',
    crowd=dict(n=22, do=['cheer']), sfx=['cheer@0'], barbell=dict(at=[0, 6]))
e.s("One giant weight. Whoever lifts it wins a year of free pizza.", 'stadium_town', [c('mayor', 0, 0, 'stern', ['point'])], 'full', 'push',
    accent='pizza', barbell=dict(at=[0, 6]), signs=[dict(text='WIN: 1 YEAR|FREE PIZZA', at=[6, 12, 7], w=6, h=3, bg='#e8452a', fg='#ffffff')])
e.s("But there was one rule. The contest was in the library.", 'bank', [c('mayor', 0, 6, 'smirk', ['talk'])], 'medium', 'punch', accent='library',
    barbell=dict(at=[0, 4]), signs=[dict(text='LIBRARY|SILENCE PLEASE', at=[0, 18, 8], w=8, h=3, post=False)], sfx=['record_stop@0.2'])
e.s("No talking. No hussing.", 'bank', [c('teacher', 0, 6, 'stern', ['point'])], 'close', 'push', accent='hussing', instruct='strict whisper')
e.s("The mailman grabbed the bar. Nothing.", 'bank', [c('man3', 0, 6, 'shout', ['fight'], scale=2.0)], 'full', 'push', accent='Nothing',
    barbell=dict(at=[0, 4]))
e.s("Without a huss, those muscles were just balloons.", 'bank', [c('man3', 0, 6, 'shock', ['shocked'], scale=2.0)], 'medium', 'punch', accent='balloons',
    sfx=['pop@0.4'])
e.s("Grandma tried. The bully tried. Nothing moved.", 'bank', [c('granny', -4, 6, 'worried', ['fight'], scale=1.6), c('bully', 4, 6, 'worried', ['fight'], scale=1.5)],
    'full', 'handheld', accent='Nothing', barbell=dict(at=[0, 4]))
e.s("Then it was my turn.", 'bank', [c(H, 0, 6, 'stern', ['walk:0,8'])], 'full', 'push', accent='turn', barbell=dict(at=[0, 10]), sfx=['heartbeat@0'])
e.s("Three thousand real push-ups. Not one huss.", 'bank', [c(H, 0, 6, 'stern', ['fight'])], 'close', 'push', accent='real', hud=3000,
    barbell=dict(at=[0, 4], z=1.2))
e.s("I lifted it. In total silence.", 'bank', [c(H, 0, 6, 'stern', ['arms_up'])], 'medium', 'crane', accent='silence', barbell=dict(at=[0, 5.0], z=3.9),
    sfx=['stomp@0.5'])
e.s("The mayor whispered, when did you get so strong?", 'bank', [c('mayor', 0, 6, 'shock', ['talk'])], 'close', 'push', accent='strong',
    instruct='amazed whisper')
e.s("While you were out hussing.", 'bank', [c(H, 0, 6, 'smirk', ['arms_cross'])], 'close', 'punch', accent='hussing', instruct='cool, slow, iconic',
    pause=0.5)
e.s("Now the whole town does real push-ups.", 'town', [c('man1', -5, 0, 'stern', ['kneel']), c('granny', 0, 0, 'stern', ['kneel']),
    c('man3', 5, 0, 'stern', ['kneel'])], 'wide', 'crane', accent='real', confetti=True)
e.s("And I finally said it. Huss.", 'court', [c(H, 0, 4, 'smile', ['arms_up'], scale=1.6)], 'full', 'tilt_up', accent='Huss', instruct=PANT,
    sfx=['boom@0.5'])
e.s("Turns out, it works if you already did the push-ups.", 'court', [c(H, 0, 4, 'smirk', ['arms_cross'], scale=2.4)], 'full', 'low_push',
    accent='push-ups', pause=0.4)
e.s("Comment huss if you're training right now.", 'court', [c(H, 0, 4, 'smile', ['wave'], scale=2.4)], 'medium', accent='huss', pause=0.8,
    instruct='cheerful sign-off')
e.write()
