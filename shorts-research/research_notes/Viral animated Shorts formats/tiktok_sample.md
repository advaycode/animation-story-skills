# TikTok sample: 1,032 videos from 11 story/animation tags (pulled 2026-11-30)

**Method.** I scraped the public TikTok tag pages without logging in: animatedstory, whatwouldyoudo, animatedseries, whatif, 3danimation, historyanimation, robloxstory, fruitstory, stickmananimation, choosewisely, povanimation. Then I read each video's metadata with yt-dlp: views, likes, length, date.
- 730 of the 1,032 videos were posted on or after 2026-09-01.
- I looked at 8-frame contact sheets for the top 22 accounts.
- The raw data is in `research/trend2026/` (`tiktok_meta.jsonl`, `analysis.txt`, `board1.jpg`, `board2.jpg`).
- Limit: the tag pages show TikTok's "top" selection, so the sample leans toward winners. Medians are a comparison between tags, not typical performance.

## Median views by tag (all dates)
| tag | n | median | p90 | share over 1M | median length |
|---|---|---|---|---|---|
| animatedstory | 42 | 398,550 | 2.2M | 26% | 119 s |
| 3danimation | 103 | 311,100 | 4.1M | 23% | 20 s |
| whatif | 108 | 272,800 | 5.4M | 26% | 74 s |
| povanimation | 103 | 211,800 | 3.5M | 21% | 61 s |
| animatedseries | 105 | 209,900 | 2.6M | 18% | 58 s |
| stickmananimation | 109 | 171,000 | 4.3M | 19% | 34 s |
| whatwouldyoudo | 107 | 118,900 | 3.6M | 28% | 69 s |
| robloxstory | 108 | 116,850 | 3.1M | 22% | 104 s |
| historyanimation | 113 | 90,400 | 2.1M | 19% | 90 s |
| choosewisely | 106 | 4,732 | 0.7M | 8% | 44 s |
| fruitstory | 28 | 735 | 0.2M | 4% | 82 s |

AI fruit stories are dead: median 735 views. The Fruit Love Island wave is over.

## Length (videos since Sep 1, median views)
| length | n | median views |
|---|---|---|
| under 30 s | 168 | 94K |
| 30-59 s | 92 | 167K |
| 60-90 s | 188 | 165K |
| 91-180 s | 187 | 242K |
| over 180 s | 95 | 289K |

Longer story videos are not penalised. Story videos of 60 s or more (which qualify for Creator Rewards) do as well as or better than short ones.

## Cluster 1: "WHAT IF" cinematic simulation (the biggest numbers)
- @simulator_universe, "What If You Fell Of A Cruise Ship": **27.5M views / 1.9M likes**, 71 s, posted 2026-11-06.
- @man_ia_c, "What if electrons disappeared for 5 seconds? You're in Central Park...": **19.7M**, 80 s, 2026-10-06. The oxygen version got 14.5M.
- @whatifimpact, "What if a giant pop star shrank with every beat?": **13.2M**, 80 s, 2026-11-10. Same character in two more videos: 7.2M ("walked out of the sea").
- @simplysimulated, "what if all men disappeared?": **11.6M**, 76 s.
- @oytunjfqayi, "What If Everyone on Earth Slept for 1000 Years": 11.2M, 201 s.
- Also @what_if_space (5.9M, 4.0M), @ifinity3d ("car never stopped accelerating, speed doubles every...", 4.3M), @curiousbrainbits (7.2M).

**Grammar seen in the frames:**
- Second person, placed somewhere concrete ("You're in Central Park, noon").
- One premise escalated step by step, with a **persistent instrument readout** in small caps and thin serif type: HEART RATE 135→186 BPM, ELECTRONS RETURN IN 0:04.377, HER HEIGHT 76 ft → 3.2 in, a time-jump stamp (+10 SEC, +1 MIN, +1 DAY, +1 WEEK, +1 YEAR, +25 YEARS), or a big stat card ("72.5% of the world's lawmakers were men").
- One elegant serif italic caption line, with one red key word.
- Clean, calm 3D: simple city blocks, grey-white mannequin-like people, ocean, wireframe shots.
- Ends on a black title card restating "What if X?" plus "What WTF idea should we try next? TELL US IN THE COMMENTS". That ending is the engagement and series engine.
- Length 70-80 s. Muted palette. Mostly ambient score.

## Cluster 2: "IN THIS TOWN..." blocky Roblox-style world-rule stories
- @synelite1, "In this town everyone is playing GTA 6 except me": **12.8M**, 66 s, 2026-11-20. Also "Every night our parents send us outside" (4.9M). Recurring hero "HUSS".
- @jexario, "In this town, your neck gets LONGER every time you say NO": **9.9M**, 118 s, 2026-11-23.
- @herrorbit, "In this town, everything ALMOST happens": **7.8M**, 125 s, 2026-11-21. Includes scoreboards and "CLASS PRESIDENT LILY 49 / MAX 50".
- Also @goopie.yt (4.3M haystack/golden needle), @liamzbloxx (4.0M "A Giant Wave Chooses Your Power"), @zaylento.yt (3.6M "monster can only move when it touches water"), @whatifstoriess_ (3.4M "everyone has a guardian angel"), @aymshorts (5.5M), @aseefa.bhutto553 (4.6M horror).

**Grammar:**
- One absurd rule for a whole town, stated in the title.
- First-person kid narrator ("me").
- Bright daylight Roblox R6 characters with cartoon faces.
- One big bold white word-caption at a time.
- In-world scoreboards and counters.
- The rule is escalated, then a twist ending.
- 60-160 s.
- **This is exactly the look of our approved blocky kit (K01/D-series).**

## Cluster 3: stickman parts and dilemma horror
- @alexi.yt1, "FOLLOW FOR PART 2": **33.9M**, 38 s, 2026-11-03. A 2D round-head stick character composited into detailed 3D/photoreal sets (canyon railway, train station). Copied by @dida_sida (5.4M).
- @inkwell.dilemmas, "Would you trust the phone... or the door? Night 2 is out": **9.8M**, 83 s.
  - Dark room, a clock HUD (3:07 AM), RULE #2 cards, a phone-message insert.
  - Ends with a **"PHONE OR DOOR?" two-button choice**. Each night is an episode.
- @trz_ftb_, "Lockdown" in 6 parts: an 8.3M compilation, with part videos at 4-5M. @trapy209cauteloso ("The Warden's car... or the woods?", 3.6M).
- @mr.survival4, "7 Days To build a bunker": 8.8M, 573 s (a day counter).

## Others
- @paperwaranimation, "Farm birds vs spicy chili": 33M. A cute 3D animal battle.
- @glopsicle, "The nonchalant friend": 11.6M. A recurring 2D comedy duo.
- @hustlersnthehoodtv: 9.1M. An episodic drama with recurring characters (Reggie and Shawna), driven by fan requests.
- Choose-wisely image templates: median 4.7K. Weak.

## Keyword medians (since Sep 1)
| keyword in title | n | median views |
|---|---|---|
| "what if" | 69 | 347K |
| "pov" | 48 | 258K |
| "school" | 16 | 299K |
| "mom" | 13 | 1.1M |
| "dad" | 10 | 668K |
| "part" | 100 | 91K |
| "would you" | 47 | 91K |
| "choose" | 43 | 8K |

"Part N" on its own is not a lift. The premise does the work, and parts are a retention add-on.
