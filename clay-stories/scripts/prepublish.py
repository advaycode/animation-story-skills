"""Automatic gate before a video may be posted, plus the upload-ready file and caption.

Usage: python scripts/prepublish.py episodes/<slug>
Exit 0 and prints READY when every check passes; exit 1 and prints BLOCKED with the reasons otherwise.
Nobody watches these videos before they go public, so this gate is deliberately strict.
Writes out/<slug>_ig.mp4 (under 9.5 MB, the browser-upload limit) and out/caption.txt.
"""
import json, re, subprocess, sys
from pathlib import Path
from common import ROOT, cfg, ep_dir

MAX_BYTES = 9_500_000
TAGS = "#fruitstory #animation #storytime #shortfilm #3danimation #moralstory #cartoon #reels"
TAGS_PEOPLE = "#claymation #claystory #stopmotion #animation #storytime #shortfilm #moralstory #reels"


def sh(cmd):
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def spoken_check(src, ep):
    """Transcribe the final mix with Whisper and compare with the script. Returns a problem string or ''."""
    try:
        import os
        from faster_whisper import WhisperModel
        model = WhisperModel(os.environ.get("YT_WATCH_WHISPER", "small"), device="cpu", compute_type="int8",
                             download_root=str(Path.home() / ".cache" / "whisper"))
        segs, _ = model.transcribe(str(src), language="en")
        heard = [w.lower() for s in segs for w in re.findall(r"[a-z']+", s.text.lower())]
    except Exception as e:
        return f"could not transcribe the audio to check it ({e})"
    norm = lambda t: [w for w in re.findall(r"[a-z']+", t.lower())]
    lines = [c["line"] for c in ep["clips"] if c.get("line")]
    script = [w for l in lines for w in norm(l)]
    bag = list(heard)
    hit = 0
    for w in script:
        if w in bag:
            bag.remove(w); hit += 1
    recall = hit / max(1, len(script))
    last = [w for w in norm(lines[-1]) if len(w) > 3][-2:]
    tail = heard[-(len(norm(lines[-1])) + 6):]
    if recall < 0.8:
        return f"only {recall:.0%} of the scripted words are audible in the final audio (need 80%): voices are missing, garbled or buried"
    if last and not any(w in tail for w in last):
        return f"the last line is not audible at the end of the video (expected to hear {last}): the ending is cut off"
    print(f"audio check: {recall:.0%} of scripted words heard; last line present")
    return ""


def main():
    folder, ep = ep_dir(sys.argv[1])
    slug = folder.name
    out = folder / "out"
    src = out / f"{slug}.mp4"
    bad = []
    if not src.exists():
        print("BLOCKED\n- final video missing:", src); sys.exit(1)
    lint = sh([sys.executable, str(ROOT / "scripts" / "lint_episode.py"), str(folder)])
    if lint.returncode:
        bad.append("lint fails: " + lint.stdout.strip().splitlines()[-1])
    pr = json.loads(sh(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(src)]).stdout)
    dur = float(pr["format"]["duration"])
    v = next(s for s in pr["streams"] if s["codec_type"] == "video")
    has_a = any(s["codec_type"] == "audio" for s in pr["streams"])
    if not 20 <= dur <= 90:
        bad.append(f"duration {dur:.1f}s outside 20-90s")
    if (v["width"], v["height"]) != (1080, 1920):
        bad.append(f"size {v['width']}x{v['height']} is not 1080x1920")
    if not has_a:
        bad.append("no audio track")
    else:
        vd = sh(["ffmpeg", "-hide_banner", "-i", str(src), "-af", "volumedetect", "-f", "null", "-"]).stderr
        m = re.search(r"mean_volume: (-?[\d.]+) dB", vd)
        if not m or float(m.group(1)) < -35:
            bad.append(f"audio is silent or far too quiet ({m.group(1) if m else '?'} dB mean)")
        vo = folder / "work" / "voice.wav"
        if vo.exists():
            m2 = re.search(r"mean_volume: (-?[\d.]+) dB", sh(["ffmpeg", "-hide_banner", "-i", str(vo), "-af", "volumedetect", "-f", "null", "-"]).stderr)
            if not m2 or float(m2.group(1)) < -40:
                bad.append("voice track is empty: the speech synthesis failed")
    # the story must have passed the cold-reader review, for exactly this version of the script
    import story_review
    rv = folder / "work" / "review.json"
    if not rv.exists():
        bad.append("no story review: run story_review.py --packet / --grade first")
    else:
        rj = json.loads(rv.read_text(encoding="utf-8"))
        if not rj.get("pass"):
            bad.append("story review failed: " + "; ".join(rj.get("problems", []))[:200])
        elif rj.get("hash") != story_review.story_hash(ep):
            bad.append("the script changed after it was reviewed: review it again")
    # listen to the finished audio: every scripted line must actually be audible, including the last one
    heard = spoken_check(src, ep)
    if heard:
        bad.append(heard)
    # black or frozen picture = a broken render
    bl = sh(["ffmpeg", "-hide_banner", "-i", str(src), "-vf", "blackdetect=d=1.0:pix_th=0.08,freezedetect=n=-50dB:d=4", "-an", "-f", "null", "-"]).stderr
    if "black_start" in bl:
        bad.append("picture has a black stretch of 1s or more")
    if "freeze_start" in bl:
        bad.append("picture is frozen for 4s or more")
    log = ROOT / "publish_log.jsonl"
    if log.exists() and any(json.loads(l).get("slug") == slug and json.loads(l).get("status") == "posted" for l in log.read_text(encoding="utf-8").splitlines() if l.strip()):
        bad.append("already posted (see publish_log.jsonl)")
    if bad:
        print("BLOCKED"); [print("-", b) for b in bad]; sys.exit(1)

    ig = out / f"{slug}_ig.mp4"
    for kbps in (1900, 1500, 1100, 800):
        sh(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-c:v", "libx264", "-preset", "slow", "-b:v", f"{kbps}k",
            "-maxrate", f"{int(kbps * 1.3)}k", "-bufsize", f"{kbps * 2}k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(ig)])
        if ig.exists() and ig.stat().st_size <= MAX_BYTES:
            break
    else:
        print("BLOCKED\n- could not fit the upload under 9.5 MB"); sys.exit(1)
    cap = f"{ep['title']}\n\n{ep['logline']}\n\n{ep['series']}, part {ep['part']}. Original animated story, made with AI-assisted tools.\n\n{TAGS_PEOPLE if cfg().get('render', {}).get('cast') == 'people' else TAGS}"
    (out / "caption.txt").write_text(cap, encoding="utf-8")
    print(f"READY\nvideo: {ig.resolve()}\nsize: {ig.stat().st_size / 1e6:.1f} MB, {dur:.1f}s\ncaption: {(out / 'caption.txt').resolve()}")


if __name__ == "__main__":
    main()
