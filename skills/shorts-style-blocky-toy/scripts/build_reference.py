"""Expand episodes/spec.py into frame-exact GPU jobs.

    python authoring/build.py                     every episode -> job/films/<ID>.json and docs/shotlists/<ID>.md
    python authoring/build.py A01                 one episode
    python authoring/build.py A01 --vo work/A01/vo  re-lock shot lengths to the recorded voice (one wav per shot)

Writes per episode:
    jobs/<ID>/film.json      the job: every shot with frames, camera op, still + clip requests, captions, sound
    jobs/<ID>/shotlist.md    the same, for people
    jobs/<ID>/vo_lines.json  one line per shot for the TTS stage (voice settings included)
    jobs/<ID>/captions.srt   planned word-by-word captions (re-timed from the real voice by the stitch)
and jobs/index.json (release order, budgets) and jobs/plan_data.json (for the shareable plan page).

Refuses to write a job whose shots do not tile its frames exactly, and prints a WARN for any shot whose
narration is too fast to say in its length (more than 3.2 words a second).
"""
import json, math, re, sys, hashlib, os, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent          # authoring/
PKG = ROOT.parent                                # the job package
sys.path.insert(0, str(ROOT))
import spec  # noqa: E402

FPS = 24
OUT_W, OUT_H = 1080, 1920
OVERSCAN = 1.20                          # every picture is made 20% larger than delivery so the stitch can move
WAN = dict(                              # proven 5060 Ti profile (film-knowledge docs 14/15)
    model_high="wan2.2_i2v_high_noise_14B_fp8_scaled", model_low="wan2.2_i2v_low_noise_14B_fp8_scaled",
    lora_high="wan2.2_i2v_lightx2v_4steps_lora_v1_high_noise", lora_low="wan2.2_i2v_lightx2v_4steps_lora_v1_low_noise",
    vae="wan_2.1_vae", text_encoder="umt5_xxl_fp8_e4m3fn_scaled",
    steps=4, split=2, cfg=1.0, shift=5.0, sampler="euler", scheduler="simple",
    width=576, height=1024, fps=16, max_frames=81)
WAN5B = dict(model="wan2.2_ti2v_5B_fp16", vae="wan2.2_vae", text_encoder="umt5_xxl_fp8_e4m3fn_scaled",
             steps=20, cfg=5.0, shift=8.0, sampler="uni_pc", scheduler="simple", width=704, height=1280, frames=1)
HEAD_S = 0.25                            # model's first frames settle; thrown away
HANDLE_F = 8                             # output frames kept past both ends of a clip for transitions
PLAN_WPS = 3.2                           # planned narration speed = the reference reels' measured average (231 words / 72 s)

STYLE_A = {
 "day":    "stylized low-poly 3D toy-town render, blocky toy characters with cube heads and simple painted faces, smooth matte plastic, soft warm global illumination, pastel colours, shallow depth of field, clean vertical composition",
 "night":  "stylized low-poly 3D toy-town render at night, blocky toy characters with cube heads and simple painted faces, matte plastic, cool blue moonlight and warm window glow, soft shadows, shallow depth of field, vertical composition",
 "dark":   "stylized 3D render, dark winter night, snow, deep green and charcoal palette, strong green rim light and volumetric green glow, high contrast, cinematic, shallow depth of field, vertical composition",
 "memory": "stylized low-poly 3D toy render, warm golden memory light, soft focus, gentle vignette, blocky toy characters with simple painted faces, vertical composition",
}
HERO_A = "detailed stylized 3D character render, game-cinematic quality, heavy cloth and riveted metal, dramatic rim lighting, volumetric light, vertical composition"
CLIP_TAIL = {"day": "Low-poly toy-town 3D animation, soft light, smooth motion.",
             "night": "Low-poly toy-town 3D animation at night, soft moonlight, smooth motion.",
             "dark": "Stylized 3D animation, snowy night, green glow, cinematic, smooth motion.",
             "memory": "Low-poly toy 3D animation, warm golden light, gentle motion."}
NEG_A = ("photorealistic, realistic human skin, pores, realistic human face, uncanny, deformed, extra limbs, extra fingers, "
         "bad anatomy, blurry, low quality, jpeg artifacts, watermark, logo, emblem, text, letters, subtitles, "
         "flickering, morphing, melting, camera movement, zoom, pan")
NEG_A_STILL = NEG_A.replace(", camera movement, zoom, pan", "") + ", collage, border, frame, split screen"
SECONDARY = {  # one clause of background life per set (doc 14: secondary motion sells the frame)
 "TOWN_SQUARE": "bunting flutters gently and background townsfolk shift their weight",
 "RADIO_TOWER": "grass sways and a thin wisp of cloud drifts behind the tower",
 "BOOTH": "dust motes drift in the window light", "WORKSHOP": "loose papers flutter and a coil hums with faint sparks",
 "STAGE": "confetti drifts down slowly", "GATE": "snow falls steadily", "SNOW_ROAD": "snow falls and the scarf blows in the wind",
 "RIDGE_CASTLE": "green banners ripple and snow falls", "WALL_STARS": "leaves skitter along the ground",
 "BATTLEFIELD": "dust and embers drift", "CLOCK_TOWER": "pigeons flap past the clock face", "TIME_OFFICE": "papers drift from a desk",
 "END_CASTLE": "stars twinkle slowly", "LOOM": "golden threads ripple", "RIVER": "the water ripples and reflections shimmer",
 "RETRO_TOWN": "the monorail glides past in the distance", "RETRO_HOME": "a lamp's light flickers very faintly",
 "CITY": "distant traffic lights blink", "DARK_ROOM": "the lamp flickers very faintly", "SCHOOL_HILL": "autumn leaves drift down",
 "VOID": "sand blows across the dunes",
}
SIZE_WORDS = {"EWS": "extreme wide shot", "WS": "wide shot", "MS": "medium shot", "MCU": "medium close-up",
              "CU": "close-up", "ECU": "extreme close-up", "INS": "insert close-up of the detail", "CARD": "title card"}
CAM = {  # stitch camera ops on the overscanned picture: zoom from -> to, roll degrees, eased cubic in-out
 "static": (1.00, 1.00, 0.0), "push_s": (1.00, 1.05, 0.0), "push_m": (1.00, 1.10, 0.0), "push_f": (1.00, 1.18, 0.0),
 "pull_s": (1.05, 1.00, 0.0), "pull_m": (1.10, 1.00, 0.0), "pull_f": (1.18, 1.00, 0.0),
 "roll_l": (1.02, 1.06, -2.0), "roll_r": (1.02, 1.06, 2.0),
}
TOKEN = re.compile(r"\b[A-Z][A-Z_]{2,}\b")


def tc(f):
    s, fr = divmod(f, FPS)
    return f"{s // 60:02d}:{s % 60:02d}:{fr:02d}"


def seed(*parts):
    return int(hashlib.sha1("|".join(map(str, parts)).encode()).hexdigest()[:8], 16) % 2_000_000_000


def wan_len(out_frames):
    sec = out_frames / FPS + HEAD_S
    n = math.ceil(sec * WAN["fps"])
    n = n + ((1 - n) % 4)                # (n - 1) % 4 == 0
    return min(n, WAN["max_frames"]), n > WAN["max_frames"]


def words(t):
    return re.findall(r"[A-Za-z0-9']+", t.replace("[REED]", ""))


def ids_in(text, table):
    return [t for t in dict.fromkeys(TOKEN.findall(text)) if t in table]


SET_SHORT = {"TOWN_SQUARE": "town square", "RADIO_TOWER": "radio tower", "BOOTH": "phone booth", "VICTOR_ROOM": "small bedroom",
             "WORKSHOP": "attic workshop", "STAGE": "school stage", "GATE": "town gate", "SNOW_ROAD": "snowy road",
             "RIDGE_CASTLE": "castle ridge", "WALL_STARS": "wall of painted stars", "BATTLEFIELD": "battlefield",
             "CLOCK_TOWER": "clock tower", "TIME_OFFICE": "time office", "END_CASTLE": "castle at the end of time",
             "LOOM": "giant glowing loom machine", "RIVER": "river", "RETRO_TOWN": "retro town", "RETRO_HOME": "retro living room",
             "CITY": "city", "DARK_ROOM": "dark little room", "SCHOOL_HILL": "school on the hill", "VOID": "desert of forgotten things"}


def describe(text, cast, short_sets=True):
    """Replace cast ids with their description (full for stills, a short pointer for clips) and set ids with a short name."""
    def rep(m):
        k = m.group(0)
        if k in cast:
            return cast[k]
        if k in spec.SETS_A:
            return SET_SHORT.get(k, k.lower().replace("_", " "))
        return k.lower().replace("_", " ")
    return TOKEN.sub(rep, text)


POINTER = {  # short pointers for clip prompts (doc 14: point at the subject, the still already describes it)
 "PRIYA": "the girl in the yellow raincoat", "MARCUS": "the boy in glasses and a red sweater", "GUS": "the small boy with orange hair",
 "VICTOR_KID": "the small boy in the green scarf", "VICTOR_TEEN": "the lanky teen in the green scarf", "VICTOR_HOOD": "the hooded figure in green",
 "MOTHER": "the woman in the green shawl", "REED_TEEN": "the tall teen in the blue sweater", "REED_ADULT": "the tall man in the blue jumpsuit",
 "DOOM": "the armoured figure in the iron mask and green cloak", "TONY": "the man in red-and-gold armour", "PETER_KID": "the boy in the red hoodie",
 "PETER_TEEN": "the teen in the red-and-blue suit", "THANOS": "the purple giant", "LOKI": "the slim man in the green coat",
 "LOKI_KING": "the crowned figure in the green robe", "MOBIUS": "the grey-haired man in the brown suit", "CLERK": "the grey-uniformed clerk",
 "PURPLE_MAN": "the smiling man in the purple robe", "SYLVIE": "the blond woman in the dark cape", "STRANGE": "the man in the red cape",
 "STRANGE_DARK": "the pale man in the black cape", "CLEA": "the woman in the starry cloak", "REED": "the tall man in the blue suit",
 "SUE": "the blond woman in the blue suit", "JOHNNY": "the young man in the blue suit", "BEN": "the big man made of orange rock",
 "FRANKLIN": "the toddler", "SURFER": "the silver surfer", "GALACTUS": "the colossal horned giant", "VALENTINA": "the woman in the white blazer",
 "YELENA": "the blond woman in the black vest", "RED_GUARDIAN": "the bearded man in the red suit", "WALKER": "the man with the round shield",
 "GHOST": "the flickering hooded figure", "BUCKY": "the man with the metal arm", "BOB": "the shy blond man in the gown",
 "SENTRY": "the glowing man in gold and white", "CHARLES": "the bald man in the wheelchair", "ERIK": "the old man in the red cape and helmet",
 "CYCLOPS": "the man with the red visor", "MYSTIQUE": "the blue-skinned woman", "NIGHTCRAWLER": "the blue man with a tail",
 "BEAST": "the big blue furry man", "GAMBIT": "the man in the trench coat", "DEADPOOL": "the man in the red mask",
 "WOLVERINE": "the man in the yellow suit with claws",
}
missing = set(spec.CAST_A) - set(POINTER)
assert not missing, f"add clip pointers for {missing}"


def voice_wavs(vo_dir):
    """Recorded voice per shot: <vo_dir>/<shot id>.wav -> seconds."""
    out = {}
    if not vo_dir:
        return out
    for p in Path(vo_dir).glob("*.wav"):
        with wave.open(str(p)) as w:
            out[p.stem] = w.getnframes() / w.getframerate()
    return out


def build(ep, vo_dir=None):
    style = ep["style"]
    bpm = 80 if style == "A" else 120
    beat_f = int(round(FPS * 60 / bpm))   # 18 or 12
    warns, shots, stills, clips = [], [], [], []
    rec = voice_wavs(vo_dir)
    f = 0
    for n, s in enumerate(ep["shots"], 1):
        sid = f"{ep['id']}_S{n:02d}"
        beats = s["beats"]
        vo = s.get("vo", "") if style == "A" else ""
        speaker = "REED" if vo.startswith("[REED]") else ep.get("narrator", "")
        vo_text = vo.replace("[REED]", "").strip()
        nw = len(words(vo_text))
        planned = beats
        if sid in rec:                     # re-lock to the real voice: smallest whole number of beats that fits
            need = rec[sid] + 0.25
        else:                              # before recording: the line must be sayable at PLAN_WPS or slower
            need = (nw / PLAN_WPS + 0.15) if nw else 0
        beats = max(beats, math.ceil(need * FPS / beat_f))
        if beats != planned:
            warns.append(f"NOTE {sid}: extended {planned} -> {beats} beats so the line fits")
        dur_f = beats * beat_f
        dur_s = dur_f / FPS
        f0, f1 = f, f + dur_f
        z0, z1, roll = CAM[s["cam"]]
        shot = dict(id=sid, n=n, f0=f0, f1=f1, frames=dur_f, beats=beats, tc_in=tc(f0), tc_out=tc(f1),
                    size=s.get("size", "MS"), camera=dict(op=s["cam"], zoom_from=z0, zoom_to=z1, roll_deg=roll,
                    ease="cubic_in_out", overscan=OVERSCAN))
        # sound effects on frames
        sfx = []
        for item in filter(None, [x.strip() for x in s.get("sfx" if style == "A" else "fx", "").split(",")]):
            name, _, at = item.rpartition("@")
            try:
                fr = f0 + int(round(float(at) * beat_f))
            except ValueError:
                name, fr = item, f0
            sfx.append(dict(name=name, frame=min(fr, f1 - 1)))
        shot["sound"] = dict(sfx=sfx, music=s.get("music", ""))
        if style == "A":
            look = s.get("look", "day")
            cast_ids = ids_in(s["does"], spec.CAST_A)
            set_ids = ids_in(s["does"], spec.SETS_A)
            shot.update(source=s["source"], look=look, does=s["does"], cast=cast_ids, sets=set_ids,
                        vo=dict(text=vo_text, speaker=speaker, words=nw), note=s.get("note", ""))
            # word-by-word captions, evenly planned over the line (the stitch re-times from whisperX on the real voice)
            caps = []
            if s["source"] == "card":
                cw = s["does"].split()
                start, span = f0 + 3, dur_f - 6
            else:
                cw = vo_text.split()
                spoken = rec.get(sid, nw / 2.7 + 0.1)
                start, span = f0 + 4, min(dur_f - 6, int(spoken * FPS))
            if cw:
                step = max(span // len(cw), 6)
                for i, w in enumerate(cw):
                    a = start + i * step
                    caps.append(dict(word=w, f0=a, f1=min(a + step, f1 - 1)))
            shot["captions"] = dict(mode="card" if s["source"] == "card" else "word", words=caps)
            desc = re.sub(r"\(stitch[^)]*\)", "", describe(s["does"], spec.CAST_A)).strip()
            setting = " ".join(f"Setting: {spec.SETS_A[k]}." for k in set_ids)
            if s["source"] in ("wan", "plate", "hero"):
                still_id = f"KF_{sid}"
                frame_words = SIZE_WORDS[shot["size"]]
                if s["source"] == "hero":
                    prompt = f"{frame_words.capitalize()}: {desc}. {setting} {HERO_A}, {STYLE_A[look]}".replace("  ", " ")
                    src = "wan5b"
                else:
                    prompt = f"{frame_words.capitalize()}: {desc}. {setting} {STYLE_A[look]}".replace("  ", " ")
                    src = "blender"
                stills.append(dict(id=still_id, shot=sid, source=src, seed=seed(ep["id"], sid, "still"),
                                   width=int(OUT_W * OVERSCAN), height=int(OUT_H * OVERSCAN),
                                   blender=dict(sets=set_ids, cast=cast_ids, framing=shot["size"], look=look,
                                                camera_note="frame for the END of the camera move; keep 20% margin for the push") if src == "blender" else None,
                                   wan5b=dict(WAN5B, prompt=prompt, negative=NEG_A_STILL, seed=seed(ep["id"], sid, "5b")),
                                   prompt=prompt))
                shot["still"] = still_id
            if s["source"] in ("wan", "hero"):
                length, too_long = wan_len(dur_f + 2 * HANDLE_F)
                sec = SECONDARY.get(next((x for x in set_ids if x in SECONDARY), ""), "the background drifts very slightly")
                # clip prompt: the action first, pointers not descriptions (the still already shows who is who)
                action = re.sub(r"\(stitch[^)]*\)", "", describe(s["does"], POINTER)).strip()
                cprompt = f"{action[0].upper() + action[1:]}. {sec.capitalize()}. Static camera. {CLIP_TAIL[look]}"
                if len(cprompt.split()) > 100:
                    warns.append(f"WARN {sid}: clip prompt is {len(cprompt.split())} words (keep under 100)")
                if too_long:
                    warns.append(f"NOTE {sid}: {dur_s:.2f} s is longer than one 81-frame clip; render 81 and let the stitch hold/slow the tail, or chain a second clip from the last frame")
                clip = dict(id=f"CL_{sid}", shot=sid, still=f"KF_{sid}", seed=seed(ep["id"], sid, "clip"),
                            length=length, head_drop=int(HEAD_S * WAN["fps"]), handle_frames=HANDLE_F,
                            retime="mci_16_to_24", upscale_to=[int(OUT_W * OVERSCAN), int(OUT_H * OVERSCAN)],
                            prompt=cprompt, negative=NEG_A, takes=2 if shot["size"] in ("CU", "ECU", "MCU") else 1,
                            **{k: WAN[k] for k in ("model_high", "model_low", "lora_high", "lora_low", "vae", "text_encoder",
                                                    "steps", "split", "cfg", "shift", "sampler", "scheduler", "width", "height", "fps")})
                clips.append(clip)
                shot["clip"] = clip["id"]
        else:  # style B: code-drawn chibi rigs, no GPU
            cast_ids = [c.strip() for c in s["cast"].split(",")]
            shot.update(source="svg_rig", cast=cast_ids, background=s["bg"], action=s["action"],
                        transition=s.get("trans", "cut"), note=s.get("note", ""))
        shots.append(shot)
        f = f1
    total = f
    assert shots[0]["f0"] == 0 and all(a["f1"] == b["f0"] for a, b in zip(shots, shots[1:])) and shots[-1]["f1"] == total, \
        f"{ep['id']}: shots do not tile the timeline"
    model_frames = sum(c["length"] * c["takes"] for c in clips)
    film = dict(
        id=ep["id"], slug=ep["slug"], title=ep["title"], style=ep["style"], release=ep.get("release"),
        fps=FPS, size=[OUT_W, OUT_H], overscan=OVERSCAN, tempo_bpm=bpm, beat_frames=beat_f,
        frames=total, duration_s=round(total / FPS, 3), hook_line=ep.get("hook_line", ""),
        narrator=ep.get("narrator"), voice=ep.get("voice"), second_voices=ep.get("second_voices", {}),
        facts=ep.get("facts", []),
        style_lock=dict(still=STYLE_A if style == "A" else None, hero=HERO_A if style == "A" else None,
                        negative=NEG_A if style == "A" else None, negative_still=NEG_A_STILL if style == "A" else None),
        stills=stills, clips=clips, shots=shots,
        budget=dict(shots=len(shots), stills_blender=sum(1 for s in stills if s["source"] == "blender"),
                    stills_wan5b=sum(1 for s in stills if s["source"] == "wan5b"), clips=len(clips),
                    clip_takes=sum(c["takes"] for c in clips), model_frames=model_frames,
                    est_gpu_minutes=round(sum(c["takes"] * (0.6 + c["length"] * 0.028) for c in clips), 0),
                    est_note="estimate for 576x1024 4-step 14B on a 5060 Ti; the job times the first clip and prints the real forecast"),
        checks=dict(tiles=True, warnings=warns),
    )
    return film


def shotlist_md(film):
    L = [f"# {film['id']} {film['title']}", "",
         f"Release {film['release']} · {film['duration_s']} s · {film['frames']} frames at {FPS} fps · {film['tempo_bpm']} BPM "
         f"(1 beat = {film['beat_frames']} frames) · {film['budget']['shots']} shots · {film['budget']['clips']} Wan clips · "
         f"{film['budget']['model_frames']} model frames", ""]
    if film["style"] == "A":
        L += [f"**Hook:** {film['hook_line']}", "", "**Facts to keep true:**"] + [f"- {x}" for x in film["facts"]] + ["",
              "| # | frames | timecode | size | source | camera | what we see | narration | sound |", "|---|---|---|---|---|---|---|---|---|"]
        for s in film["shots"]:
            snd = ", ".join(f"{x['name']}@{x['frame']}" for x in s["sound"]["sfx"])
            if s["sound"]["music"]:
                snd = (f"music: {s['sound']['music']}; " + snd).strip("; ")
            L.append(f"| {s['n']} | {s['f0']}-{s['f1'] - 1} ({s['frames']}) | {s['tc_in']} | {s['size']} | {s['source']} | {s['camera']['op']} | "
                     f"{s['does']} | {s['vo']['text']} | {snd} |")
    else:
        L += ["**Facts to keep true:**"] + [f"- {x}" for x in film["facts"]] + ["",
              "| # | frames | timecode | cast | background | action | stickers / sound | camera | music | in |", "|---|---|---|---|---|---|---|---|---|---|"]
        for s in film["shots"]:
            snd = ", ".join(f"{x['name']}@{x['frame']}" for x in s["sound"]["sfx"])
            L.append(f"| {s['n']} | {s['f0']}-{s['f1'] - 1} ({s['frames']}) | {s['tc_in']} | {', '.join(s['cast'])} | {s['background']} | "
                     f"{s['action']} | {snd} | {s['camera']['op']} | {s['sound']['music']} | {s['transition']} |")
    if film["checks"]["warnings"]:
        L += ["", "## Warnings", ""] + [f"- {w}" for w in film["checks"]["warnings"]]
    return "\n".join(L) + "\n"


def srt(film):
    def t(fr):
        ms = int(fr * 1000 / FPS)
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    out, i = [], 1
    for s in film["shots"]:
        for w in s.get("captions", {}).get("words", []):
            out.append(f"{i}\n{t(w['f0'])} --> {t(w['f1'])}\n{w['word']}\n")
            i += 1
    return "\n".join(out)


def main():
    args = sys.argv[1:]
    vo_dir = None
    if "--vo" in args:
        vo_dir = args[args.index("--vo") + 1]
        args = [a for a in args if a not in ("--vo", vo_dir)]
    eps = [e for e in spec.EPISODES if not args or e["id"] in args]
    index, plan = [], []
    for ep in eps:
        d_vo = vo_dir
        if vo_dir == "auto":               # each episode's own recorded voice, if the job has made it
            p = PKG / "work" / ep["id"] / "vo"
            d_vo = str(p) if p.exists() else None
        film = build(ep, d_vo)
        fd, sd = PKG / "job" / "films", PKG / "docs" / "shotlists"
        fd.mkdir(parents=True, exist_ok=True); sd.mkdir(parents=True, exist_ok=True)
        (fd / f"{ep['id']}.json").write_text(json.dumps(film, indent=1, ensure_ascii=False), encoding="utf-8")
        (sd / f"{ep['id']}.md").write_text(shotlist_md(film), encoding="utf-8")
        d = fd
        if film["style"] == "A":
            lines = [dict(shot=s["id"], speaker=s["vo"]["speaker"], text=s["vo"]["text"],
                          voice=(film["second_voices"].get(s["vo"]["speaker"]) or film["voice"]))
                     for s in film["shots"] if s["vo"]["text"]]
            (sd / f"{ep['id']}_captions.srt").write_text(srt(film), encoding="utf-8")
        b = film["budget"]
        print(f"{film['id']}  {film['duration_s']:6.2f} s  {film['frames']:5d} f  {b['shots']:2d} shots  {b['clips']:2d} clips  "
              f"{b['model_frames']:5d} model frames  ~{b['est_gpu_minutes']:.0f} GPU min  {len(film['checks']['warnings'])} warnings")
        for w in film["checks"]["warnings"]:
            print("   ", w)
        index.append(dict(id=film["id"], title=film["title"], release=film["release"], style=film["style"],
                          duration_s=film["duration_s"], frames=film["frames"], **{k: b[k] for k in ("shots", "clips", "model_frames", "est_gpu_minutes")}))
        plan.append(film)
    if not args:
        (PKG / "job" / "films" / "index.json").write_text(json.dumps(dict(episodes=index, later=spec.LATER), indent=1), encoding="utf-8")
        import subprocess
        subprocess.run([sys.executable, str(PKG / "job" / "make_screenplay.py")])
        tot = sum(e["est_gpu_minutes"] for e in index)
        print(f"\nTOTAL {len(index)} episodes, {sum(e['clips'] for e in index)} Wan clips, "
              f"{sum(e['model_frames'] for e in index)} model frames, ~{tot / 60:.1f} GPU hours (estimate)")


if __name__ == "__main__":
    main()
