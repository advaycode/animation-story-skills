# Local open-weights image generation and editing models for consistent start frames (RTX 5060 Ti 16 GB, ComfyUI, late 2026)

Research date: 2026-11-29. Many of the late-2026 models (Qwen-Image-2.1, FLUX 3 Image Klein, Ming-Image, H3-Image, HiDream-O1, ERNIE Image, Krea 2, Anima) were released after the researcher's training data, so everything about them comes only from the sources cited below. Several of those sources are SEO-style blogs, so check each model card before downloading.

## 1. Which models lead on quality, prompt adherence and text rendering (open weights)?

### Takeaway
On the live Artificial Analysis open-weights text-to-image arena, the top models are now late-2026 releases: Ming-Image-0.2-Design, H3-Image, Qwen-Image-2.1 and FLUX 3 Image Klein. The 2025 favourites (Qwen-Image 1.0, FLUX.1, Z-Image Turbo) sit mid-table. For a 16 GB card, the realistic top tier is Qwen-Image-2.1 (int8; non-commercial license), FLUX 3 Image Klein (int8; Kommunity license), FLUX.2 klein 4B (Apache 2.0) and Z-Image Turbo (Apache 2.0).

### Cited Findings
- AA open-weights T2I arena (AA-Image-T2I v2.1, Overall Elo; FLUX.2 [dev] is the 1000 anchor): Ming-Image-0.2-Design 1095 (Nov 2026); H3-Image 1067 (Nov 2026); Qwen-Image-2.1 1049 (Sep 2026); FLUX 3 Image Klein 1040 (Oct 2026); Fibo 2.0 1037; Ideogram 4.0 (Quality) 1026; FLUX.2 [dev] 1000; Cosmos3-Super-Text2Image 987–997; HunyuanImage 3.0 Instruct 985; HiDream-O1-Image 979; Z-Image Turbo 937; HunyuanImage 3.0 934; FLUX.2 [klein] 9B 931; ERNIE Image 908–916; Qwen Image (Aug 2025) 911; GLM-Image 891; FLUX.1 Krea dev 873; FLUX.2 [klein] 4B 838; FLUX.1 dev 813; HiDream-O1-Image-Dev 806; FLUX.1 schnell 742; OmniGen V2 702; Bagel 603. — [Artificial Analysis open-weights leaderboard](https://artificialanalysis.ai/image/leaderboard/text-to-image/open-weights)
- Search-result snippets from an earlier snapshot of the same leaderboard showed different numbers: Cosmos3-Super 1230, HiDream-O1-Image-Dev-2604 1187, ERNIE Image 1167. A third-party export dated 2026-04-06 had FLUX.2 [dev] Turbo on top at 1163. The scale was rebased (v2.1, FLUX.2 dev = 1000), so do not mix Elo numbers across snapshots. — [AA leaderboard](https://artificialanalysis.ai/image/leaderboard/text-to-image); [magichour export](https://magichour.ai/model-leaderboard/image-generation)
- The leaderboard page shows no licenses, and the open-weights Image Editing board's data did not load in the fetch. — [AA](https://artificialanalysis.ai/image/leaderboard/text-to-image/open-weights)
- Qwen-Image-2.1 (released 2026-09-20; Turbo on 2026-10-09): 7B single-stream DiT (32 layers) plus a Qwen3-VL 8B text encoder. One checkpoint handles both generation and editing, with up to 10 reference images, native 2048×2048 output, RGBA transparency and "improved typography". The README says it can "preserve identity for people and products" (for example, a group photo built from 6 portrait references). License: **Qwen Research License (non-commercial)**. Turbo runs in 8 steps. — [Qwen-Image-2.1 README](https://raw.githubusercontent.com/QwenLM/Qwen-Image-2.1/main/README.md); [ComfyUI blog](https://blog.comfy.org/p/qwen-image-21-in-comfyui-open-weight); [ComfyUI docs](https://docs.comfy.org/tutorials/image/qwen/qwen-image-2-1)
- FLUX 3 Image Klein (released 2026-10-15): 5.6B transformer plus a Qwen3-VL 4B encoder, with an optional Qwen3.5 9B prompt upsampler. It does T2I, instruction editing, bounding-box layout and up to 10 references. **FLUX Kommunity License**: non-commercial use, plus commercial use of outputs for individuals and companies under US$5M revenue (with filtering/review and AI disclosure where the law requires it). Text on a sticky note rendered correctly in testing. — [computingforgeeks test](https://computingforgeeks.com/flux-3-klein-comfyui/); [andrew.ooo](https://andrew.ooo/answers/best-open-weight-image-generation-models-2026-ranked/)
- FLUX.2 [dev] (Nov 2025): 32B, up to 10 reference images, edits up to 4 MP, BFL non-commercial license. Too large for 16 GB in practice (FP8 is about 35 GB). — [andrew.ooo](https://andrew.ooo/answers/best-open-weight-image-generation-models-2026-ranked/); [vdf.ai](https://vdf.ai/blog/best-local-image-generation-models/)
- License and size table. Z-Image-Turbo: 6B, Apache 2.0. FLUX.2 klein 4B: Apache 2.0. FLUX.2 klein 9B: FLUX non-commercial. ERNIE-Image: 8B, Apache 2.0, Baidu says 24 GB. HiDream-O1-Image: 8B, MIT, BF16 16.37 GB / FP8 8.07 GB. GLM-Image: MIT, about 23 GB with offload. LongCat-Image: 6B, Apache 2.0. Qwen-Image-2512: 20B, Apache 2.0, FP8 20.4 GB. Krea 2: 12B, community license free under $1M revenue, FP8 13.1 GB. Ideogram 4: non-commercial. SD 3.5 Medium/Large: Stability Community license (free under $1M). HunyuanImage 2.1: 17B, and 3.0: 80B MoE, both under a Tencent community license that excludes the EU, UK and South Korea, and neither suits 16 GB. — [vdf.ai](https://vdf.ai/blog/best-local-image-generation-models/)
- Qwen-Image 1.0 (Aug 2025, 20B, Apache 2.0) is described as having strong multilingual text rendering and the most mature ComfyUI ecosystem. — [andrew.ooo](https://andrew.ooo/answers/best-open-weight-image-generation-models-2026-ranked/)
- The page says Z-Image-Edit had not been released as of its update. — [andrew.ooo](https://andrew.ooo/answers/best-open-weight-image-generation-models-2026-ranked/)
- The common summary across 2026 guides: FLUX.2 for raw quality, Qwen for text, Z-Image for speed. — [thundercompute](https://www.thundercompute.com/blog/best-open-source-image-generation-models); [builderai](https://builderai.tools/blog/best-open-source-image-generation-stack-2026)

### Inferences
- For keyframes that feed Wan 2.2 i2v, Qwen-Image-2.1 int8 is probably the best quality-plus-editing option that fits, if the work is non-commercial. Monetised YouTube Shorts are likely commercial use, so check the license first. FLUX 3 Image Klein's license permits commercial outputs for a small creator under $5M, and it ranks about the same. That makes it arguably the safest top-tier pick. Z-Image Turbo and FLUX.2 klein 4B are the fully permissive (Apache 2.0) options.
- Every one of these models should give far better start frames than single stills from Wan 2.2 5B, which is a video model and is not ranked on image boards.
- Not researched in depth: Chroma, Lumina-Image 2.0, SD 3.5 and HiDream-I1/E1 did not appear near the top of the 2026 board (HiDream-I1/E1 have been superseded by HiDream-O1). They look like lower priorities.

### Gaps
- Ming-Image-0.2-Design and H3-Image (Nov 2026, ranks 1–2): I found no info on their licenses, sizes or ComfyUI support. They are worth a follow-up check.
- No open-weights image-editing leaderboard data was retrieved.
- Qwen-Image-Edit-2509/2511 licenses were not re-verified. The 2025 Qwen-Image line was Apache 2.0, and the Edit models are presumed the same.

## 2. What fits on 16 GB (fp8 / int8 / GGUF / Nunchaku), and how many seconds per image?

### Takeaway
On a 5060 Ti 16 GB, measured warm times at 1024² are about 3 s for FLUX.2 klein 4B FP8, 6–12 s for FLUX 3 Klein int8 and about 21 s cold for Qwen-Image-2.1 int8. Z-Image Turbo figures conflict (2–38 s). ComfyUI's newer int8 "convrot" checkpoints are now the default low-VRAM format. On this card, NVFP4 was measured slower than int8 for FLUX 3 Klein.

### Cited Findings
- FLUX.2 klein 4B FP8 on an RTX 5060 Ti: 2.9 s per 1024×1024 image, peak VRAM 12.2 GB (ComfyUI 0.38.1). — [Civitai workflow](https://civitai.com/models/2991813/flux2-klein-4b-fp8-tested-on-16-gb-rtx-5060-ti-29-s-per-image)
- ComfyUI docs on FLUX.2 klein (measured on a 5090): 4B distilled uses 8.4 GB, 4 steps, about 1.2 s; 4B base uses 9.2 GB, about 17 s. Files: `flux-2-klein-4b-fp8.safetensors`, `flux-2-klein-9b-fp8.safetensors`, encoders `qwen_3_4b` / `qwen_3_8b_fp8mixed`, `flux2-vae`. The example workflow supports multi-reference editing with two LoadImage inputs. — [ComfyUI FLUX.2 klein docs](https://docs.comfy.org/tutorials/flux/flux-2-klein.md); [Comfy blog](https://blog.comfy.org/p/flux2-klein-4b-fast-local-image-editing)
- FLUX 3 Image Klein on a 5060 Ti 16 GB (1024², cold/warm): int8 + w4a8 upsampler 25.3 / 12.2 s; int8 without upsampler 11.3 / 6.0 s; NVFP4 without upsampler 15.6 / 7.8 s; BF16 without upsampler 21.6 / 15.5 s; 2048² with upsampler 54.1 / 40.0 s. Peak VRAM 11.4–15.6 GiB, and process RAM up to about 21 GiB, so 32 GB of system RAM is recommended. Requires ComfyUI v0.42.1 or later. Files: `flux3-image-klein-int8-convrot.safetensors` (5.83 GB), `qwen3vl_4b_int8_convrot`, `qwen3.5_9b_flux3_prompt_upsampler_w4a8`. "NVFP4 was slower than int8 on the 5060 Ti." — [computingforgeeks](https://computingforgeeks.com/flux-3-klein-comfyui/)
- Qwen-Image-2.1 with ComfyUI's int8 template on a 5060 Ti: 1024×1024 in 21.4 s cold (cu130). The source page would not load, so this comes from a search snippet only. — [smeltcore (snippet)](https://smeltcore.com/recipes/qwen-image-2-1-on-rtx-5060-ti-the-int8-comfyui-template-2k-output-and-editing-in-16-gb/)
- Qwen-Image-2.1 sizes: the BF16 image model is 14.23 GB and the encoder 17.53 GB. The INT8 image model is 7.26 GB and the INT8 encoder 6.31 GB, so it fits via INT8. — [vdf.ai](https://vdf.ai/blog/best-local-image-generation-models/)
- Z-Image-Turbo: the model card says it fits "comfortably within 16 GB". BF16 with encoder and VAE is 20.5 GB, and the INT8 ComfyUI build is 6.2 GB. It runs in 8 steps. — [vdf.ai](https://vdf.ai/blog/best-local-image-generation-models/); [runaihome](https://runaihome.com/blog/z-image-turbo-16gb-vram-home-lab-image-gen-2026/)
- Z-Image Turbo speed on a 5060 Ti: sources conflict at about 2–3 s, about 18 s, and 1.56 images/min (about 38 s). — [search summary of gpubattle / willitrunai / bestgpuforai](https://gpubattle.com/ai/geforce-rtx-5060-ti); [willitrunai](https://willitrunai.com/gpus/rtx-5060-ti-16gb)
- Nunchaku: NVFP4 SVDQuant checkpoints need Blackwell (RTX 50 series); older GPUs use the INT4 variants. The paper reports a 3.1× speedup on a 5090. — [HF blog: Nunchaku in Diffusers](https://huggingface.co/blog/nunchaku-diffusers)
- A Nunchaku NVFP4 build of Qwen-Image-Edit-2511 exists, about 11 GB at r32 and RTX 50 only. — [stuqiu/nunchaku-qwen-image-edit-2511](https://huggingface.co/stuqiu/nunchaku-qwen-image-edit-2511); [nunchaku-ai/nunchaku-qwen-image](https://huggingface.co/nunchaku-ai/nunchaku-qwen-image/blob/fd7d045cae217cb9366fa28c35598457e2a6c93f/README.md)
- Nunchaku's supported-models list includes Z-Image-Turbo (NVFP4). Sources disagree on whether NVFP4 works on all Blackwell cards or only the 5090; the Blackwell-wide statement has better support. — [deepwiki Nunchaku models](https://deepwiki.com/nunchaku-ai/nunchaku/4-supported-models)
- The full-precision Qwen-Image-Edit (20B) needs about 42 GB and will not fit unquantized. One aggregator lists about 14.7 s quantized. — [willitrunai](https://willitrunai.com/gpus/rtx-5060-ti-16gb)
- HiDream-O1-Image fits on 16 GB only at FP8 (8.07 GB). Krea 2 FP8 is 13.1 GB. — [vdf.ai](https://vdf.ai/blog/best-local-image-generation-models/)

### Inferences
- Rough throughput per 1024² frame on this card: klein 4B about 3 s, FLUX 3 Klein about 6–12 s, Qwen-Image-2.1 int8 about 15–25 s (Turbo, 8 steps, probably faster). A full 20-shot keyframe set, with 4 candidates per shot, takes roughly 5–30 minutes depending on the model.
- With 16 GB of VRAM, system RAM (32 GB or more) becomes the bottleneck for model swapping between the image model and Wan 2.2. Unload models between stages.
- Generating at 2K on Qwen-Image-2.1 or FLUX 3 Klein is unnecessary when Wan 2.2 takes 720p input. Generate at about 1MP in the target aspect ratio (9:16, for example 720×1280 or 768×1344).

### Gaps
- No reliable 5060 Ti timing for Qwen-Image-Edit-2511 Nunchaku or for Z-Image Turbo. Benchmark these locally.
- No Nunchaku build was found for FLUX.2 klein or Qwen-Image-2.1.
- GGUF availability for the late-2026 models was not confirmed. ComfyUI is shipping int8 "convrot" files instead.

## 3. Character consistency across 15–20 shots: multi-reference editing, IP-Adapter/PuLID/InstantID, and local LoRA training

### Takeaway
In late 2026 the main method is reference-based editing in the model itself: Qwen-Image-2.1 and FLUX 3 Klein take up to 10 refs, Qwen-Image-Edit-2511 up to 3, and FLUX.2 klein two or more. Build a character sheet once (face close-up, front and back full body) and feed it as refs to every shot. A character LoRA on Z-Image or FLUX.2 klein 4B is trainable on 16 GB. Qwen-Image LoRA training on 16 GB is reported as OOM or very tight.

### Cited Findings
- Qwen-Image-Edit-2511 improves over 2509 in identity preservation, with "high-fidelity fusion of multiple person images". It accepts up to 3 reference images in ComfyUI and ships with a 4-step Lightning LoRA option. The official template is material-replacement oriented, so you have to build a character-consistency graph yourself. — [ComfyUI docs 2511](https://docs.comfy.org/tutorials/image/qwen/qwen-image-edit-2511); [Comfy blog](https://blog.comfy.org/p/qwen-image-edit-2511-and-qwen-image); [HF model card](https://huggingface.co/Qwen/Qwen-Image-Edit-2511); [the-decoder](https://the-decoder.com/qwen-updates-image-editing-model-with-better-character-consistency/)
- A community report on 3-ref character sets (face close-up, front body, back body) through TextEncodeQwenImageEditPlus: artifacts at full true-CFG, clean on Lightning, and results that depend on the reference content. — [HF forum](https://discuss.huggingface.co/t/multi-image-edit-3-refs-artifacts-at-true-cfg-fine-on-lightning-reference-content-dependent/175726)
- Qwen-Image-2.1: up to 10 refs via the Text Encode Qwen Image 2.1 node (image_1…image_10), used "for characters, products, and styles". — [ComfyUI blog](https://blog.comfy.org/p/qwen-image-21-in-comfyui-open-weight); [ComfyUI docs](https://docs.comfy.org/tutorials/image/qwen/qwen-image-2-1)
- FLUX 3 Image Klein: up to 10 references, plus bounding-box layout. Multi-image editing workflows exist, but the test page reports no consistency results. — [andrew.ooo](https://andrew.ooo/answers/best-open-weight-image-generation-models-2026-ranked/); [computingforgeeks](https://computingforgeeks.com/flux-3-klein-comfyui/)
- FLUX.2 [dev] supports up to 10 references but does not fit 16 GB. FLUX.2 klein supports multi-reference editing (two LoadImage inputs in the official template). — [andrew.ooo](https://andrew.ooo/answers/best-open-weight-image-generation-models-2026-ranked/); [ComfyUI klein docs](https://docs.comfy.org/tutorials/flux/flux-2-klein.md)
- LoRA dataset size guidance: about 25 varied images beat 60 near-duplicates. Minimums are 12 for Z-Image, 15 for FLUX.2 Klein / Krea 2 and 20 for SDXL. Another guide suggests about 60 images and 4,000–6,000 steps for Z-Image Base. — [iimagined LoRA guide](https://iimagined.ai/blog/lora-training-guide-consistent-ai-influencer-faces); [neurocanvas](https://neurocanvas.net/blog/ai-toolkit-vs-onetrainer-zimage-guide/)
- VRAM for training: Z-Image is feasible on 16 GB (quantized, low-VRAM mode). FLUX.2 Klein 4B estimates range from 12–16 GB to 24 GB. For 9B, use layer offloading, 7-bit quant and rank 8–16. One user report says Qwen Image and Flux.2 Klein go OOM on 16 GB, and another guide says Qwen needs 24 GB at FP8, or 12 GB with heavy block swap and 64 GB of RAM. — [localaimaster AI-Toolkit guide](https://localaimaster.com/blog/ai-toolkit-lora-training-guide); [note.com comparison](https://note.com/ai_techlog/n/n18cf9192afcb?hl=en); [sanj.dev](https://sanj.dev/post/lora-training-requirements-guide/)
- Training time: FLUX.2 klein takes 15–30 minutes on a 4090 in one source and about 1 hour for 1,800 steps of Klein 4B in another. — [localaimaster](https://localaimaster.com/blog/ai-toolkit-lora-training-guide); [earngenix](https://www.earngenix.com/blog/ai-toolkit-vs-kohya-vs-fluxgym)
- Tooling: AI-Toolkit (ostris) is the most recommended trainer. For FLUX.2, Qwen-Image and Z-Image, use AI-Toolkit, OneTrainer or musubi-tuner, because kohya sd-scripts does not list those models. FluxGym is FLUX.1-era. — [localaimaster](https://localaimaster.com/blog/ai-toolkit-lora-training-guide); [earngenix](https://www.earngenix.com/blog/ai-toolkit-vs-kohya-vs-fluxgym)
- lora-dataset-studio (GitHub) is a local, ComfyUI-powered tool. It builds a character dataset from one photo, captions it (JoyCaption), and trains with ai-toolkit for Krea 2, FLUX.1, FLUX.2 Klein, Qwen-Image 2.1, Z-Image, SDXL and Anima. — [perfectgf/lora-dataset-studio](https://github.com/perfectgf/lora-dataset-studio)

### Inferences
- Suggested pipeline:
  1. Generate a hero character sheet in the target style.
  2. Use multi-ref edit (Qwen-Image-2.1 or FLUX 3 Klein; Qwen-Image-Edit-2511 if you need Apache 2.0) to make 15–25 varied poses.
  3. Use those as references for every shot. Optionally, train a Z-Image or klein-4B LoRA on them (about 25 images, roughly 1–2 h on a 5060 Ti, which is a guess scaled from 4090 figures) for the strongest lock.

  Bootstrapping a dataset from one generated image (step 2) is what lora-dataset-studio automates.
- IP-Adapter, PuLID and InstantID are SDXL / FLUX.1-era face-ID adapters. I found no 2026 sources showing ports to Qwen-Image-2.1, FLUX 3 Klein or Z-Image. Built-in multi-ref editing appears to have replaced them for new models. They remain relevant only on an SDXL / Illustrious anime path. This is an inference.
- Stylized non-human characters (LEGO minifigs, blocky toys, pixel sprites) suit reference editing better than face-ID tools, which are trained on real faces.

### Gaps
- No head-to-head consistency benchmark (for example identity-similarity scores) comparing Qwen-Image-2.1, FLUX 3 Klein and Qwen-Edit-2511 was found.
- No measured LoRA training times on a 5060 Ti specifically.
- Whether FLUX 3 Klein LoRA training is supported in AI-Toolkit was not confirmed.

## 4. Style LoRAs for the target looks, and anime-specific bases

### Takeaway
Style LoRAs exist on Civitai/HF for pixel art (Z-Image, Qwen-2512, FLUX.1) and Pixar-like 3D (Krea 2 / Z-Image Turbo), and there is a stylized-PBR animation LoRA for Qwen/Klein. LEGO LoRAs were found only for SDXL/SD1.5. For anime/cel, the main 2026 bases are Anima (newer, non-commercial) and NoobAI-XL / Illustrious XL (SDXL, huge LoRA ecosystem; Pony is superseded).

### Cited Findings
- Pixel art LoRA for Z-Image Turbo (no trigger word; put "pixel art" in the prompt). — [HF elusarca pixel-art Z-Image](https://huggingface.co/reverentelusarca/elusarca-pixel-art-style-lora-zimage-turbo)
- Pixel Art Redmond for Qwen-Image. — [HF artificialguybr PIXELART-REDMOND-QWENIMAGE](https://huggingface.co/artificialguybr/PIXELART-REDMOND-QWENIMAGE/blob/main/README.md)
- Search results also listed a Qwen-Image-2512 pixel-art LoRA (trigger "Pixel Art, PixArFK") and a FLUX.1 dev hard-edge pixel LoRA (downscale 4× nearest-neighbour). — [civarchive mirror](https://civarchive.com/models/1408208)
- A Pixar/Disney CGI LoRA for Krea 2 with a Z-Image Turbo version (trigger "3dpixar"), and a "Stylized PBR Animation" LoRA for Qwen/Klein (claymation-adjacent). — [Civitai 2362311](https://civitai.com/models/2362311); [Civitai 2831766](https://civitai.com/models/2831766)
- LEGO: only "LeLo" (SDXL/SD1.5) was found. — search result via [civarchive](https://civarchive.com/civitasbay/models/12D260E1C29943B9EF7042910224441402BEB2DF/versions/12D260E1C29943B9EF7042910224441402BEB2DF)
- A Civitai 2026 stylization cookbook covers Krea 2, Qwen, Flux.2 Klein 9B, Z-Image and Flux.1 Dev style families. It warns that long, overloaded prompts wash the style out. — [Civitai article 36938](https://civitai.com/articles/36938)
- fal publishes Krea 2 style LoRAs on HF. — [HF laoK888/fal-Krea-2-Style-LoRAs](https://huggingface.co/laoK888/fal-Krea-2-Style-LoRAs)
- Anime: Anima (Base v1.0 dated 2026-05-15, non-commercial license, natural-language prompting) was the base for 9,239 new LoRAs in a month versus 7,695 for Illustrious. NoobAI-XL V-Pred 1.0 is called the strongest Illustrious-family model but fiddly to set up. Illustrious XL has replaced Pony as the dominant SDXL anime base. — [lilting.ch Anima ecosystem](https://lilting.ch/en/articles/wai-anima-anima-ecosystem-evolution); [insiderllm](https://insiderllm.com/guides/best-anime-stylized-checkpoints-local-image-generation/); [techtactician Illustrious](https://techtactician.com/best-illustrious-xl-sdxl-anime-model-fine-tunes-comparison/); [airmore](https://airmore.ai/ai-review/local-anime-ai-image-models-comparison)
- Mirror sites (civarchive, CivitasBay) appear often. Check the original Civitai pages and base-model compatibility before downloading. — [search summary](https://civitai.com/articles/36938)

### Inferences
- Of the six target looks, here is the suggested starting point for each:
  - **Pixar-3D:** base model prompting (Qwen-Image-2.1 / FLUX 3 Klein) plus the "3dpixar" LoRA on Z-Image.
  - **Anime/cel:** Anima or an Illustrious/NoobAI checkpoint (both SDXL-class, very fast on 16 GB), or style-transfer a reference into Qwen-Image-2.1.
  - **LEGO brick:** strong modern bases can probably prompt it directly. Otherwise, train your own small style LoRA, since only an SDXL LEGO LoRA exists.
  - **Pixel art:** the Z-Image / Qwen pixel LoRAs, then a nearest-neighbour downscale.
  - **Ink motion comic:** a base model plus a comic LoRA (no specific one verified).
  - **Live-action 35mm:** Z-Image Turbo is noted for photorealism, and FLUX 3 Klein and Qwen-Image-2.1 also suit it.
- Style can also be transferred by editing: pass a style reference image plus a character reference to a multi-ref model. This avoids LoRA-compatibility issues with the newest bases.

### Gaps
- No verified LoRAs yet for Qwen-Image-2.1 or FLUX 3 Klein (both are too new). Claymation-specific and ink/halftone comic LoRAs were not verified.
- Neta Lumina and Lumina-Image 2.0 anime models: no 2026 sources found.

## 5. Upscalers and detailers for final frames

### Takeaway
SeedVR2 is natively supported in ComfyUI. It comes in 3B and 7B sizes with INT8 / FP8 / NVFP4 / GGUF builds and an official single-image upscale template, and the quantized 7B should fit 16 GB.

### Cited Findings
- SeedVR2 is native in ComfyUI (PR #14424). It has 3B and 7B variants in FP16, FP8, INT8, NVFP4 and MXFP8, and single-image upscale templates for 3B INT8 and 7B INT8 (`seedvr2_7b_int8_convrot.safetensors`). The 3B is lower VRAM and the 7B is higher quality. — [ComfyUI SeedVR2 docs](https://docs.comfy.org/tutorials/utility/seedvr2); [comfyorg/comfyui_seedvr2](https://github.com/comfyorg/comfyui_seedvr2)
- GGUF Q4_K_M sizes: 3B is 1.91 GB and 7B is 4.64 GB. The community node and models are Apache 2.0. — [AEmotionStudio SeedVR2-models](https://huggingface.co/AEmotionStudio/SeedVR2-models/blob/main/README.md); [numz/SeedVR2_comfyUI](https://huggingface.co/numz/SeedVR2_comfyUI)

### Inferences
- For Wan 2.2 input, upscaling the start frame is optional, because Wan resizes to 720p. SeedVR2 is more useful on the final video, or on thumbnail stills. Upscale keyframes only when they show visible artifacts.

### Gaps
- No measured SeedVR2 peak VRAM or seconds per image on a 16 GB card.
- Face/hand detailers (Impact Pack FaceDetailer, etc.) were not researched for the 2026 models.
