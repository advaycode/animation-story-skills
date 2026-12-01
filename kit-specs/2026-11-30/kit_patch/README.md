# kit_patch (30 Nov 2026)
These are overlay fixes already live on the owner's PC. Copy them over `C:\AI\shorts-kit\kit\`.
- **`post.py`:** the "bar" HUD for the town series. One scene-tinted top bar holds the series name, the counter and the PART chip, with an adaptive scrim and measured layout, so nothing overlaps. Turn it on with `story.hud_style`; it's the default when `caption_mode` is `word`.
- **`sim_post.py`:**
  - The countdown uses real clock formats.
  - The part label is right-aligned on the readout row.
  - A soft adaptive shade sits behind the readout and the captions.
  - The accent red is brighter.

See `00_SHARED_UPGRADES.md` §G2.
