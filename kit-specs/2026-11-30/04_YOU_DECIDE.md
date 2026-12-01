# 04: YOU DECIDE (rank 4): a choose-your-path POV thriller with a comment vote

- **Look ID:** `decide`.
- **Series:** `series/you_decide/make_series.py`, episodes `Y01`-`Y03` (Part 1 of each). Part 2 is made from the vote.
- **Skill to write:** `shorts-variant-y-you-decide`.

## 1. References
| Ref | Numbers | What it is |
|---|---|---|
| `refs/video/DgHU2o_h-Dx.mp4` saveo.house "You just took $2,000,000 off an airport carousel" | 3.8k likes and **290 comments in its first days** (7.7% comments, the highest ratio in the saves) | 99 s, 17 cuts (5.5 s per shot, but there's motion inside every shot), narrated in the 2nd person at 3.16 words/s. |
| earlier saves: saveo.house "You just stole $10M" (997k), plotshift "You find $20M" (144k) | see `research/SAVED_REELS_STYLES.md`, family E | the same format |

**What the reference does:**
- **Look:** a comic-illustrated hero (a teen in a yellow puffer jacket and headphones) kept identical across 12 or more stills, in teal-and-amber night lighting.
- **Persistent HUD** top-left: `CASH $2,000,000`, plus two meters, **HE KNOWS 0-60%** and **POLICE 0-35%**, which move as the story goes on.
- **Cream-paper infographic cards:** "PROBLEM 1 · THE WEIGHT: $2M in hundreds = 20,000 bills" with a bill grid; a weight gauge "44 lb · airline limit 50 lb"; a luggage-tag card; a "NOTICE OF BAGGAGE INSPECTION" document stamped INSPECTED.
- **Black rule cards:** "RULE 1 · Tonight, you don't go home"; "BUT · Police can take cash they think is **dirty**".
- **Time stamps:** "11:47 PM", "12:14 AM".
- **Ending:** a split "TWO WAYS OUT" panel, **RUN** vs **RETURN**, with plus and minus bullets, then "PART 2 follows what you pick. Comment RUN or RETURN."

## 2. Format rules (from the transcript in `refs/transcripts/DgHU2o_h-Dx.txt`)
1. **Hook (0-9 s):** "You just ___ by accident, and somewhere ___ the person who ___ just ___." The stakes and the threat land in the first sentence.
2. **Problems, numbered:** "Problem 1. Problem 2." Each problem is backed by **one real fact with a number** (the bill weight, the airline limit), shown on an infographic card.
3. **Rules:** "Rule 1: Tonight, you don't go home."
4. **The "you do the right thing" reversal:** a real-world law or twist the viewer didn't know (civil forfeiture). It teaches something true, which earns saves and shares.
5. **The perspective flip:** "Now do the math from his side."
6. **The clock:** the time stamps raise urgency, and the last problem arrives by a phone buzz (the tracker in the lining).
7. **The choice:** two options, each with an upside and **two** downsides; neither is obviously right.
8. **Ask:** "Comment A or B. Part 2 follows what you pick."
9. **Length:** 85-100 s at 3.1-3.2 words/s, with a 0.36 s median pause. The voice is a calm, low, confident male (about 126 Hz) at +5 dB over a dark pulse bed.

## 3. Engine (`kit/decide/`)
- **Hero and stills:**
  - one hero character bible (`02_PALS` §3 step 1, same image-model stack) in a **comic illustration style** (thick lines, cel shading, cinematic night lighting);
  - 12-16 stills per episode made by image edit from the hero refs plus a scene prompt;
  - 1080×1920; leave the top 300 px calm for the HUD.
- **Motion on stills,** cheap and reliable:
  - parallax 2.5D: depth from Depth-Anything v2, a mesh displacement in Blender or a code renderer, then a slow push or orbit;
  - or Wan 2.2 i2v (4-step) for the 3-4 hero moments only (the zipper opening on the cash, the hand dialling 911, the taxi);
  - a subtle handheld drift on everything.
- **Cards and HUD in code** (HyperFrames, lemo-opuscar styles, or Pillow + ffmpeg like `sim_post.py`):
  - the HUD with `cash` plus 2 meters that animate to new values on each beat, and an orange accent;
  - **cream cards** (#EFEBE3 background, dark grey text, orange #F26B1D accent, pin dot, barcode footer), with animated grids, gauges, documents and stamps;
  - **black rule cards;**
  - **time-stamp cards;**
  - the **choice panel** with option reveal, one bullet per beat;
  - captions: 1-3 white words, low centre, current word highlighted.
- **story.json keys:**
  ```json
  {"look":"decide", "hud":{"cash":2000000,"meters":["HE KNOWS","POLICE"]},
   "shots":[{"line":"...", "still":"hero at carousel pulling black duffel, airport night", "move":"push", "hud":{"HE KNOWS":0,"POLICE":0}},
            {"card":{"type":"stat","kicker":"PROBLEM 1 · THE WEIGHT","grid":"bills","title":"$2M in hundreds = 20,000 bills"}, "line":"..."},
            {"card":{"type":"rule","kicker":"RULE 1","text":"Tonight, you don't go home."}},
            {"card":{"type":"time","text":"12:14 AM"}},
            {"choice":{"a":"RUN","a_pros":["..."],"a_cons":["...","..."],"b":"RETURN", ...}}],
   "vote":{"a":"RUN","b":"RETURN"}}
  ```
- **`MAKE_PART2.ps1 -Short Y01 -Pick A`:** copies the hero, HUD state and facts into a `Y01b` story stub, starting from the chosen branch. The writer finishes the script.

## 4. Audio
- **Narrator:** Qwen3 VoiceDesign, "calm low male, late 20s, intimate, slightly ominous, American", cloned for consistency. Lines are whispered on the scariest beats.
- **Bed:** a dark low pulse or trap at about 112 bpm (ACE-Step).
  - It cuts out on every RULE and BUT card for 0.4 s, followed by a deep hit.
  - A riser into the choice panel, then a tick-tock clock under the final ask.
- **SFX:** zipper, cash riffle, a phone buzz, a dial-tone beep, the airport PA ambience, a taxi interior, a heartbeat on the tracker reveal.

## 5. Series to generate (Part 1 of each)
1. **Y01** "You just found a phone that shows tomorrow's news, and it's about you." Choice: READ IT / SMASH IT.
2. **Y02** "You just won $50M, but the ticket is in your dead uncle's coat at his funeral." Choice: TAKE IT / TELL THE FAMILY.
3. **Y03** "You just got hired as the night guard at a closed theme park. Rule 1: never ride the last ride." Choice: RIDE / QUIT.

Each one needs 2 or more real facts with numbers (lottery claim windows and lump-sum tax, phone-tracking facts, and so on). The writer verifies them.

## 6. Acceptance checklist
- [ ] The same hero in every still (the owner's board check). No text or watermarks hallucinated into the stills.
- [ ] HUD meters change on at least 4 beats. At least 2 stat cards with animated graphics, at least 1 rule card, at least 1 time card, and the choice panel.
- [ ] Every still moves (parallax or i2v); nothing is static for longer than 0.8 s.
- [ ] 85-100 s, 3.0-3.3 words/s, voice +5 dB over the bed, the bed drops on rule cards.
- [ ] The vote words appear in the last frame and in `out\<ID>.txt`, and `MAKE_PART2.ps1` produces a valid stub.
