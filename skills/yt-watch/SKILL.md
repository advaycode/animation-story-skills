---
name: yt-watch
description: Watch and learn from a video - a YouTube video, an Instagram reel, a TikTok, a Short, or a local video file. Downloads the transcript (YouTube captions, Whisper fallback) and on-screen frames laid out on contact sheets, so Claude both hears AND sees the video, then writes a learning note into the Obsidian vault. Short upright videos (reels, TikToks, Shorts) are cut into their shots, with every cut timed and each spoken line filed under its shot, and any moment can be pulled out frame by frame. Use whenever the user sends a YouTube/youtu.be/Shorts/instagram.com/tiktok.com link or a video file and wants it watched, learned, studied, summarized, turned into steps/code/notes, or asked about ("watch this", "learn this", "learn how they make these", "what does he do at 4:30", "how do they build X in this video"), including reels sent as references for his own clay stories. NOT for searching YouTube (use yt-research) or NotebookLM decks (use notebooklm).
---

# yt-watch

Claude can't stream video, so this skill turns one into what Claude *can* consume: a timestamped transcript interleaved with keyframes that show what was on screen when it was said.

**Script:** `~/.claude/skills/yt-watch/scripts/yt_watch.py`
**Cache:** `~/.cache/yt-watch/<video_id>/` (video, frames, sheets — reused on reruns)
**Learned notes:** `<vault>/Learned/YouTube/` + `_Index.md`

## 1. Run it

```bash
python ~/.claude/skills/yt-watch/scripts/yt_watch.py "URL"
```

| Flag | Use |
|------|-----|
| `--start 12:00 --end 20:00` | user only cares about a section, or the video is >1 h and the question is narrow |
| `--max-frames 150` | visually dense video (code, slides, CAD, UI walkthrough) — default scales 30–150 with length |
| `--threshold 0.03` | subtle changes matter (typing code, small UI edits); raise to 0.07 for jittery handheld footage |
| `--res 1080` | tiny on-screen text (IDE, terminal, spreadsheets) |
| `--whisper force` | captions are garbage/wrong language; `off` to skip audio entirely |
| `--no-video` | podcast / talking head where visuals carry nothing |
| `--force` | wipe the cache for this video and redo |

A local file path works in place of a URL (transcribed with Whisper). Runtime: ~40 s for a 20-min video with captions; Whisper on CPU is ~3x faster than real time, so warn the user before a long uncaptioned video. The script prints a JSON summary (paths to `watch.md` and every sheet).

## Reels, TikToks and Shorts (reel mode)

An Instagram, TikTok or Shorts link, or an upright file up to 3 minutes, switches to reel mode by
itself (`--reel on|off` to force it). One frame a second misses the cuts in a 30-90 s reel, so here
the video is split at its cuts first:

- `watch.md` gets a **Rhythm** block (shots, median shot length, first cut, first word, words per
  second, loudness) and a **shot table**: in, out, length, how the shot is entered, motion, its frames,
  and the words spoken inside it. Views, likes, comments and the sound's name are recorded when the
  site gives them.
- Frames are the first and last picture of every shot (`in`, `out`) plus pictures inside long shots,
  8 to a sheet. `shots.json` holds the table as data.
- Rows marked `?` (a weak spike) or `join` (dissolve, fade, look-alike generated clips) are guesses.
  Confirm them on the frames and correct the counts in your note. Exact on hard-cut edits; finds
  about two thirds of the joins on dissolve-heavy generated edits.
- **The sound is studied too, every time** (`scripts/reel_audio.py`, run by reel mode itself): `audio.md`
  (tempo, key, sections, the biggest rise and fall, silences, cuts against the beat, strongest hits),
  `audio.png` (the sound as a picture: hits are upright streaks, held notes are level lines, cuts in
  red, changes in the sound in cyan) and `audio_hits.jpg` (the frame at every strong hit and every
  change). Read all three. Say what the track is (its name is on the post: open the page and find the
  audio link), what the sound does at the payoff, and what would be lost with the sound off. A
  loudness number is not a study of the music: the author rejected work on 2026-11-28 for exactly that.
  Add `--events 8.0:rock_breaks` when running `reel_audio.py` by hand to draw the story's moments on it.
- **Frame by frame** for one moment (a cut, a caption popping in, a gesture): add
  `--strip 4.2-5.4` (seconds) and Read the picture it prints; up to 32 consecutive frames.
- `--res` limits the short side (default 720). `--max-frames` defaults to 96.

**Where the note goes:** if the reel is a reference for the author's own story videos (the default when he
sends story, claymation or "AI story" reels, or says "learn how to make these"), do NOT write a
Learned/YouTube note. Follow `<clay-stories>/research/reels/README.md`: one
breakdown per reel there, then update `PATTERNS.md` and `_Index.md`. Any other reel gets the normal
note in step 3 below. Story reels he shares from his phone to the contact "Reel Study" queue in
`research/reels/inbox.md`; section 0 of that README says how to collect and work through them.

Instagram can ask for a login or rate-limit: never use his browser cookies; ask him to save or
screen-record the reel and send the file. Instagram does not report a length or a view count.

## 2. Watch it — do all of this, don't skim

1. **Read `watch.md` in full** (chunk with offset/limit if long). It has metadata, chapters, description, and the timeline: `**[mm:ss]** transcript…` paragraphs interleaved with `> [F#n] mm:ss · sheet s tile k · frames/f_XXXXX.jpg` markers.
2. **Read every contact sheet** in `sheets/` — issue the Reads in parallel. Each tile is labelled `#n mm:ss`, matching `F#n` in the timeline.
3. **Zoom in**: Read the full-res `frames/f_XXXXX.jpg` for any tile with code, equations, terminal output, settings, diagrams or slide text you need verbatim. Never reconstruct code/commands from a contact-sheet thumbnail.
4. **Fill gaps**: if the transcript references something on screen that no keyframe caught ("click here", "as you can see"), grab that exact moment:
   `ffmpeg -v error -ss 4:31 -i ~/.cache/yt-watch/<id>/video.* -frames:v 1 ~/.cache/yt-watch/<id>/frames/extra_0431.jpg` then Read it.
5. Cross-reference speech and visuals. The useful knowledge is often visual-only (a value typed into a field, a wiring diagram, a CAD constraint) or speech-only (the *why*). Capture both.

## 3. Learn it — write the note

Write `<vault>/Learned/YouTube/YYYY-MM-DD <Short Title>.md` (date = today; strip `\/:*?"<>|` from the title):

```markdown
---
source: <url>
channel: <channel>
duration: <h:mm:ss>
watched: <YYYY-MM-DD>
tags: [youtube, <topic tags>]
---
# <Title>

**TL;DR** — 2–3 sentences: what this teaches and whether it's worth the author's time.

## Key ideas
- Concept explained in my own words, with [mm:ss] timestamps

## How-to / procedure        (only if the video teaches one)
1. Step — exact commands/code/settings as read from full-res frames, in code blocks

## Seen, not said
- Things only visible on screen (diagrams, values, UI paths, code not read aloud)

## Claims to verify
- Numbers, benchmarks, "best practice" assertions that are the creator's opinion or may be outdated

## Applies to
- Concrete links to the author's projects/hubs (see `Obsidian/Claude/Memory/_Home.md`), or "nothing direct"

## Timestamps
- mm:ss — what happens
```

Rules: paraphrase — short quotes only, never paste the transcript into the vault (it stays in the cache). Be honest about coverage: keyframes are sampled, so say so if a section was fast-moving or the captions were auto-generated/garbled.

Then append one line to `Learned/YouTube/_Index.md`: `- [[YYYY-MM-DD Short Title]] — channel · topic · one-line takeaway`.

If the video teaches a technique the author will reuse in an active project (FTC, CAD, GNN-PCNA, etc.), also update the matching project memory or the Memory-hub note with a one-line pointer to the note.

## 4. Reply

Terse. Answer the user's actual question first (with timestamps); otherwise give the 3–5 most useful takeaways and the note path. Don't recite the note back.

## Later questions about a watched video

Check `_Index.md` first. If the cache folder still exists, re-Read `watch.md` / specific frames instead of re-running; rerunning is cheap anyway (downloads are cached).

## Gotchas

- **TikTok "Unexpected response from webpage request"** → same fix as the next line (an out-of-date yt-dlp; 2026.11.23 fixed it on 2026-11-27).
- **HTTP 403 on download** → `pip install -U "yt-dlp[default]"`. YouTube changes often; the `[default]` extra brings `yt-dlp-ejs`, and the script enables node/bun as the JS challenge runtime (yt-dlp only enables deno by default).
- **Captions fail / PO-token errors** → script falls back to Whisper automatically (`faster-whisper small`, cached in `~/.cache/whisper`; set `YT_WATCH_WHISPER=medium` for accuracy).
- **Age-restricted / members-only / private** videos need cookies, which this doesn't handle. Ask the user to download the file and pass the path.
- **Live streams** aren't supported, only finished VODs.
- Videos take ~1 MB/min at 720p in the cache; delete `~/.cache/yt-watch/<id>/video.*` if disk matters (frames + notes survive).
