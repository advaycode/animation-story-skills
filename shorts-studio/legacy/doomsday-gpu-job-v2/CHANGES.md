# Changes

## V10: the partner's LEGO add-on (second pass), merged 2026-11-29
The partner's `doomsday-V08-lego-addon-2.zip` calls this Short V08. Here V08 was already the live-action 35mm Short,
so it is **V10**, and it renders right after V09 (release key 2026-12-01c).
- authoring\looks.py: the partner's add-on 2 file. It adds look L8_brick (minifigures written part by part in `cast`,
  `lead`/`lead_empty` prompt openers, NEG_BRICK, step=2, retime=nearest, post=brick). Every other look is unchanged.
- authoring\build_v2.py: only the partner's `cast_of()`, `lead`, and step/retime in `look_style`. Kept here: takes=1
  (the add-on has second takes on close-ups) and the release override. Also new: a one-Short build adds a new row to
  index.json.
- authoring\spec_v2.py: the partner's episode, unchanged except id V10, order 10 and release 2026-12-01c.
- authoring\make_skills.py: slug v10-brick-three-clues and the "three clues" structure.
- job\stitch.py, job\look_fx.py: the partner's files (stop-motion hold on twos, real-frame retime, brick filter, and
  the fix for long three-word captions running off the frame, which also reaches V02 and V03).
- NOT taken: the add-on's spec_v2.py episode list (it turns V01/V02 live and drops V09), its index.json, START_HERE.md.
- Checked: V01-V09 films are byte-for-byte unchanged. V10's prompts, negatives, lines, cut times and look_style are
  the same as the add-on's V08.json (seeds differ, because they come from the id).
- Not rendered before this run.
- restart_at_clip.ps1: restarted the render at a clip boundary so V10 joins the queue.

## Merge of the partner's version 3 into the running v2 job (2026-11-29)
- authoring\looks.py: partner's v3 (NEG_CORE / NEG_LIVE split, live() looks L1_live..L7_live, figure_line). The seven
  drawn looks are unchanged: V01-V07 rebuild byte-for-byte the same.
- authoring\spec_v2.py: V01/V02 keep L1_blocky / L2_faceted. NEW V08 (= V01 in L1_live) and V09 (= V02 in L2_live).
- authoring\build_v2.py: partner's v3 (figure_line, --live, index row update), with takes=1 kept.
- authoring\make_skills.py: partner's slugs, renamed to v8/v9.
- job\run_job.py: partner's v3 (a start frame made from an older prompt is remade).
- setup.ps1: partner's v3 (also finds ComfyUI via doomsday-gpu-job-v1/-v2).
- NOT taken: the partner's progress.py (its stitch estimate of 20 min; measured is about 4) and second takes.
- New: queue_after.ps1, and keep_awake.ps1 also stays on while queue_after.ps1 waits.

## Speed-ups (2026-11-29, no change to the pictures)
- Second takes off (takes=1): the stitch used take 1 unless picked, so 16 renders were never seen.
- supervisor.py --parallel-stitch: each Short stitches on the CPU while the next one renders.

## Partner's own v3 notes
See the partner's CHANGES.md in doomsday-gpu-job-v3.zip (Downloads).
