# Local open-weights video models for stylized animated Shorts on an RTX 5060 Ti 16 GB (as of 2026-11-29)

Baseline: Wan 2.2 14B I2V (fp8 high/low noise + lightx2v 4-step LoRAs), ~832x480, 16 fps, ~5 s, ComfyUI on Windows.

Research note: most of the 2026 coverage is third-party blogs, model-card pages and vendor marketing. Where I could reach a primary source (Artificial Analysis pages, the Hugging Face MiniMax-H3 card, the Bilibili GitHub, the Comfy blog), it is marked. I found no Reddit benchmark threads with timings on a 5060 Ti specifically. About 18 tool calls were used.

## 1. Did Alibaba open-source Wan 2.5 / 2.6 / 2.7 / 3.0? What is the newest open Wan?

### Takeaway
No. Wan 2.5, 2.6, 2.7 and 3.0 are hosted/API-only. **Wan 2.2 (28 Jul 2025, Apache 2.0) is still the newest open Wan video base model.** The open additions since then are add-on models for Wan (for example Wan Animate 2), not a new open base.

### Cited Findings
- "As of 5 November 2026, Wan 3.0 has no public weights, code or licence." Wan 2.5, 2.6 and 2.7 are hosted only. Wan 2.2 (28 Jul 2025, Apache 2.0) is "still the newest open Wan video flagship". The Wan-AI HF org holds about 27 repos from the 2.1/2.2 lines, and code is at github.com/Wan-Video/Wan2.2. — [kenerateai](https://kenerateai.com/blogs/is-wan-3-0-open-source)
- As of 24 Sep 2026 there were no Wan 2.5 weights on the official HF or GitHub. Alibaba's docs list `wan2.5-t2v-preview` / `wan2.5-i2v-preview` as hosted only. — [wan27.org](https://wan27.org/blog/wan-2-5-open-source-guide); [8frame](https://www.8frame.co/blog/is-wan-3-open-source); [framesurfer](https://framesurfer.com/blogs/wan-ai-video-generator)
- Conflicting claims that Wan 2.5 is Apache-2.0 open come from vendor/API marketing pages with no repo link, so they are unreliable. One "no" source admits it once repeated the open claim itself. — [MindStudio](https://www.mindstudio.ai/blog/what-is-wan-2-5-video-open-source); [ModelsLab](https://modelslab.com/wan-25-text-to-video)
- A leaderboard snapshot quoted in a Pika review lists Wan 3.0 at 1324 Elo, a closed model on the overall board. — [aireiter](https://aireiter.com/blog/pika-h3-flex-review-open-weights-6-step-video-model)
- **Wan Animate 2** (Comfy blog, 8 Aug 2026) is "the Wan team's new SOTA character animation model". It is natively supported in ComfyUI, with weights at HF `Comfy-Org/Wan-Animate-2`. A **Lite** variant targets real-time streaming character animation. The optional `WanAnimate2Cache` node roughly halves generation time in exchange for system RAM. The page gives no license, base model, parameter count or VRAM. — [Comfy blog](https://blog.comfy.org/p/wan-animate-2-is-now-available-in)

### Inferences
- Upgrading "within Wan" means better add-ons on 2.2 (Animate 2, Fun VACE 2.2, SVI, newer lightx2v builds), not a new open base.
- Wan Animate 2 weights are downloadable, but its license is unverified. Check the HF card before commercial use.

### Gaps
- Wan Animate 2 license, parameter count, base (2.2 or newer) and 16 GB fit were not confirmed.
- I found no evidence of an open Wan 2.2 "refresh" checkpoint in 2026.

## 2. The candidate field: rankings, specs and licenses

### Takeaway
On Artificial Analysis's open-weights boards, the 2026 top tier is **MiniMax H3 (33B, Jul 2026)** and its derivatives (Hyperflow H3, Pika H3 Flex), well ahead of **LTX-2.5 (22B, Aug 2026)**. The MiniMax-family license excludes the US, EU, UK and South Korea for local deployment without separate authorization, and commercial use of outputs needs a MiniMax commercial license. For an unrestricted commercial local pipeline, the realistic upgrade candidates are LTX-2.5 (free under $10M revenue), HunyuanVideo 1.5 (Tencent community license), Kandinsky 5 Lite (MIT, reported) and Wan-based specialists (AniSora, Apache 2.0). Wan 2.2 is not on the AA open-weights top-7 list, which in that capture contains only MiniMax-family and LTX models.

### Cited Findings
**Artificial Analysis open-weights leaderboards (primary, captured late Nov 2026)**

| Rank | Model | Creator | Released | Elo |
|---|---|---|---|---|
| 1 | MiniMax H3 (768p) | MiniMax | Jul 2026 | I2V 1135; T2V 1164 |
| 2–3 | Hyperflow H3 | Video Rebirth | Sep 2026 | I2V 1120; T2V 1156 |
| 2–3 | Pika H3 Flex | Pika | Oct 2026 | I2V 1116; T2V 1123 |
| 4–5 | LTX-2.5 Fast | Lightricks | Aug 2026 | I2V 914; T2V 938 |
| 4–5 | LTX-2.5 Pro | Lightricks | Aug 2026 | I2V 912; T2V 932 |
| 6–7 | LTX-2.3 Pro | Lightricks | Mar 2026 | I2V 838; T2V 884 |
| 6–7 | LTX-2.3 Fast | Lightricks | Mar 2026 | I2V 832; T2V 831 |

Sources: [AA I2V open weights](https://artificialanalysis.ai/video/leaderboard/image-to-video/open-weights); [AA T2V open weights](https://artificialanalysis.ai/video/leaderboard/text-to-video/open-weights). The fetched capture may be truncated, so older open models (Wan 2.2, HunyuanVideo 1.5 and others) may sit below rank 7. Third-party write-ups give conflicting ranks. — [Pinggy](https://pinggy.io/blog/best_video_generation_ai_models/); [buildfastwithai](https://blog.buildfastwithai.com/best-ai-video-models-2026)

**MiniMax H3 (Hailuo 3.0 open weights)** — primary: [HF MiniMaxAI/MiniMax-H3](https://huggingface.co/MiniMaxAI/MiniMax-H3)
- 33B dense single-stream transformer. About 13B of that is AdaLN branches that are not needed for inference.
- Text encoder is the full Qwen3-VL-32B. Separate visual VAE (16x spatial, 4x temporal, 24 channels) and audio VAE.
- 768p base output (short side 768), 24 fps, 4–15 s, 32 kHz stereo audio. 2K output (H3-Regenerate-2K) is API-only.
- Checkpoints are CFG-distilled. ComfyUI has R2V and T2V templates, and the model tree lists about 106 community quantizations.
- License: MiniMax H3 Community License, with an application form for the US, EU, UK and South Korea. — [HF card](https://huggingface.co/MiniMaxAI/MiniMax-H3)
- Weights were published around 3 Aug 2026. — [explainx](https://explainx.ai/blog/minimax-h3-open-video-model-hailuo-july-2026); [HF blog](https://huggingface.co/blog/ResterChed/minimax-h3-hailuo-3-0)
- License detail (secondary): the US, EU, UK and KR are "Excluded Territories" that must apply to MiniMax. Written approval is needed above $20M yearly revenue. Comfy's docs say commercial use of locally generated outputs needs a MiniMax commercial license sold through Comfy. — [openclawdc](https://openclawdc.com/blog/can-i-run-minimax-h3-locally/); [creativeaishow](https://creativeaishow.com/minimax-h3-open-weights-the-free-33b-ai-video-model-with-native-audio-and-the-license-catch-for-us-creators/)

**Pika H3 Flex (29 Oct 2026)**
- Two LoRA adapters post-trained on MiniMax H3: FL2VA (text/image/first-last frame) and Ref2VA (up to 12 image/video/audio references). Distilled from 50 to **6 steps** (PDMD + ReFL + DPO), with an lcm sampler.
- Locally it runs at 480p or 768p, 5–15 s, 24 fps, with audio. 1080p, 2K and 4K, stems and the prompt enhancer are Pika-hosted only.
- Adapters fall under the MiniMax H3 Community License, so the same territorial issue applies. Only the code is Apache 2.0.
- About 215 GB download. Validated on an H100 80 GB. Community runs: 480p 5 s at 66–69 GiB VRAM; about 5 min per 10 s clip on an RTX 5090.
- Sources: [aireiter](https://aireiter.com/blog/pika-h3-flex-review-open-weights-6-step-video-model); [Pika](https://pika.art/pika-h3-flex); [Pika on X](https://x.com/pika_labs/status/2115860474533466477)

**Hyperflow H3 (Video Rebirth, Sep 2026)**
- Ranked #2–3 on AA. I found no details on its license, size or ComfyUI support. It appears MiniMax-H3-derived (the AA row shows a MiniMax logo), but that is unconfirmed. — [AA](https://artificialanalysis.ai/video/leaderboard/image-to-video/open-weights)

**LTX-2.5 (Lightricks, Aug 2026)** — [freakyjolly 16 GB guide](https://freakyjolly.com/ltx-2-5-comfyui-16gb-gguf-setup/)
- 22B DiT with **joint audio+video in one pass**. Native output up to 4K and up to 50 fps.
- Examples use 121 frames (5 s at 24 fps). Frame counts must be 8n+1. An auto-duration head picks clip length.
- License: LTX-2.x Community License, free for commercial use under $10M annual revenue.
- Checkpoints: Distilled (bf16 42 GB, INT8 21.5 GB, NVFP4 18.7 GB, GGUF), Dev, and Pre-Trained.
- LTX-2.3 (Mar 2026) is the predecessor. One comparison says LTX-2 does up to 20 s in one take. — [wavespeed](https://wavespeed.ai/blog/posts/ltx-2-3-vs-wan-2-2-comparison-2026/)
- The official ComfyUI-LTXVideo README states 32 GB+ VRAM. Community quantized builds go lower (see section 3). — [localaimaster](https://localaimaster.com/blog/ltx-2-local-setup-guide)

**HunyuanVideo 1.5 (Tencent)**
- Minimum 14 GB GPU memory with model offloading. Native ComfyUI support, and the ComfyUI docs pitch it at 24 GB consumer GPUs.
- License `tencent-hunyuan-community`: commercial use allowed with conditions, reported EU/UK exclusion and large-scale-use limits. Verify against the license text.
- Sources: [HF card](https://huggingface.co/tencent/HunyuanVideo-1.5); [ComfyUI docs](https://docs.comfy.org/tutorials/video/hunyuan/hunyuan-video-1-5); [Comfy blog](https://blog.comfy.org/p/hunyuanvideo-15-native-support); [airmore review](https://airmore.ai/ai-review/hunyuan-video-review)

**Kandinsky 5.0 Video Lite**
- Open weights, reported MIT license (one source says Apache 2.0; its VAE reportedly carries Tencent terms). About 12 GB VRAM, though one source budgets 32 GB. Up to 10 s.
- Sources: [bonega](https://bonega.ai/en/blog/kandinsky-5-open-source-ai-video-generation-2025); [apatero](https://apatero.com/blog/kandinsky-5-0-complete-guide-t2i-t2v-i2v-2025); [quantacloud](https://quantacloud.net/guides/open-source-video-generation-models)

**SkyReels V3 (Skywork)**
- Skywork Community License, which permits commercial use. Pipelines are reference-to-video, video extension and talking avatar, not plain T2V.
- Minimum 16 GB at 480p with offload, 24 GB recommended (FP8 weight-only quantization plus block offload below 24 GB).
- Sources: [clore docs](https://docs.clore.ai/guides/video-generation/skyreels); [builderai](https://builderai.tools/tool/skyreels-v3)

**Head-to-head opinions (secondary, method-light)**
- LTX is consistently faster than Wan 2.2: roughly 10–14x in one write-up, 2–3x in another.
- Wan 2.2 is said to win on cinematic motion, prompt fidelity and micro-texture, while LTX-2.3 softens textures in busy motion.
- One table rates stylized output 7.5/10 for Wan 2.2 against 8.5/10 for LTXVideo, with no stated method.
- Sources: [wavespeed](https://wavespeed.ai/blog/posts/ltx-2-3-vs-wan-2-2-comparison-2026/); [ltxworkflow](https://ltxworkflow.com/blog/ltx-2-3-vs-hunyuanvideo-vs-wan2-2-comparison-2026); [aimagicx](https://www.aimagicx.com/blog/open-source-ai-video-models-comparison-2026); [localaimaster](https://localaimaster.com/blog/local-ai-video-generation)

### Inferences
- **Highest quality you can run locally:** MiniMax H3 (and Pika H3 Flex), by a clear margin of about 200 Elo over LTX-2.5. For a US-based creator, though, the license makes local use legally murky without applying to MiniMax, and monetized Shorts plausibly count as commercial use. Treat it as "best quality, license blocker" until the license is read in full.
- **Best upgrade with a clean license on 16 GB:** LTX-2.5 distilled GGUF. It adds native audio (useful for SFX; Kokoro would still handle narration), 24 fps and longer clips. It ranks above LTX-2.3, which commentators already put near Wan 2.2. Its stylized-animation quality against Wan 2.2 plus LoRAs is not proven, so A/B test it on the user's styles.
- Wan 2.2 keeps the deepest control and LoRA ecosystem (VACE, Animate, FLF2V, Civitai style LoRAs) and an Apache 2.0 license. The likely best setup is a hybrid: Wan 2.2 for control-heavy, character-consistent shots, and LTX-2.5 tested for b-roll and audio shots.
- MAGI-1, Step-Video, Mochi and CogVideoX do not appear on the 2026 open-weights top tier I captured. They are likely superseded, but that is unverified.

### Gaps
- No VBench 2026 numbers were found.
- The full AA open-weights list beyond rank 7 (to place Wan 2.2 and HunyuanVideo 1.5) was not visible.
- No primary data was found on MAGI-1, Step-Video, Mochi, CogVideoX successors or SkyReels V2 in 2026.
- No Hyperflow H3 details were found.
- No independent stylized or anime comparison of MiniMax H3 or LTX-2.5 against Wan 2.2 was found.

## 3. Fit on 16 GB, quantizations and speed

### Takeaway
All three main candidates run on 16 GB only with GGUF/INT8 quants plus CPU offload. In practice **64 GB of system RAM** becomes the requirement for LTX-2.5 and MiniMax H3. No 5060 Ti timings were published. The nearest is a 5070 Ti doing MiniMax H3 768p 5 s in about 3–5 min.

### Cited Findings
- **LTX-2.5 on 16 GB:**
  - Files: GGUF Q3_K_M (12.92 GB) or Q4_K_M (15.69 GB) from `Abiray/LTX-2.5-Distilled-GGUF`, plus `realrebelai/LTX-2.5_GGUFs`. Text encoder (Gemma-4 12B GGUF, `elix3r/gemma4-12b-with-proj-ltx-2.5-GGUF`) needs a ComfyUI-GGUF patch.
  - Settings: distilled, 8 steps, CFG 1.0, 24 fps, stage 1 at 960x544, then x2 spatial upscale. Prompt enhancer off.
  - RAM: 64 GB recommended, 32 GB workable with GGUF encoders.
  - Source: [freakyjolly](https://freakyjolly.com/ltx-2-5-comfyui-16gb-gguf-setup/)
- LTX-2.5 quantized variants are described as having a 16 GB floor. — [Runpod](https://www.runpod.io/blog/ltx-2-5-the-open-weights-world-model-built-for-speed-and-how-to-run-it-on-runpod); [note.com](https://note.com/ai_creative_log/n/nd0764eb8f103?hl=en)
- LTX-2 on 16 GB: one report gives about 512x512, 4–6 s clips with occasional out-of-memory errors. — [WaveSpeed](https://wavespeed.ai/blog/posts/blog-ltx-2-comfyui-quickstart/); [DEV](https://dev.to/gary_yan_86eb77d35e0070f5/how-to-install-and-configure-ltx-2-gguf-models-in-comfyui-complete-2026-guide-1d3m); [Thundercompute](https://www.thundercompute.com/blog/ltx-2-3-comfyui)
- **MiniMax H3 on 16 GB:**
  - Files: pruned Q4 GGUF, 11.4–11.6 GB (Q4_K_M recommended). Text encoder NVFP4 (15.69 GB) or Q4_K_M GGUF (14.6–18.2 GB). The ComfyUI template's INT8 model (21 GB) works with offloading. The four template files total about 40 GB.
  - The text encoder, not the 33B DiT, sets the VRAM floor.
  - RTX 5070 Ti: 768p 5 s in about 3–5 min with 64 GB RAM. With 32 GB RAM the system froze. No 5060 Ti run was found, and it is expected to take "several minutes" per clip.
  - Source: [openclawdc](https://openclawdc.com/blog/can-i-run-minimax-h3-locally/)
- Comfy-Org INT8 checkpoints run H3 at about 12 GB with CPU offload. — [willitrunai](https://willitrunai.com/video-models/minimax-h3); [spheron](https://www.spheron.network/blog/deploy-minimax-h3-gpu-cloud/)
- **Pika H3 Flex** is not realistic on 16 GB. Even 480p needs a 24 GB card with offload, and 64 GB+ RAM is recommended. — [aireiter](https://aireiter.com/blog/pika-h3-flex-review-open-weights-6-step-video-model)
- **HunyuanVideo 1.5** needs a 14 GB minimum with offload. — [HF](https://huggingface.co/tencent/HunyuanVideo-1.5)
- **Kandinsky 5 Lite** needs about 12 GB. — [apatero](https://apatero.com/blog/kandinsky-5-0-complete-guide-t2i-t2v-i2v-2025)
- **SkyReels V3** needs 16 GB at 480p with offload. — [clore](https://docs.clore.ai/guides/video-generation/skyreels)
- **Wan 2.2 14B** needs 16 GB+ (the 5B fits 8–12 GB). — [wavespeed](https://wavespeed.ai/blog/posts/ltx-2-3-vs-wan-2-2-comparison-2026/)

### Inferences
- The user's system RAM is decisive. Below 64 GB, MiniMax H3 is likely to freeze, and LTX-2.5 is borderline.
- The 5060 Ti has less compute than the 5070 Ti, so a rough guess is 5–8 min per 5 s 768p H3 clip (unverified extrapolation). LTX-2.5 distilled at 8 steps should be the fastest of the high-tier options.

### Gaps
- No measured seconds per clip on a 5060 Ti or 4060 Ti for LTX-2.5, HunyuanVideo 1.5 or Kandinsky 5.
- No r/StableDiffusion benchmark threads were retrieved.

## 4. Speed-ups (lightx2v, rCM, CausVid, FusionX, caches, SageAttention, Nunchaku)

### Takeaway
The big wins come from step distillation, plus NVFP4 on Blackwell. SageAttention adds about 30–35%. SageAttention 3 (FP4, Blackwell-only) exists, but the evidence on Wan is anecdotal and artifacts are reported above 720p.

### Cited Findings
- **LightX2V `LightWan2.2-A14B`:** NVFP4 quantization-aware 4-step distill with sparse attention, built for Blackwell. Claimed 73.9–118.7x end-to-end speedup against the 40-step original. — [HF lightx2v/LightWan2.2-A14B](https://huggingface.co/lightx2v/LightWan2.2-A14B); [GitHub ModelTC/LightX2V](https://github.com/ModelTC/lightx2v)
- **SageAttention 3:**
  - Uses Blackwell FP4 tensor cores and needs CUDA 12.8+.
  - One RTX 5080 WSL2 report: a 2K video in 5.7 min, with no baseline given.
  - Temporal artifacts are noted above 720p.
  - Source: [k1n0F/sageattention3-blackwell-wsl2](https://github.com/k1n0F/sageattention3-blackwell-wsl2)
- **SageAttention 2.2 on sm_120:** prebuilt wheel, about 35% faster sampling. — [mobcat40/sageattention-blackwell](https://github.com/mobcat40/sageattention-blackwell)
- Windows install guide for RTX 50: about 30–35% faster. It warns that the global flag can give black or corrupted output with Wan/Qwen, so use the per-node CUDA kernel setting instead. — [freakyjolly](https://freakyjolly.com/install-sageattention-windows-comfyui/)
- 12 Wan 2.2 speed tips (caches, distill LoRAs and more). — [aiidelist](https://aiidelist.com/blog/how-to-make-wan-2-2-video-generation-faster)
- Don't stack extra speed LoRAs on Pika H3 Flex or on already-distilled LTX-2.5 checkpoints. — [aireiter](https://aireiter.com/blog/pika-h3-flex-review-open-weights-6-step-video-model); [freakyjolly](https://freakyjolly.com/ltx-2-5-comfyui-16gb-gguf-setup/)
- The `WanAnimate2Cache` node roughly halves Animate 2 time, at the cost of RAM. — [Comfy blog](https://blog.comfy.org/p/wan-animate-2-is-now-available-in)

### Inferences
- The cheapest upgrade to the current pipeline is to swap the fp8 + lightx2v LoRA setup for LightX2V's NVFP4 Blackwell checkpoint on the 5060 Ti, if ComfyUI/Kijai loaders support it. Verify that first.

### Gaps
- No 2026 sources found on rCM, CausVid, FusionX, TeaCache/MagCache or Nunchaku video support. Searches did not surface them, so their current status is unverified.

## 5. Character consistency and control

### Takeaway
Wan 2.2 still has the richest control stack: Animate / Animate 2, Fun VACE 2.2, FLF2V and SVI chaining. Pika H3 Flex Ref2VA (up to 12 references) and MiniMax H3 R2V are the strongest reference-to-video options, but they don't fit 16 GB comfortably and carry license restrictions.

### Cited Findings
- **Wan 2.2 Animate:**
  - Two modes: Mix (character swap from a reference image) and Move (drive a reference character with a video's motion).
  - Native ComfyUI support, with iterative long-video generation and frame-offset chaining.
  - Sources: [ComfyUI docs](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate); [Comfy hub](https://comfy.org/hub/workflows/wan2-2-animate-character-animation-and-replacement-c2c4b45b7df5/)
- **Wan Animate 2 / Lite:** native in ComfyUI as of Aug 2026. — [Comfy blog](https://blog.comfy.org/p/wan-animate-2-is-now-available-in)
- **VACE 14B:** reference images, masking and inpainting. Fun VACE 2.2 is reported better than VACE 2.1 (one user), and VACE holds consistency longer than plain I2V chaining. — [Banodoco KB](https://nathanshipley.github.io/banodoco-kb/kb/wan/index.html)
- **SVI (Stable Video Infinity):**
  - A LoRA that conditions each new clip on the previous frames, used to daisy-chain long shots.
  - Exposure and contrast creep per 81 frames, and character drift, are "rampant" with naive chaining. About 3 overlap frames is the practical maximum.
  - Sources: [wanx-troopers SVI](https://wanx-troopers.github.io/svi.html); [SVIPro_wan22 workflow](https://huggingface.co/datasets/Xeno443/ComfyUI_Workflows/commit/d3f0a2e33a3ded2429967fd0ac9135e2bf8d36ea)
- **Pika H3 Flex Ref2VA:** up to 12 combined image/video/audio references. FL2VA does first/last frame. — [aireiter](https://aireiter.com/blog/pika-h3-flex-review-open-weights-6-step-video-model)
- **MiniMax H3:** ComfyUI R2V template. — [HF](https://huggingface.co/MiniMaxAI/MiniMax-H3)
- **LTX-2.5 IC-LoRAs:**
  - Layout-To-Render, Refine-Details, x2 upscaler, Restore/Deblur, Alpha-Gen, Colorization, Day-To-Night, Clean-Plate and others.
  - Slow-Motion and Cinemagraph LoRAs.
  - LTX-2.3 IC-LoRAs don't work on 2.5.
  - Source: [freakyjolly](https://freakyjolly.com/ltx-2-5-comfyui-16gb-gguf-setup/)

### Inferences
- For recurring characters across a Short, keep Wan 2.2 with VACE / Animate 2 and FLF2V anchors. LTX-2.5's control set is geared toward render and refine, not identity.

### Gaps
- No 2026 status was found for Phantom, MAGREF, Stand-In, Wan S2V, Uni3C or the camera-control LoRAs. Searches did not reach them.

## 6. Anime-specific models and style LoRAs

### Takeaway
**Index-AniSora (Bilibili, Apache 2.0, built on Wan 2.1 I2V 14B)** is the main open anime-specific video model. It loads through Kijai's WanVideoWrapper and fits the existing Wan workflow, so it is the most direct upgrade for the anime/cel variant (V05). I could not research style LoRAs (LEGO, claymation, pixel art, Pixar, comic) on Civitai for 2026.

### Cited Findings
- **Index-AniSora:**
  - V2 and V3 weights are Apache 2.0 on HF and ModelScope. Built on Wan 2.1.
  - An `anisora-anymask` I2V model with temporal and spatial masks was released 31 Oct 2025.
  - Source: [GitHub bilibili/Index-anisora](https://github.com/bilibili/Index-anisora)
- AniSora loads via Kijai WanVideoWrapper. A wiki lists V3, V3.1 and V3.2 in fp16/fp8; V3.1 and V3.2 were not confirmed on the official repo. — [comfyui-wiki](https://comfyui-wiki.com/en/models/wan/anisora)
- A third-party node, `Yuan-ManX/ComfyUI-AniSora`, has about 57 stars and looks stale. — [comfy.icu](https://comfy.icu/extension/Yuan-ManX__ComfyUI-AniSora)
- `aidealab/AnimeGen-I2V` is another anime I2V model on HF. Details were not checked. — [HF](https://huggingface.co/aidealab/AnimeGen-I2V)
- Community LoRA example on Civitai (Wan workflow/LoRA). Contents not checked. — [civitai 2418122](https://civitai.com/models/2418122)

### Inferences
- Because AniSora is Wan-2.1-based, it reuses the user's existing 14B fp8 pipeline and VRAM profile. Low risk, and worth testing for V05 (anime) and possibly V06 (motion comic).
- For LEGO, pixel art and claymation looks, Wan 2.2's large Civitai LoRA ecosystem is still the likely reason to keep Wan in the pipeline. LTX-2.5 LoRAs must be 2.5-specific.

### Gaps
- No 2026 survey of Civitai/HF style LoRAs (anime, claymation, LEGO/brick, pixel art, Pixar/3D, comic) for Wan 2.2, HunyuanVideo 1.5 or LTX-2.5 was completed.
- No 2026 update on ToonCrafter or Animate-Anything was found.
- AniSora V3.x release notes and license per version are not confirmed.
