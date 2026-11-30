"""Expand authoring/spec_v2.py (seven Shorts, seven looks) into frame-exact jobs the GPU job runs unchanged.

    python authoring/build_v2.py                 every Short -> job/films/<ID>.json, docs/shotlists/<ID>.md, index.json
    python authoring/build_v2.py V03             one Short
    python authoring/build_v2.py --vo auto       re-lock shot lengths to each Short's recorded voice (work/<ID>/vo)
    python authoring/build_v2.py --live V03      v3: that Short in the live-action film look (no ids = all seven);
                                                 its captions, voice and cut times stay. To keep it, set look= in spec_v2.py

The film JSON has the same shape as v1 (style "A", so run_job/supervisor/stitch/progress run it), plus:
    look        the look id (authoring/looks.py); the stitch reads post filter, captions, tag and title styles from it
    look_style  the look's stitch settings, copied in so the job needs no authoring files
    hook_title  the on-screen hook text for the first seconds
    shots[].tag "NAME|identifier" name tag (or THEORY)
"""
import json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PKG = ROOT.parent
sys.path.insert(0, str(ROOT))
import build as B          # noqa: E402  (v1 helpers: models, camera ops, seeds, clip lengths)
import looks as LK         # noqa: E402
import spec_v2 as SP       # noqa: E402

FPS, OUT_W, OUT_H, OVERSCAN = B.FPS, B.OUT_W, B.OUT_H, B.OVERSCAN
PLAN_WPS = 2.9             # clearer than v1's 3.2: the user could not follow v1
SECONDARY = {"CASTLE": "green banners stir and torches flicker", "CASTLE_EXT": "banners ripple and snow falls",
             "LATVERIA": "snow falls gently", "COLLEGE": "papers flutter and sparks fly", "MONASTERY": "embers drift",
             "CITY_SKY": "clouds drift past the giant planet", "SPACE": "stars drift slowly", "END_OF_TIME": "glowing threads sway",
             "RETRO_CITY": "a monorail glides past", "MANSION_RUINS": "smoke drifts", "BATTLEFIELD": "dust and embers blow",
             "HOME": "steam rises from cups", "DANCE_1940s": "lamp light flickers", "NYC": "traffic moves in the background",
             "TVA": "papers drift", "PORTALS": "blue smoke swirls", "STUDIO": "dust floats in the spotlight"}
TOKEN = re.compile(r"\b[A-Z][A-Z_0-9]{2,}\b")


def cast_of(look, k):
    """(identity, pointer) of a character. A look may carry its own for some characters (L8_brick writes each one as
    a minifigure, part by part); every other look and character uses the look-neutral ones in spec_v2.CAST."""
    return (LK.LOOKS[look].get("cast", {}) if look else {}).get(k) or SP.CAST[k]


def describe(text, look=None, pointer=True):
    """Cast ids -> short pointers, set ids -> short names; doubled words collapsed ("snowy snowy village" -> "snowy village")."""
    def rep(m):
        k = m.group(0)
        if k in SP.CAST:
            return cast_of(look, k)[1]
        if k in SP.SETS:
            return SP.SETS[k][1]
        return k
    out = TOKEN.sub(rep, text)
    for _ in range(3):
        out = re.sub(r"\b(\w+) \1\b", r"\1", out)
    out = re.sub(r"\b(his|her|their) (the|a) ", r"\2 ", out)
    return out


def who_is_who(text, look):
    ids = list(dict.fromkeys(ids_in(text, SP.CAST)))
    if not ids:
        return ""
    fig = LK.LOOKS[look]["figure"].rstrip(", ")
    parts = [f"{cast_of(look, k)[1][0].upper() + cast_of(look, k)[1][1:]} is {cast_of(look, k)[0]}." for k in ids]
    line = LK.LOOKS[look].get("figure_line") or f"Every character is drawn as {fig}."     # v3: live action is not "drawn"
    return " ".join(parts) + " " + line


def ids_in(text, table):
    return [k for k in TOKEN.findall(text) if k in table]


def build(ep, vo_dir=None, look=None):
    look = look or ep["look"]
    L = LK.LOOKS[look]
    bpm = L["bpm"]
    beat_f = int(round(FPS * 60 / bpm))
    assert abs(FPS * 60 / bpm - beat_f) < 1e-6, f"{look}: bpm {bpm} is not a whole number of frames"
    rec = B.voice_wavs(vo_dir)
    warns, shots, stills, clips = [], [], [], []
    f = 0
    for n, s in enumerate(ep["shots"], 1):
        sid = f"{ep['id']}_S{n:02d}"
        vo = s["vo"]
        speaker = "DOOM" if vo.startswith("[DOOM]") else "NARRATOR"
        vo_text = vo.replace("[DOOM]", "").strip()
        nw = len(B.words(vo_text))
        beats = s["beats"]
        need = rec[sid] + 0.25 if sid in rec else ((nw / PLAN_WPS + 0.2) if nw else 0)
        if s["source"] == "card":
            need = max(need, 1.2)
        nb = max(beats, math.ceil(need * FPS / beat_f))
        if nb != beats:
            warns.append(f"NOTE {sid}: {beats} -> {nb} beats so the line fits")
        dur_f = nb * beat_f
        f0, f1 = f, f + dur_f
        z0, z1, roll = B.CAM[s["cam"]]
        mood = s["look"]
        shot = dict(id=sid, n=n, f0=f0, f1=f1, frames=dur_f, beats=nb, tc_in=B.tc(f0), tc_out=B.tc(f1), size=s["size"],
                    camera=dict(op=s["cam"], zoom_from=z0, zoom_to=z1, roll_deg=roll, ease="cubic_in_out", overscan=OVERSCAN),
                    source=s["source"], look=mood, does=s["does"], tag=s.get("tag", ""),
                    cast=ids_in(s["does"], SP.CAST), sets=ids_in(s["does"], SP.SETS),
                    vo=dict(text=vo_text, speaker=speaker, words=nw), note="")
        sfx = []
        for item in filter(None, [x.strip() for x in s.get("sfx", "").split(",")]):
            name, _, at = item.rpartition("@")
            try:
                fr = f0 + int(round(float(at) * beat_f))
            except ValueError:
                name, fr = item, f0
            sfx.append(dict(name=name, frame=min(fr, f1 - 1)))
        shot["sound"] = dict(sfx=sfx, music=s.get("music", ""))
        shot["captions"] = dict(mode="card" if s["source"] == "card" else "word", words=[])
        if s["source"] in ("wan", "plate", "hero"):
            hero = s["source"] == "hero"
            desc = describe(s["does"], look) + ". " + who_is_who(s["does"], look)
            setting = " ".join(f"Setting: {SP.SETS[k][0]}." for k in shot["sets"])
            prompt = f"{B.SIZE_WORDS[s['size']].capitalize()}: {desc} {setting} {LK.still_style(look, mood, hero)}".replace("  ", " ")
            lead = L.get("lead") if shot["cast"] else L.get("lead_empty", L.get("lead"))
            if lead:                               # a look can open every start-frame prompt with what the picture IS
                prompt = lead + " " + prompt
            kf = f"KF_{sid}"
            stills.append(dict(id=kf, shot=sid, source="wan5b", seed=B.seed(ep["id"], sid, "still"),
                               width=int(OUT_W * OVERSCAN), height=int(OUT_H * OVERSCAN), blender=None,
                               wan5b=dict(B.WAN5B, prompt=prompt, negative=LK.negative(look, True), seed=B.seed(ep["id"], sid, "5b")),
                               prompt=prompt))
            shot["still"] = kf
            if len(prompt.split()) > 160:
                warns.append(f"WARN {sid}: still prompt is {len(prompt.split())} words")
        if s["source"] in ("wan", "hero"):
            length, too_long = B.wan_len(dur_f + 2 * B.HANDLE_F)
            sec = next((SECONDARY[k] for k in shot["sets"] if k in SECONDARY), "the background drifts very slightly")
            action = describe(s["does"], look)
            cprompt = f"{action[0].upper() + action[1:]}. {sec.capitalize()}. Static camera. {L['clip']}"
            if too_long:
                warns.append(f"NOTE {sid}: {dur_f / FPS:.2f} s is longer than one 81-frame clip; the stitch holds the tail")
            clip = dict(id=f"CL_{sid}", shot=sid, still=f"KF_{sid}", seed=B.seed(ep["id"], sid, "clip"),
                        length=length, head_drop=int(B.HEAD_S * B.WAN["fps"]), handle_frames=B.HANDLE_F,
                        retime="mci_16_to_24", upscale_to=[int(OUT_W * OVERSCAN), int(OUT_H * OVERSCAN)],
                        prompt=cprompt, negative=LK.negative(look), takes=1,  # second takes on request only (--takes 2); the stitch uses take 1 unless picked
                        **{k: B.WAN[k] for k in ("model_high", "model_low", "lora_high", "lora_low", "vae", "text_encoder",
                                                  "steps", "split", "cfg", "shift", "sampler", "scheduler", "width", "height", "fps")})
            clips.append(clip)
            shot["clip"] = clip["id"]
        shots.append(shot)
        f = f1
    total = f
    assert shots[0]["f0"] == 0 and all(a["f1"] == b["f0"] for a, b in zip(shots, shots[1:])), f"{ep['id']}: shots do not tile"
    nwords = sum(s["vo"]["words"] for s in shots)
    if not 120 <= nwords <= 220:
        warns.append(f"WARN: {nwords} words of narration (aim 140-200)")
    film = dict(
        id=ep["id"], slug=ep["slug"], title=ep["title"], style="A", look=look, structure=ep["structure"],
        release=ep.get("release") or "2026-12-%02d" % ep["order"], fps=FPS, size=[OUT_W, OUT_H], overscan=OVERSCAN, tempo_bpm=bpm, beat_frames=beat_f,
        frames=total, duration_s=round(total / FPS, 3), hook_line=shots[0]["vo"]["text"], hook_title=ep["hook_title"],
        narrator="NARRATOR", voice=L["voice"], second_voices={"DOOM": dict(kokoro="bm_george", speed=0.9)},
        facts=[SP.__doc__.split("Facts used")[1].strip()],
        look_style={"name": L["title"], "post": L["post"], "captions": L["captions"], "tag": L["tag"], "hookbox": L["hookbox"],
                    **{k: L[k] for k in ("step", "retime") if k in L}},       # stop-motion looks only (L8_brick)
        style_lock=dict(still={m: LK.still_style(look, m) for m in L["moods"]}, hero=L["hero"],
                        negative=LK.negative(look), negative_still=LK.negative(look, True)),
        stills=stills, clips=clips, shots=shots,
        budget=dict(shots=len(shots), stills_blender=0, stills_wan5b=len(stills), clips=len(clips),
                    clip_takes=sum(c["takes"] for c in clips), model_frames=sum(c["length"] * c["takes"] for c in clips),
                    est_gpu_minutes=round(len(stills) * 0.35 + sum(c["takes"] * 3.6 for c in clips), 0), narration_words=nwords,
                    est_note="measured on this 5060 Ti at 150 W: ~20 s a start frame, ~3.6 min a clip"),
        checks=dict(tiles=True, warnings=warns))
    return film


def main():
    args = sys.argv[1:]
    vo = None
    if "--vo" in args:
        vo = args[args.index("--vo") + 1]
        args = [a for a in args if a not in ("--vo", vo)]
    as_live = "--live" in args                 # v3: build these Shorts in the live-action film look instead of their own
    args = [a for a in args if a != "--live"]
    eps = [e for e in SP.EPISODES if not args or e["id"] in args]
    fd, sd = PKG / "job" / "films", PKG / "docs" / "shotlists"
    fd.mkdir(parents=True, exist_ok=True); sd.mkdir(parents=True, exist_ok=True)
    index = []
    for ep in eps:
        d = vo
        if vo == "auto":
            p = PKG / "work" / ep["id"] / "vo"
            d = str(p) if p.exists() else None
        film = build(ep, d, LK.live_id(ep["look"]) if as_live else None)
        (fd / f"{ep['id']}.json").write_text(json.dumps(film, indent=1, ensure_ascii=False), encoding="utf-8")
        b = film["budget"]
        print(f"{film['id']} {film['look']:12s} {film['duration_s']:5.1f} s {b['shots']:2d} shots {b['clips']:2d} clips "
              f"{b['narration_words']:3d} words ~{b['est_gpu_minutes']:.0f} GPU min  {len(film['checks']['warnings'])} notes")
        for w in film["checks"]["warnings"]:
            if w.startswith("WARN"):
                print("   ", w)
        index.append(dict(id=film["id"], title=film["title"], release=film["release"], style="A", look=film["look"],
                          structure=film["structure"], duration_s=film["duration_s"], frames=film["frames"],
                          **{k: b[k] for k in ("shots", "clips", "model_frames", "est_gpu_minutes")}))
    if args and (fd / "index.json").exists():      # v3: one Short rebuilt -> its row in the index is brought up to date too
        old = json.loads((fd / "index.json").read_text(encoding="utf-8"))
        new = {e["id"]: e for e in index}
        old["episodes"] = [new.get(e["id"], e) for e in old["episodes"]]
        old["episodes"] += [e for k, e in new.items() if k not in {x["id"] for x in old["episodes"]}]   # a new Short gets a row
        (fd / "index.json").write_text(json.dumps(old, indent=1), encoding="utf-8")
    if not args:
        (fd / "index.json").write_text(json.dumps(dict(episodes=index, later=[]), indent=1), encoding="utf-8")
        print(f"\nTOTAL {len(index)} Shorts, {sum(e['clips'] for e in index)} clips, ~{sum(e['est_gpu_minutes'] for e in index) / 60:.1f} GPU hours")


if __name__ == "__main__":
    main()
