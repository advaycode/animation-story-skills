# Claude Code skills, MCP servers and workflows for reference-style replication and local ComfyUI/Blender Shorts production (late 2026)

Context: single RTX 5060 Ti 16 GB, Windows. User already has a reelmimic "video-clone" analyzer, a comfyui-wan MCP, Blender 5.3, yt-dlp, faster-whisper. Research date 2026-11-29. Star counts are as shown on pages at fetch time; several aggregator star counts are inconsistent (flagged inline).

## 1. Claude Code skills / plugins / MCP servers for ComfyUI, Blender, Remotion, HyperFrames, Manim, motion graphics

### Takeaway
The mature, agent-ready pieces are: two ComfyUI MCPs (official Comfy-Org/comfy-mcp, local, AGPL; and artokun/comfyui-mcp, MIT, a full Claude Code plugin with Wan skill guides), blender-mcp (~36k stars, GPL-3.0 from v2.4.0), and the official Remotion and HyperFrames Claude Code plugins. The "Claude makes studio-level animations" / "N Claude plugins for video" reels almost certainly refer to Remotion + HyperFrames (HTML/GSAP) + motion-design skill packs, not to diffusion video.

### Cited Findings

**ComfyUI control**
- Comfy-Org/comfy-mcp (official): MCP server for Claude Code/Desktop/Cursor that wraps comfy-cli; 42 tools covering run-workflow-JSON, async job submit/wait/cancel, failure reports, contact sheets for video previews, node/model/template introspection, graph validation, template-slot editing, variant generation, launch/stop/restart ComfyUI and read logs. Install: `pip install comfy-mcp "comfy-cli>=1.14.0"`, then add `comfy-mcp` to the MCP config. License AGPL-3.0-or-later OR Commercial. Local stdio, no path to Comfy Cloud; partner-API nodes (Veo, Kling, Seedream, Gemini) and `partner_generate` spend paid Comfy credits, local-only graphs do not. README suggests >=24 GB VRAM as a "good default" for local generation — [Comfy-Org/comfy-mcp README](https://raw.githubusercontent.com/Comfy-Org/comfy-mcp/main/README.md); also [PyPI](https://pypi.org/project/comfy-mcp/), [docs.comfy.org agent-tools/local](https://docs.comfy.org/agent-tools/local)
- Separate hosted Comfy Cloud MCP at `https://cloud.comfy.org/mcp` (paid account, cloud GPUs) — [Comfy-Org/comfy-mcp README](https://raw.githubusercontent.com/Comfy-Org/comfy-mcp/main/README.md)
- artokun/comfyui-mcp: "local-first control plane", MIT, Windows/macOS/Linux. Ships as both an MCP (`npx -y comfyui-mcp`) and a Claude Code plugin (`/plugin marketplace add artokun/comfyui-mcp` then `/plugin install comfy`). Reports 38 MCP tools (gen, ControlNet, IP-Adapter, video, upscaling, workflow composition/validation, model downloads, VRAM clearing, registry search, comfy-cli integration, process control), 42 skills (model-family guides incl. WAN, LTX 2.3, Flux, Qwen; model registry with download URLs; node authoring; launch/perf flags), 56 installer packs, 11 slash commands, 4 agents, 3 hooks, plus an in-ComfyUI sidebar agent that edits the live graph in natural language. Its built-in video action uses LTX-2.3; Wan is supported through skill guides/installer packs (animate, longer video, transparent), not a dedicated action. Tool/skill counts differ across search snippets (one said 108 tools/29 skills), so the count is version-dependent — [artokun/comfyui-mcp README](https://raw.githubusercontent.com/artokun/comfyui-mcp/main/README.md); [unpkg README v0.52.205](https://app.unpkg.com/comfyui-mcp@0.52.205/files/README.md)
- Other community ComfyUI MCPs: shawnrushefsky/comfyui-mcp (Docker-based); ConstantineB6/comfy-pilot (MCP + embedded terminal so Claude Code can view/edit workflows, ~197 stars per a directory listing, unreviewed) — [shawnrushefsky/comfyui-mcp](https://github.com/shawnrushefsky/comfyui-mcp); [Enterprise DNA listing for comfy-pilot](https://enterprisedna.co/directories/mcp/constantineb6-comfy-pilot)

**Blender**
- ahujasid/blender-mcp ("MCP for Blender"): ~36.3k stars, 3.3k forks. License GPL-3.0 from v2.4.0 (MIT up to v2.3.4). PyPI package renamed `mcp-for-blender`. Features: create/modify objects and materials, visual self-checks (viewport, camera, multi-angle, wireframe, renders), arbitrary Blender Python execution, assets from Poly Haven (CC0, no key), Sketchfab (API key), Poly Pizza (free key, some CC-BY), AI 3D generators (Meshy, Tripo, Hyper3D Rodin, Hunyuan3D — these are cloud/paid or key-based), image/video via fal.ai (paid). Install: `uvx mcp-for-blender setup`, `uvx mcp-for-blender install-addon`, enable "Interface: MCP for Blender". Requires Blender 3.0+, Python 3.10+; Gaussian-splat worlds (World Labs) need Blender 5.3+. Security: socket server has no auth (keep on localhost), optional `BLENDER_MCP_SAFE_MODE=1`; Windows Smart App Control can block launcher (OS error 4551); anonymous telemetry on by default, disable with `DISABLE_TELEMETRY=true` — [ahujasid/blender-mcp](https://github.com/ahujasid/blender-mcp)
- squall01337/mixamo-llm-mocap (~465 stars): converts a video into a Mixamo animation and applies it in Blender via MCP — directly useful for copying character motion from a reference — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills)
- sunxiayi/make-blender-education-video-skill (~79 stars): fact-checked educational videos made in Blender — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills)
- A Japanese tutorial documents a free Windows pipeline: Claude Code drives Blender via Blender MCP (modeling, materials, animation, render) then finishes in Remotion — [note.com TrueNorthAI](https://note.com/truenorthai/n/n9c6ef9b817f7?hl=en)

**Remotion**
- Official Remotion Claude Code plugin: `claude plugin marketplace add remotion-dev/claude-code-plugin` then `claude plugin install remotion@remotion`; includes Remotion Agent Skills and a `/remotion:remotion-create` skill — [remotion.dev docs](https://www.remotion.dev/docs/agents/claude-code-plugin)
- remotion-dev/skills (~8.4k stars) also installable via `npx skills add remotion` — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills); [wilwaldon/Claude-Code-Video-Toolkit](https://github.com/wilwaldon/Claude-Code-Video-Toolkit)
- Remotion framework uses a custom license; some companies need a paid license for commercial use (individuals/small teams free) — [trinhstudio 17 repos](https://trinhstudio.com/inside/claude-motion-graphics-repos-2026)
- Community Remotion skills: wshuyi/remotion-video-skill (~486 stars, graded CAUTION), Hainrixz/editor-pro-max (~315), jhartquist/claude-remotion-kickstart (~125), haidrrrry/claude-remotion-skill (captions, B-roll, sound), digitalsamba/claude-code-video-toolkit (skills + `/video`, `/record-demo`, `/brand` commands, transitions, themes, ffmpeg skill) — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills); [trinhstudio](https://trinhstudio.com/inside/claude-motion-graphics-repos-2026); [wilwaldon toolkit](https://github.com/wilwaldon/Claude-Code-Video-Toolkit)

**HyperFrames (HeyGen)**
- heygen-com/hyperframes: ~92.6k stars, Apache-2.0, open-sourced 2026-04-17. Renders HTML/CSS/JS + GSAP to MP4 via headless Chrome + FFmpeg; free Studio app for Mac/Windows/Linux; needs Node 22+ and FFmpeg. Install skill: `npx skills add heygen-com/hyperframes` (choose Core Skills) or `claude plugin marketplace add heygen-com/hyperframes` + `claude plugin install hyperframes@hyperframes` — [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes); [DEV: Can Claude edit videos](https://dev.to/saurabh_bhayana/can-claude-edit-videos-how-to-edit-reels-with-claude-code-remotion-and-hyperframes-1am9)
- Sunwood-ai-labs/hyperframes-motion-reel-skill (~215 stars): beat-cut showreels on a 120 BPM grid for teasers/social reels — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills)

**Manim**
- adithya-s-k/manim_skill (~1.4k stars), Yusuke710/manim-skill (plugin: `/plugin marketplace add Yusuke710/manim-skill`, `/plugin install manim-skill/manim-skill`; plans, writes, renders, iterates), HarleyCoops/Math-To-Manim (55+ examples), shuyicc/MathLens (~357) — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills); [wilwaldon toolkit](https://github.com/wilwaldon/Claude-Code-Video-Toolkit)

**Motion-design skill packs (likely what "studio level animations" reels show)**
- "Opus 5.5 Motion Lab: Make Claude Animate Like a Studio" — community post whose toolkit is Remotion, HyperFrames, GSAP, Motion, Three.js — [X post](https://x.com/flxrnc/status/2105311836190978392); [XiaoHu.AI write-up](https://xiaohu.ai/en/article/claude-motion-lab/); [Substack](https://nervegna.substack.com/p/how-to-build-a-motion-design-studio)
- 17-repo list: cth9191/animate (asks story/style/storyboard first, preset styles, music sync), whaleyxbt/claude-motion (aesthetic rules + reviews its own rendered frames), howseen-ai/claude-motion-design (HTML + Playwright + ffmpeg), AbubakrChan/product-launch-motion, charlie947/motion-graphics-skills, Barty-Bart/motion-graphics (B-roll from transcript), LottieFiles/motion-design-skill (12 animation principles), iart-ai/motion-design-skills, frankxai/awesome-motion-design-agent-skills — [trinhstudio](https://trinhstudio.com/inside/claude-motion-graphics-repos-2026)

**Curated lists ("25 plugins", "6 plugins for video editing")**
- zhuyansen/awesome-claude-video-skills: 180 repos by type, each security-graded (SAFE/CAUTION), EN/中文 — [GitHub](https://github.com/zhuyansen/awesome-claude-video-skills)
- wilwaldon/Claude-Code-Video-Toolkit: MIT, ~131 stars; lists Remotion skills, digitalsamba toolkit, Manim skills/MCP, Playwright MCP `--save-video`, op7418/Youtube-clipper-skill (~633 stars; yt-dlp + ffmpeg/libass subtitle burn-in, chaptering, clipping) — [GitHub](https://github.com/wilwaldon/Claude-Code-Video-Toolkit)
- Viprasol-Tech/claude-video-editing-skills (~46 stars, 95 editing skills incl. captions) — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills)
- A blog notes Anthropic's own skills repo has no video skill; video skills are third-party (Remotion, HyperFrames) — [pasqualepillitteri.it](https://pasqualepillitteri.it/en/news/37417/claude-skills-slides-logos-video); [hyperframes.studio blog](https://hyperframes.studio/blog/best-claude-code-skills-for-video)

**"Free GitHub toolbox for faceless pages" candidates**
- harry0703/MoneyPrinterTurbo: prompt -> script, stock/local footage, subtitles, TTS -> vertical short; MIT; Windows one-click package; ~101k stars per a DEV article (third-party claim); short vertical only — [README](https://www.github.com/harry0703/MoneyPrinterTurbo/blob/main/README-en.md); [DEV](https://dev.to/creeta/101k-stars-and-cant-do-long-form-moneyprinterturbos-limit-26jk)
- ShortGPT (experimental Shorts/TikTok automation framework, Docker) and FujiwaraChoki/MoneyPrinter (original, MoviePy) — [ShortGPT](https://github.com/SolvAI/ShortGPT); [MoneyPrinter README](https://raw.githubusercontent.com/FujiwaraChoki/MoneyPrinter/main/README.md)
- NarratorAI-Studio/narrator-ai-cli-skill (~3.4k), dreamfab (short dramas/commentary agent framework) — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills)

### Inferences
- For this user, artokun/comfyui-mcp is the most useful add-on next to the existing comfyui-wan MCP: it can author/validate/modify workflows and install node packs, which the bespoke MCP likely lacks. Official comfy-mcp is the safer, more conservative choice (AGPL is fine for personal use). Running both against one ComfyUI is possible but only one should manage the process lifecycle.
- The comfy-mcp "24 GB good default" is generic guidance; the user's 5060 Ti already runs Wan 2.2 locally, so it is not a blocker.
- The "studio level animation" reels are code-driven motion graphics (HTML/GSAP/React), which suit captions, titles, kinetic type, overlays — complementary to Wan clips, not a replacement.
- Blender MCP's AI-3D and fal.ai integrations are paid/cloud; the core object/material/animation/render control plus Poly Haven is free and local.

### Gaps
- Exact last-commit dates for most repos were not visible on fetched pages (Releases sections empty in captures).
- Star counts from zhuyansen's aggregator are internally inconsistent (e.g. HyperFrames 92.5k vs 60,291 in two tables; openmotion 17.5k sidebar vs 9.5k badge). Treat as approximate.
- Did not verify ComfyUI-Copilot (AIDC-AI) or skills.sh marketplace listings directly; not covered by fetched sources.
- Could not identify the exact reels ("6 powerful Claude plugins", "25 Claude Code plugins", "free GitHub toolbox"); candidates above are inferences.

## 2. Reference-video style replication (style transfer, style LoRA, VLM captioning, shot-by-shot description)

### Takeaway
The practical local route on 16 GB is: Wan VACE (2.1 or 2.2 Fun VACE) control-video restyle with depth/pose from the reference plus a stylized reference image, or Wan 2.2 Animate for character motion; VLM nodes (ComfyUI-QwenVL with Qwen3-VL) to auto-write per-shot style prompts; and a single-frame-mode Wan 2.2 style LoRA (musubi-tuner reported working on a 5060 Ti). Research methods (StyleMaster, UniVST) have code but are SD1.5-era or slow and less practical. OpenMotion (Apache-2.0) is a new agent tool that rebuilds a reference video as editable HTML motion graphics.

### Cited Findings
- Comfy "Video Restyle" template uses Wan 2.1 VACE for video style transfer: base video + stylized reference image, preprocessing via ComfyUI-WanVideoWrapper and comfyui-depthanythingv2; style strength adjustable in sampler — [Comfy hub Video Restyle](https://comfy.org/hub/workflows/video-restyle-5931e9bdf9db/)
- Official VACE docs: control-video workflow keeps motion/timing of a source video while restyling with text prompt + reference image ("Wan2.1 VACE Control Video" template) — [docs.comfy.org VACE](https://docs.comfy.org/tutorials/video/wan/vace)
- Wan 2.2 Fun VACE video-to-video style transfer tutorial; notes high VRAM / multiple models and that Wan 2.2 Animate can achieve similar results; Kijai's WanVideoWrapper ships example workflows in `custom_nodes/ComfyUI-WanVideoWrapper/example_workflows` — [stablediffusiontutorials](https://www.stablediffusiontutorials.com/2025/09/wan2.2-vace-fun.html)
- RunComfy Wan 2.2 VACE workflow: auto style prompting from reference image, motion signals from source video, two-stage Wan 2.2 sampler, Depth Anything v2 for structure (retains layout, hand pose, occlusion) — [RunComfy](https://www.runcomfy.com/comfyui-workflows/wan-2-2-vace-in-comfyui-pose-driven-motion-video-workflow)
- Wan VACE reference-to-video tutorial (subject/style from ref image) — [stable-diffusion-art](https://stable-diffusion-art.com/wan-vace-ref/); Wan 2.2 Animate docs — [docs.comfy.org](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate.md)
- OpenMotion (nexu-io/openmotion): upload a reference video or social link; agent rebuilds it as editable HTML motion graphics with your brand kit/copy; Studio editor; MP4 render; introduces "Motion.md" (shot order, timing, transitions). Apache-2.0; ~17.5k stars (badge says 9.5k, inconsistent). Local workflow has no subscription; generation providers are BYOK/paid. Install from source (`npm ci && npm run build:studio && npm start`) or `npx skills add nexu-io/openmotion --skill openmotion` (the skill route connects OpenMotion Cloud MCP). Node version requirement conflicts (26.11.1 vs 22.18+) — [nexu-io/openmotion](https://github.com/nexu-io/openmotion)
- Other "clone viral video" repos in the aggregator: hypit-ai/hypit (swap face/words/B-roll; listed 31.9k stars), lemomo-ai/lemo-opuscar (99 film styles as style prompts with demos), lumian2015/opus-5-5-video-templates (30 templates remade from viral videos, 9 stars) — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills) (not independently verified)
- Style LoRA for Wan 2.2: AI-Toolkit example config for Wan 2.2 14B is tuned for 24 GB and defaults to Num Frames = 1 (image-only), i.e. train style from stills — [RunComfy AI-Toolkit guide](https://www.runcomfy.com/trainer/ai-toolkit/wan-2-2-t2v-14b-lora-training)
- musubi-tuner Wan 2.2 discussion: a quick test reported taking ~30 min on a 5060 Ti; can train high- and low-noise LoRAs together with `--dit` and `--dit_high_noise`; a 16 GB user hit "Cannot swap more than 39 blocks" (block-swap settings matter) — [kohya-ss/musubi-tuner discussion #455](https://github.com/kohya-ss/musubi-tuner/discussions/455); [Civitai-archive 16GB training](https://civarchive.com/models/1971596/wan22-16gb-training); contradicted by [Apatero](https://apatero.com/blog/train-wan-22-loras-best-practices-2025) claiming 16 GB "struggles" and 24 GB is the comfortable minimum
- VLM captioning nodes: 1038lab/ComfyUI-QwenVL (Qwen3-VL / Qwen2.5-VL; image captioning, video summarization, no API key; ~363k downloads, v2.1.1, updated Feb 2026); Qwen3-VL Run node with JoyCaption-style presets; aistudynow QwenVL pack (same author as ComfyUI-JoyCaption; samples frames and interleaves with prompt); kantan-kanto/ComfyUI-MultiModal-Prompt-Nodes (built for Wan 2.2 prompts, local GGUF Qwen3-VL); ComfyUI-QwenVL-Mod (4-segment Wan 2.2 story generation) — [1038lab/ComfyUI-QwenVL](https://github.com/1038lab/ComfyUI-QwenVL); [comfy.icu Qwen3VL_Run](https://comfy.icu/node/Qwen3VL_Run); [comfy.icu aistudynow](https://comfy.icu/node/aistudynow_QwenVL); [ecosyste.ms MultiModal-Prompt-Nodes](https://awesome.ecosyste.ms/projects/github.com%2Fkantan-kanto%2FComfyUI-MultiModal-Prompt-Nodes); [Gitee QwenVL-Mod](https://gitee.com/wj7927/ComfyUI-QwenVL-Mod); tutorial [kombitz](https://www.kombitz.com/2025/11/08/how-to-generate-video-prompts-in-comfyui-with-qwen3-vl/)
- UniVST (QuanjianSong/UniVST): training-free localized video style transfer on SD 1.5, AdaIN at latent and attention level, optical-flow sliding-window smoothing; ~163 s per run vs ~7 s for CAST — [arXiv 2410.20084](https://arxiv.org/html/2410.20084v5)
- StyleMaster (KwaiVGI/StyleMaster): style extraction with local patch selection to reduce content leakage, motion adapter trained on stills, gray tile ControlNet for video style transfer — [arXiv 2412.07744](https://arxiv.org/html/2412.07744v1); [HF papers](https://huggingface.co/papers/2412.07744)

### Inferences
- Recommended replication loop: reelmimic analyzer -> extract 1 keyframe per shot -> Qwen3-VL (local, via ComfyUI-QwenVL or a script) writes a structured per-shot prompt in Wan vocabulary (shot size, angle, lens, movement, lighting, style tags; see section 3) -> optional Wan VACE depth/pose control from the reference clip when motion must match -> Wan 2.2 generation. For a recurring look, train a 1-frame-mode style LoRA from 15-40 stills (frame grabs or style-matched images). Expect VACE 14B at 16 GB to require GGUF/fp8 and block swap.
- Using the reference's own frames as VACE control directly copies composition/motion of someone else's content; for originality, prefer extracting style descriptors and pacing rather than restyling the reference footage itself.
- StyleMaster/UniVST are research code, likely not ComfyUI-integrated; low practical priority versus VACE.

### Gaps
- RAVE, AnimateDiff vid2vid, Ebsynth-style tools, StyleCrafter: no sources gathered in this pass (search returned nothing for RAVE). Their relevance in late 2026 vs Wan VACE is unverified.
- No verified, published 16 GB recipe for a few-frame Wan 2.2 style LoRA; settings must be tested.
- Florence-2 / JoyCaption quality versus Qwen3-VL for style prompts: no comparison found.
- No explicit Wan 2.2 VACE (non-Fun) official 16 GB workflow found; most official docs are Wan 2.1 VACE.

## 3. Prompting guides: Wan camera/lighting/aesthetic language, "directing" vs "describing"

### Takeaway
Alibaba's Model Studio prompt guide is the closest to an official Wan prompt guide and gives a formula (Entity + Scene + Motion + Aesthetic control + Stylization; for I2V just Motion + Camera movement) plus a fixed vocabulary for light, shot size, angle, lens, composition and camera movement. "Directing" means naming shot size, angle, lens, one camera move and motion amplitude/speed per clip, one shot per clip.

### Cited Findings
- Formulas: Basic = Entity + Scene + Motion; Advanced = Entity + Scene + Motion + Aesthetic control + Stylization; Image-to-video = Motion + Camera movement (image supplies subject/style); multi-shot (Wan 3.0/2.7/2.6) = overall description + shot number + timestamp + shot content — [Alibaba Cloud Model Studio prompt guide](https://www.alibabacloud.com/help/en/model-studio/text-to-video-prompt)
- Vocabulary: light source (daylight, firelight, moonlight, overcast, practical, fluorescent, neon...), light type (soft, hard, side, rim, backlight, top light, low/high contrast), time (dawn, dusk, golden hour, night...), shot size (extreme full, full, medium full, medium, medium close-up, close-up, establishing), shot type (single, two-shot, group, over-the-shoulder), angle (eye-level, low, high, top-down, aerial, tilted), lens (long-focus, wide-angle, ultra-wide fisheye, tilt-shift, medium-focus), composition (center, left/right-heavy, symmetrical, balanced, short-side), camera movement (pushes in, pulls out, moves left/right, pans, tilts up, follow-cam, orbiting, drone/fly-through, fixed camera), tone (warm/cool, low/high saturation) — [Alibaba guide](https://www.alibabacloud.com/help/en/model-studio/text-to-video-prompt)
- Stylization keywords include 3D cartoon style, 8-bit pixel style, claymation, stop-motion animation, puppet animation, felt style, line art illustration, VHS glitch, CRT scanline, black-and-white animation, tilt-shift photography — [Alibaba guide](https://www.alibabacloud.com/help/en/model-studio/text-to-video-prompt)
- Motion advice: state amplitude and speed ("swaying violently", "moving slowly"); keep actions short and simple; one continuous shot per clip (cuts between clips); push-in = intimacy/tension, pull-out = scale/isolation, tracking = alongside subject, orbit = importance (keep arc under 45 degrees), fixed = stillness; avoid named real people, exact on-screen text, rapid scene changes, long choreography — [Alibaba guide](https://www.alibabacloud.com/help/en/model-studio/text-to-video-prompt)
- Community templates: "[Primary motion], [camera movement], [environmental effects], [speed modifiers]" (VEED); aesthetic tags like volumetric dusk, neon rim light, teal-and-orange, anamorphic bokeh (ImagineArt); contradictory camera commands break temporal sequence (Dreamina) — [VEED](https://www.veed.io/learn/wan-2-2-prompting-guide); [ImagineArt](https://help.imagine.art/ai-models/video-models/wan-2.2); [Dreamina](https://dreamina.capcut.com/ai-video/wan-2-2-prompt); also [HF blog MonsterMMORPG](https://www.huggingface.co/blog/MonsterMMORPG/how-to-prompt-wan-models-full-tutorial-and-guide)

### Inferences
- The guide now covers Wan 2.5-3.0 hosted models (sound, multi-shot); the vocabulary still applies to local Wan 2.2, but multi-shot/timestamp prompts are a hosted-model feature and should not be expected to work in local Wan 2.2.
- A VLM style-prompt writer should be constrained to output exactly these vocabulary slots so prompts are consistent across shots.

### Gaps
- Did not locate the original Wan 2.2 GitHub/HF prompt-extension system prompt text in this pass; Alibaba Model Studio guide is the best official proxy.

## 4. Caption / motion-graphics tools for Shorts and beat cutting

### Takeaway
Free, local options: Remotion's official TikTok caption template (bundles Whisper.cpp), remotion-captioneer, pycaps (MIT, CSS-styled word captions), subreel (Apache-2.0, transparent karaoke overlays), or pysubs2 -> ASS -> ffmpeg/libass burn-in driven by faster-whisper word timestamps. Beat-synced cutting is covered by small skills (code-video-showcase, hyperframes-motion-reel-skill, motion-video-skill).

### Cited Findings
- Remotion TikTok template: animated word-by-word captions on a local video, auto-installs Whisper.cpp — [remotion.dev/templates/tiktok](https://remotion.dev/templates/tiktok); [GitHub template-tiktok](https://github.com/remotion-dev/template-tiktok)
- remotion-captioneer (npm): drop-in caption components (word highlight, karaoke) with word-level timestamps — [pkgstats](https://www.pkgstats.com/pkg:remotion-captioneer)
- pycaps: Python, CSS-styled animated subtitles, MIT, active development, Python 3.10-3.12, install from GitHub — [pycaps mirror README](https://gh.r-mj.com/yehigo/pycaps); [DEV tutorial](https://dev.to/francozanardi/adding-animated-subtitles-to-videos-with-python-4hml)
- subreel: word-by-word karaoke as green-screen H.264 or transparent WebM/ProRes, Apache-2.0 — [PyPI subreel](https://pypi.org/project/subreel/)
- caption-cast: karaoke presets (wipe, neon, bounce, wave) via pysubs2 — [PyPI](https://pypi.org/project/caption-cast/); captify (Whisper + word captions + zoom) — [GitHub](https://github.com/streylix/captify); captions-cli (TS, MIT, local Whisper + ffmpeg/libass, 0 stars) — [ecosyste.ms](https://awesome.ecosyste.ms/projects/github.com%2Fjurczykpawel%2Fcaptions-cli); OpenCut (MIT, Remotion-based engine from timeline + transcript) — [floomhq/opencut](https://github.com/floomhq/opencut)
- yubraaj11/ffmpeg-mcp (~12 stars): FFmpeg MCP with auto captions and short-form formatting — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills)
- Beat cutting: Moessif/code-video-showcase (~584 stars, Python audio analysis + FFmpeg beat sync), Sunwood-ai-labs/hyperframes-motion-reel-skill (~215, 120 BPM grid), bestagentkits/motion-video-skill (~158, beat-synced 1080p motion graphics with VO) — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills)
- Auto-editing: MakeMyClip/editor (silence/retake removal), WhiteTowerAI/cut-as-code (agentic editing, OpusClip/CapCut alternative), kmilo93sd/agent-video-editor (pacing/cuts/captions guidance) — [awesome-claude-video-skills](https://github.com/zhuyansen/awesome-claude-video-skills)

### Inferences
- Since faster-whisper already gives word timestamps, the lowest-dependency path is a small script writing ASS karaoke (`\k`/`\kf` tags, pysubs2) and burning with ffmpeg; Remotion/HyperFrames are worth adding only for richer kinetic typography or overlays.
- Recommended overall stack for this user:
  1. Keep existing comfyui-wan MCP; add artokun/comfyui-mcp (MIT plugin) or Comfy-Org/comfy-mcp for workflow authoring/validation and node/model management.
  2. Style analysis: reelmimic + local Qwen3-VL (ComfyUI-QwenVL) to write per-shot prompts in the Alibaba vocabulary.
  3. Style lock: Wan 2.2 style LoRA via musubi-tuner (1-frame mode, block swap); Wan VACE depth/pose control only when motion must match.
  4. 3D/blocking: blender-mcp (free core; avoid paid fal/3D generators) + mixamo-llm-mocap for motion from reference.
  5. Titles/captions/motion graphics: HyperFrames (Apache-2.0) or Remotion plugin (check license for commercial); ASS/ffmpeg or pycaps for burned captions; beat cut via librosa-style analysis (code-video-showcase pattern).
  6. Optional: OpenMotion locally for rebuilding a reference's motion-graphic layout as editable HTML (avoid the cloud MCP route if staying free).

### Gaps
- No independent verification of caption-tool quality or maintenance for pycaps/subreel/caption-cast.
- Submagic-like open-source full apps (auto-zoom, emoji, B-roll) beyond these were not found in a reliable source.
- Beat-detection libraries (librosa, madmom, aubio) were not separately sourced in this pass.
