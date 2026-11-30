# Wan 2.2 style LoRAs, character consistency, LoRA training and the 16 GB system-RAM limit (RTX 5060 Ti 16 GB, Windows, ComfyUI; researched 2026-11-29)

Scope note: Civitai returned HTTP 403 to direct fetches, so Civitai numbers come from search snippets or the CivArchive mirror. Download counts, ratings and licenses should be re-checked on the live page before downloading. Several findings are from community blogs (wan27.org, genvidkit, apatero, earngenix, freakyjolly), which are lower-quality sources than GitHub issues and model cards. They are flagged where used.

## 1. Style LoRAs for each target look (Wan 2.2, plus Wan 2.1 LoRAs that load on 2.2)

### Takeaway
Wan 2.2 14B has community LoRAs for claymation, LEGO minifigs, pixel-art sprites, generic cartoon and 2D anime. I found no Wan 2.2 LoRA for Pixar/feature 3D, ink/halftone motion comic, low-poly blocky toy, or 35mm film. Those looks are best reached through the base model's built-in style vocabulary ("3D cartoon", "claymation style", "stop-motion animation", "pixel style") plus a styled first frame for i2v. For anime, the Bilibili Index-AniSora V3.2 fine-tune of Wan 2.2 I2V is the strongest option. Note that 14B LoRAs usually come as a HIGH-noise and LOW-noise pair.

### Cited Findings
- **Claymation**: "Claymation Transformation" (Wan2.2 I2V 14B v2.0; Wan2.1 T2V 14B v1.0; a newer v2.1 for MiniMax H3). Triggers for the Wan 2.2 I2V version: "Claymation transformation", "plasticine-transforms". Weight 1.0 (in Kijai VACE workflows). For T2V the page suggests CFG 6.0 and shift 5.0. About 1,302 downloads. The H3 file is 284 MB. No license was stated on the mirror. It is aimed at plasticine morphing/transformation effects, not general clay scenes. — [CivArchive mirror](https://civarchive.com/models/1659949); [Civitai](https://civitai.com/models/1659949/claymation-transformation-wan22-14b-i2vwan21-14b-t2v)
- **LEGO / brickfilm**: "Lego Minifigures", Wan2.2 T2V 14B (HIGH/LOW versions), published Aug 2025. Trigger sentence: "This shot features lego minifigures in a lego world." Download count and license not retrieved (403). — [Civitai](https://civitai.com/models/1658853/lego-minifigures) (via search snippet)
- **Pixel art**:
  - "wan2.2 lora, walk animation, side view sprite animation, pixel style" v1.0: weight 0.7-0.9, 24 frames, 16 fps. — [Civitai](https://civitai.com/models/2172038/wan22-lora-walk-animation-side-view-sprite-animation-pixel-style)
  - "wan2.2 pixel attack animation lora" v2.0: trained on sprite data. Input images should be about 64x64 pixel characters upscaled to 512x512. — [Civitai](https://civitai.com/models/2085866/wan22-pixel-attack-animation-lora)
  - HF "styly-agents/Wan2-2-pixel-animate": pixel sprite animation adapter, LoRA rank 256 (a large file). — [HuggingFace](https://huggingface.co/styly-agents/Wan2-2-pixel-animate)
  - These are sprite-sheet and game-asset oriented, not cinematic pixel-art scenes.
- **2D anime cel**:
  - "Anime Style [WAN 2.2 I2V]" v2.0 (High + Low noise): about 12.5k downloads (the most-downloaded anime result). Triggers "An1meStyl3", "AnimeStyle". Trained on a mix of shows. It counters Wan's drift toward realism or 3D. — [Civitai I2V](https://civitai.com/models/2222779/anime-style-wan-22-i2v)
  - T2V version: [Civitai](https://civitai.com/models/2200950/anime-style-wan-22-t2v). The author notes Wan 2.2 "appears to have a strong bias towards realistic generations".
  - "Switch to Anime Style [WAN 2.2 I2V]": converts a realistic first frame to anime. — [Civitai](https://civitai.com/models/2243780/switch-to-anime-style-wan-22-i2v)
  - Gurren Lagann style Wan 2.2 14B LoRA: the creator says it sometimes still comes out looking 3D even after 300+ epochs. — [CivArchive](https://civarchive.com/models/1897405?modelVersionId=2147818)
- **Index-AniSora (anime)**: Bilibili's anime fine-tune of Wan 2.2 I2V A14B. V3.2 weights are "trained on the stronger wan2.2 model" and can run in about 8 steps. — [Index-AniSora page](https://bilibili.github.io/Index-anisora/)
  - It drops into any Wan 2.2 i2v workflow. GGUF builds load with Unet Loader (GGUF). — [QuantStack/Index-Anisora-V3.2-GGUF discussion](https://huggingface.co/QuantStack/Index-Anisora-V3.2-GGUF/discussions/1)
  - One user there gave up on it and moved to LTX-2 (mixed uptake).
  - Kijai fp8_scaled HIGH/LOW files load with the core UNETLoader. One project reports about 10 min per 5 s clip (GPU not stated). — [GitHub PR](https://github.com/DanielMartinez98/touchsphere-dashboard/pull/32)
- **Generic cartoon (closest to Pixar)**: "(Wan2.2 T2V Lora) - Cartoon Style", trigger "r3tr0c0m1c". Strength 1 works at up to 720x480 (16:9) or 960x720 (4:3). It is a retro-comic cartoon look, not Pixar. — [Civitai](https://civitai.com/models/1862320/wan22-t2v-lora-cartoon-style); [CivArchive](https://civarchive.com/models/1862320?modelVersionId=2107735)
- **Pixar 3D**: the only "Pure-Pixar 3D" LoRA found targets the Anima image model, not Wan. It could be used to make styled first frames for i2v. — [Civitai](https://civitai.com/models/2977368/pure-pixar-3d-or-anima-or)
- **Semi-realistic 3D**: "NN - Semi-realistic - Wan2.2" (HIGH), trained on 334 images. — [Civitai](https://civitai.com/models/2048082/nn-semi-realistic-wan22)
- **Built-in styles**: Alibaba's official Wan prompt guide lists stylization terms demonstrated with Wan 2.2: "3D cartoon", "pixel style / 8-bit pixel style", "claymation style", "stop-motion animation", "puppet animation", "felt style", "black and white animation", "line art illustration", "tilt-shift photography", "VHS glitch aesthetic", "documentary photography style". — [Alibaba Cloud Model Studio prompt guide](https://www.alibabacloud.com/help/en/model-studio/text-to-video-prompt)

### Inferences
- **Pixar, low-poly toy, motion comic, 35mm**: the practical route on this PC is (a) make a strong styled keyframe with an image model or image LoRA, then (b) Wan 2.2 i2v (or the 5B TI2V) with an official style term in the prompt. The prompt should then focus on motion and camera, since the image already carries the style. This matches Alibaba's i2v formula (Motion + Camera movement).
- **Brickfilm "shot on twos"**: no LoRA does this. Generate at 16 fps and drop or duplicate frames in post (for example ffmpeg) to fake 12 fps stop-motion stutter.
- **LoRA size**: Wan 14B LoRAs are usually about 150-600 MB each (rank-dependent). A HIGH+LOW pair uses RAM and VRAM at load. This is minor next to the base model, but it matters at 16 GB RAM. This is an inference; the only verified size is the 284 MB H3 file.

### Gaps
- No live download counts, ratings or licenses for most Civitai pages (403). Civitai LoRAs usually carry the uploader's per-model permissions, not a standard license. Check each page.
- No Wan 2.2 LoRA found for: Pixar/feature 3D, blocky low-poly toy, ink/halftone motion comic, 35mm film grain. A search on Civitai's site filtered to "Wan Video 2.2" with terms like "3D cartoon", "comic", "film grain", "low poly" may find small ones that web search does not index.
- Wan 2.1 14B LoRAs on 2.2: commonly said to load on the 2.2 LOW-noise model with reduced effect. I did not find a primary source confirming quality, so this is unverified.

## 2. Character consistency on Wan 2.2 (Phantom, MAGREF, Stand-In, VACE 2.2 Fun, Lynx, Animate) under 16 GB VRAM + 16 GB RAM

### Takeaway
The best-documented identity stack on Wan 2.2 is Wan2.2-VACE-Fun-A14B (unofficial, from Alibaba PAI's Fun team) with a reference image, optionally plus ByteDance Lynx for faces. Both are 14B-class, so on 16 GB RAM they need GGUF (Q4/Q5) VACE and main model, an fp8 or GGUF text encoder, and careful memory flags. Stand-In, Phantom and MAGREF are Wan 2.1-14B based. A trained character LoRA, or a fixed styled keyframe fed to i2v, remains the most RAM-friendly route to consistency.

### Cited Findings
- **VACE 2.2 Fun**: "has been released by the Fun Team of Alibaba and it is not official". — [WanGP models doc](https://huggingface.co/spaces/USF00/Wan2GP_Demo/raw/main/docs/MODELS.md)
  - GGUF builds: [QuantStack/Wan2.2-VACE-Fun-A14B-GGUF](https://huggingface.co/QuantStack/Wan2.2-VACE-Fun-A14B-GGUF/tree/main) (HighNoise/LowNoise folders).
  - Kijai GGUF VACE modules work "in the WanVideoWrapper as extra_models, or in native workflows using GGUFLoaderKJ node from KJNodes" (Apache-2.0). Module file sizes listed include about 1.4-2 GB (Q4_K_M), 2.04 GB (Q6_K) and 3.25 GB (Q8_0). — [Kijai/WanVideo_comfy_GGUF](https://huggingface.co/Kijai/WanVideo_comfy_GGUF)
  - fp8_scaled VACE modules: [Kijai/WanVideo_comfy_fp8_scaled/VACE](https://huggingface.co/Kijai/WanVideo_comfy_fp8_scaled/tree/main/VACE)
- **Lynx (ByteDance)**: in WanVideoWrapper issue #1307, users report strong face consistency. One called it "phenomenal" with Wan 2.2 VACE. Kijai found full reference strength too strong (weak prompt following, pushes toward front-facing headshots), and lowering strength or limiting blocks helped. It works on animated characters but can swap identity across several faces. For Wan 2.2 i2v, load it on the HIGH-noise model. With Wan Animate, use only the IP-adapter layer. It needs insightface (Python 3.13 wheel problems). One 8 GB RTX 3070 user needed about 740 s per step at 480x640x121 frames. No RAM figures were reported. — [GitHub issue #1307](https://github.com/kijai/ComfyUI-WanVideoWrapper/issues/1307)
- WanGP's developer says VACE + Lynx works "much better than Vace StandIn". This is one developer's opinion. — [WanGP doc](https://huggingface.co/spaces/USF00/Wan2GP_Demo/raw/main/docs/MODELS.md)
- **Stand-In (WeChatCV)**: a plug-and-play identity adapter with about 1% extra parameters (v1.0 = 153M params, for Wan2.1-14B, released 2025-08-12). It was accepted at CVPR 2026. The paper says it also applies to pose-guided generation, stylization and face swap. A Kijai LoRA form exists, and WanVideoWrapper support was labeled work in progress at one point. — [arXiv 2508.07901](https://arxiv.org/html/2508.07901v4); [HF BowenXue/Stand-In](https://huggingface.co/BowenXue/Stand-In); [Koxae/WanVideo_comfy Stand-In README](https://huggingface.co/Koxae/WanVideo_comfy/blob/main/LoRAs/Stand-In/README.md); [CVPR 2026 poster](https://cvpr.thecvf.com/virtual/2026/poster/39942)
- **Wan 2.2 Animate**: specialized for body and face motion transfer. Official ComfyUI docs describe the reference-image character replacement workflow. One user found the Animate GGUF "an easier to use Wan2.2 VACE with better motion tracking especially for facial features". — [ComfyUI docs](https://docs.comfy.org/tutorials/video/wan/wan2-2-animate); [QuantStack Animate GGUF discussion](https://huggingface.co/QuantStack/Wan2.2-Animate-14B-GGUF/discussions/2)
  - A 12 GB GGUF Animate + LoRA workflow exists on Civitai. — [Civitai 2046477](https://civitai.com/models/2046477/lightweight-wan22-animate-lora-12gb-gguf-version)
- A Wan-Animate-2 (Apache 2.0, 7 Aug 2026) is mentioned in a 2026 roundup without specs. — [vdf.ai](https://vdf.ai/blog/best-local-video-generation-models/)
- **Phantom**: listed by WanGP as "Person/object transfer" on Wan 2.1. — [WanGP doc](https://huggingface.co/spaces/oKen38461/WanGP-HunyuanVideoAvatar/blame/main/docs/MODELS.md)
- **Wan 2.2 14B GGUF sizes**: one Q4_K_M expert is about 9.7 GB vs 14.3 GB fp8_scaled. A Q4_K_M HIGH+LOW pair is about 19.3 GB on disk. — [RunPod guide](https://www.runpod.io/articles/guides/comfyui-wan-2-2); [genvidkit](https://www.genvidkit.com/blog/wan-2-2-gguf)
  - Repo: [QuantStack/Wan2.2-I2V-A14B-GGUF](https://huggingface.co/QuantStack/Wan2.2-I2V-A14B-GGUF)
  - Wan2.1 I2V 14B 480P Q4_K_M is 11.3 GB. — [city96 HF](https://huggingface.co/city96/Wan2.1-I2V-14B-480P-gguf/blob/main/wan2.1-i2v-14b-480p-Q4_K_M.gguf)

### Inferences
- **What fits on 16 GB RAM**:
  - 14B Q4_K_M expert (about 9.7 GB) plus a Q4 VACE module (about 2 GB) fits in 16 GB VRAM with little or no block swap. RAM only needs to stage each file at load. ComfyUI unloads the HIGH expert before loading LOW, so peak RAM is roughly one expert plus the text encoder plus Windows (about 3-4 GB).
  - Q5_K_M is probably the ceiling. Q6/Q8 and fp8 (14.3 GB per expert) leave no RAM headroom and force heavy pagefile use.
  - Use an fp8 or GGUF umt5 text encoder, and unload it after encoding.
- **Lynx and Stand-In** add an insightface model plus adapters. That is fine in VRAM terms, but each extra loaded model costs RAM on a 16 GB system.
- **Most RAM-safe consistency**: a character LoRA (Section 3) or a fixed styled keyframe per shot fed to i2v, used together with a consistent prompt descriptor.

### Gaps
- No source found for MAGREF file sizes, license or ComfyUI status on Wan 2.2. My background knowledge: it is a Wan2.1-I2V-14B-based multi-reference model at 480p, with Kijai wrapper support. This is unverified here.
- No Phantom-on-Wan-2.2 port confirmed.
- No user report specifically running VACE 2.2 + Lynx on 16 GB system RAM.
- No head-to-head benchmark of Phantom vs MAGREF vs Stand-In vs Lynx on Wan 2.2.

## 3. Training your own Wan 2.2 style/character LoRA locally (16 GB VRAM, 16 GB RAM)

### Takeaway
Training a **Wan 2.2 TI2V-5B** LoRA on a 5060 Ti is proven: about 12 GB RAM, 9.8 GB VRAM, 30 minutes for a 7-item dataset. Training **14B** LoRAs on 16 GB VRAM works with musubi-tuner plus fp8_base/fp8_scaled and blocks_to_swap 18-28, but runs take 8-12 hours. Block swap holds the swapped blocks in system RAM, so 14B training on 16 GB RAM is high-risk and probably needs a huge pagefile or a RAM upgrade.

### Cited Findings
- **5B on a 5060 Ti (best evidence)**: musubi-tuner discussion #455. User "Auswolf-debug" on a 5060 Ti, Wan 2.2 TI2V 5B, fp8_base + fp8_scaled + fp8_t5, no block swap. 7 items, batch 1, 128 epochs / 896 steps. "Used about 12gb ram and 9.8gb vram", "Training time 30 minutes". — [musubi-tuner Discussion #455](https://github.com/kohya-ss/musubi-tuner/discussions/455)
- **14B on 16 GB VRAM**: same thread. 4070 Ti Super 16 GB, blocks_to_swap 28, fp8_base + fp8_scaled. Video buckets 480x272x65f and 512x512x33f (later 360x360x65f / 640x640x21f). 2400 steps took about 8 hours. 1600 steps each for HIGH then LOW took about 12 hours. RAM not stated. — [Discussion #455](https://github.com/kohya-ss/musubi-tuner/discussions/455)
- Another user found rank 8 worked well for a motion/identity LoRA (1250 steps at rank 32 on a 4090). Training HIGH and LOW separately avoided block swap on 24 GB. — [Discussion #455](https://github.com/kohya-ss/musubi-tuner/discussions/455)
- **Musubi docs**: about 12 GB VRAM for image training and 24 GB for video. At 12 GB use 960x544 or lower plus --blocks_to_swap and --fp8_llm. A Windows guide estimates 16 GB VRAM needs blocks_to_swap 24-32+. — [John6666 HF summary](https://huggingface.co/datasets/John6666/forum1/blob/e2772d17729a88bbc2d7379c6220c46b85ef5a31/wan22_lora_training.md); [note.com Windows guide](https://note.com/memiha_kabano/n/n4faa25186d61?hl=en)
- A ComfyUI musubi trainer node page claims musubi guidance suggests about 24 GB VRAM and 64 GB RAM as a "comfortable floor" for video training. I could not confirm this in musubi's own docs. — [comfy.icu MusubiWanLoraTrainer](https://comfy.icu/node/MusubiWanLoraTrainer)
- AI-Toolkit and diffusion-pipe: no 16 GB-RAM Wan 2.2 reports found in this pass.

### Inferences
- **Recommended path**:
  - Train **style LoRAs on the 5B** with images (stills of the target look). 15-40 images at 512-768 px, rank 16-32, about 1-2k steps, roughly 30-90 min on the 5060 Ti.
  - Train **character LoRAs on the 14B LOW-noise expert only**, image-only, at 512 px. That reduces block-swap RAM. Expect hours, and a high risk of RAM exhaustion with blocks_to_swap 24+ at 16 GB RAM.
  - These figures are extrapolated from the reports above, not measured.
- **Pre-caching**: musubi caches latents and text-encoder outputs to disk first, so the T5 encoder does not have to sit in RAM during training. This helps at 16 GB.
- Images-only datasets teach look and identity. Short clips (17-33 frames) are needed only for motion style (for example "on twos" stop-motion timing).

### Gaps
- No verified system-RAM reading for 14B Wan 2.2 LoRA training on a 16 GB RAM machine.
- No AI-Toolkit (Ostris) or diffusion-pipe low-RAM reports found.

## 4. Which newer models actually run with 16 GB system RAM; is 64 GB RAM the biggest unlock; cost

### Takeaway
With 16 GB RAM, the realistic models are:
- Wan 2.2 TI2V-5B (fp8 or GGUF)
- Wan 2.2 14B at Q4/Q5 GGUF
- HunyuanVideo 1.5 (8.3B) fp8/GGUF at 480p
- the small Kandinsky Lite tier

LTX-2.x (19-22B, with large Gemma-class encoders) has the hardest RAM needs. System RAM, not VRAM, is the main limit for this PC, and 64 GB is the biggest single unlock. However, DDR5 prices spiked in 2025-2026 (about $1,000-1,400 for a 64 GB kit in Nov 2026), so 32 GB is the cost-effective middle step.

### Cited Findings
- **Kijai on RAM at load**: in WanVideoWrapper issue #360, Kijai said "It's the 32GB RAM that's the issue, block swap will only take hold once it gets to the sampler". The crash happened at model load. Fixes: fp8 quantization of the model and text encoder, or GGUF text encoders. — [Issue #360](https://github.com/kijai/ComfyUI-WanVideoWrapper/issues/360)
- **Pinned memory**: non-blocking block swap "pins the memory and keeps it reserved". Users saw over 100 GB of RAM+swap use on Wan 2.2 I2V. Mitigations: the text-encoder removal node and `--cache-none` (mixed results). — [Issue #1017](https://github.com/kijai/ComfyUI-WanVideoWrapper/issues/1017)
- **RAM leaks**: RAM stays high after VACE runs and crashes on the 2nd or 3rd run. — [Issue #805](https://github.com/kijai/ComfyUI-WanVideoWrapper/issues/805); [Issue #1272](https://github.com/kijai/ComfyUI-WanVideoWrapper/issues/1272)
- **Native block swap**: the ComfyUI-JITBlockSwap author's verified workaround for pinned-memory errors is `--disable-pinned-memory --disable-dynamic-vram`. — [ComfyUI-JITBlockSwap](https://github.com/lovemachine100/ComfyUI-JITBlockSwap)
- A guide's troubleshooting table: if RAM maxes out on load with Q8 or large fp8 models, raise the pagefile to 60 GB+, upgrade to 64 GB, or drop to Q5. It lists 32 GB RAM as the minimum. Blog source. — [wan27.org GGUF guide](https://wan27.org/blog/wan-2-2-gguf-guide)
- Hardware guide: 16 GB RAM is the minimum, 32 GB recommended if any model needs CPU offloading. Blog source. — [earngenix](https://www.earngenix.com/tutorials/vram-hardware-guide-ai-video-comfyui)
- **Model specs (2026 roundup)**: — [vdf.ai roundup](https://vdf.ai/blog/best-local-video-generation-models/)
  - Wan 2.2 TI2V-5B: FP16 model 10.0 GB, FP8 text encoder 6.74 GB, 8 GB VRAM with ComfyUI offload, Apache 2.0.
  - Wan 2.2 A14B: 14.29 GB per fp8 expert, Apache 2.0.
  - HunyuanVideo 1.5: 8.3B, fp8 8.33 GB per model, Qwen2.5-VL-7B fp8 encoder 9.38 GB, 14 GB VRAM minimum with offload. Tencent community license excludes EU/UK/South Korea.
  - LTX-2.5 (Aug 2026): 22B, INT8 transformer 21.5 GB, INT8 encoder 15.37 GB, LTX community license (free under $10M revenue), gated.
  - Kandinsky 6.0 Lite (Sep 2026): 3B, transformer 7.48 GB, shared encoder 16.6 GB, MIT.
  - MiniMax H3 (Aug 2026): GGUF from 6.72 GB, 5-6 GB VRAM at 480p via WanGP per the author. Its license excludes US/EU/UK/South Korea.
  - Note: "Kandinsky 5 Lite" from the brief appears to have been followed by Kandinsky 6.0 Lite; verify.
- **HunyuanVideo 1.5**: 16 GB RAM minimum, 64 GB recommended (blog). Runs on 16 GB VRAM with offload. — [apatero guide](http://apatero.com/blog/hunyuan-video-15-comfyui-setup-guide-2025); [localai.computer](https://localai.computer/models/tencent-hunyuanvideo-1-5); [Tencent HF](https://huggingface.co/tencent/HunyuanVideo-1.5)
- **LTX**:
  - Official ComfyUI-LTXVideo README asks for 32 GB+ VRAM. — [localaimaster](https://localaimaster.com/blog/ltx-2-local-setup-guide)
  - An LTX-2.5 16 GB guide says to have 64 GB system RAM (the text encoder is moved to RAM after encoding). Use the distilled model at 8 steps. — [freakyjolly](https://freakyjolly.com/ltx-2-5-comfyui-16gb-gguf-setup/)
  - A DEV guide claims a 16 GB RAM minimum for GGUF. — [DEV](https://dev.to/gary_yan_86eb77d35e0070f5/how-to-install-and-configure-ltx-2-gguf-models-in-comfyui-complete-2026-guide-1d3m)
  - NVIDIA recommends 540p24, 4 s clips, 20 steps for 8-16 GB GPUs. — [NVIDIA LTX-2 guide](https://www.nvidia.com/en-sg/geforce/news/rtx-ai-video-generation-guide/)
- **RAM prices (Nov 2026)**: — [BottleneckPC](https://bottleneckpc.com/blog/best-ram-deals); [GameGPU](https://en.gamegpu.com/news/zhelezo/tseny-na-ddr5-vzleteli-za-18-mesyatsev-na-500-i-prevysili-usd1250-za-64-gb); [TechRadar](https://www.techradar.com/pro/64gb-of-ddr5-ram-now-costs-more-than-a-macbook-air-memory-prices-have-surged-300-percent-in-just-six-months)
  - Cheapest first-party 64 GB DDR5-6000 kit: TEAMGROUP T-Force Delta at $999.99 (Nov 10).
  - Other listings: Kingston FURY Beast 64 GB at $1,059.99, G.Skill Trident Z5 Neo at $1,199.99, Crucial DDR5-6400 at $1,399.
  - 32 GB DDR5: about $480 (median about $550).
  - 64 GB DDR5-6000 averaged $200-250 in mid-2025 and passed $1,250 by Aug 2026.

### Inferences
- **Runnable now at 16 GB RAM (ranked by safety)**:
  1. Wan 2.2 TI2V-5B fp8/GGUF at 720p (10 GB model + 6.7 GB fp8 T5 is still tight; prefer a GGUF T5 and a Q8 5B)
  2. Wan 2.2 14B i2v Q4_K_M/Q5_K_M with GGUF T5, 480-576p, ≤81 frames
  3. HunyuanVideo 1.5 fp8/GGUF 480p (its 9.4 GB VL encoder is the RAM problem; use GGUF)
  4. Kandinsky 6 Lite (its 16.6 GB shared encoder would need GGUF or fp8 to fit)
  - Probably not workable: LTX-2.x (21.5 + 15.4 GB files) and MiniMax H3 INT8. Exception: aggressive GGUF builds of LTX with a 40-60 GB pagefile on NVMe, which is slow and risky.
- **Is 64 GB the biggest unlock?** Yes, for model choice. It enables fp8 14B with LoRAs, VACE + Lynx stacks, LTX-2.x, 14B LoRA training, and no pagefile thrash.
- **Cost-adjusted**: 32 GB (about $480 extra if DDR5) captures most of the benefit for Wan Q5/Q8, HunyuanVideo 1.5 and 5B training. 64 GB costs about $1,000-1,400 at current prices.
- If the motherboard is DDR4, prices differ and were not researched. The board's RAM type and number of free slots should be checked before buying.
- **Free step before any purchase**: set a fixed Windows pagefile of about 48-64 GB on the fastest NVMe drive.

### Gaps
- No first-hand Reddit or GitHub report found of someone running Wan 2.2 14B GGUF specifically on 16 GB system RAM (search did not surface r/StableDiffusion threads).
- No DDR4 pricing.
- Kandinsky 5 vs 6 naming is uncertain.

## 5. Prompt techniques for "directed" film looks (official Wan vocabulary, motion, negatives)

### Takeaway
Alibaba's official guide (examples rendered with Wan 2.2) gives the formulas below and a fixed vocabulary for light source, lighting type, time of day, shot size, composition, lens, angle, camera movement, color tone and style. Use one shot size and one camera move per clip, and make motion explicit with speed and amplitude adverbs.

| Formula | Structure |
|---|---|
| Basic | Entity + Scene + Motion |
| Advanced | Entity + Scene + Motion + Aesthetic control + Stylization |
| i2v | Motion + Camera movement only |

### Cited Findings
- **Official vocabulary** — [Alibaba Cloud prompt guide](https://www.alibabacloud.com/help/en/model-studio/text-to-video-prompt):
  - Light sources: daylight, firelight, overcast, clear sky, practical, moonlight, neon/fluorescent.
  - Lighting types: soft, hard, side, rim, backlight, top light, high/low contrast, mixed.
  - Time of day: dawn, sunrise, daytime, sunset, dusk, night, golden hour.
  - Shot sizes: extreme full, full / medium full, medium, medium close-up, close-up, half-length, wide.
  - Composition: center, left-heavy, right-heavy, symmetrical, balanced, short-side.
  - Lens: long-focus, wide-angle, ultra-wide fisheye, medium focal length, tilt-shift.
  - Angles: eye-level, low-angle, high-angle, top-down, over-the-shoulder, aerial.
  - Shot types: clean single, two-shot, group, establishing.
  - Camera movement: push-in, pull-out, move left/right, pan, tilt up/down, tracking, orbiting, follow-cam, fixed camera, drone / fast fly-through.
  - Color tones: warm, cool, low/high saturation, mixed.
  - Motion guidance: speed adverbs ("quickly", "slowly"), amplitude ("swaying violently", "shattering the glass"), and scale (still / slight / large / local / overall). Emotion cues are also supported.
  - Multi-shot timestamps and reference-to-video syntax apply only to Wan 2.6/2.7/3.0 (cloud), not Wan 2.2.
- Wan's camera keywords: "dolly in", "pan left"; "static shot" / "fixed shot" to lock the camera. — [search summary of Alibaba docs](https://help.aliyun.com/en/model-studio/text-to-video-prompt)
- 80-120 words; avoid contradictory instructions; one shot type and one movement. — [wan27 prompt guide](https://www.wan27.org/blog/wan-2-2-prompt-guide); [veed](https://www.veed.io/learn/wan-2-2-prompting-guide)
- Community examples stack "edge lighting, low contrast, warm colors, desaturated colors, high contrast lighting" with the shot type. — [HF MonsterMMORPG guide](https://www.huggingface.co/blog/MonsterMMORPG/how-to-prompt-wan-models-full-tutorial-and-guide)

### Inferences
- **Template per shot**: "[Style term], [shot size], [angle], [lens]. [Subject] [verb + adverb + amplitude] [in scene]. [Camera move]. [Light source + lighting type], [time of day], [color tone]."
  - Example: "3D cartoon, medium close-up, low-angle shot, wide-angle lens. A cube-headed toy knight slowly raises his shield as sparks swirl violently around him. Camera pushes in. Rim light and warm practical firelight, dusk, high saturation."
- **Negative prompt**: Wan's widely used default (Chinese-origin) negative prompt covers oversaturation, static frames, blur, extra fingers, deformed limbs, subtitles, watermark and messy background. It is shipped in ComfyUI's Wan templates. For stylized looks, add "photorealistic, live action, realistic skin" to fight Wan's realism bias (the bias is noted by the anime LoRA author). I did not fetch the exact official negative text in this pass.

### Gaps
- No official Wan 2.2 model-card negative prompt text was retrieved (the ComfyUI template default is from memory, not verified here).
- No controlled test of which lens and grade terms Wan 2.2 actually obeys. Community reports say "fixed shot" and "push-in" are reliable, while focal-length terms are weak. That claim is unverified.
