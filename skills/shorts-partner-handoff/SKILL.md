---
name: shorts-partner-handoff
description: The exchange protocol between the writer and the renderer/kit-builder partner - what gets sent (story files, series folders, reference reels, notes), what comes back (finished videos, caption files, kit changes), folder and zip naming, and the review loop. Use when packaging work to send to the partner, when receiving a zip from them, or when merging their kit changes.
---

# Partner hand-off

## Writer -> renderer ("job" zip)
`JOB_<series-or-ID>_<yyyy-mm-dd>.zip` containing:
- `shorts\<ID>\story.json` for every episode (and `series\<name>\` if the series generator is used)
- `NOTES.md`: what is new (new characters/sets/scenes needed, with reference images or reel links), priority order, deadline
- optional `refs\` (reference reels or stills for a new look)
Nothing else: no work folders, no models.

## Renderer does
1. Unzip into the kit root (stories only overwrite stories).
2. If NOTES asks for new characters/sets/scenes: add them (`shorts-kit`), look-test, keep a list of what changed.
3. `RUN_BATCH.ps1 -Pattern '<IDs>'` overnight.
4. Review every video at phone size; re-render only broken shots (delete `work\frames\sNN\` and run again - everything else is cached).

## Renderer -> writer ("result" zip)
`RESULT_<series>_<yyyy-mm-dd>.zip` containing:
- `out\<ID>.mp4` + `out\<ID>.txt` (caption/hashtags) for each episode
- `CHANGES.md`: kit changes (new cast entries, sets, scenes, bug fixes) and any story lines changed and why
- `kit_patch\`: the changed kit files (`kit\*.py`, `RUN_*.ps1`) so both kits stay identical
Large videos: share by drive link instead of chat (chat upload limit ~30 MB).

## Keeping two kits in sync
- The kit folder is the single source of truth; merge `kit_patch\` files over your kit, then rebuild the plugin package (`BUILD_PACKAGE.ps1`) so your Claude's skills match.
- Never edit the same kit file on both sides in the same week; the renderer owns `kit\`, the writer owns `shorts\` and `series\`.
- `config.json` is per machine and never shared.

## Review loop
Writer watches each Short and answers per episode: OK / fix list (shot id + what). Small fixes = renderer re-renders shots; script fixes = writer edits story.json and resends just that file.
