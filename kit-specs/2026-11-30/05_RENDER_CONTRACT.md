# 05: Render contract: what the owner must be able to do

The owner does not want to code. When a kit is delivered, all of these must be true.

## Commands (from any terminal)
```powershell
# one episode
powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\shorts-kit\RUN_SHORT.ps1 -Short T10_inside_mall -NoPause -NoResume
# a whole series overnight, queued after whatever is rendering
powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\shorts-kit\QUEUE_AFTER_BATCH.ps1 -Shorts T10_inside_mall,T11_roblox_except_me
# re-do only broken shots (new seed or re-render), keeping everything else cached
powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\shorts-kit\REDO_SHOTS.ps1 -Short P01_puddle -Shots 4,7
```
- **Routing:** `RUN_SHORT.ps1` picks the kit from `story.json` → `look` (`town2`, `pals`, `double`, `decide`). Old looks are unchanged.
- **One-time setup:** each kit lists its new model downloads and Python packages in `setup\SETUP.ps1 -InstallMissing`. That includes the image model, Rhubarb, RIFE, Real-ESRGAN, Depth-Anything v2, the SFX library and `clips.blend`. Nothing else should need installing by hand.
- **Resume and power cuts:** every step resumes. A power cut reopens queues through `RESUME_ON_BOOT.ps1`, which already works.

## Outputs (copied to OneDrive `renders\` by `copy_to`)
For each episode:

| File | What it is |
|---|---|
| `<ID>.mp4` | full mix |
| `<ID>_nomusic.mp4` | voice + SFX only, for adding trending audio in-app |
| `<ID>.txt` | caption, hashtags, the "send this to" line or the vote words, and an AI-disclosure note where needed |
| `<ID>_board.jpg` | 6×4 contact sheet, so the owner can judge it from the laptop |
| `<ID>_qa.txt` | QA summary, from `00` §I |
| `<ID>_short.mp4` | PALS only: the 20-25 s cut |

## Progress, without Claude
Keep writing `renders\RENDER_STATUS.txt` and `RENDER_PROGRESS.txt`, as now. For AI-video kits, add a per-shot line: "P01 shot 7/15 (Wan) 4 min".

## Global quality gates (fail or flag in `_qa.txt`)
- **Loudness:** −14 LUFS ±1, true peak ≤ −1 dBTP.
- **Words:** narration word error rate 0 against the script.
- **Picture:**
  - no frozen 1 s windows;
  - 10% or less of pixels clipped;
  - captions inside the safe area: top 220 px and bottom 380 px clear, 60 px side margins.
- **Length:**
  - at least 61 s for monetised cuts;
  - frame 1 has the flash, slam and impact;
  - the hook is spoken or shown within 2 s.
- **Story lint:** passes (`00` §A2).

## Hand-back (per `shorts-partner-handoff`)
`RESULT_kits_<yyyy-mm-dd>.zip` containing:
- `kit_patch\` with the changed files;
- `CHANGES.md`;
- one proof video per kit;
- the new skills: `shorts-variant-t2-town`, `-p-pals`, `-x-double-it`, `-y-you-decide`.

Then run `BUILD_PACKAGE.ps1` so the shorts-studio plugin matches, and push to GitHub.
