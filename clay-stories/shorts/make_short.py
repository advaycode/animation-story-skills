"""Make a comparison short: one unbroken clay shot, no dialogue, a few labels, its own sound.

  python shorts/make_short.py shorts/<slug> --draft 0.6,5,10.4     a few stills at these seconds -> work/draft_sheet.jpg
  python shorts/make_short.py shorts/<slug>                        render every frame, then finish the video
  python shorts/make_short.py shorts/<slug> --post                 keep the rendered frames; redo labels, sound and the encode
  python shorts/make_short.py shorts/<slug> --sound                only build work/sound.wav (plan the sound before the picture)

Each short is a folder with scene.py (the Blender scene, built on scripts/blender), short.json
(length, labels, counters, caption, the timeline) and, from 002 on, sound.py (the soundtrack, built
with soundkit.py from the same timeline). Blender writes the frames and work/layout.json. This
script stacks the lanes, adds the labels and counters as pictures on top, lays the sound under them
and writes out/<slug>.mp4, out/sheet.jpg and out/caption.txt.

Everything is local and free: Blender, ffmpeg, sound synthesised here.
"""
import importlib.util, json, math, re, subprocess, sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))
import make_music, sfx as sfxlib  # noqa: E402
from render_episode import find_blender, write_wav  # noqa: E402

W, H, FPS, SR = 1080, 1920, 30, 44100
FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
FONT = "C:/Windows/Fonts/bahnschrift.ttf"  # the series' caption face
TAG, INK = (255, 230, 61), (20, 20, 20)    # the series' yellow name tag, and its ink
# bloom and vignette, the same as the episodes get (done in RGB so the colours do not shift)
POST = ("format=gbrp,split[a][b];[b]lutrgb=r='clip((val-185)*3,0,255)':g='clip((val-185)*3,0,255)':b='clip((val-185)*3,0,255)',"
        "gblur=sigma=16[g];[a][g]blend=all_mode=screen:all_opacity=0.3,eq=saturation=1.12:contrast=1.04,vignette=angle=PI/7")


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode:
        sys.exit(f"ERROR: {str(cmd)[:200]}\n{(r.stderr or r.stdout)[-2500:]}")
    return r.stdout


def ease_back(t):
    t = max(0.0, min(1.0, t)); c = 1.7
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


def font(size):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name("Bold SemiCondensed")
    except Exception:
        pass
    return f


def draw_tag(lines, size, tilt=0.0, point=None):
    """One label as a picture: a yellow paper tag with dark capitals, a soft shadow, a slight tilt.
    Drawn at twice the size and scaled down so the edges stay clean."""
    k = 2
    f = font(size * k)
    track = int(size * k * 0.05)
    widths = [sum(f.getlength(ch) + track for ch in ln) - track for ln in lines]
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 0.86)
    padx, pady = int(size * k * 0.5), int(size * k * 0.3)
    tw, th = int(max(widths)) + 2 * padx, lh * len(lines) + 2 * pady - int(size * k * 0.1)
    nub = int(size * k * 0.42) if point else 0
    m = int(size * k * 0.5)
    im = Image.new("RGBA", (tw + nub + 2 * m, th + 2 * m), (0, 0, 0, 0))
    shape = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(shape)
    d.rounded_rectangle([m, m, m + tw, m + th], radius=int(size * k * 0.22), fill=255)
    if point == "right":
        cy = m + th // 2
        d.polygon([(m + tw - 2, cy - nub * 0.6), (m + tw + nub, cy), (m + tw - 2, cy + nub * 0.6)], fill=255)
    shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 120), (int(size * k * 0.06), int(size * k * 0.1)), shape)
    im = Image.alpha_composite(im, shadow.filter(ImageFilter.GaussianBlur(size * k * 0.09)))
    im.paste(TAG + (255,), (0, 0), shape)
    d = ImageDraw.Draw(im)
    for i, (ln, wd) in enumerate(zip(lines, widths)):
        x = m + (tw - wd) / 2
        y = m + pady + i * lh - int(size * k * 0.06)
        for ch in ln:
            d.text((x, y), ch, font=f, fill=INK + (255,))
            x += f.getlength(ch) + track
    if tilt:
        im = im.rotate(tilt, resample=Image.BICUBIC, expand=True)
    return im.resize((im.width // k, im.height // k), Image.LANCZOS)


def lane_tops(spec):
    tops, y = {}, 0
    for ln in spec.get("lanes", []):
        tops[ln["id"]] = y
        y += ln["height"]
    return tops


def place(lab, tag, spec, layout):
    """Centre of a label in the frame."""
    if "lane" in lab:  # top left of its lane, clear of Instagram's own header in the top lane
        top = lane_tops(spec)[lab["lane"]]
        return 46 + tag.width / 2, top + (150 if top < 100 else 40) + tag.height / 2
    if "room" in lab:
        r = next(x for x in layout["rooms"] if x["floor"] == lab["room"])
        return r["top_right"][0] - tag.width / 2, r["ceil_y"] + 2 + tag.height / 2
    fx, fy = layout[lab.get("at", "flower")]
    return fx - 170 - tag.width / 2, fy - 6


def label_frames(spec, layout, out):
    """One transparent picture per frame holding everything drawn on top: the labels popping in,
    the counters ticking up, and the line between the lanes."""
    if out is not None:
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("l_*.png"):
            old.unlink()
    tags = []
    for lab in spec.get("labels", []):
        tag = draw_tag(lab["lines"], lab.get("size", 36), lab.get("tilt", 0), lab.get("point"))
        tags.append((lab, tag, place(lab, tag, spec, layout)))
    tops = lane_tops(spec)
    counters, digits = [], {}
    for c in spec.get("counters", []):
        times = sorted(t for name in c["events"] for t in spec["timeline"][name])
        counters.append((c, times, tops[c["lane"]]))
    base = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(base)
    for lid, top in tops.items():
        if top:
            bd.rectangle([0, top - 5, W, top + 5], fill=(26, 20, 16, 255))
    def state(t):
        key = tuple(round(min(1.0, (t - lab["t"]) / 0.24), 3) if t >= lab["t"] else -1 for lab, _, _ in tags)
        ckey = []
        for c, times, top in counters:
            done = [x for x in times if x <= t]
            ckey.append((len(done), round(min(1.0, (t - done[-1]) / 0.2), 2) if done else -1))
        return key, ckey

    def draw(key, ckey):
        im = base.copy()
        for (lab, tag, (cx, cy)), u in zip(tags, key):
            if u < 0:
                continue
            s = max(0.05, ease_back(u))
            g = tag if abs(s - 1) < 1e-3 else tag.resize((max(1, int(tag.width * s)), max(1, int(tag.height * s))), Image.LANCZOS)
            if u < 0.34:
                g = g.copy(); g.putalpha(g.getchannel("A").point(lambda v, q=u / 0.34: int(v * q)))
            im.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
        for (c, times, top), (count, u) in zip(counters, ckey):
            if count == 0:
                continue
            if (count, c["lane"]) not in digits:
                digits[(count, c["lane"])] = draw_tag([f"{count} {c['unit'][:-1] if count == 1 and c['unit'].endswith('S') else c['unit']}" if c.get("unit") else str(count)], c.get("size", 60))
            g = full = digits[(count, c["lane"])]
            s = 1.0 + 0.28 * (1 - u) ** 2  # a small jump each time the number changes
            if s > 1.005:
                g = g.resize((int(g.width * s), int(g.height * s)), Image.LANCZOS)
            cx, cy = W - 46 - full.width / 2, top + (150 if top < 100 else 40) + full.height / 2
            im.alpha_composite(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
        return im

    if out is None:  # just hand back a way to draw the overlay for any moment (the draft sheet uses it)
        return lambda t: draw(*state(t))
    n = int(round(spec["seconds"] * FPS))
    last_key, last_file = None, None
    for f in range(n):
        key, ckey = state(f / FPS)
        path = out / f"l_{f:05d}.png"
        if (key, ckey) == last_key:  # nothing moved: the same picture again
            path.write_bytes(last_file.read_bytes())
            continue
        draw(key, ckey).save(path, compress_level=1)
        last_key, last_file = (key, ckey), path
    return n


def default_sound(spec, layout):
    """The sound of 001 (the episodes' music with notes on the events). Kept so 001 still builds;
    it is what the author rejected. New shorts bring their own sound.py."""
    secs = spec["seconds"]
    n = int(secs * SR)
    ev = layout.get("events", {})
    fx = np.zeros(n + SR)

    def put(y, at, gain):
        s = int(max(0.0, at) * SR)
        y = y[: len(fx) - s]
        fx[s:s + len(y)] += y * gain

    for lab in spec.get("labels", []):
        put(sfxlib.SFX["pop"](), lab["t"], 0.35)
    scale = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84, 86, 88]
    for i, t in enumerate(ev.get("leaves", [])):
        put(make_music.tone(scale[min(i, len(scale) - 1)], 0.35, "mallet"), round(t / 0.125) * 0.125, 0.5)
    if "bloom" in ev:
        put(sfxlib.SFX["sparkle"](), ev["bloom"], 0.55)
        put(sfxlib.SFX["ding"](), ev["bloom"] + 0.45, 0.5)
    for t in ev.get("react", []):
        put(sfxlib.SFX["gasp"](), t, 0.55)
    music = make_music.build(make_music.merge([(spec.get("music", "quirky"), secs)]), sum(map(ord, spec["title"])) % 9973)
    y = music[:n] * 0.56 + fx[:n] * 0.7
    return y / (np.max(np.abs(y)) or 1.0) * 0.9


def build_sound(folder, spec, layout, work):
    """work/sound.wav at -14 LUFS. The level is set with one fixed gain and a limiter for the peaks,
    never a loudness leveller: a leveller would pull the quiet parts up and flatten the payoff."""
    f = folder / "sound.py"
    if f.exists():
        s = importlib.util.spec_from_file_location("short_sound", f)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        y = m.build(spec, layout)
    else:
        y = default_sound(spec, layout)
    write_wav(work / "sound_raw.wav", y)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(work / "sound_raw.wav"), "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    gain = max(-12.0, min(14.0, -14.0 - float(m[-1]))) if m else 0.0
    run(FF + ["-i", str(work / "sound_raw.wav"), "-af", f"volume={gain:.2f}dB,alimiter=limit=0.9:attack=3:release=120:level=false,aresample=48000", str(work / "sound.wav")])
    return gain


def stack_stills(work, spec):
    """Draft stills, one picture per moment with the lanes stacked as in the finished frame."""
    lanes = [ln["id"] for ln in spec.get("lanes", [])]
    if not lanes:
        return [Image.open(p) for p in sorted((work / "stills").glob("t_*.jpg"))]
    out = []
    for p in sorted((work / f"stills_{lanes[0]}").glob("t_*.jpg")):
        parts = [Image.open(work / f"stills_{k}" / p.name) for k in lanes]
        im = Image.new("RGB", (parts[0].width, sum(x.height for x in parts)))
        y = 0
        for x in parts:
            im.paste(x, (0, y)); y += x.height
        out.append(im)
    return out


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    folder = Path(a[0]).resolve()
    spec = json.loads((folder / "short.json").read_text(encoding="utf-8"))
    work, out = folder / "work", folder / "out"
    work.mkdir(exist_ok=True); out.mkdir(exist_ok=True)
    lanes = [ln["id"] for ln in spec.get("lanes", [])]
    blender = [find_blender(), "-b", "--factory-startup", "-P", str(folder / "scene.py"), "--", str(work)]
    if "--sound" in a:
        lay = json.loads((work / "layout.json").read_text(encoding="utf-8")) if (work / "layout.json").exists() else {}
        print(f"sound: {work / 'sound.wav'} (gain {build_sound(folder, spec, lay, work):+.1f} dB)")
        return
    if "--draft" in a:
        run(blender + ["--quality", "draft", "--stills", a[a.index("--draft") + 1]])
        ims = stack_stills(work, spec)
        if lanes:  # the lanes with their labels and counters, as the finished frame will show them
            over = label_frames(spec, json.loads((work / "layout.json").read_text(encoding="utf-8")), None)
            times = [float(x) for x in a[a.index("--draft") + 1].split(",")]
            done = []
            for im, tt in zip(ims, sorted(times)):
                full = im.resize((W, H), Image.LANCZOS).convert("RGBA")
                full.alpha_composite(over(tt))
                d = ImageDraw.Draw(full)
                d.rectangle([0, H - 64, 210, H], fill=(0, 0, 0, 255))
                d.text((12, H - 56), f"{tt:.1f} s", font=font(44), fill=(255, 255, 255, 255))
                done.append(full.convert("RGB").resize((W // 2, H // 2), Image.LANCZOS))
            ims = done
        cols = min(4, len(ims)); rows = math.ceil(len(ims) / cols)
        sheet = Image.new("RGB", (ims[0].width * cols, ims[0].height * rows))
        for i, im in enumerate(ims):
            sheet.paste(im, ((i % cols) * im.width, (i // cols) * im.height))
        sheet.save(work / "draft_sheet.jpg", quality=90)
        print("draft sheet:", work / "draft_sheet.jpg")
        return
    if "--post" not in a:
        quality = a[a.index("--quality") + 1] if "--quality" in a else "laptop"
        print("rendering every frame in Blender; this takes a while", flush=True)
        subprocess.run(blender + ["--quality", quality], check=True)
    layout_file = work / "layout.json"
    if not lanes and "events" not in json.loads(layout_file.read_text(encoding="utf-8")):
        run(blender + ["--quality", "draft", "--layout-only"])
    layout = json.loads(layout_file.read_text(encoding="utf-8"))
    n = int(round(spec["seconds"] * FPS))
    dirs = [f"frames_{k}" for k in lanes] or ["frames"]
    for d in dirs:
        got = len(list((work / d).glob("f_*.jpg")))
        if got < n:
            sys.exit(f"ERROR: {d}: {got} frames rendered, {n} needed. Run without --post.")
    label_frames(spec, layout, work / "labels")
    gain = build_sound(folder, spec, layout, work)
    final = out / f"{spec['slug']}.mp4"
    ins = []
    for d in dirs:
        ins += ["-framerate", str(FPS), "-i", f"{d}/f_%05d.jpg"]
    k = len(dirs)
    stack = "".join(f"[{i}:v]" for i in range(k)) + f"vstack=inputs={k}[s];[s]" if k > 1 else "[0:v]"
    fc = f"{stack}{POST}[p];[p][{k}:v]overlay=format=auto,scale={W}:{H}:flags=lanczos,format=yuv420p[v]"
    run(FF + ins + ["-framerate", str(FPS), "-i", "labels/l_%05d.png", "-i", "sound.wav", "-filter_complex", fc, "-map", "[v]", "-map", f"{k + 1}:a",
                    "-r", str(FPS), "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
                    "-t", f"{spec['seconds']:.3f}", str(final)], cwd=work)
    run(FF + ["-i", str(final), "-vf", f"fps=1/{spec['seconds'] / 12:.3f},scale=270:-1,tile=6x2", "-frames:v", "1", str(out / "sheet.jpg")])
    (out / "caption.txt").write_text(spec["caption"] + "\n", encoding="utf-8")
    print(f"OK: {final}  {spec['seconds']:.1f}s  (sound gain {gain:+.1f} dB)\ncheck sheet: {out / 'sheet.jpg'}\ncaption: {out / 'caption.txt'}")


if __name__ == "__main__":
    main()
