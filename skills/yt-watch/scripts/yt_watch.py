#!/usr/bin/env python3
"""yt_watch: turn a YouTube video (or local video file) into something Claude can watch.

Produces, in one cache folder per video:
  watch.md          metadata + chapters + timestamped transcript interleaved with frame markers
  transcript.txt    plain timestamped transcript
  frames/           deduplicated keyframes (scene changes + max-gap coverage), named by timestamp
  sheets/           contact sheets (grids of labelled keyframes) for skimming the visuals cheaply
  frames.json       frame index: time, file, sheet, tile

Usage:
  python yt_watch.py URL_OR_FILE [--start 5:00] [--end 20:00] [--max-frames 120]
                     [--res 720] [--whisper auto|force|off] [--lang en] [--force]

Reel mode (automatic for Instagram / TikTok / Shorts links and short upright files; --reel on|off):
  the video is cut into its shots instead of being sampled once a second. Adds
  shots.json         every shot: in, out, length, motion, the words spoken inside it
  and watch.md gains a rhythm summary and a shot table. Frames are the first and last picture of
  every shot plus pictures inside long shots. For one moment picture by picture:
  python yt_watch.py URL_OR_FILE --strip 4.2-5.4      -> strips/strip_*.jpg
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

CACHE_ROOT = Path(os.environ.get("YT_WATCH_CACHE", Path.home() / ".cache" / "yt-watch"))
THUMB = (64, 36)          # tiny grayscale thumbnail used for novelty scoring
TILE_W = 512              # contact sheet tile width (3 cols -> 1536 px, Claude's sweet spot)
SHEET_COLS, SHEET_ROWS = 3, 3
# YouTube's JS challenges need a runtime; yt-dlp only enables deno by default, this box has node/bun.
YDL_BASE = {"quiet": True, "no_warnings": True, "noplaylist": True, "noprogress": True,
            "js_runtimes": {r: {} for r in ("deno", "node", "bun") if shutil.which(r)}}


def log(msg: str) -> None:
    print(f"[yt-watch] {msg}", file=sys.stderr, flush=True)


def ts(sec: float) -> str:
    sec = max(0, int(sec))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def parse_time(s: str | None) -> float | None:
    if not s:
        return None
    parts = [float(p) for p in s.split(":")]
    return sum(p * 60 ** i for i, p in enumerate(reversed(parts)))


# --------------------------------------------------------------------------- metadata

def fetch_info(url: str) -> dict:
    import yt_dlp
    with yt_dlp.YoutubeDL(YDL_BASE) as ydl:
        return ydl.sanitize_info(ydl.extract_info(url, download=False))


def local_info(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True)
    dur = float(json.loads(out.stdout)["format"]["duration"])
    return {"id": re.sub(r"[^\w-]", "_", path.stem)[:60], "title": path.stem, "duration": dur,
            "webpage_url": str(path), "uploader": "(local file)"}


# --------------------------------------------------------------------------- transcript

def pick_caption_track(info: dict, lang: str) -> tuple[str, str] | None:
    """Return (kind, json3_url). Manual subs beat auto captions; original language beats translations."""
    def json3(tracks):
        for t in tracks or []:
            if t.get("ext") == "json3":
                return t.get("url")
        return None

    manual = info.get("subtitles") or {}
    auto = info.get("automatic_captions") or {}
    for key in [lang, *[k for k in manual if k.startswith(lang + "-")]]:
        if key in manual and (u := json3(manual[key])):
            return "manual", u
    for key in [f"{lang}-orig", lang]:
        if key in auto and (u := json3(auto[key])):
            return "auto", u
    # Non-English video: take its original-language auto track rather than nothing.
    for key in auto:
        if key.endswith("-orig") and (u := json3(auto[key])):
            return f"auto ({key})", u
    return None


def download_captions(info: dict, lang: str) -> tuple[list[dict], str] | None:
    track = pick_caption_track(info, lang)
    if not track:
        return None
    kind, url = track
    import yt_dlp
    try:
        with yt_dlp.YoutubeDL(YDL_BASE) as ydl:
            data = json.loads(ydl.urlopen(url).read().decode("utf-8"))
    except Exception as e:  # PO-token walls, 429s, etc. -> caller falls back to Whisper
        log(f"caption download failed ({e}); will try Whisper")
        return None
    segs = []
    for ev in data.get("events", []):
        text = "".join(s.get("utf8", "") for s in ev.get("segs") or []).replace("\n", " ").strip()
        if not text:
            continue
        start = ev.get("tStartMs", 0) / 1000
        segs.append({"start": start, "end": start + ev.get("dDurationMs", 0) / 1000, "text": text})
    return (segs, f"YouTube captions ({kind})") if segs else None


def whisper_transcribe(media: Path, words: bool = False) -> tuple[list[dict], str]:
    """words=True also times every single word, which reel mode needs to set lines against cuts."""
    from faster_whisper import WhisperModel
    model_name = os.environ.get("YT_WATCH_WHISPER", "small")
    log(f"transcribing with faster-whisper '{model_name}' on CPU (slow: roughly real-time / 3)...")
    model = WhisperModel(model_name, device="cpu", compute_type="int8",
                         download_root=str(Path.home() / ".cache" / "whisper"))
    segments, meta = model.transcribe(str(media), vad_filter=True, beam_size=1, word_timestamps=words)
    out = []
    for s in segments:
        seg = {"start": s.start, "end": s.end, "text": s.text.strip()}
        if words and s.words:
            seg["words"] = [{"t": w.start, "end": w.end, "w": w.word.strip()} for w in s.words]
        out.append(seg)
    return out, f"faster-whisper {model_name} (detected language: {meta.language})"


# --------------------------------------------------------------------------- downloads

def ytdlp_download(url: str, fmt: str, dest_stem: Path) -> Path:
    import yt_dlp
    opts = {**YDL_BASE, "format": fmt, "outtmpl": str(dest_stem) + ".%(ext)s"}
    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])
    hits = [p for p in dest_stem.parent.glob(dest_stem.name + ".*") if p.suffix not in (".part", ".ytdl")]
    if not hits:
        raise RuntimeError(f"yt-dlp produced no file for format {fmt!r}")
    return hits[0]


def cached(dest_stem: Path) -> Path | None:
    hits = [p for p in dest_stem.parent.glob(dest_stem.name + ".*") if p.suffix not in (".part", ".ytdl")]
    return hits[0] if hits else None


# --------------------------------------------------------------------------- frames

def thumb(frame: np.ndarray) -> np.ndarray:
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    g = cv2.resize(g, THUMB, interpolation=cv2.INTER_AREA)
    return cv2.GaussianBlur(g, (3, 3), 0).astype(np.float32) / 255.0


def novelty(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.mean(np.abs(a - b)))


def probe_size(video: Path) -> tuple[int, int]:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
         "-of", "json", str(video)], capture_output=True, text=True, check=True)
    st = json.loads(out.stdout)["streams"][0]
    return int(st["width"]), int(st["height"])


def extract_frames(video: Path, frames_dir: Path, start: float, end: float, max_frames: int,
                   threshold: float, max_gap: float, min_gap: float) -> list[dict]:
    """Stream frames out of ffmpeg at a low sample rate, keep the visually novel ones, then prune
    the least novel until at most max_frames remain."""
    span = end - start
    sample_fps = 1.0 if span <= 3600 else 0.5
    w, h = probe_size(video)
    if w > 1280:
        w, h = 1280, int(round(h * 1280 / w / 2) * 2)
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.2f}", "-i", str(video), "-t", f"{span:.2f}",
           "-vf", f"fps={sample_fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    frame_bytes = w * h * 3
    kept: list[dict] = []
    last_thumb, prev_thumb, last_t, i, waiting = None, None, -1e9, 0, 0
    while True:
        buf = proc.stdout.read(frame_bytes)
        if len(buf) < frame_bytes:
            break
        t = start + i / sample_fps
        i += 1
        frame = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
        th = thumb(frame)
        nov = 1.0 if last_thumb is None else novelty(th, last_thumb)
        motion = 1.0 if prev_thumb is None else novelty(th, prev_thumb)
        prev_thumb = th
        gap = t - last_t
        if waiting or (nov >= threshold and gap >= min_gap) or gap >= max_gap:
            # Mid-fade/mid-scroll frames are unreadable: wait (up to 3 samples) for the screen to settle.
            if motion < threshold / 3 or waiting >= 3 or last_thumb is None:
                waiting = 0
                if nov >= threshold or gap >= max_gap:  # a transient flash that reverted is skipped
                    path = frames_dir / f"f_{int(t):05d}.jpg"
                    cv2.imwrite(str(path), frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
                    kept.append({"t": t, "path": path, "thumb": th, "novelty": nov})
                    last_thumb, last_t = th, t
            else:
                waiting += 1
        if i % 300 == 0:
            log(f"  scanned {ts(t - start)} / {ts(span)}  ({len(kept)} candidate frames)")
    proc.wait()

    # Prune: repeatedly drop the frame that adds the least over its predecessor.
    while len(kept) > max_frames:
        scores = [novelty(kept[k]["thumb"], kept[k - 1]["thumb"]) for k in range(1, len(kept))]
        drop = 1 + int(np.argmin(scores))
        kept[drop]["path"].unlink(missing_ok=True)
        kept.pop(drop)
    for k in kept:
        k.pop("thumb")
    return kept


def build_sheets(frames: list[dict], sheets_dir: Path, SHEET_COLS: int = SHEET_COLS,
                 SHEET_ROWS: int = SHEET_ROWS, TILE_W: int = TILE_W) -> None:
    per = SHEET_COLS * SHEET_ROWS
    for s in range(math.ceil(len(frames) / per)):
        chunk = frames[s * per:(s + 1) * per]
        tiles = []
        for n, f in enumerate(chunk):
            img = cv2.imread(str(f["path"]))
            th = int(img.shape[0] * TILE_W / img.shape[1])
            img = cv2.resize(img, (TILE_W, th), interpolation=cv2.INTER_AREA)
            label = f.get("label") or f"#{s * per + n + 1}  {ts(f['t'])}"
            cv2.rectangle(img, (0, 0), (len(label) * 13 + 12, 30), (0, 0, 0), -1)
            cv2.putText(img, label, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2, cv2.LINE_AA)
            tiles.append(img)
            f["sheet"], f["tile"] = s + 1, n + 1
        tile_h = max(t.shape[0] for t in tiles)
        blank = np.full((tile_h, TILE_W, 3), 40, np.uint8)
        tiles = [cv2.copyMakeBorder(t, 0, tile_h - t.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(40, 40, 40))
                 for t in tiles]
        tiles += [blank] * (per - len(tiles))
        rows = [np.hstack(tiles[r * SHEET_COLS:(r + 1) * SHEET_COLS]) for r in range(SHEET_ROWS)]
        rows = [r for k, r in enumerate(rows) if k * SHEET_COLS < len(chunk)]
        cv2.imwrite(str(sheets_dir / f"sheet_{s + 1:02d}.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 85])


# --------------------------------------------------------------------------- report

def paragraphs(segs: list[dict], target: float = 45.0) -> list[dict]:
    out, cur = [], None
    for s in segs:
        if cur is None or s["start"] - cur["start"] >= target:
            cur = {"start": s["start"], "parts": []}
            out.append(cur)
        cur["parts"].append(s["text"])
    for p in out:
        p["text"] = re.sub(r"\s+", " ", " ".join(p.pop("parts"))).strip()
    return out


def write_report(out: Path, info: dict, segs: list[dict], tsource: str, frames: list[dict],
                 start: float, end: float) -> Path:
    chapters = [c for c in info.get("chapters") or [] if c["end_time"] > start and c["start_time"] < end]
    lines = [f"# {info.get('title', '(untitled)')}", "",
             f"- **Channel:** {info.get('uploader') or info.get('channel', '?')}",
             f"- **URL:** {info.get('webpage_url')}",
             f"- **Duration:** {ts(info.get('duration') or 0)}"
             + (f"  (watched {ts(start)}–{ts(end)})" if start > 0 or end < (info.get('duration') or end) else ""),
             f"- **Uploaded:** {info.get('upload_date', '?')}   **Views:** {info.get('view_count', '?')}",
             f"- **Transcript source:** {tsource}",
             f"- **Frames:** {len(frames)} keyframes on {math.ceil(len(frames) / (SHEET_COLS * SHEET_ROWS))}"
             f" contact sheets (`sheets/`), full-res in `frames/`", ""]
    if chapters:
        lines += ["## Chapters", ""] + [f"- {ts(c['start_time'])} {c['title']}" for c in chapters] + [""]
    desc = (info.get("description") or "").strip()
    if desc:
        lines += ["## Description", "", desc[:2000] + ("…" if len(desc) > 2000 else ""), ""]

    lines += ["## Timeline", "",
              "_Transcript paragraphs (~45 s) interleaved with keyframes. `[F#n]` = frame n "
              "(sheet s, tile k) -> open the full-res file when on-screen text/code matters._", ""]
    events = [("p", p["start"], p) for p in paragraphs(segs)]
    events += [("f", f["t"], f) for f in frames]
    events += [("c", c["start_time"], c) for c in chapters]
    events.sort(key=lambda e: (e[1], {"c": 0, "f": 1, "p": 2}[e[0]]))
    for kind, t, e in events:
        if kind == "c":
            lines += ["", f"### {ts(t)} — {e['title']}", ""]
        elif kind == "f":
            n = frames.index(e) + 1
            lines.append(f"> [F#{n}] {ts(t)} · sheet {e['sheet']} tile {e['tile']} · `{e['path'].relative_to(out).as_posix()}`")
        else:
            lines += ["", f"**[{ts(t)}]** {e['text']}", ""]
    if not segs:
        lines += ["", "_(no transcript available — rely on the frames)_"]
    report = out / "watch.md"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report


# --------------------------------------------------------------------------- reel mode
# A 30-90 s reel is cut every 1-10 s, so one frame a second (the mode above) misses shots and cannot say
# how long each one is. Here the video is split at its cuts first; frames and words are then filed per shot.

REEL_HOSTS = re.compile(r"(tiktok\.com|instagram\.com|youtube\.com/shorts/|facebook\.com/reel|fb\.watch)", re.I)
REEL_MAX_S = 180.0


def ts1(sec: float) -> str:
    """mm:ss.t: reels are cut faster than whole seconds can show."""
    sec = max(0.0, sec)
    return f"{int(sec // 60):02d}:{sec % 60:04.1f}"


def probe_video(video: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_type,width,height,avg_frame_rate", "-of", "json", str(video)],
        capture_output=True, text=True, check=True)
    data = json.loads(out.stdout)
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), {})
    num, _, den = (v.get("avg_frame_rate") or "30/1").partition("/")
    fps = float(num) / float(den) if den and float(den) else 0.0
    return {"duration": float(data.get("format", {}).get("duration") or 0),
            "width": int(v.get("width") or 0), "height": int(v.get("height") or 0), "fps": fps or 30.0,
            "has_audio": any(s.get("codec_type") == "audio" for s in streams)}


def wants_reel(a, info: dict, local: Path | None) -> bool:
    if a.strip:
        return True
    if a.reel != "auto":
        return a.reel == "on"
    if a.no_video:
        return False
    if local:
        pv = probe_video(local)
        upright, dur = pv["height"] > pv["width"], pv["duration"]
    else:
        upright = (info.get("height") or 0) > (info.get("width") or 0)
        dur = float(info.get("duration") or 0)      # 0 = the site did not say (Instagram): treat as a reel
    return (upright or bool(REEL_HOSTS.search(a.source))) and dur <= REEL_MAX_S


def scene_scores(video: Path, start: float, span: float) -> list[tuple[float, float]]:
    """(time, score) for every frame. The score is ffmpeg's scene-change measure: 0 = same picture as the
    frame before, near 1 = a completely different picture."""
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{span:.3f}", "-i", str(video), "-an",
           "-vf", "scale=320:-2,select='gte(scene,0)',metadata=print:file=-", "-f", "null", "-"]
    text = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    res, t = [], None
    for line in text.splitlines():
        if line.startswith("frame:"):
            m = re.search(r"pts_time:(-?[\d.]+)", line)
            t = float(m.group(1)) if m else None
        elif "lavfi.scene_score=" in line and t is not None:
            res.append((start + t, float(line.rsplit("=", 1)[1])))
    return res


def find_cuts(scores: list[tuple[float, float]], threshold: float, min_len: float = 0.35) -> list[tuple[float, float]]:
    """(time, score) of every point where a new shot starts.

    Calibrated on nine Shorts whose cuts were checked by eye (FruitStories research, 2026-11): hard cuts
    score 0.3-1.0, but a cut between two similar generated clips can score as low as 0.11, the same as a
    fast move inside one shot. So: a score over the threshold is a cut unless the whole stretch is that busy;
    a lower score counts only when it is a lone spike in a quiet half second and clears the video's own
    motion level. A burst of peaks (a flash, a whip, a morph) counts once. Soft cuts are marked '?' in the
    report: confirm them on the frames."""
    if not scores:
        return []
    vals = np.array([s for _, s in scores], np.float32)
    span = max(scores[-1][0] - scores[0][0], 0.01)
    w = max(4, round(0.5 * len(scores) / span))                 # frames in half a second
    floor = min(threshold, max(0.1, 1.8 * float(np.percentile(vals, 97))))
    cuts: list[tuple[float, float]] = []
    for i, (t, sc) in enumerate(scores):
        if sc < floor:
            continue
        around = np.concatenate([vals[max(0, i - w):max(0, i - 2)], vals[i + 3:i + w + 1]])
        if around.size:
            if sc >= threshold and sc < 3.0 * float(np.median(around)):
                continue
            if sc < threshold and sc < 3.0 * float(np.percentile(around, 90)):
                continue
        if cuts and t - cuts[-1][0] < min_len:
            if sc > cuts[-1][1]:
                cuts[-1] = (t, sc)
            continue
        cuts.append((t, sc))
    return cuts


def soft_joins(video: Path, start: float, span: float, scores: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """(time, change) of joins the frame-to-frame measure cannot see: cross-dissolves, dips to black, and
    butt joins between two generated clips that share a palette (on four of the nine calibration Shorts
    these were most of the scene changes). Compares the picture 0.4 s before a moment with 0.4 s after it:
    at a join that difference is large while the picture on each side, over the same distance, hardly
    changes. A pan or a fast move changes on both sides too, so it is not taken for a join."""
    fps, side, half = 10.0, 24, 4
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{span:.3f}", "-i", str(video), "-an",
           "-vf", f"fps={fps},scale={side}:{side}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    size = side * side * 3
    n = len(raw) // size
    if n < 4 * half:
        return []
    desc = np.frombuffer(raw[:n * size], np.uint8).reshape(n, size).astype(np.float32) / 255.0
    change = np.zeros(n, np.float32)
    calm = np.zeros(n, np.float32)
    for i in range(half, n - half):
        a, b = i - half, i + half
        change[i] = np.mean(np.abs(desc[b] - desc[a]))
        calm[i] = max(float(np.mean(np.abs(desc[a] - desc[max(0, a - half)]))),
                      float(np.mean(np.abs(desc[min(n - 1, b + half)] - desc[b]))))
    found: list[tuple[float, float]] = []
    for i in range(1, n - 1):
        c = float(change[i])
        if c >= 0.06 and c >= 2.8 * max(float(calm[i]), 0.012) and c >= change[i - 1] and c > change[i + 1]:
            t = start + i / fps
            if found and t - found[-1][0] < 1.0:
                if c > found[-1][1]:
                    found[-1] = (t, c)
                continue
            found.append((t, c))
    # The comparison only places a join to within about 0.4 s; the exact frame is where the picture jumps most.
    placed = []
    for t, c in found:
        near = [(s, ft) for ft, s in scores if abs(ft - t) <= 0.5]
        placed.append((max(near)[1] if near else t, c))
    return placed


def build_shots(cuts: list[tuple[float, float]], joins: list[tuple[float, float]], threshold: float,
                start: float, end: float, scores: list[tuple[float, float]]) -> list[dict]:
    """Shots between the cuts. Each shot records how it is entered: `kind` is 'start', 'cut' (a hard cut),
    'soft' (a weak lone spike, may be a fast move) or 'join' (dissolve, fade or look-alike join); `cut` is
    the scene score there."""
    marks = [(t, sc, "cut" if sc >= threshold else "soft") for t, sc in cuts]
    marks += [(t, c, "join") for t, c in joins if all(abs(t - h) > 0.6 for h, _ in cuts)]
    marks = [(start, None, "start")] + sorted(m for m in marks if start + 0.2 < m[0] < end - 0.2)
    shots = []
    for i, (a, sc, kind) in enumerate(marks):
        b = marks[i + 1][0] if i + 1 < len(marks) else end
        inner = [s for t, s in scores if a + 0.05 < t < b]      # leaves out the cut frame itself
        shots.append({"n": i + 1, "start": a, "end": b, "len": b - a, "kind": kind,
                      "cut": round(float(sc), 2) if sc is not None else None,
                      "motion": round(float(np.mean(inner)) * 100, 2) if inner else 0.0})
    return shots


def shot_frame_times(shots: list[dict], budget: int) -> list[tuple[float, int, str]]:
    """(time, shot, role). Every shot gives its first and last picture ('in', 'out'); long shots also give
    pictures in between, spaced wider and wider until the whole reel fits the budget. Shots are never dropped."""
    step = 1.25
    while True:
        plan: list[tuple[float, int, str]] = []
        for k, s in enumerate(shots):
            if s["len"] < 0.8:
                plan.append((s["start"] + s["len"] / 2, s["n"], "only"))
                continue
            # stay clear of a dissolve: its middle frames are a blend of both shots
            nxt = shots[k + 1]["kind"] if k + 1 < len(shots) else ""
            a = s["start"] + min(0.4 if s["kind"] == "join" else 0.12, s["len"] / 4)
            b = s["end"] - min(0.4 if nxt == "join" else 0.12, s["len"] / 4)
            inner = max(0, round(s["len"] / step) - 1)
            plan.append((a, s["n"], "in"))
            plan += [(a + (b - a) * (j + 1) / (inner + 1), s["n"], "mid") for j in range(inner)]
            plan.append((b, s["n"], "out"))
        if len(plan) <= budget or step > 30:
            return plan
        step *= 1.4


def grab_frame(video: Path, t: float, path: Path, long_side: int = 1280) -> bool:
    vf = (f"scale='if(gt(iw,ih),min({long_side},iw),-2)':'if(gt(iw,ih),-2,min({long_side},ih))'")
    for back in (0.0, 0.15, 0.4):       # the very last frames of a file sometimes cannot be reached
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0.0, t - back):.3f}", "-i", str(video),
                        "-frames:v", "1", "-vf", vf, "-q:v", "3", str(path)])
        if path.exists() and path.stat().st_size > 0:
            return True
    return False


def loudness(media: Path) -> float | None:
    """Integrated loudness in LUFS (EBU R128). Shorts are usually mastered near -14."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(media), "-vn", "-af", "ebur128",
                          "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8",
                         errors="replace").stderr
    hits = re.findall(r"I:\s+(-?\d+(?:\.\d+)?) LUFS", err)
    return float(hits[-1]) if hits else None


def write_strip(video: Path, out: Path, window: str, fps: float) -> int:
    """One picture holding every frame of a short moment, to study a move or a transition frame by frame."""
    left, _, right = window.partition("-")
    t0, t1 = parse_time(left), parse_time(right)
    if t0 is None or t1 is None or t1 <= t0:
        log("--strip wants START-END in seconds, for example --strip 4.2-5.4")
        return 2
    dur = t1 - t0
    n = min(32, max(1, round(dur * fps)))
    cols = min(8, n)
    rows = math.ceil(n / cols)
    strips = out / "strips"
    strips.mkdir(parents=True, exist_ok=True)
    dest = strips / f"strip_{int(t0 * 10):05d}_{int(t1 * 10):05d}.jpg"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t0:.3f}", "-t", f"{dur:.3f}", "-i", str(video),
                    "-vf", f"fps={n / dur:.4f},scale=240:-2,tile={cols}x{rows}", "-frames:v", "1", "-q:v", "3",
                    str(dest)], check=True)
    print(json.dumps({"strip": str(dest), "from": t0, "to": t1, "frames": n, "every_s": round(dur / n, 3),
                      "reads": "left to right, then top to bottom"}, indent=2))
    return 0


def write_reel_report(out: Path, info: dict, pv: dict, segs: list[dict], tsource: str, frames: list[dict],
                      shots: list[dict], lufs: float | None, start: float, end: float, threshold: float) -> Path:
    span = max(end - start, 0.01)
    words = [w for s in segs for w in s.get("words", [])]
    for sh in shots:
        sh["said"] = " ".join(w["w"] for w in words if sh["start"] <= w["t"] < sh["end"])
        sh["frames"] = [f["n"] for f in frames if f["shot"] == sh["n"]]
    lens = [s["len"] for s in shots]
    cuts = [s["start"] for s in shots[1:]]

    def num(key: str) -> str:
        v = info.get(key)
        return f"{v:,}" if isinstance(v, (int, float)) else "?"

    lines = [f"# {info.get('title') or '(untitled)'}", "",
             f"- **Creator:** {info.get('uploader') or info.get('channel') or '?'}",
             f"- **URL:** {info.get('webpage_url')}",
             f"- **Length:** {span:.1f} s   **Picture:** {pv['width']}x{pv['height']} at {pv['fps']:.0f} fps",
             f"- **Uploaded:** {info.get('upload_date', '?')}   **Views:** {num('view_count')}   "
             f"**Likes:** {num('like_count')}   **Comments:** {num('comment_count')}   "
             f"**Reposts:** {num('repost_count')}"]
    if info.get("track") or info.get("artist"):
        lines.append(f"- **Sound:** {info.get('track') or '?'} / {info.get('artist') or '?'}")
    lines += [f"- **Transcript source:** {tsource}", ""]
    desc = (info.get("description") or "").strip()
    if desc and desc != (info.get("title") or "").strip():
        lines += ["## Caption / description", "", desc[:1500] + ("…" if len(desc) > 1500 else ""), ""]

    lines += ["## Rhythm", "",
              f"- **Shots:** {len(shots)}   median {float(np.median(lens)):.1f} s   mean {float(np.mean(lens)):.1f} s"
              f"   shortest {min(lens):.1f} s   longest {max(lens):.1f} s",
              f"- **Cuts:** first at {ts1(cuts[0]) if cuts else 'none'}   in the first 3 s: "
              f"{sum(1 for c in cuts if c - start <= 3.0)}   per 10 s: {len(cuts) / span * 10:.1f}"]
    if words:
        lines.append(f"- **Speech:** first word at {ts1(words[0]['t'])}   {len(words)} words   "
                     f"{len(words) / span:.1f} words/s over the whole reel   "
                     f"shots with no words: {sum(1 for s in shots if not s['said'])}")
    else:
        lines.append("- **Speech:** none heard (music or silence only, or the transcript was switched off)")
    if lufs is not None:
        lines.append(f"- **Loudness:** {lufs:.1f} LUFS integrated")
    kinds = {k: sum(1 for s in shots if s["kind"] == k) for k in ("cut", "soft", "join")}
    lines += ["", f"_How each shot is entered (`cut` column): a number = a hard cut and how hard (1 = a completely "
              f"new picture), {kinds['cut']} here; `?` = a weak lone spike, {kinds['soft']} here, which may be a "
              f"fast move inside one shot; `join` = a dissolve, fade or a join between look-alike generated clips, "
              f"{kinds['join']} here, placed to within about half a second. Confirm every `?` and `join` by "
              "comparing the `out` frame before it with its `in` frame, and correct the counts above if one is "
              "wrong. A join can still go unseen: a shot whose framing jumps part-way is two shots. Motion = how "
              "much the picture changes inside the shot (0 = a still)._", "",
              "## Shots", "", "| # | in | out | s | cut | motion | frames | said |",
              "|---|---|---|---|---|---|---|---|"]
    for s in shots:
        fr = s["frames"]
        fr_txt = (f"F#{fr[0]}" if len(fr) == 1 else f"F#{fr[0]}-{fr[-1]}") if fr else "-"
        said = s["said"].replace("|", "/") or "·"
        cut = {"start": "start", "join": "join", "soft": f"{s['cut'] or 0:.2f}?"}.get(s["kind"], f"{s['cut'] or 0:.2f}")
        lines.append(f"| {s['n']} | {ts1(s['start'])} | {ts1(s['end'])} | {s['len']:.1f} | {cut} | {s['motion']:.1f} "
                     f"| {fr_txt} | {said} |")

    lines += ["", "## Frames", "",
              "_`in` / `out` = first / last picture of a shot, `mid` = inside it. Sheets are in `sheets/`; open "
              "the full-size file when on-screen text matters. For one moment picture by picture run the script "
              "again with `--strip START-END`._", ""]
    lines += [f"- [F#{f['n']}] shot {f['shot']} {f['role']} · {ts1(f['t'])} · sheet {f['sheet']} tile {f['tile']} · "
              f"`{f['path'].relative_to(out).as_posix()}`" for f in frames]
    lines += ["", "## Transcript", ""]
    lines += [f"**[{ts1(s['start'])}]** {s['text']}" for s in segs] or ["_(nothing heard)_"]
    report = out / "watch.md"
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report


def reel_main(a, info: dict, local: Path | None) -> int:
    out = Path(a.out) if a.out else CACHE_ROOT / info["id"]
    if a.force and out.exists() and not a.strip:
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    video = local or cached(out / "video")
    if not video:
        log(f"downloading video (short side <= {a.res})...")
        r = a.res
        video = ytdlp_download(a.source, f"bv*[width<={r}][vcodec^=avc1]/bv*[width<={r}][vcodec!^=av01]"
                                         f"/bv*[width<={r}]/b[width<={r}]/bv*/b", out / "video")
    pv = probe_video(video)
    duration = pv["duration"] or float(info.get("duration") or 0)
    if not duration:
        log("could not read the video's length")
        return 2
    if a.strip:
        return write_strip(video, out, a.strip, pv["fps"])
    info = {**info, "duration": duration}
    start = parse_time(a.start) or 0.0
    end = min(parse_time(a.end) or duration, duration)
    (out / "meta.json").write_text(json.dumps(
        {**{k: info.get(k) for k in ("id", "title", "uploader", "channel", "webpage_url", "duration", "upload_date",
                                     "view_count", "like_count", "comment_count", "repost_count", "track", "artist",
                                     "description", "tags")}, "picture": pv}, indent=2, default=str), encoding="utf-8")
    log(f"{info.get('title')} [{duration:.1f} s, reel mode] -> {out}")

    # Sound: every word timed, so each line can be set against the shot it is spoken in.
    segs, tsource, lufs = [], "none", None
    audio = video if pv["has_audio"] else None
    if audio is None and not local:
        audio = cached(out / "audio") or ytdlp_download(a.source, "ba[abr<=96]/ba/b", out / "audio")
    if audio is not None:
        lufs = loudness(audio)
        if a.whisper != "off":
            segs, tsource = whisper_transcribe(audio, words=True)
    segs = [s for s in segs if s["end"] >= start and s["start"] <= end]
    (out / "transcript.txt").write_text(
        "\n".join(f"[{ts1(s['start'])}] {s['text']}" for s in segs) + "\n", encoding="utf-8")
    log(f"transcript: {len(segs)} segments from {tsource}")

    # Picture: find the cuts, then take frames shot by shot.
    scores = scene_scores(video, start, end - start)
    shots = build_shots(find_cuts(scores, a.cut_threshold), soft_joins(video, start, end - start, scores),
                        a.cut_threshold, start, end, scores)
    plan = shot_frame_times(shots, a.max_frames or 96)
    log(f"{len(shots)} shots, taking {len(plan)} frames...")
    frames_dir, sheets_dir = out / "frames", out / "sheets"
    for d in (frames_dir, sheets_dir):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir()
    frames: list[dict] = []
    for t, shot, role in plan:
        path = frames_dir / f"s{shot:02d}_{int(round(t * 10)):05d}_{role}.jpg"
        if grab_frame(video, t, path):
            n = len(frames) + 1
            frames.append({"n": n, "t": t, "path": path, "shot": shot, "role": role,
                           "label": f"#{n} S{shot} {role} {ts1(t)}"})
    if not frames:
        log("no frames could be read from the video")
        return 2
    probe = cv2.imread(str(frames[0]["path"]))
    upright = probe.shape[0] > probe.shape[1]
    build_sheets(frames, sheets_dir, 4 if upright else 3, 2 if upright else 3, 384 if upright else 512)
    (out / "frames.json").write_text(json.dumps(
        [{"n": f["n"], "t": round(f["t"], 2), "time": ts1(f["t"]), "shot": f["shot"], "role": f["role"],
          "file": f["path"].relative_to(out).as_posix(), "sheet": f["sheet"], "tile": f["tile"]}
         for f in frames], indent=1), encoding="utf-8")
    report = write_reel_report(out, info, pv, segs, tsource, frames, shots, lufs, start, end, a.cut_threshold)
    (out / "shots.json").write_text(json.dumps(
        [{k: (round(v, 2) if isinstance(v, float) else v) for k, v in s.items()} for s in shots], indent=1),
        encoding="utf-8")
    # The sound, studied as carefully as the picture: tempo, sections, where it rises and drops,
    # and the frame at each strong hit (audio.md, audio.png, audio_hits.jpg). Never skipped.
    sound = {}
    try:
        import reel_audio
        res = reel_audio.analyse(out)
        if res:
            sound = {"sound_report": res.get("report"), "sound_picture": res.get("picture"), "sound_hit_sheet": res.get("hit_sheet"),
                     "sound": {"tempo_bpm": round(res["tempo"]), "steady_beat": res["has_beat"], "key": res["key"], "level_range_db": round(res["level_range"], 1),
                               "biggest_rise": [round(res["rise"][0], 1), round(res["rise"][1], 1)], "bass_in": [round(res["bass_in"][0], 1), round(res["bass_in"][1], 1)]}}
            with open(report, "a", encoding="utf-8") as fh:
                fh.write("\n## Sound: READ THESE TOO\n\n`audio.md` (tempo, sections, rises and drops, cuts against the beat), `audio.png` (the sound as a picture) and "
                         "`audio_hits.jpg` (the frame at every strong hit and at every change in the sound). The sound is half of a reel: say what the track is, "
                         "what it does at the payoff, and what would be lost with the sound off. The name of the track is on the post itself, not here.\n")
    except Exception as e:
        sound = {"sound_error": f"{type(e).__name__}: {e}"}
    lens = [s["len"] for s in shots]
    print(json.dumps(sound | {
        "mode": "reel", "title": info.get("title"), "creator": info.get("uploader"), "length_s": round(end - start, 1),
        "views": info.get("view_count"), "likes": info.get("like_count"),
        "shots": len(shots), "median_shot_s": round(float(np.median(lens)), 2),
        "first_cut_s": round(shots[1]["start"], 2) if len(shots) > 1 else None, "loudness_lufs": lufs,
        "out_dir": str(out), "report": str(report), "shots_file": str(out / "shots.json"),
        "transcript_source": tsource, "transcript_segments": len(segs),
        "frames": len(frames), "sheets": [str(p) for p in sorted(sheets_dir.glob("*.jpg"))],
    }, indent=2))
    return 0


# --------------------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", help="YouTube URL (or any yt-dlp URL) or a local video file")
    ap.add_argument("--start", help="only watch from here (e.g. 5:30)")
    ap.add_argument("--end", help="only watch up to here (e.g. 1:02:00)")
    ap.add_argument("--max-frames", type=int, default=0, help="frame budget (default scales with length, 30-150)")
    ap.add_argument("--threshold", type=float, default=0.045, help="novelty needed to keep a frame (0-1)")
    ap.add_argument("--max-gap", type=float, default=0, help="always keep a frame at least this often (s)")
    ap.add_argument("--res", type=int, default=720, help="max video height to download")
    ap.add_argument("--lang", default="en", help="preferred caption language")
    ap.add_argument("--whisper", choices=["auto", "force", "off"], default="auto")
    ap.add_argument("--no-video", action="store_true", help="transcript only")
    ap.add_argument("--out", help="output folder (default ~/.cache/yt-watch/<id>)")
    ap.add_argument("--force", action="store_true", help="ignore cached downloads/frames")
    ap.add_argument("--reel", choices=["auto", "on", "off"], default="auto",
                    help="shot-by-shot mode for short upright videos (auto: Instagram/TikTok/Shorts links and "
                         "upright files up to 3 min); in it --res limits the short side and --max-frames defaults to 96")
    ap.add_argument("--cut-threshold", type=float, default=0.3,
                    help="reel mode: scene-change score that counts as a cut (lower finds softer cuts)")
    ap.add_argument("--strip", metavar="START-END",
                    help="write one picture with every frame between two times in seconds (e.g. 4.2-5.4), then stop")
    a = ap.parse_args()

    local = Path(a.source).expanduser()
    is_local = local.exists()
    info = local_info(local) if is_local else fetch_info(a.source)
    if wants_reel(a, info, local if is_local else None):
        return reel_main(a, info, local if is_local else None)
    duration = float(info.get("duration") or 0)
    if not duration and not is_local:
        log("no duration reported (live stream?) — use a VOD URL")
        return 2
    start = parse_time(a.start) or 0.0
    end = min(parse_time(a.end) or duration, duration)
    span = end - start
    out = Path(a.out) if a.out else CACHE_ROOT / info["id"]
    if a.force and out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "meta.json").write_text(json.dumps(
        {k: info.get(k) for k in ("id", "title", "uploader", "channel", "webpage_url", "duration",
                                  "upload_date", "view_count", "description", "chapters", "tags")},
        indent=2, default=str), encoding="utf-8")
    log(f"{info.get('title')} [{ts(duration)}] -> {out}")

    # Transcript
    segs, tsource = [], "none"
    if a.whisper != "force" and not is_local:
        got = download_captions(info, a.lang)
        if got:
            segs, tsource = got
    if not segs and a.whisper != "off":
        audio = local if is_local else (cached(out / "audio") or ytdlp_download(
            a.source, "ba[abr<=96]/ba/b", out / "audio"))
        segs, tsource = whisper_transcribe(audio)
    segs = [s for s in segs if s["end"] >= start and s["start"] <= end]
    (out / "transcript.txt").write_text(
        "\n".join(f"[{ts(s['start'])}] {s['text']}" for s in segs) + "\n", encoding="utf-8")
    log(f"transcript: {len(segs)} segments from {tsource}")

    # Frames
    frames: list[dict] = []
    if not a.no_video:
        video = local if is_local else cached(out / "video")
        if not video:
            log(f"downloading video (<= {a.res}p, video-only)...")
            r = a.res
            video = ytdlp_download(a.source, f"bv*[height<={r}][vcodec^=avc1]/bv*[height<={r}][vcodec!^=av01]"
                                             f"/bv*[height<={r}]/b[height<={r}]/b", out / "video")
        frames_dir, sheets_dir = out / "frames", out / "sheets"
        for d in (frames_dir, sheets_dir):
            shutil.rmtree(d, ignore_errors=True)
            d.mkdir()
        budget = a.max_frames or int(min(150, max(30, span / 20)))
        max_gap = a.max_gap or min(60.0, max(10.0, span / budget * 1.5))
        log(f"extracting keyframes (budget {budget}, max gap {max_gap:.0f}s)...")
        frames = extract_frames(video, frames_dir, start, end, budget, a.threshold, max_gap, min_gap=2.0)
        build_sheets(frames, sheets_dir)
        (out / "frames.json").write_text(json.dumps(
            [{"n": i + 1, "t": round(f["t"], 1), "time": ts(f["t"]), "file": f["path"].relative_to(out).as_posix(),
              "sheet": f["sheet"], "tile": f["tile"]} for i, f in enumerate(frames)], indent=1), encoding="utf-8")

    report = write_report(out, info, segs, tsource, frames, start, end)
    sheets = sorted((out / "sheets").glob("*.jpg")) if frames else []
    print(json.dumps({
        "title": info.get("title"), "duration": ts(duration), "window": f"{ts(start)}-{ts(end)}",
        "out_dir": str(out), "report": str(report), "transcript_source": tsource,
        "transcript_segments": len(segs), "transcript_chars": sum(len(s["text"]) for s in segs),
        "frames": len(frames), "sheets": [str(p) for p in sheets],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
