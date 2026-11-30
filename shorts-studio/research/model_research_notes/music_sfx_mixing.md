# Local music, SFX and audio mixing for 45-90 s animated vertical Shorts (RTX 5060 Ti 16 GB, Windows)

Research date: 2026-11-29. Budget: ~16 tool calls. Tags: **[verified]** = read on a primary page (repo, model card, vendor announcement) this session. **[secondary]** = roundup or blog site, could be wrong. **[prior knowledge]** = from the model's training data (cutoff mid-2026), not re-checked this session. Treat these as leads to confirm.

## Q1. Music generation: which local open-weights models fit cinematic / trailer / lo-fi / synthwave instrumental beds, and how controllable are they?

### Takeaway
For this GPU and for commercial use, the main pick is **ACE-Step 1.5**: MIT license, native ComfyUI support, BPM, key and duration controls, reference audio, repaint and LoRA. Run the 2B turbo or sft model with the 1.7B LM, or XL-turbo with offload. **Stable Audio 3 Small or Medium** is a strong second choice for pure instrumental beds. It has no lyrics path, its training data is licensed, and it can inpaint. Its Community License is free only under $1M a year in revenue and requires registration. Avoid MusicGen, YuE2 and MiniMax Music 3 for monetized channels unless you check their terms.

### Cited Findings
**ACE-Step 1.5** (released Jan 2026; XL 4B variants released 2026-04-02)
- Variants: 2B DiT `turbo` (8 steps, no CFG, "very high quality, medium diversity"), plus `sft` and `base` (50 steps; base supports CFG and is easiest to fine-tune). XL 4B comes as `xl-base`, `xl-sft` and `xl-turbo` with higher quality. LM "planners" come in 0.6B, 1.7B and 4B sizes. [verified] — [ACE-Step-1.5 GitHub](https://github.com/ACE-Step/ACE-Step-1.5)
- VRAM tiers from the README: 8-16 GB means 2B turbo or sft with the 0.6B or 1.7B LM. 16-20 GB means 2B sft or XL turbo. XL needs at least 12 GB with offload and quantization, or 20 GB without offload. Weights are about 9 GB for XL and 4.7 GB for 2B. [verified] — [GitHub](https://github.com/ACE-Step/ACE-Step-1.5)
- The paper claims "<4 GB VRAM" for the base model, under 2 s per full song on an A100 and under 10 s on an RTX 3090. [verified] — [arXiv 2602.00744](https://arxiv.org/abs/2602.00744)
- Duration runs from 10 s to 10 min, with batches of up to 8. Controls: duration, BPM, key/scale, time signature, reference audio, cover, repaint/selective edit, track separation, multi-track layering, Vocal2BGM. LoRA training takes about 8 songs and about 1 h on a 3090 at 12 GB. [verified] — [GitHub](https://github.com/ACE-Step/ACE-Step-1.5)
- The README does not document an explicit "instrumental" flag or structure tags like [intro]/[drop]. **Uncertain**: ACE-Step v1 accepted `[instrumental]` lyrics and section tags in practice [prior knowledge]. Test whether 1.5 honours `[Intro] [Build] [Drop] [Outro]` with lyrics set to `[instrumental]`. — [GitHub](https://github.com/ACE-Step/ACE-Step-1.5)
- License: MIT. A model card says it is "Commercial-Ready" and that generated music can be used commercially. The README disclaimer asks users to check originality and disclose AI use. [verified] — [HF acestep-v15-base](https://huggingface.co/ACE-Step/acestep-v15-base/blob/main/README.md); [GitHub](https://github.com/ACE-Step/ACE-Step-1.5)
- Windows: Python 3.11-3.12, `uv sync`, `start_gradio_ui.bat` (port 7860) or `start_api_server.bat` (port 8001, useful for a Python pipeline). A portable Windows package exists. [verified] — [GitHub](https://github.com/ACE-Step/ACE-Step-1.5)
- ComfyUI has native support through the Audio template "ACE-Step 1.5". **Cover and Repaint are not exposed natively**. The community packs ComfyUI-AceMusic and ryanontheinside's nodes fill the gap. — [Comfy docs](https://docs.comfy.org/tutorials/audio/ace-step/ace-step-v1-5); [Comfy blog](https://blog.comfy.org/p/ace-step-15-is-now-available-in-comfyui); [dev.to ComfyUI-AceMusic](https://dev.to/genelab_999/comfyui-acemusic-the-first-full-implementation-of-ace-step-15-features-that-werent-yet-2kje) [secondary]
- ACE-Step v1 (Apr 2025) is Apache 2.0. [secondary] — [creativeainews roundup](https://www.creativeainews.com/articles/best-open-source-ai-music-models-2026/)

**Stable Audio 3** (Stability AI, May 2026. Sources say 16 May or 20 May.)
- Family: Small SFX (0.6B), Small music (0.6B, up to about 2 min), Medium (2B, up to 6:20), all open weights. Large is API or enterprise only. Family features include variable length and inpainting (single and multi-segment, causal continuation). LoRA training is documented for Small and Medium. The announcement said ComfyUI support was "coming". [verified] — [Stability announcement](https://stability.ai/news-updates/meet-stable-audio-3-the-model-family-built-for-artistic-experimentation-with-open-weight-models); [HF collection](https://huggingface.co/collections/stabilityai/stable-audio-3); [TechCrunch](https://techcrunch.com/2026/05/20/stability-ai-release-a-new-audio-model-that-can-create-six-minute-songs/)
- Small-music card: Stability AI Community License (gated repo). Commercial use is covered by stability.ai/license. The T5Gemma text encoder falls under the Gemma Terms. Generation takes under 2 s on an H200 and "a few seconds" on an M4 MacBook. Example prompts write BPM in free text ("124 BPM") along with genre and "instrumental". There is no structured BPM field and no audio-to-audio. Inference: `StableAudioModel.from_pretrained("small-music").generate(prompt, duration=120)`, or stable-audio-tools with `steps=8, cfg_scale=1.0, sampler "pingpong"`. [verified] — [HF stable-audio-3-small-music](https://huggingface.co/stabilityai/stable-audio-3-small-music)
- Training data: about 1.28M recordings, 806k licensed from AudioSparx plus about 472k Freesound CC0, CC-BY and Sampling+ files, with copyrighted music filtered out. That carries lower copyright risk for monetized Shorts. [verified] — [HF card](https://huggingface.co/stabilityai/stable-audio-3-small-music)
- Community License terms: free for commercial use under $1M a year in revenue, with registration required. Enterprise license and indemnity apply above that. [verified, announcement + secondary] — [Stability](https://stability.ai/news-updates/meet-stable-audio-3-the-model-family-built-for-artistic-experimentation-with-open-weight-models); [creativeainews](https://www.creativeainews.com/articles/best-open-source-ai-music-models-2026/)
- I found no evidence of native ComfyUI nodes for Stable Audio 3 as of this search. Only Stable Audio Open 1.0 is in the Comfy docs. — [Comfy audio models (mirror)](https://www.mintlify.com/Comfy-Org/ComfyUI/models/audio-models)

**Magenta RealTime 2** (Google; the official page says 4 June 2026, a roundup says 28 May)
- 2.4B base model and 230M small model. Steered by text, audio style prompts and MIDI (notes and drums). 40 ms frames with about 200 ms control latency. The packaged apps and plugins are **Apple Silicon / MLX** only. No tempo control is mentioned. Code: github.com/magenta/magenta-realtime, weights huggingface.co/google/magenta-realtime-2, `pip install magenta-rt`. [verified] — [Magenta RT2 page](https://magenta.tensorflow.org/magenta-realtime-2)
- Weights are reportedly CC BY 4.0 and Google "claims no rights in outputs". Trained on mostly instrumental stock music. [secondary] — [creativeainews](https://www.creativeainews.com/articles/best-open-source-ai-music-models-2026/)
- Windows/CUDA support for MRT2 is not shown on the page. MRT v1 ran on Colab TPU or GPU [prior knowledge].

**Other models**
- **MusicGen / AudioCraft (incl. JASCO)**: weights are CC BY-NC 4.0, so **no commercial use**. [secondary] — [creativeainews](https://www.creativeainews.com/articles/best-open-source-ai-music-models-2026/)
- **YuE v1**: Apache 2.0, and the card encourages monetizing with credit. **YuE2 (Sep 2026)**: CC BY-NC 4.0, needs about 24 GB GPU and 24 GB RAM. Not suitable. [secondary] — [creativeainews](https://www.creativeainews.com/articles/best-open-source-ai-music-models-2026/); [mer.vin YuE2](https://mer.vin/news/yue2-3b-claims-it-beats-suno-v6-on-open-music-generation/)
- **DiffRhythm / DiffRhythm 2**: code and DiT are Apache 2.0, but the VAE comes from Stable Audio Open (Stability Community License) and the MuQ-MuLan style encoder is CC BY-NC 4.0. That is a mixed-license trap. An instrumental mode was added. — [issoh.co.jp write-up](https://www.issoh.co.jp/md/tech/5685) [secondary]; [HF license discussion](https://huggingface.co/ASLP-lab/DiffRhythm-base/discussions/2); [DiffRhythm+ paper](https://arxiv.org/html/2507.12890v2)
- **HeartMuLa** (Jan 2026): 3B open release under Apache 2.0, with 7B still "to-do". Focused on vocals. — [HeartLib GitHub](https://github.com/HeartMuLa/HeartLib); [creativeainews](https://www.creativeainews.com/articles/best-open-source-ai-music-models-2026/)
- **MiniMax Music 3** (open weights Aug 2026, about 11B): sources disagree on the license. One says CC BY-NC, another says a "Community" license that requires AI labelling and written approval above $20M a year. VRAM is about 22 GB with offload, or 8 GB with layer streaming. — [creativeainews](https://www.creativeainews.com/articles/best-open-source-ai-music-models-2026/); [mer.vin](https://mer.vin/news/minimax-music-3-is-open-weight-but-not-open-for-business/); [oflight](https://www.oflight.co.jp/en/columns/minimax-music3-requirements-local-2026)
- **LeVo / SongGeneration**: license unclear. [secondary] — [creativeainews](https://www.creativeainews.com/articles/best-open-source-ai-music-models-2026/)

### Inferences
- **Recommended setup on a 16 GB card:** ACE-Step 1.5 2B-sft (or XL-turbo with offload) plus the 1.7B LM, called through `start_api_server.bat` from the Python pipeline. Generate **one continuous bed for the whole Short** (e.g. 62 s at a set BPM such as 100 or 128), not a separate clip for each shot. This alone should fix much of the "doesn't fit the mood" problem, because per-shot synthesized clips have no musical arc.
- Use structure in the prompt (e.g. "cinematic hybrid trailer, 100 BPM, D minor, instrumental, low pulsing intro, build, big drop") and then **hit the timestamps in post**. Pick the generated take whose detected drop (from onset/energy analysis) is closest to the reveal, then time-stretch or trim it to fit, or use ACE-Step repaint to regenerate one section. No reviewed model guarantees "drop at t = 34.0 s" from the prompt alone.
- **Reference track:** ACE-Step accepts reference audio and cover. Stable Audio 3 offers inpainting or continuation only. Only use a reference track you hold rights to, because cover-style generation from copyrighted trailers adds legal risk.
- Genre fit (untested, [prior knowledge]): ACE-Step and Stable Audio both handle synthwave and lo-fi well. Orchestral or trailer "epic" output is generally weaker and more generic from all open models. Hybrid electronic-trailer prompts (braams, risers, pulses) tend to work better than pure orchestra.

### Gaps
- No measured VRAM or speed for any of these on an RTX 5060 Ti (Blackwell, sm_120). PyTorch CUDA 12.8+ builds are needed. Verify locally.
- I could not open the SongBloom, InspireMusic, JASCO or Levo cards this session, so their licenses and VRAM are unconfirmed.
- I found no blind quality comparison of instrumental cinematic or trailer output across these models.
- Whether ACE-Step 1.5 honours structure tags or timestamps for instrumentals is unverified.

## Q2. Video-to-audio / SFX: which local models give usable whooshes, impacts and footsteps in sync?

### Takeaway
**HunyuanVideo-Foley XL** (about 8 GB with offload) or **MMAudio** (via Kijai's ComfyUI node) are the realistic local V2A options on 16 GB. For a stylized animated Short, a practical recipe is to generate whooshes and impacts with **Stable Audio 3 Small-SFX** or a CC0 library and place them on cut and beat timestamps from your own shot list. That is more controllable than V2A, which is tuned for realistic footage.

### Cited Findings
- **HunyuanVideo-Foley** (Tencent): XXL default needs about 20 GB normally and about 12 GB with offload. XL needs about 16 GB normally and about 8 GB with offload. [verified] — [GitHub](https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley); [paper](https://arxiv.org/abs/2508.16930v1)
- Community ComfyUI port: fp8 runs under 8 GB, and with block swap under 4 GB (community claim). — [phazei/ComfyUI-HunyuanVideo-Foley](https://github.com/phazei/ComfyUI-HunyuanVideo-Foley)
- **MMAudio** (Sony/UIUC, hkchengrex): ComfyUI via [kijai/ComfyUI-MMAudio](https://github.com/kijai/ComfyUI-MMAudio). Uses `mmaudio_large_44k_v2_fp16.safetensors` plus the BigVGAN v2 vocoder and CLIP. Kijai's repo lists MIT. Another community mirror lists **CC BY-NC 4.0**, a conflict. The original repo had a separate (non-commercial?) weights license [prior knowledge, uncertain]. — [Kijai/MMAudio_safetensors](https://huggingface.co/Kijai/MMAudio_safetensors/blob/main/README.md); [AEmotionStudio mirror](https://huggingface.co/AEmotionStudio/mmaudio-models/blob/main/README.md)
- MMAudio is the joint-training baseline that 2026 papers compare against. — [MMAudio paper](https://arxiv.org/html/2412.15322v1)
- **Kling-Foley** reports SOTA on its own Kling-Audio-Eval set (20,935 clips), which is self-reported. — [arXiv 2506.19774](https://arxiv.org/abs/2506.19774v1)
- **ThinkSound** works in three stages (CoT MLLM, Foley, object refinement, editing) and reports SOTA plus out-of-distribution results on Movie Gen Audio. — [arXiv 2506.21448](https://arxiv.org/abs/2506.21448)
- **FoleyBench** found that 74% of clips in earlier V2A eval sets had poor audio-visual correspondence, so older benchmark claims are weak. — [FoleyBench](https://arxiv.org/html/2511.13219v2)
- 2026 follow-ups: ControlFoley (Apr 2026, treats MMAudio, HunyuanVideo-Foley, Kling-Foley and ThinkSound as representative), Foley-Omni and FoleyGenEx (Jun 2026). — [ControlFoley](https://arxiv.org/html/2604.15086); [Foley-Omni](https://arxiv.org/html/2606.03672); [FoleyGenEx](https://arxiv.org/html/2606.14049v1)
- **Stable Audio 3 Small-SFX** (0.6B, open weights, Community License). — [HF collection](https://huggingface.co/collections/stabilityai/stable-audio-3)

### Inferences
- Wan-rendered animated clips (blocky toy, anime, pixel) are out of distribution for V2A models trained on VGGSound-style real footage. Expect plausible ambience but unreliable sharp transients. The deterministic SFX-on-timestamps approach above is more dependable for whooshes on cuts and impacts on hits.
- If V2A is used, run it per shot (clips of 5-8 s match MMAudio's default 8 s window [prior knowledge]) and mix it low (-25 to -30 LUFS short-term) as a texture layer.

### Gaps
- I found no head-to-head sync numbers (DeSync, IB-score) in one table across all eight requested models. Not checked: AudioX, TangoFlux, AudioLDM2, Stable Audio Open 1.0 SFX. From prior knowledge: TangoFlux is fast text-to-SFX, but its weights are non-commercial (Stability-derived). AudioLDM2 is older and lower quality. All unverified.
- ThinkSound and Kling-Foley VRAM and weight licenses were not confirmed.

## Q3. Royalty-free / CC0 local music libraries and trending sounds

### Takeaway
I could not research this within budget. The only sourced fact is that Freesound hosts a large CC0 pool (about 266k CC0 recordings ended up in Stable Audio 3's training set).

### Cited Findings
- Stable Audio 3 training used 266,324 CC0 plus 194,840 CC-BY Freesound files, so Freesound's CC0 filter is a real source of SFX like whooshes and impacts. — [HF SA3 card](https://huggingface.co/stabilityai/stable-audio-3-small-music)

### Inferences
- From prior knowledge, unverified: YouTube Audio Library (free, some tracks need attribution, usable on Shorts), Pixabay Music (Pixabay content license, not CC0, Content ID issues reported), Kenney / OpenGameArt CC0 SFX packs, and Sonniss GDC bundles (royalty-free, not CC0). "Trending sounds" on TikTok and Reels are mostly licensed commercial tracks picked in-app. They cannot be legally baked into a locally rendered file, and the in-app library is not available for YouTube Shorts uploads. The usual approach is to add the trending sound in the platform editor at very low volume.

### Gaps
- None of the library licenses above were verified this session. I have no data on how creators pick trending sounds.

## Q4. Mixing: loudness targets, ducking numbers, tools, stem separation and beat detection

### Takeaway
Export the final mix at **-14 LUFS integrated, -1 dBTP true peak**. Keep the music bed about **15-20 dB under the voice** while narration plays (narration-heavy explainers lean toward -18 to -20 dB). Duck with a sidechain compressor or a gain envelope: attack about 50-300 ms, release about 500-1500 ms. The current baseline ducks only about 12 dB under words and the bed is too loud. Both point to setting the bed's *base* level lower (about -30 LUFS short-term under voice), not just ducking harder.

### Cited Findings
- YouTube recommends -14 LUFS integrated and -1 dBTP. Quieter uploads are reportedly not boosted. Sources conflict on that, so treat it as unresolved. — [OpenClip loudness](https://openclip.app/learn/loudness-standard); [forasoft LUFS targets 2026](https://www.forasoft.com/learn/audio-for-video/articles-audio/lufs-targets-per-platform-2026); [Sweetwater](https://www.sweetwater.com/insync/how-to-master-audio-for-youtube/) (-13 to -15)
- TikTok and Reels at -14 LUFS appears only in blog posts. I found no official TikTok or Meta spec. — [dev.to](https://dev.to/arthurvalle1_a2586dd2b4bc/mastering-for-reels-tiktok-and-youtube-shorts-the-lufs-14-standard-2ck5)
- Music under voice: "-15 to -20 dB below voice", "-15 dB under narration, -12 dB under casual dialogue", or "music -18 to -12 dB when voice present". One source says voice-centred video can sit at -16 LUFS. — [opus.pro](https://opus.pro/blog/best-loudness-normalizers); [dj-master TikTok BGM](https://dj-master-web.vercel.app/en/blog/tiktok-bgm-mastering-en); [vloggingpro](https://vloggingpro.com/tools/audio-loudness/)
- Ian Shepherd says integrated LUFS is a delivery reference, not a mixing target. — [Sound On Sound](https://www.soundonsound.com/techniques/ian-shepherd-loudness-dynamics)
- ffmpeg `sidechaincompress` is the standard ducking filter (voice is split so one copy keys the compressor). User example: `threshold=0.1:ratio=5`. Cookbook presets: natural is `threshold=0.02:ratio=6:attack=300:release=1500`, tight is `ratio=8:attack=50:release=500` (unofficial). — [ffmpeg-user thread](https://ffmpeg.org/pipermail/ffmpeg-user/2018-August/040933.html); [ffmpeg-cookbook ducking](https://ffmpeg-cookbook.pages.dev/en/articles/audio-ducking/); [official filter docs](https://ffmpeg.org/ffmpeg-filters.html#sidechaincompress)
- Beat tracking: **Beat This!** (CPJKU, `pip install beat-this`) is the current SOTA neural tracker and needs no DBN. On the GlobalTap crowd benchmark, madmom DBN scored F=.897 vs Beat This! F=.841, though most of the gap is metrical level and phase choice. I found no sourced comparison against librosa. — [Beat This! paper](https://arxiv.org/html/2407.21658v1); [PyPI beat-this](https://pypi.org/project/beat-this/); [GlobalTap](https://arxiv.org/pdf/2611.11137)

### Inferences (recipes, starting points to tune by ear)
1. **Gain staging before ducking.** Normalize the narration stem (Kokoro) to about -16 LUFS integrated. Normalize the music bed so its short-term loudness *under voice* is about -32 to -34 LUFS, roughly 16-18 dB below the voice. In gaps or the intro hook without words, let it rise to about -20 to -22 LUFS. Use `pyloudnorm` (`Meter(sr).integrated_loudness`, `normalize.loudness`) [prior knowledge: github.com/csteinmetz1/pyloudnorm].
2. **Envelope ducking (deterministic, preferred for a pipeline).** Kokoro gives word or segment timestamps, so build a gain curve directly: -18 dB under speech, 80-150 ms fade-down starting about 100 ms *before* the word onset (look-ahead, which no real-time compressor can do), and 400-700 ms fade-up after a pause of at least 350 ms. Do not swell back up in gaps shorter than about 350 ms. Apply with numpy, or ffmpeg `volume='...':eval=frame`.
3. **Sidechain compression alternative (ffmpeg):**
   `[1:a]asplit=2[vk][vm];[0:a][vk]sidechaincompress=threshold=0.02:ratio=8:attack=80:release=900:makeup=1[duck];[duck][vm]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.0:LRA=9`
   (0 = music, 1 = voice). Consider `alimiter` at the end. Use two-pass `loudnorm` with measured values for accuracy [prior knowledge]. Avoid `dynaudnorm` on the final mix because it pumps the music back up in pauses.
4. **pedalboard (Spotify)** for Python mastering: HighpassFilter on the music at about 120-150 Hz under voice, or a gentle cut of about -3 dB at 2-4 kHz to make room for speech intelligibility. Add Compressor and Limiter on the master [prior knowledge: github.com/spotify/pedalboard, GPL-3.0].
5. **Reference analysis.** Run Demucs htdemucs_ft, or a BS-RoFormer / MelBand-RoFormer model (via `audio-separator`, the UVR backend), on top-performing reference reels to split vocals and music. Then measure LUFS per stem with pyloudnorm to get the real voice-to-music gap used by successful Marvel recap reels [prior knowledge; repos: github.com/adefossez/demucs, github.com/nomadkaraoke/python-audio-separator].
6. **Cut on beats.** Run `beat_this` on the final bed to get beats and downbeats. Snap shot cuts to the nearest downbeat within ±120 ms, and put whoosh SFX starting about 150-250 ms *before* the cut and impacts *on* the downbeat.

### Gaps
- I found no official TikTok or Instagram loudness spec.
- pyloudnorm, pedalboard, Demucs, BS-RoFormer and madmom details are from prior knowledge, not fetched this session. madmom's Python 3.12 / Windows install status in 2026 is unknown (historically fragile).
- I did not measure the actual voice-to-music gap on real Marvel recap reels. Recipe 5 is the way to get it.
