# Audio research: voice, music and pacing in top Doomsday/Marvel Shorts (2026-11-29)

**What was measured.** I ran the same script (`research/hooks/audio_breakdown.py`) on all three groups:

- **Instagram:** 19 narrated reels from the hook study (12k–2.1M likes).
- **TikTok:** 16 talking or narrated explainers out of the 45 most-liked videos under #avengersdoomsday and #mcutheory (13k–292k likes). The other 29 were trailer edits set to songs.
- **Ours:** V01 and V08 (they share a sound track) and v1's A01.

Every word is timed with faster-whisper, so pace, pauses and the level between words can be measured without separating the voice from the music. Raw numbers are in `hooks/audio/instagram.json`, `tiktok/audio_tiktok.json` and `hooks/audio/ours.json`.

## The numbers

| | Instagram (median) | TikTok (median) | **Ours, V01/V08** |
|---|---|---|---|
| Words per second | **3.3** (2.6–4.1) | **3.7** (2.4–4.3) | **2.4** |
| Words in the first 3 s | 11 | 11 | 10 |
| Share of the film with someone talking | 77% | 90% | 71% |
| Pause between words (median) | 0.38 s | 0.34 s | **0.60 s** |
| Longest pause | 0.8 s | 0.6 s | **1.5 s** |
| How far the sound drops between words (quietest 10% vs typical) | **−10 dB** (best: −15 to −23) | **−10 dB** | **−5 dB** |
| Voice pitch | 146 Hz (conversational) | 207 Hz (many women and young men) | **110 Hz** (deep, older British voice: bm_george at 0.97) |
| Voice loudness swing (expressiveness) | 13.4 dB | 15.2 dB | **10.2 dB** (flat) |
| Loudness (LUFS) | −14.2 | −21 (phone mic; TikTok normalizes on playback) | −15.5 |

**Our music, measured on its own** (from `job/score.py`, the V01 stems):
- Before ducking, the synthesized score is **1.9 dB louder than the voice**, and it plays under **97%** of the film.
- It ducks 12 dB only while a word is sounding, so it comes straight back between words and lines.
- That is why, between words, our sound drops only 5 dB, against the 10 dB or more the top reels have.

## What that means

1. **The music is too loud, and it plays almost all the time.**
   - In the top reels the music is a bed you feel more than hear.
   - Between words it sits about 10 dB down, and the best ones (vivicosmic, jenkz.p style) are 15–23 dB down.
   - Ours stays almost as loud as the voice.
2. **We talk 30% slower than the top reels, with longer gaps.**
   - Both platforms run at 3.3–3.7 words a second with 0.35 s pauses and almost never a pause over 1 s.
   - Ours runs at 2.4 words a second with 0.6 s pauses and 1.5 s holes. The cause is how lines are placed:
     - Each line starts at its shot's cut and then waits for the next cut.
     - Shots only ever grow to fit the line, never shrink.
3. **The voice is too deep, slow and flat for this audience.**
   - The narrated reels are mid-pitched and conversational (Instagram 146 Hz, TikTok 207 Hz), with a lot of loud/soft movement for emphasis.
   - bm_george at 0.97 is a 110 Hz "documentary" read.
4. **TikTok differs from Instagram in one way:** the explainers are mostly a person talking straight to the phone, often with no music at all. Speech fills 90% of the film and there are 8 pauses a minute, against 23 a minute on Instagram.

## Rules (added to the `shorts-hooks-and-story` skill)

| | Rule | Target |
|---|---|---|
| A1 | Voice always on top | Music bed **−20 dB under the voice** while talking, **−14 dB** in short gaps. It only rises in a real beat (a card, a reveal) of 0.8 s or more. |
| A2 | Less music | The bed plays under at most 60% of the film. Hit, drop and swell only at 2–4 marked moments. Drums and choir never under words. |
| A3 | Pace | **3.2–3.6 words a second** (Kokoro speed about 1.15–1.25 for most voices). |
| A4 | Gaps | Next line starts **0.25–0.4 s** after the last one ends. No gap over 0.8 s except a deliberate beat before a reveal. Cuts follow the voice, not the other way round. |
| A5 | Voice | Mid-pitch, conversational, energetic: af_heart, af_bella, am_michael or am_puck. Keep bm_george for Doom's own lines. |
| A6 | Emphasis | One stressed word a line: a short pause before the payoff word, plus captions highlighting it. |
| A7 | Loudness | Final mix −14 LUFS, true peak −1 dB (as now). Check that the quietest 10% of 100 ms frames sits 10 dB or more below the median. |

## How to re-check a Short

```
python research/hooks/audio_breakdown.py <film.mp4> --json x.json
python research/hooks/audio_summary.py x.json
python research/hooks/bed_floor.py x x.json
```
