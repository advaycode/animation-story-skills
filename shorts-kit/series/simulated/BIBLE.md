# SIMULATED: series bible (WHAT IF sim kit)

**Why this series:** the TikTok sample of 2026-11-30 (1,032 videos) found that cinematic "What if..." simulations made the biggest single videos:
- @simulator_universe, cruise ship: 27.5M views
- @man_ia_c, electrons for 5 seconds: 19.7M views
- @whatifimpact, giant pop star: 13.2M views
- @simplysimulated: 11.6M views

The full study is in `Content Creation/reports/Viral animated Shorts formats.md`. The raw data is in `research/trend2026/`.

## The format, every episode
1. **Hook (≤8 words):** the question itself. "What if gravity vanished for ten seconds?"
2. **Place the viewer:** second person, somewhere concrete and ordinary. "You're walking down a busy street at noon." Shows a `place` line.
3. **The switch:** a white flash, and the readout appears (countdown, temperature, depth, height, speed...).
4. **Escalate in 6-9 beats.** Each beat is one picture and one true, surprising consequence. Every 3 beats add a turn: "So what happens?", "But", "Then you make the mistake of...".
5. **Peak:** the worst moment. A `stat` card gives one hard number ("53 KM/H | YOUR SPEED WHEN YOU LAND").
6. **The quiet reframe:** one line on what it means.
7. **End card:** the question repeated, then "What should we simulate next? Tell us in the comments." **Commenters pick future episodes.** This is the series engine, and it gives each episode its own outcome (YouTube's July 2026 inauthentic-content rule penalises "same situation, same outcome").

**Length:** min_sec 61.5 (TikTok Creator Rewards). Aim for 62-80 s, about 160-190 words.

**Truth rule:** every consequence must be physically right. Check the numbers before writing. This genre's comment sections fact-check, and being right is the moat against the AI-slop channels.

## Look
- **3D:** calm, clean Blender scenes with matte faceless mannequin people (`kit/sim.py`).
- **Finish:** a muted documentary grade, ONE thin serif italic caption line with a red key word, and a letter-spaced readout top-left (`kit/sim_post.py`).
- **Voice:** Qwen3 "Aiden" as an intimate documentary narrator.
- **Music:** an ambient score with a lift before the peak and a hard drop on the impact.

## Episodes (in order; after part 3, swap in the top comment requests)
| # | Premise | Readout | Sets | Peak number |
|---|---|---|---|---|
| W01 | What if gravity vanished for ten seconds? | GRAVITY RETURNS IN 0:10.000 | street, city, park | landing at about 53 km/h from 11 m |
| W02 | What if the Sun went out right now? | TIME SINCE THE SUN DIED, and the temperature | park, city, space | 8 min 20 s before you notice; −18 °C after a week; the oceans freeze over the surface in about a year |
| W03 | What if you fell into the deepest point of the ocean? | DEPTH m and PRESSURE (atm) | ship_deck, ocean (dark), void | about 1,100 atm at 10,935 m (a car on every fingernail) |
| W04 | What if Earth stopped spinning for one second? | GROUND SPEED km/h | city, park, desert_road | at the equator, everything not bolted down keeps going at about 1,670 km/h |
| W05 | What if every other human vanished? | TIME ALONE (+1 HOUR → +25 YEARS stamps) | city, street, park, room | the lights fail within days; vines on the towers by year 25 |
| W06 | What if a lift fell from the 100th floor? | SPEED km/h and FLOOR | hallway, city | brakes and the air cushion; why jumping at the end doesn't save you |
| W07 | What if the Moon orbited as close as the ISS? | MOON DISTANCE km | ocean, city, space | tides a kilometre high, then the Moon tears apart (Roche limit) |
| W08 | What if every phone died for 24 hours? | HOURS OFFLINE | room, street, city | cards, maps, 911 and logistics; the first day is calmer than you think |
| W09 | What if it never stopped raining? | RAINFALL mm | street, city, park (storm) | the sewers fail at about 50 mm/h |
| W10 | Comment finale: the most-requested premise | depends | depends | the viewer whose comment won is named on screen |

Recurring signature: the same navy-jacket "you" in every episode, the same readout style, the same end card, and a series label (SIMULATED 1/10) top-right.

## Companion series for the EXISTING blocky kit (the data says this is the stronger format)
"In this town..." world-rule stories: **1.3M median views across 26 recent videos (54% over 1M)**, 60-160 s.
- Examples: @synelite1 "everyone is playing GTA 6 except me" (12.8M), @jexario "your neck gets LONGER every time you say NO" (9.9M), @herrorbit "everything ALMOST happens" (7.8M).
- **Grammar:**
  - one absurd rule for the whole town;
  - a first-person kid narrator;
  - bright daylight blocky people;
  - in-world scoreboards and counters (the HUD);
  - the rule escalates, then a twist ending that bends the rule.
- **Ideas:**
  - "In this town, every lie makes you one centimetre shorter."
  - "In this town, your bank balance floats above your head."
  - "In this town, you can only say 100 words a day."
  - "In this town, the oldest person is in charge."
  - "In this town, everyone swaps bodies at midnight."

This needs no new kit (K01/stage.py look). Write the stories with `shorts-hooks-and-story` and the HUD counter.
