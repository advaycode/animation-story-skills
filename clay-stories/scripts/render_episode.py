"""Render an episode end to end on this machine. No external video or voice service.

Usage: python scripts/render_episode.py episodes/<slug> [--draft] [--audio-only] [--quality NAME]
  --draft       render only 2 stills per clip into out/sheet.jpg (about a minute); check staging there
  --audio-only  rebuild voices, music, captions and the final mux without re-rendering the picture
  --reuse-frames  keep the frames Blender already rendered and redo only the encode and sound
  --quality     auto (default: film if Blender finds a graphics card, else laptop), laptop, gpu, film.
                Profiles live in config.json "render". The look (clay or classic) is set there too.

Stages: Kokoro voices (pitch-shaped per character) -> clip lengths and lip-sync curve from the
audio -> 3D render (Blender, scripts/blender/) -> synthesized music + sfx, ducked under the
voices -> captions from the script text -> -14 LUFS master. Output: episodes/<slug>/out/<slug>.mp4
"""
import hashlib, json, math, subprocess, sys, wave
from pathlib import Path
import numpy as np
from common import ROOT, cast, cfg, ep_dir
import make_music, sfx as sfxlib

SR, FPS = 44100, 30
LEAD, TAIL = 0.3, 0.55
import os
# FS_KOKORO_PY: python that has kokoro-onnx installed. Default: this machine's kokoro venv, else the python running this script.
_kv = Path.home() / "tools/kokoro_venv/Scripts/python.exe"
KOKORO_PY = Path(os.environ.get("FS_KOKORO_PY") or (_kv if _kv.exists() else sys.executable))
FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]


def run(cmd, cwd=None, inp=None, shell=False):
    r = subprocess.run(cmd, cwd=cwd, input=inp, capture_output=True, text=True, encoding="utf-8", errors="replace", shell=shell)
    if r.returncode:
        sys.exit(f"ERROR: {str(cmd)[:160]}\n{(r.stderr or r.stdout)[-2500:]}")
    return r.stdout


def find_blender():
    import glob, shutil
    hit = os.environ.get("FS_BLENDER") or shutil.which("blender")
    if hit:
        return hit
    c = sorted(glob.glob(r"C:/Program Files/Blender Foundation/Blender */blender.exe") + glob.glob("/opt/blender*/blender")
               + glob.glob("/Applications/Blender.app/Contents/MacOS/Blender") + glob.glob(str(Path.home() / "blender*/blender")))
    if not c:
        sys.exit("ERROR: Blender not found. Install it: winget install BlenderFoundation.Blender")
    return c[-1]


def read_wav(p):
    with wave.open(str(p), "rb") as w:
        n, sr, ch, sw = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(n)
    y = np.frombuffer(raw, dtype={2: "<i2", 4: "<i4"}[sw]).astype(np.float64) / float(2 ** (8 * sw - 1))
    return (y.reshape(-1, ch).mean(axis=1) if ch > 1 else y), sr


def write_wav(p, y):
    y = np.clip(y, -1, 1)
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())


def shape_voice(y, sr, pitch):
    """Resample so the voice is `pitch` times higher (and its formants with it: the cartoon effect),
    then bring to SR and trim silence. Speed was pre-compensated in the TTS request."""
    n = int(len(y) / pitch * SR / sr)
    y = np.interp(np.linspace(0, len(y) - 1, n), np.arange(len(y)), y)
    loud = np.where(np.abs(y) > 0.02)[0]
    if len(loud):
        y = y[max(0, loud[0] - 400): loud[-1] + 2000]
    return y / (np.max(np.abs(y)) or 1) * 0.85


def ts(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def main():
    folder, ep = ep_dir(sys.argv[1])
    draft, audio_only = "--draft" in sys.argv, "--audio-only" in sys.argv
    C, K = cfg(), cast()
    A = C["audio"]
    W, H = C["video"]["width"], C["video"]["height"]
    work, out = folder / "work", folder / "out"
    work.mkdir(exist_ok=True); out.mkdir(exist_ok=True)
    clips = ep["clips"]

    # 1. voices
    jobs = []
    for i, c in enumerate(clips, 1):
        if not c.get("line"):
            continue
        t = K[c["speaker"]]["tts"]
        text = c["line"].strip()
        if text[-1] not in ".!?":
            text += "."
        sig = hashlib.md5(json.dumps([text, t]).encode()).hexdigest()
        raw, tag = work / f"vo_{i:02d}.raw.wav", work / f"vo_{i:02d}.sig"
        if not (raw.exists() and tag.exists() and tag.read_text() == sig):
            jobs.append({"text": text, "voice": t["voice"], "speed": round(t["speed"] / t["pitch"], 3), "out": str(raw)})
            tag.write_text(sig)
    if jobs:
        print(f"voices: synthesizing {len(jobs)} line(s)")
        run([str(KOKORO_PY), str(ROOT / "scripts" / "tts_worker.py")], inp=json.dumps(jobs))

    # 2. timing + lip-sync
    scene_clips, voice, t0, events, segs, cues = [], [], 0.0, [], [], []
    name_tags, introduced = [], set()
    n_card = A["caption_words_per_card"]
    for i, c in enumerate(clips, 1):
        mouth, y = [], None
        if c.get("line"):
            raw, sr = read_wav(work / f"vo_{i:02d}.raw.wav")
            y = shape_voice(raw, sr, K[c["speaker"]]["tts"]["pitch"])
            dur = len(y) / SR
            # the last line gets a longer hold so the ending never sounds cut off
            secs = max(2.2, LEAD + dur + (1.6 if i == len(clips) else TAIL))
        else:
            secs = float(c.get("duration", 3))
        frames = math.ceil(secs * FPS)
        secs = frames / FPS
        if y is not None:
            win = SR // FPS
            rms = np.array([np.sqrt(np.mean(y[k * win:(k + 1) * win] ** 2)) if k * win < len(y) else 0 for k in range(frames)])
            rms = rms / (np.percentile(rms[rms > 0], 90) if np.any(rms > 0) else 1)
            env = np.clip(rms, 0, 1) ** 0.7
            lead_f = int(LEAD * FPS)
            mouth = [0.0] * lead_f + [round(float(v), 3) for v in env[: frames - lead_f]]
            voice.append((t0 + LEAD, y))
            if c["speaker"] not in introduced:
                introduced.add(c["speaker"])
                name_tags.append((t0 + 0.1, K[c["speaker"]]["name"].upper()))
            toks = c["line"].split()
            wts = [max(1, len(x)) for x in toks]
            a, b, acc, tot = LEAD, LEAD + dur, 0, sum(wts)
            for k, (x, wgt) in enumerate(zip(toks, wts)):
                s0, s1 = a + (b - a) * acc / tot, a + (b - a) * (acc + wgt) / tot
                acc += wgt
                card = k // n_card * n_card
                if k == len(toks) - 1:
                    s1 = min(secs, s1 + 0.25)  # hold the last card a beat; never overlap the next card
                txt = " ".join((r"{\c&H3DE6FF&\fscx108\fscy108}" + g.upper() + r"{\r}") if card + j == k else g.upper()
                               for j, g in enumerate(toks[card:card + n_card]))
                events.append(f"Dialogue: 0,{ts(t0 + s0)},{ts(t0 + s1)},Cap,,0,0,0,,{txt}")
        for s in c.get("sfx", []):
            name, _, at = s.partition("@")
            cues.append((t0 + float(at or 0), name))
        segs.append((c["music"], secs))
        scene_clips.append({
            "frames": frames, "set": ep["locations"][c["location"]], "staging": c["staging"], "speaker": c.get("speaker"),
            "mouth": mouth, "camera": {"shot": c["shot"], "move": c.get("move", "static"), "focus": c.get("focus", "all")},
            "placed": c.get("placed", []),
        })
        t0 += secs
    total = t0
    for at, nm in name_tags:  # who is speaking, the first time each character talks
        events.append(f"Dialogue: 1,{ts(at)},{ts(at + 1.8)},Tag,,0,0,0,,{nm}")

    # 3. picture (Blender). Draft = a few stills per clip for the contact sheet, no video.
    R = C.get("render", {})
    # Which puppets play the cast: "people" (sculpted clay people) or "fruit". Same ids, names and voices either way.
    people = (os.environ.get("FS_CAST") or R.get("cast", "fruit")) == "people"
    puppet = lambda v: dict(v["person"], kind="person") if people and v.get("person") else v["model"]
    scene = {"fps": FPS, "width": W, "height": H, "cast": {k: puppet(v) for k, v in K.items()}, "clips": scene_clips, "render": R}
    props = work / "scene.json"
    props.write_text(json.dumps({"scene": scene}), encoding="utf-8")
    frames_dir = work / ("stills" if draft else "frames")
    blender = find_blender()
    base = [blender, "-b", "--factory-startup", "-P", str(ROOT / "scripts" / "blender" / "fruit_render.py"), "--", str(props.resolve()), str(frames_dir.resolve())]
    # Look and quality come from config.json "render"; the command line and FS_* variables override it.
    #   --quality auto|laptop|gpu|film (FS_QUALITY)   FS_LOOK=clay|classic   FS_ENGINE, FS_SCALE, FS_SAMPLES, FS_STEP
    over = []
    for flag, env in (("--look", "FS_LOOK"), ("--engine", "FS_ENGINE"), ("--scale", "FS_SCALE"), ("--samples", "FS_SAMPLES"), ("--step", "FS_STEP")):
        if os.environ.get(env):
            over += [flag, os.environ[env]]
    if draft:
        import shutil
        shutil.rmtree(frames_dir, ignore_errors=True)
        print(f"draft: rendering 2 stills per clip ({len(scene_clips)} clips)")
        run(base + ["--stills", "2", "--quality", "draft"] + (["--look", os.environ["FS_LOOK"]] if os.environ.get("FS_LOOK") else []))
        stills = sorted(frames_dir.glob("clip_*/f_*.jpg"))
        lst = work / "stills.txt"
        NL = chr(10)
        lst.write_text("".join(f"file '{p.resolve().as_posix()}'{NL}duration 1{NL}" for p in stills), encoding="utf-8")
        sheet = out / "sheet.jpg"
        cols = 6
        rows = math.ceil(len(stills) / cols)
        run(FF + ["-f", "concat", "-safe", "0", "-i", str(lst), "-vf", f"scale=270:-1,tile={cols}x{rows}", "-frames:v", "1", str(sheet)])
        print(f"OK draft: {len(stills)} stills (2 per clip, in order), estimated length {total:.1f}s")
        print(f"check sheet: {sheet}")
        return
    silent = work / "picture.mp4"
    reuse = "--reuse-frames" in sys.argv and any(frames_dir.glob("clip_*/f_*.jpg"))
    if not audio_only:
        import shutil
        if not reuse:
            shutil.rmtree(frames_dir, ignore_errors=True)
        print(f"picture: rendering {sum(c['frames'] for c in scene_clips)} frames ({total:.1f}s) in Blender; this takes a while")
        quality = (sys.argv[sys.argv.index("--quality") + 1] if "--quality" in sys.argv else "") or os.environ.get("FS_QUALITY") or R.get("quality", "auto")
        if not reuse:
            subprocess.run(base + ["--quality", quality] + over, check=True)
        lst = work / "frames.txt"
        allf = sorted(frames_dir.glob("clip_*/f_*.jpg"))
        NL = chr(10)
        lst.write_text("".join(f"file '{p.resolve().as_posix()}'{NL}duration {1 / FPS:.6f}{NL}" for p in allf), encoding="utf-8")
        # light bloom + vignette in post: cheap, and the same on every machine
        # (done in RGB: screen-blending YUV chroma planes tints the picture magenta)
        post = ("format=gbrp,split[a][b];[b]lutrgb=r='clip((val-185)*3,0,255)':g='clip((val-185)*3,0,255)':b='clip((val-185)*3,0,255)',"
                "gblur=sigma=16[g];[a][g]blend=all_mode=screen:all_opacity=0.3,eq=saturation=1.12:contrast=1.04,vignette=angle=PI/6,format=yuv420p")
        run(FF + ["-f", "concat", "-safe", "0", "-i", str(lst), "-vf", post, "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "16", str(silent)])
    elif not silent.exists():
        sys.exit(f"ERROR: {silent} missing; run once without --audio-only")

    # 4. sound
    n = int(total * SR) + SR
    vo, fx = np.zeros(n), np.zeros(n)
    for at, y in voice:
        s = int(at * SR); vo[s:s + len(y)] += y[: n - s]
    for at, name in cues:
        if name in sfxlib.SFX:
            y = sfxlib.SFX[name](); s = int(at * SR); fx[s:s + len(y)] += y[: n - s] * 0.5
    write_wav(work / "voice.wav", vo[: int(total * SR)])
    write_wav(work / "fx.wav", fx[: int(total * SR)])
    make_music.write(work / "music.wav", make_music.build(make_music.merge(segs), sum(map(ord, ep["title"])) % 9973))

    ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Bahnschrift,88,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,1,0,0,0,100,100,1,0,1,7,3,2,80,80,{int(H * 0.19)},1
Style: Tag,Bahnschrift,72,&H00101010,&H00101010,&H003DE6FF,&H003DE6FF,1,0,0,0,100,100,2,0,3,14,0,8,80,80,{int(H * 0.1)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(events) + "\n"
    (work / "captions.ass").write_text(ass, encoding="utf-8")

    final = out / f"{folder.name}.mp4"
    fc = (f"[1:a]asplit=2[v1][v2];[3:a]volume={A['music_gain_db']}dB[m];"
          f"[m][v1]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350[md];"
          f"[v2][2:a][md]amix=inputs=3:duration=first:normalize=0,loudnorm=I={A['target_lufs']}:TP=-1.5:LRA=7,aresample=48000[a];"
          f"[0:v]scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5,ass=captions.ass[v]")
    run(FF + ["-i", silent.name, "-i", "voice.wav", "-i", "fx.wav", "-i", "music.wav", "-filter_complex", fc,
              "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
              "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{total:.3f}", str(final.resolve())], cwd=work)
    sheet = out / "sheet.jpg"
    step = max(1.0, total / 24)
    run(FF + ["-i", str(final), "-vf", f"fps=1/{step:.2f},scale=270:-1,tile=6x4", "-frames:v", "1", str(sheet)])
    desc = (f"{ep['logline']} {ep['moral']}" + (f"\n\n{ep['next_part_tease']}" if ep.get("next_part_tease") else "")
            + f"\n\n{ep['series']} - Part {ep['part']}. An original animated story.")
    (folder / "upload.txt").write_text(f"TITLE: {ep['title']}\n\nDESCRIPTION:\n{desc}\n", encoding="utf-8")
    print(f"OK: {final}  {total:.1f}s  {len(clips)} clips\ncheck sheet: {sheet}")


if __name__ == "__main__":
    main()
