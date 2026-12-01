# Making code-driven 3D Shorts animation rich, alive and matched to the script (Blender 5.x + local AI, late 2026)

Scope: local Windows pipeline, RTX 5060 Ti 16 GB, Blender 5.x Python/Eevee building shots from JSON specs; blocky Roblox-style characters and faceless mannequins with hand-coded keyframe loops. Researched 2026-11-30, about 20 tool calls, so some areas are covered thinly (see the Gaps sections). Craft advice that comes from general animation practice rather than a fetched source is marked as an inference.

## 1. Script-to-motion: turning each narration line into specific on-screen actions

### Takeaway
No off-the-shelf local tool maps narration to timed character acting. The workable design is a "verb -> clip" lookup driven by word timestamps (the pipeline already has these from TTS and captions). Each mapped clip is placed so its key pose lands on the stressed word, with an anticipation pose before it and a settle or overshoot after it. Text-to-motion models (section 2) can fill verbs the library does not cover.

### Cited Findings
- Roblox story channels are not procedurally animated. They are manually keyframed in Moon Animator with custom rigs, driven by a script and sound-synced timing. A freelancer listing describes "Smooth and cinematic animations (manually created using Moon Animator)" — [Fiverr listing](https://fiverr.com/japa_yuki/create-a-roblox-animation); see also [Roblox DevForum: How to make Roblox animations for trailers/YouTube](https://devforum.roblox.com/t/how-to-make-roblox-animations-for-trailersyoutube/2572053)
- Moon Animator is used to animate cameras alongside characters for cutscenes and trailers. Cutscenes are "simply timed animations" — [Roblox DevForum: How do animators manipulate the camera](https://devforum.roblox.com/t/how-do-animators-manipulate-the-camera/265201); [exitlag Moon Animator guide](https://www.exitlag.com/blog/moon-animator-roblox/)
- Kimodo (NVIDIA, released 16 Mar 2026, v1.1 on 10 Apr 2026) generates motion from text plus sparse kinematic constraints such as keyframe poses and root paths. That suits "walk to the door, then point" beats that must hit set positions — [NVIDIA Kimodo project page](https://research.nvidia.com/labs/sil/projects/kimodo); [arXiv 2603.15546](https://arxiv.org/html/2603.15546v1)
- MotionLCM accepts text plus spatial-temporal control signals such as trajectories, at about 30 ms per sequence — [MotionLCM repo](https://github.com/Dai-Wenxun/MotionLCM); [paper](https://arxiv.org/html/2404.19759v2)

### Inferences (design proposals for the partner programmer)
- **Beat schema.** Extend each story.json line with `beats: [{word_idx, actor, verb, target, intensity}]`. The writer (or an LLM pass) tags verbs ("runs", "screams", "drops", "points at", "falls"). Then `t_hit = word_start_time - lead`, where the lead is about 2-4 frames so the key pose reads slightly before the word, because the eye leads the ear. A "clip" means a named Action with `anticipation_frames`, `contact_frame` and `recovery_frames`. The scheduler aligns `contact_frame` to `t_hit`.
- **Verb lexicon.** Build about 60-120 verbs mapped to clips, each with synonyms, e.g. run/sprint/flee -> `run_panic`, look/notice/realise -> `head_turn + eyebrow_up`. Fall back by category (locomotion, gesture, reaction, impact, idle). If no clip matches, call text-to-motion offline and cache the result as a new library clip.
- **Reaction shots.** For every line containing a shock or reveal word, schedule a 0.4-0.8 s cutaway of a bystander reacting (head snap, step back, hands up). Short-form animated skits get much of their energy from reaction cutaways. This is a convention, not a sourced statistic.
- **Never idle.** Layer a breathing/weight-shift idle under everything (an NLA track at low influence) and add random blink and head-look timing. Hand-coded loops look "rudimentary" mainly because characters freeze between actions.
- **Props.** Use Child Of constraints with keyed influence (grab at frame N, release at frame M). For throws, release into a rigid body with an initial velocity, then let physics finish.
- **Layering in Blender.** Use the NLA editor or Blender 4.4+/5.x slotted/layered Actions: one strip for base locomotion, an additive strip for gestures, and a strip for face. Blend in and out over 3-6 frames to avoid pops.

### Gaps
- No published open-source "script -> animation beat" system for stylised shorts was found. The JSON beat scheduler above is my own design.
- No creator breakdowns of specific "In this town" channels were found. How those channels time actions to voice is inferred from general Moon Animator practice.

## 2. Character animation sources usable from Python (libraries, mocap, text-to-motion, video-to-motion) and retargeting

### Takeaway
Best value is a cached clip library from Mixamo (free, royalty-free in finished videos) plus CMU BVH (cgspeed conversions described as free for any use), retargeted once onto the blocky rig with a free GPL Blender 5 extension. For long-tail verbs: Kimodo SOMA weights (NVIDIA Open Model License, stated as ready for commercial use) or HY-Motion via ComfyUI, with GLB/FBX export to Mixamo-style skeletons. Many academic text-to-motion and video-to-motion models are trained on AMASS/HumanML3D or use SMPL, and their weights or data are non-commercial, so check every licence.

### Cited Findings
**Mixamo**
- Free, royalty-free use of characters and animations "for personal, commercial, and non-profit projects", including films and games. Redistributing the raw FBX files (asset packs) is not allowed, and using them to train ML models is prohibited — [Adobe Mixamo FAQ as quoted on itch.io](https://itch.io/post/7765268); [Adobe community FAQ thread](https://community.adobe.com/t5/mixamo-discussions/mixamo-faq-licensing-royalties-ownership-eula-and-tos/td-p/13234775). (These are forum reproductions, not the EULA itself.)

**CMU mocap / BVH**
- The cgspeed BVH conversions of the CMU database: Bruce Hahne says the data is free for any project with "no use license". A later Daz-friendly release says it is free for research and commercial use worldwide — [cgspeed Google group announcement](https://groups.google.com/g/bvhacker/c/r906SGjjcTA); [cgspeed group](https://groups.google.com/g/cgspeed/c/DSAjQI2iqWM). Some third-party listings say "research" only, and a Hugging Face derivative is tagged CC-BY-4.0, so sources conflict — [CMU resources](https://mocap.cs.cmu.edu/resources.php); [HF CMUMDB](https://huggingface.co/datasets/ckinpdx/CMUMDB)

**SMPL body model**
- SMPL-Body is licensed CC BY 4.0, with attribution required. The SMPL-Model has a separate licence and Max Planck patents — [SMPL licence page](https://smpl.is.tue.mpg.de/license.html). SMPL/SMPL-X files are registration-gated and cannot be redistributed — [GVHMR HF mirror](https://huggingface.co/ryanrudes/gvhmr)

**Text-to-motion models**
- **HY-Motion 1.0 (Tencent, released 30 Dec 2025):** 1.0B parameters (Lite 0.46B), DiT plus flow matching. The official README lists 26 GB minimum VRAM (Lite 24 GB) and suggests one seed, prompts under 30 words and clips under 5 s to save VRAM, plus `DISABLE_PROMPT_ENGINEERING=True` — [GitHub Tencent-Hunyuan/HY-Motion-1.0](https://github.com/Tencent-Hunyuan/HY-Motion-1.0); [arXiv 2512.23464](https://arxiv.org/html/2512.23464). FlowHMR, a video-to-motion model built on HY-Motion, was announced on 30 Oct 2026 (same README).
  - Licence: a "TENCENT HY-MOTION 1.0 COMMUNITY LICENSE" allows free commercial use except for services over 100M MAU — [CGWorld](https://cgworld.jp/flashnews/01-202601-HY-Motion.html). SourceForge lists MIT instead — [SourceForge mirror](https://sourceforge.net/mirror/hy-motion-1-0). The sources conflict; read License.txt in the repo.
  - The ComfyUI node pack **ComfyUI-HY-Motion1** (jtydhr88) offers FBX export with Mixamo retarget for `mixamorig:` bone names (needs `fbxsdkpy`), GLB export with no extra dependencies, NPZ save, a 3D preview, GGUF Qwen3-8B text encoder options and LLM CPU offload — [repo mirror](https://gh.hhj520.top/jtydhr88/ComfyUI-HY-Motion1); [comfy.icu node list](https://comfy.icu/node/HYMotionExportGLB). A third-party page claims about 8 GB VRAM (Lite about 4 GB) with these optimisations, which conflicts with the official 24-26 GB figure — [RunComfy](https://www.runcomfy.com/comfyui-nodes/ComfyUI-HY-Motion1)
- **Kimodo (NVIDIA, Mar/Apr 2026):** code is Apache-2.0. The SOMA and G1 weights use the NVIDIA Open Model License and their cards say "ready for commercial use". The SMPL-X variant uses a research-only licence. Text plus keyframe/path constraints. One community README says about 17 GB VRAM for fully-GPU generation, mostly the text encoder, so 16 GB needs offload — [HF nvidia/Kimodo-SOMA-SEED-v1.1](https://huggingface.co/nvidia/Kimodo-SOMA-SEED-v1.1); [HF nvidia/Kimodo-SMPLX-RP-v1](https://huggingface.co/nvidia/Kimodo-SMPLX-RP-v1); [project info](https://research.nvidia.com/labs/sil/projects/kimodo/docs/project_info.html). Also available: **ComfyUI-Kimodo** by the same node author — [github.com/jtydhr88/ComfyUI-Kimodo](https://github.com/jtydhr88/ComfyUI-Kimodo) — and a paid "Kimodo Blender Bridge" on Superhive — [Superhive](https://superhivemarket.com/products/kimodoblenderbridge/docs)
- **MoMask:** code is MIT, but it depends on SMPL/SMPL-X and datasets "which each have their own respective licenses". Its README retargets BVH output in Blender with the keemap rig-transfer add-on — [MoMask repo](https://github.com/EricGuo5513/momask-codes)
- **MotionLCM (ECCV 2024):** about 0.030 s per sequence versus 24.74 s for MDM on HumanML3D, with trajectory control. Needs the HumanML3D dataset for setup. Licence not found — [arXiv 2404.19759](https://arxiv.org/html/2404.19759v2); [MotionLCM-V2 blog](https://huggingface.co/blog/wxDai/motionlcm-v2)

**Video-to-motion (reference clip -> animation)**
- **GVHMR** (world-grounded SMPL recovery from video): weights are non-commercial research. Community Blender importers exist, but SMPL files must be installed separately — [HF GVHMR mirror](https://huggingface.co/ryanrudes/gvhmr); [paper](https://arxiv.org/html/2409.06662v1). **ComfyUI-MotionCapture** wraps video mocap in ComfyUI — [github.com/PozzettiAndrea/ComfyUI-MotionCapture](https://github.com/PozzettiAndrea/ComfyUI-MotionCapture)

**Retargeting in Blender 5.x**
- **Retarget (KBS-DEV)**, a GPL extension for Blender 5.0+, does retargeting to Rigify, has an Action Manager and handles BVH workflows — [extensions.blender.org/add-ons/retarget](https://extensions.blender.org/add-ons/retarget/)
- **Humanoid Remap Studio**, automatic humanoid retargeting, lists Blender 5.1+ — [extensions.blender.org](https://extensions.blender.org/add-ons/humanoid-remap-studio/)
- Blender 5.0 manual documents the BVH importer. One developer reports the legacy `io_anim_bvh` is disabled by default in 5.0+, so enable it first — [Blender manual 5.0 BVH](https://docs.blender.org/manual/th/5.0/addons/import_export/anim_bvh.html)
- Free older option: Diffeomorphic BVH/FBX Retargeter (5.x status unverified) — [bitbucket wiki](https://bitbucket.org/Diffeomorphic/retarget_bvh.git/wiki); also [Arthur151/blender-animation-retargeting](https://github.com/Arthur151/blender-animation-retargeting)

### Inferences
- **Practical recipe.** Give the blocky character and mannequin a Mixamo-compatible bone naming (`mixamorig:Hips`, etc.). One standard skeleton then accepts Mixamo FBX, HY-Motion FBX/GLB (auto-mapped to `mixamorig:`) and, through a mapping table, CMU BVH. Retarget each source once, bake to an Action, and save it into a `.blend` clip library. The JSON director then only references clip names.
- **Blocky rigs.** Roblox R6-style characters are rigid parts parented to bones. Retargeted human mocap works if the limb pivots sit at shoulders and hips. For R6-style looks, exaggerate the mocap (scale rotation curves by about 1.2-1.5) and remove finger and spine micro-noise so it reads "toy-like".
- **HumanML3D/AMASS licence caution.** Models trained only on HumanML3D (MoMask, T2M-GPT, MotionLCM, MDM) inherit AMASS-derived data terms, which I believe are non-commercial research licences (not verified this session). For monetised Shorts, prefer Mixamo, CMU/cgspeed, Kimodo SOMA (Open Model License) and HY-Motion (community licence), each after checking its licence file.
- **16 GB VRAM.** HY-Motion Lite with GGUF text encoder and CPU offload, and Kimodo with text-encoder offload, should fit. Speed was not measured; generation is offline anyway, so cache everything.

### Gaps
- Exact HY-Motion licence text, including any territory exclusions (other Tencent Hunyuan licences exclude EU/UK/South Korea; not verified for HY-Motion).
- Licences for MotionLCM, Light-T2M, T2M-GPT and MDM weights, and confirmation of HumanML3D/AMASS terms.
- Rokoko's free Blender retarget add-on and Auto-Rig Pro (paid) were not researched in 5.x context. Blender 5.x native retargeting was not confirmed in this session.
- Measured VRAM and speed on a 5060 Ti for any text-to-motion model.

## 3. Facial expression and lip-sync for stylised characters

### Takeaway
For blocky or faceless characters, a texture-swap 2D face (an image sequence or atlas UV offset driven by a property) plus Rhubarb Lip Sync (MIT) driven from the TTS wav is the cheapest high-impact upgrade. It gives 6 basic plus 3 extended mouth shapes, keyed automatically, and expression swaps (eyes and brows) can be triggered from the beat tags.

### Cited Findings
- Rhubarb Lip Sync (Daniel S. Wolf) is described as MIT-licensed. It outputs basic mouth shapes A-F plus extended G, H, X — [dev.to Blender 5 lip-sync article](https://dev.to/codeideal/auto-lip-sync-inside-blender-5-2026-for-3d-2d-287g); [Rhubarb repo mirror](https://github.com/wzpan/rhubarb-lip-sync)
- Blender integrations: scaredyfish/blender-rhubarb-lipsync, which keys mouth shapes from a pose library — [github](https://github.com/scaredyfish/blender-rhubarb-lipsync). Premik's "Rhubarb Lipsync NG" — [github](https://github.com/Premik/blender_rhubarb_lipsync_ng). "Lip Sync" by Charley3d, GPL-3.0+ on the official extensions site — [extensions.blender.org](https://extensions.blender.org/add-ons/iocgpoly-lip-sync/). LipKit, GPL, uses Grease Pencil with one layer per mouth — [Superhive LipKit](https://superhivemarket.com/products/lipkit/docs)

### Inferences
- **Pipeline-friendly approach (no add-on).** Run `rhubarb -f json voice.wav -d transcript.txt`. Passing the dialog text improves accuracy. Parse `mouthCues` in bpy and key an integer custom property `mouth` with CONSTANT interpolation. A driver maps it to an Image Texture node's frame offset or a UV-offset mapping node over a 3x3 mouth atlas. Use the same mechanism for `eyes` (open, blink, wide, angry, sad) and brows.
- **Faceless mannequins.** Convey emotion through body language: head tilt, shoulder slump or raise, hand-to-head, and recoil timing.
- **Shape-key faces** (smooth heads) also work with the Rhubarb JSON, keying shape-key values instead.
- **Stylised clarity.** Hold expressions at least 6-8 frames. Snap between expressions in 1-2 frames, because cartoons favour pose-to-pose over smooth blends.

### Gaps
- Audio-driven 3D viseme or face models (e.g. blendshape predictors) were not researched in this pass.

## 4. The 12 principles applied procedurally (physics, camera, blur, ramps, impact frames)

### Takeaway
Most of the "alive" feel can be added as post-processing passes over existing keyframes. Examples: overshoot and settle on every pose change, squash/stretch scale keyed at contacts, lag and follow-through via delayed copies of parent rotation, physics hand-off for falls and debris, and a rule-based camera director (push-in on key words, whip-pan transitions, shake on impacts, speed ramps). Eevee motion blur supports this with tunable shutter and steps.

### Cited Findings
- Eevee motion blur: the Shutter setting controls frames between open and close, with Position options Start/Center/End on Frame. It is accumulation blur over Steps plus a post-process velocity blur; more steps allow lower Max Blur. Shutter Curve is available. Render samples round up to a multiple of steps (newer manuals) — [Blender manual 5.0 Eevee motion blur](https://docs.blender.org/manual/nb/5.0/render/eevee/render_settings/motion_blur.html); [5.2](https://docs.blender.org/manual/en/5.2/render/eevee/render_settings/motion_blur.html)

### Inferences (implementation checklist; standard animation practice, not sourced this session)
- **Anticipation / overshoot.** For each keyed transform change from A to B, insert a pre-pose (10-20% opposite to the move, 3-5 frames before) and an overshoot (5-15% past B), then settle. In bpy, insert keys and use BACK/ELASTIC easing on f-curve keyframes (`keyframe.interpolation='BACK'`, `easing='EASE_OUT'`).
- **Squash and stretch.** On landing or impact frames, key a volume-preserving scale on the root or head (e.g. Z 0.8 / XY 1.12, recover over 4-6 frames). For blocky rigs, apply it to the whole body or head, not individual limbs.
- **Secondary motion and follow-through.** Give antennas, hair, backpacks and loose parts a Damped Track or "wiggle"-style spring. A simple bpy approach: sample the parent's rotation with a 2-4 frame delay and damping, or use a cloth or soft-body pin on small parts.
- **Physics.** Falls: switch the mannequin to rigid-body pieces at the hit frame (ragdoll-lite). Destruction: Cell Fracture or Geometry Nodes fracture plus rigid body. Bake per shot. Particles or GN for dust puffs at foot contacts and impacts; these are cheap and add a lot.
- **Camera language** as a rule table keyed off beats:
  - `reveal` -> slow push-in (about 10-15% focal or dolly over the line)
  - `impact` -> 4-8 frame shake (F-Curve Noise modifier on camera rotation, strength keyed up then down) plus a 2-frame white or inverted "impact frame" and a hit-stop of 2-4 held frames
  - `transition` -> whip pan with heavy motion blur
  - `realisation` -> dolly zoom (dolly in while widening focal length)
  - comedy -> snap-zoom to the face
  - Vary shot size every cut (wide, medium, close-up) and never repeat the same angle twice in a row.
- **Speed ramps.** Retime in the compositor or VSE, or bake time remapping. Slow-mo at about 25-40% for the hit, then ramp back. Impact frames should coincide with SFX hits in the mix.
- **Overlapping action.** Offset limb keys by 1-3 frames from the root. Avoid perfectly symmetric arms. Randomly vary each crowd member's clip speed (0.9-1.1x) and start offset so crowds don't move in lockstep.

### Gaps
- No Blender 5.x-specific source was fetched for F-Curve Noise modifiers or the Python camera-shake API. The parameters above come from general practice.

## 5. What makes viral animated shorts look premium, and what Blender + local AI video can approximate on 16 GB

### Takeaway
Roblox "story" shorts look rich because of hand-keyed acting synced to the voice, constant camera motion and dense props, not because of render quality. That is reproducible in Blender with the beat system above. AI video is best used as a restyle or "polish" pass over Blender layout: depth, outline or pose passes driving Wan VACE, or Wan 2.2 Animate for character pose transfer. Full AI generation of story beats tends to drift from the script.

### Cited Findings
- Roblox story and trailer work is manual Moon Animator keyframing of characters and cameras — [Roblox DevForum](https://devforum.roblox.com/t/how-to-make-roblox-animations-for-trailersyoutube/2572053); [Fiverr listing](https://fiverr.com/japa_yuki/create-a-roblox-animation)
- **"Blender to ComfyUI AI Renderer 2.0" (Mickmumpitz)** uses depth, outline or pose passes to drive Wan 2.1 VACE 14B (SkyReels V3 R2V merge) with Depth Anything 3 and optional OpenPose. Blender's own render passes can be plugged into the control input (WanVideoVACEStartToEndFrame) to keep exact layout and motion — [RunComfy workflow page](https://www.runcomfy.com/comfyui-workflows/blender-to-comfyui-ai-renderer-2-0-workflow-cinematic-video-output); [Civitai](https://civitai.com/models/2507175). Official VACE docs: [docs.comfy.org Wan VACE](https://docs.comfy.org/tutorials/video/wan/vace)
- **Wan 2.2 Animate 14B GGUF:** QuantStack conversions exist — [HF QuantStack/Wan2.2-Animate-14B-GGUF](https://huggingface.co/QuantStack/Wan2.2-Animate-14B-GGUF). Quant guidance (listing estimates, not benchmarks): Q4_K_M about 10-12 GB, Q5_K_S about 14-16 GB — [prompthero listing](https://prompthero.com/ai-models/lightweight-wan2-2-animate-lora-12gb-gguf-version-download). A community workflow reports a 16 GB RTX 4070 Ti Super doing 141 frames at 560x992 in 11 min 36 s with 32 GB system RAM — [Civitai Wan2.2 Animate native fast GGUF](https://civitai.com/models/1983798/wan22-animate-native-comfyui-fast-gguf)
- **LTX-2 (Lightricks, open weights Jan 2026):** joint audio and video generation. The licence is reported as the LTX-2.x Community License (free commercial use, fine-tune transfer may need a paid licence); one blog says Apache 2.0, so sources conflict. 16 GB is the practical floor for quantized variants, and NVIDIA guidance is 540p/24 fps on 8-16 GB cards. Early tests found image-to-video weaker than text-to-video — [HF mirror](https://huggingface.co/ibyteohdear/Lightricks-LTX-2); [NVIDIA LTX-2 guide](https://www.nvidia.com/en-gb/geforce/news/rtx-ai-video-generation-guide); [GitHub Lightricks/LTX-2](https://github.com/Lightricks/LTX-2); [DigitalOcean test](https://www.digitalocean.com/community/tutorials/ltx-2-video-generation-audio-video-model). The successor LTX-2.5's 6.8 s per 10 s clip figure was measured on GB200 data-centre hardware, not consumer GPUs — [ngram](https://www.ngram.com/blog/ltx-2-5-open-weights-ai-video-model)

### Inferences
- **Roblox "In this town".** Fully achievable in Blender: blocky rigs, bright toy town, beat-synced acting, snap cameras, texture-swap faces. AI is not needed; the gap is acting density and camera direction.
- **"What if" low-poly sims.** Best in Blender: GN crowds, rigid-body and fluid sims, slow cinematic dolly cameras and HUD overlays. AI video adds little and risks inconsistency.
- **Cartoon sports skits (Higgsfield-style), AI animal mini-dramas, giant-hand miniature dioramas.** These are primarily AI-video looks. Two local approximations:
  - Blender layout (blockout plus mannequin acting) -> depth/pose passes -> Wan VACE restyle at 480-720p using GGUF/quantised 14B.
  - Per-shot keyframes rendered in Blender -> Wan 2.2 first-last-frame or i2v.

  Expect minutes per 5 s clip on 16 GB (see the Animate timing above), so use AI only on hero shots.
- **Hybrid rule.** Keep Blender as the source of truth for timing (script sync) and composition. Use AI only as a "skin". Pose or depth control keeps actions matched to the script, which free i2v prompting does not guarantee.

### Gaps
- No primary breakdowns found for Higgsfield "Genjutsu" skits, animal mini-drama or giant-hand diorama creators. Wan 2.5 (likely not open weights), HunyuanVideo 1.5 i2v VRAM and speed on 16 GB, and Wan 2.2 Fun-Control specifics were not verified this session.

## 6. Concrete Blender Python techniques, add-ons and repos to speed this up

### Takeaway
Shortlist:
- Clip library: Mixamo, cgspeed CMU BVH, retargeted with Retarget (KBS-DEV, GPL, Blender 5.0+).
- Long-tail motion: ComfyUI-HY-Motion1 or ComfyUI-Kimodo, exported as GLB/FBX on a Mixamo skeleton.
- Faces: Rhubarb CLI plus bpy keying of a texture-swap face.
- Motion blur: Eevee accumulation blur.
- Hero shots: the Mickmumpitz Blender->ComfyUI VACE workflow.
- Video mocap: ComfyUI-MotionCapture or GVHMR, for reference only, since GVHMR weights are non-commercial.

### Cited Findings
- Retarget extension (GPL, 5.0+) — [extensions.blender.org/add-ons/retarget](https://extensions.blender.org/add-ons/retarget/)
- Humanoid Remap Studio (5.1+) — [extensions.blender.org](https://extensions.blender.org/add-ons/humanoid-remap-studio/)
- Mixaify, Mixamo to Rigify — [Blender Artists](https://blenderartists.org/t/addon-mixaify-mixamo-to-rigify/1630129)
- ComfyUI-HY-Motion1 (FBX/GLB/NPZ export, Mixamo retarget) — [repo](https://gh.hhj520.top/jtydhr88/ComfyUI-HY-Motion1). An alternative pack, Aero-Ex ComfyUI-HyMotion, has a "Retarget to FBX" node — [comfy.icu](https://comfy.icu/extension/Aero-Ex__ComfyUI-HyMotion)
- ComfyUI-Kimodo — [github.com/jtydhr88/ComfyUI-Kimodo](https://github.com/jtydhr88/ComfyUI-Kimodo)
- Rhubarb Blender add-ons — [scaredyfish](https://github.com/scaredyfish/blender-rhubarb-lipsync), [Premik NG](https://github.com/Premik/blender_rhubarb_lipsync_ng)
- MoMask with keemap retarget path — [momask-codes](https://github.com/EricGuo5513/momask-codes)
- Blender -> ComfyUI AI Renderer 2.0 — [RunComfy](https://www.runcomfy.com/comfyui-workflows/blender-to-comfyui-ai-renderer-2-0-workflow-cinematic-video-output)

### Inferences (implementation order for the partner)
1. Standardise the rig on Mixamo bone names. Import about 80 Mixamo clips, bake them into `clips.blend`, and record contact and hit frames in `clips.json`.
2. Add the beat scheduler: word timestamps -> clip placement on NLA with blend-in and blend-out, plus an idle layer.
3. Add an auto-polish pass: anticipation, overshoot and squash keys, secondary-motion springs, crowd desync.
4. Add a camera director rule table (push-in, whip, shake, dolly zoom, shot-size variety) and Eevee motion blur.
5. Add texture-swap faces with Rhubarb and an expression-tag channel.
6. Add physics hand-offs: rigid-body falls, GN dust and debris at contacts.
7. Optional: a text-to-motion fallback (HY-Motion Lite or Kimodo, offline and cached) and a VACE restyle for hero shots.

### Gaps
- Speed of Eevee renders with accumulation motion blur on a 5060 Ti was not measured.
- Animation Nodes, Geometry Nodes simulation-zone examples for crowds and debris, and free camera-shake add-ons (e.g. Camera Shakify) were not checked for Blender 5.x compatibility.
