# Audio craft for viral animated / faceless Shorts on a fully local pipeline (late 2026)

Scope note: about 20 searches and fetches. Primary sources were model READMEs, papers and official licence pages. Anything in the "Inferences" sections that is not backed by a cited source is marked **[unverified / practitioner default]**, so an engineer can tell sourced figures from starting points to tune by ear. Hardware target: RTX 5060 Ti 16 GB, Windows.

---

## 1. Writing narration for TTS (sentence length, punctuation, pace, laughs, breaths, whispers, shouts, per-line tags)

### Takeaway
The script is the biggest lever. Write short spoken sentences, mark emotion per line (not per script), and target about 150 wpm, or 165-180 wpm for high-energy comedy. Don't go above about 180 wpm, which listeners find tiring. Non-verbal tags (laughs, sighs, gasps) only work on models trained on them, and only when used sparingly. The other models need the emotion passed as an instruct string or emotion vector per line, with laughs and breaths added as separate clips.

### Cited Findings
- Speech-rate bands by video style: tutorials 130-145 wpm, documentary 135-150, casual conversational 150-165, high-energy promo 165-180 wpm — [Typecast WPM guide](https://typecast.ai/learn/?p=15068)
- About 150 wpm is the common baseline for explainers. Go slightly slower for dense material — [Guideflow voiceover pacing](https://docs.guideflow.com/help/ai/ai-voiceover/voiceover-pacing); [CapCut explainer voiceover guide](https://www.capcut.com/create/ai-voiceovers-natural-explainer-videos)
- 170-190 wpm suits "dynamic, youthful content". Above about 180 wpm causes listening fatigue and drop-off — [Pippit speaking pace](https://www.pippit.ai/blog/choose-right-speaking-pace-ai-avatar-videos); [Syllaby pacing & silence trimming](https://syllaby.io/blog/voiceover-pacing-silence-trimming-retention-editing/)
- Dia (Nari Labs, 1.6B) supports inline non-verbal tags: (laughs), (clears throat), (sighs), (gasps), (coughs), (sniffs), (whistles) and others. The authors say to use them sparingly and only from the documented list, because unlisted or overused tags cause "weird artifacts" — [Dia-1.6B HF card](https://huggingface.co/nari-labs/Dia-1.6B); [Dia docs mirror](https://docsearch.algolia.com/mcp/docs/repo/nari-labs/dia)
- Chatterbox Turbo (350M, English) supports paralinguistic tags [laugh], [chuckle], [sigh], [shush], [cough], [groan], [sniff], [gasp], [clear throat]. The Multilingual Chatterbox drops these tags or reads them out as letters — [Chatterbox Turbo HF](https://huggingface.co/ResembleAI/chatterbox-turbo); [NVIDIA ACE Chatterbox guide](https://docs.nvidia.com/ace-for-games/chatterbox-tts/programming-guide-tts-chatterbox.html)
- Qwen3-TTS CustomVoice and VoiceDesign (1.7B) take a natural-language `instruct` per call, e.g. "Very happy." or a Chinese "say it in a very angry tone". The Base clone model and the 0.6B models have no instruct control — [Qwen3-TTS README](https://raw.githubusercontent.com/QwenLM/Qwen3-TTS/HEAD/README.md)
- IndexTTS2 takes emotion per call in four ways: an emotion reference clip (`emo_audio_prompt` + `emo_alpha` 0-1), an 8-float `emo_vector` [happy, angry, sad, afraid, disgusted, melancholic, surprised, calm], `use_emo_text` (inferred from the line), or an explicit `emo_text` description. The authors suggest `emo_alpha` ≤ 0.6 with text-driven emotion so the speech stays natural — [index-tts GitHub](https://github.com/index-tts/index-tts)

### Inferences
- **Script format for the pipeline** [practitioner default]: one line per TTS call, each with `speaker`, `text`, `instruct` (Qwen3) or `emo_vector` (IndexTTS2), `pause_after_ms`, and optional `sfx_on_word`. Rendering line by line lets you re-roll one bad line, vary emotion within a scene, and control pauses exactly in the mix rather than trusting the model's punctuation.
- **Sentence rules** [practitioner default]: 4-12 words per sentence. One idea per sentence. Front-load the key noun. Avoid parentheses, semicolons, abbreviations and digits (write "twenty twenty-six", "ten thousand"). Spell names out phonetically if the model mispronounces them; IndexTTS 2.5 supports inline CMU phoneme overrides ([index-tts](https://github.com/index-tts/index-tts)).
- **Punctuation as prosody** [practitioner default, behaviour varies by model]: a full stop gives a falling, finished line. A comma gives a short lift. An ellipsis or em dash gives a hesitation in most AR TTS models. "?" lifts the end. ALL-CAPS on one word often adds stress in LLM-based TTS (Qwen3, Dia, Higgs) but can be spelled out letter by letter by Kokoro, so test per model. For dependable comic timing, don't rely on punctuation. Cut the line before the punchline into a separate clip and insert 300-700 ms of silence in the mix (the "beat").
- **Comic pause recipe** [practitioner default]: setup line → 400-600 ms silence (music ducks or stops) → punchline at slightly lower pitch or deadpan instruct ("flat, unimpressed, quieter") → 150 ms → hit SFX (boing, record scratch, bass drop).
- **Whisper / shout**: Qwen3 instruct handles these as text ("whispering, close to the mic, secretive", "shouting angrily, out of breath"). With IndexTTS2, use an emotion reference clip of a whisper or a shout at `emo_alpha` 0.7-0.9, since the 8-dim vector has no "whisper" axis. Kokoro has no emotion control, so keep it for neutral narration only. **[unverified for Kokoro: from prior knowledge of its 82M, voice-pack-only design]**
- **Breaths**: let breath-capable models (Dia, Higgs, VibeVoice) generate their own breaths. Otherwise, strip TTS breaths and add only 1-2 library breath clips at -20 dB relative to the voice before emotional lines. Robotic delivery usually comes from evenly spaced sentences, so vary the inter-line gaps between 80 and 600 ms.
- **The user's "script needs refinement" complaint** most likely comes from (a) long written-style sentences, (b) one emotion across the whole video, and (c) no designed silences. All three are fixed at script time, not in the mixer.

### Gaps
- No published, model-specific study of how ellipsis, caps or em dashes change prosody in Qwen3-TTS, IndexTTS2 or Kokoro. This needs local A/B tests.
- No source found for genre-specific wpm on TikTok or Shorts specifically (e.g., meme storytime vs. fact explainers). The bands above come from general voiceover guides.

---

## 2. Multi-voice character dialogue: which local models, emotion control, VRAM on 16 GB

### Takeaway
On a 16 GB card, there are two workable approaches. Option A, for most control: render each character line separately with Qwen3-TTS 1.7B (VoiceDesign to invent a voice, then Base clone for consistency, or CustomVoice + instruct) or IndexTTS2 (clone + 8-dim emotion vector), then assemble the dialogue in the mix. Option B, for natural back-and-forth with interruptions and laughs: Dia-1.6B or Higgs Audio v2, which generate [S1]/[S2] dialogue in one pass but give less per-line control and higher artifact risk. VibeVoice leads on long-form multi-speaker realism in Microsoft's own tests, but its official availability is uncertain.

### Cited Findings
- **Qwen3-TTS** (report dated 23 Jan 2026; Apache-2.0 per the paper and HF cards): variants 1.7B-VoiceDesign (voice from a text description), 1.7B-CustomVoice (9 preset speakers + instruct; English presets "Ryan", a dynamic, rhythmic male, and "Aiden", a sunny American male), 1.7B-Base and 0.6B-Base (3-second cloning), 0.6B-CustomVoice (no instruct). 10 languages; streaming with about 97 ms first-packet latency. The README gives no dialogue mode. Documented workflow: design a voice with VoiceDesign → build a reusable clone prompt → generate further lines with Base for a consistent character — [Qwen3-TTS README](https://raw.githubusercontent.com/QwenLM/Qwen3-TTS/HEAD/README.md); [Qwen3-TTS paper](https://arxiv.org/html/2601.15621); [HF card](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice/blob/main/README.md)
- Qwen3-TTS VRAM: no official figure. Third-party estimates conflict: 16 GB+ recommended for 1.7B ([mintlify FAQ mirror](https://www.mintlify.com/QwenLM/Qwen3-TTS/resources/faq)) versus 6-8 GB for 1.7B ([Medium guide](https://medium.com/@zh.milo/qwen3-tts-the-complete-2026-guide-to-open-source-voice-cloning-and-ai-speech-generation-1a2efca05cd6)). FlashAttention 2 is recommended to reduce memory (fp16/bf16 only) — [README](https://raw.githubusercontent.com/QwenLM/Qwen3-TTS/HEAD/README.md)
- **IndexTTS2** (AAAI paper; licence is the *bilibili Model Use License Agreement*, not OSI): zero-shot clone with timbre and emotion disentangled, so a character's voice can be cloned from one clip and the emotion from another. Precise duration control is described in the paper but "not yet enabled in this release" for IndexTTS-2. **IndexTTS-2.5** adds `duration_factor` 0.5×-2.0×, supports zh/en/ja/es/ar, runs at RTF ≈0.21 (bf16) vs 0.33 for v2 on an RTX 4090, and supports vLLM. fp16 lowers VRAM with "very small quality loss", but no GB figure is published. On Windows, DeepSpeed is hard to install (skip it), and the CUDA toolkit needs to be 12.8+ — [index-tts GitHub](https://github.com/index-tts/index-tts); [IndexTTS2 paper](https://arxiv.org/html/2506.21619v2); [IndexTTS 2.5 report](https://arxiv.org/html/2601.03888v3)
- **Dia-1.6B** (Apache-2.0): one-pass dialogue with [S1]/[S2] speaker tags and non-verbals. About 10 GB VRAM in bf16/fp16, about 13 GB in fp32. A newer checkpoint, Dia-1.6B-0626, exists — [Dia HF card](https://huggingface.co/nari-labs/Dia-1.6B); [Dia-1.6B-0626](https://huggingface.co/nari-labs/Dia-1.6B-0626)
- **Chatterbox** (Resemble AI): the original 500M model has `exaggeration` (default 0.5) and `cfg_weight` (default 0.5). For dramatic delivery, raise exaggeration to ≥0.7 and lower cfg_weight to about 0.3, because higher exaggeration speeds up speech and lower CFG slows it back down. Chatterbox Turbo (350M) adds paralinguistic tags, but according to NVIDIA's guide it ignores `exaggeration` and `cfg_weight`; that conflicts with the general Chatterbox tips, which don't separate the variants — [Chatterbox PyPI](https://pypi.org/project/chatterbox-tts/); [NVIDIA ACE guide](https://docs.nvidia.com/ace-for-games/chatterbox-tts/programming-guide-tts-chatterbox.html); [Turbo HF](https://huggingface.co/ResembleAI/chatterbox-turbo)
- **Higgs Audio v2** (Boson AI, built on Llama-3.2-3B, Apache-2.0): in Boson's own dialogue benchmark it scored 11.89 / 14.65 (lower is better) versus 17.62 / 19.46 for Dia-1.6B-0626. One aggregator gives a model size of about 5.5 GB; no official VRAM figure was found — [Higgs Audio v2 readme (Replicate)](https://replicate.com/lucataco/higgs-audio-v2/readme); [localclaw Higgs page](https://localclaw.io/tts/higgs-audio-v2)
- **VibeVoice** (Microsoft): long-form (up to about 90 min) multi-speaker dialogue. In Microsoft's paper, VibeVoice-7B scored 3.71 on realism vs 2.95 for Higgs Audio V2 and 2.89 for Sesame CSM, which is a self-reported evaluation. Community guide: VibeVoice-1.5B at Q8 needs about 12 GB VRAM, at Q4 about 8 GB. A community guide says Microsoft pulled the TTS code and 7B weights in Sept 2025 after misuse; this was **not confirmed** from an official source — [VibeVoice tech report](https://arxiv.org/html/2508.19205v1); [VibeVoice README](https://raw.githubusercontent.com/microsoft/VibeVoice/HEAD/README.md); [localaimaster setup guide](https://localaimaster.com/blog/vibevoice-local-setup-guide)

### Inferences
- **Recommended stack for 16 GB** [inference]:
  1. **Narrator**: Qwen3-TTS 1.7B CustomVoice ("Ryan"/"Aiden" + per-line instruct), or keep Kokoro for neutral fact narration (fast, tiny).
  2. **Characters**: design each character once with Qwen3 VoiceDesign ("gravelly old pirate, slow, amused" / "squeaky hyper kid, fast, high pitch"), save a 6-10 s reference, then render all of that character's lines via the Base clone prompt. Batch character A's lines, then character B's, so only one model is loaded at a time.
  3. **Emotion-critical lines** (crying, rage, terror): IndexTTS2 with the character reference as timbre and an emotion clip or `emo_vector` such as `[0,0.8,0,0,0,0,0.2,0]` for angry and surprised, `emo_alpha` 0.6-0.8.
  4. **Banter scenes with laughs and overlaps**: Dia-1.6B (about 10 GB, fits). Generate 3-5 takes and pick the best, because its outputs vary a lot.
- Don't keep two large TTS models plus ComfyUI/Wan loaded at the same time. Run audio generation as its own stage and free VRAM between stages, which fits the existing pipeline's sequential design.
- **Two-speaker assembly** [practitioner default]: overlap replies by -50 to -150 ms for heated arguments, leave +250 to 400 ms gaps for awkward or comic beats, and pan characters only slightly (L/R ±10-15%) or not at all (see section 6, mono-safe).
- **CosyVoice 3, F5-TTS and Kokoro** were not re-verified in this pass. From prior knowledge **[unverified]**: CosyVoice 2/3 (Alibaba) supports instruct-style emotion and fine-grained tags such as [laughter] and [breath]; F5-TTS is a flow-matching cloner with good timbre but little emotion control, and its weights are CC-BY-NC; Kokoro-82M is Apache-2.0 with fixed voice packs and no emotion control.

### Gaps
- No measured VRAM figures on Windows / RTX 50-series (Blackwell, sm_120) for Qwen3-TTS, IndexTTS2 or Higgs. Blackwell needs a recent PyTorch with CUDA 12.8+, which the index-tts README's CUDA ≥12.8 note supports.
- No independent (non-vendor) head-to-head listening test of these models in 2026 was found. All the comparative numbers above are self-reported.
- VibeVoice's current official status (weights pulled or available) is unresolved.

---

## 3. Cartoon / creature vocalisations, gibberish (Simlish / Animalese), grunts and panting memes

### Takeaway
Gibberish voices are cheap to make procedurally, with no ML: cut a voiced sample into syllable sprites, play one per letter or syllable with random pitch around a base note, and apply a phrase intonation curve. This is the Animalese method, and open-source Python, Rust and JS implementations exist. For grunts, pants ("huss huss"), screams and creature noises, use non-verbal tags (Dia, Chatterbox Turbo), a short emotion reference in IndexTTS2, or library foley that is pitched and formant-shifted.

### Cited Findings
- The Animalese method: play phonetic sound sprites per character with pitch variation and intonation. The Rust `animalese` crate exposes pitch in semitones from -12 to +12 plus intonation controls — [animalese crate](https://docs.rs/crate/animalese/0.2.0/source/README.md)
- `animalese-tts` (JS, MIT) analyses text and plays per-phoneme samples with pitch adjustment and melody variation — [animalese-tts readme](https://cdn.jsdelivr.net/npm/animalese-tts@1.1.3/readme.md)
- `equalo-official/animalese-generator` is a Python Animal-Crossing-style generator with ffmpeg as a dependency (about 215 stars) — [ecosyste.ms listing](https://awesome.ecosyste.ms/projects/github.com%2Fequalo-official%2Fanimalese-generator)
- `gibberify` (Python) produces pronounceable gibberish *text* from real words using hyphenation-based syllables. It is useful as the text front end to feed a TTS for Simlish-like speech — [gibberify GitHub](https://github.com/brisvag/gibberify)
- `soundgen` (R) synthesises non-verbal vocalisations (grunts, screams, laughs) from syllable-level acoustic parameters — [soundgen PMC paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC6478631)
- Dia and Chatterbox Turbo tag lists include (gasps), (sighs), (coughs), [groan], [sniff], which you can stack for effort sounds — [Dia HF](https://huggingface.co/nari-labs/Dia-1.6B); [NVIDIA Chatterbox guide](https://docs.nvidia.com/ace-for-games/chatterbox-tts/programming-guide-tts-chatterbox.html)

### Inferences
- **Two Simlish recipes** [inference]:
  - (a) *TTS-gibberish*: gibberify the line → feed it to Qwen3 with an instruct like "excited cartoon creature, high pitch, fast" → ffmpeg `rubberband=pitch=1.4` or `asetrate` + `atempo` for a chipmunk effect. This keeps real human prosody, so it sounds most like Simlish.
  - (b) *Sprite-gibberish*: record or generate 20-40 short "ba/mi/ko/ta" syllables per character once, then a Python script concatenates one sprite per 1-2 letters with ±2-4 semitones of random pitch, a rising end on "?" and a falling end on ".". Fully deterministic, so it suits recurring mascots.
- **Panting / "huss huss" meme**: generate one exhale with Dia "(gasps)" or Chatterbox "[gasp]", or record it yourself; cut a 120-180 ms breath; loop it 4-8 times with ±1 semitone and ±10% timing jitter; add an 8 kHz low-pass for a muffled-dog feel or a pitch-up for a small creature. [unverified practitioner recipe]
- Animal sounds: use real recordings (Freesound CC0, Sonniss), then pitch, formant-shift and time-stretch for cartoon versions. Text-to-audio models (section 4) can generate "small dog bark" etc., but check their licences first.

### Gaps
- No open, local model dedicated to "cartoon creature voices" with controllable gibberish was found. Recipes (a) and (b) are assembled from tools rather than a single model.
- Didn't confirm the Python animalese-generator's internals or licence text directly.

---

## 4. SFX design: sync, whooshes, risers, record scratch, foley layers; libraries and licences; local SFX models

### Takeaway
Animated Shorts get their polish from dense, sync-accurate SFX: every cut, text pop, impact and camera move gets a sound. Source them from permissively licensed libraries first (Sonniss GDC bundles: commercial, no attribution; Freesound CC0; Kenney CC0), and generate the gaps with local models whose licences allow commercial use: Stable Audio Open Small under the Stability Community License, ACE-Step for musical stingers. Video-to-audio models (HunyuanVideo-Foley XL fits 16 GB, about 8 GB with offload) can draft foley but need review. TangoFlux is non-commercial, and the BBC archive is personal, educational or research only. Don't use either in monetised uploads.

### Cited Findings
- **Sonniss GDC bundles** (annual; 2026 bundle released March 2026): "royalty-free and commercially usable", no attribution, unlimited projects for life. Since 2024 the licence forbids AI training. The exact current wording was not fetched from sonniss.com — [BPB GDC 2026](https://bedroomproducersblog.com/2026/03/16/sonniss-gdc-2026-bundle/); [BPB GDC 2024](https://bedroomproducersblog.com/2024/06/27/sonniss-gdc-2024/); [rekkerd GDC 2026](https://rekkerd.org/sonniss-releases-gdc-2026-game-audio-bundle/)
- **BBC Sound Effects** (about 33,000 files): RemArc licence covers personal, educational or research use only, and commercial use requires a paid licence. MusicRadar claims commercial royalty-free use, but that conflicts with the licence wording reported elsewhere and looks wrong — [TechRadar](https://techradar.com/news/the-bbc-is-letting-you-download-more-than-16000-free-sound-effect-samples); [CDM](https://cdm.link/bbc-gives-away-16k-wav-sound-effects-disallows-using/); contradicted by [MusicRadar](https://musicradar.com/news/free-bbc-sound-effect-samples)
- **HunyuanVideo-Foley** (Tencent, video+text → foley): XXL needs about 20 GB VRAM (12 GB with offload). XL, released 2025-09-29, needs about 16 GB (8 GB with offload). The ComfyUI fp8 node runs in under 8 GB, or under 4 GB with block-swap. Tencent's own benchmarks put it ahead of MMAudio and ThinkSound — [HunyuanVideo-Foley GitHub](https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley); [ComfyUI node](https://github.com/phazei/ComfyUI-HunyuanVideo-Foley); [paper](https://arxiv.org/html/2508.16930v1)
- **MMAudio**: video (+ optional text) → synchronised audio via multimodal joint training. VRAM was not found in this pass — [MMAudio paper](https://arxiv.org/pdf/2412.15322)
- **Stable Audio Open Small** (341M, with Arm): free for commercial and non-commercial use under the Stability AI Community License (check stability.ai/license; the Community License has a revenue threshold). Stability positions it for "drum loops, foley, instrument riffs, ambient textures". The original **Stable Audio Open 1.0** (1.1B) was released under a non-commercial licence — [Stability/Arm announcement](https://stability.ai/news/stability-ai-and-arm-release-stable-audio-open-small-enabling-real-world-deployment-for-on-device-audio-control); [HF card](https://huggingface.co/stabilityai/stable-audio-open-small); [TechCrunch](https://techcrunch.com/?p=3007115)
- **TangoFlux**: checkpoints are for non-commercial research only and also inherit the Stable Audio Open and WavCaps licences — [TangoFlux LICENSE](https://huggingface.co/declare-lab/TangoFlux/blob/main/LICENSE.md)

### Inferences
- **Sync rules for animation** [practitioner default, no single source]:
  - Place the transient on the *impact frame*, or 1 frame (about 33-42 ms) early. The brain fuses audio that leads by a frame; audio that arrives late reads as lag.
  - **Whoosh** on every hard cut or camera whip: the peak sits on the cut frame, the tail runs 150-300 ms into the next shot. Rotate 4-6 whoosh variants so they don't repeat.
  - **Riser** 1-3 s before a reveal, ending in silence (about 100-250 ms gap) and then a **hit** or **boom** on the reveal frame. The silence before the hit makes it land harder.
  - **Record scratch + music cut** for "wait, what?" turns. **Pops, clicks and ticks** on each caption or text-card appearance at a low level (-24 to -18 dBFS peak). **Cash register / ding** for numbers or stats. **Vine boom / bass drop** on the punchline.
  - Foley layers for a single impact: (1) low thump under 120 Hz, (2) mid body (punch or wood), (3) high transient or crack, (4) optional debris tail. Offset the layers by 0-10 ms so they read as one sound.
- **Licence policy for a monetised channel** [inference]: allowed are Sonniss GDC, Freesound **CC0 only** (CC-BY works only with credits in the description; avoid NC), Kenney (CC0; known from prior knowledge, **unverified** this pass), Stable Audio Open Small output (Community License), and ACE-Step output (MIT). Excluded are BBC RemArc, TangoFlux output, Stable Audio Open 1.0 output, and recognisable meme audio ripped from other media (a Content ID risk).
- **Video-to-audio** is best used as a *draft ambience/foley bed* rendered from the final Wan clip (HunyuanVideo-Foley XL with offload fits beside nothing else in VRAM). Hand-placed library SFX on key beats sit on top. Tencent's comparative claims are self-reported.

### Gaps
- MMAudio, ThinkSound and AudioLDM2 VRAM and licences were not verified in this pass. From prior knowledge **[unverified]**: MMAudio runs comfortably under 16 GB, and AudioLDM2 is research-licensed. Check each repo before use.
- Licence of HunyuanVideo-Foley weights (Tencent Hunyuan Community License?) was not confirmed. That licence has historically excluded the EU, UK and South Korea, so check it.
- The Freesound CC0 filter and Kenney licence were not re-fetched.

---

## 5. Music: trending sounds vs baked-in, meme genres, cue changes, ducking, stops for punchlines, local generation

### Takeaway
There are two delivery paths. Bake in your own cleared music (ACE-Step 1.5 output is MIT, under 4 GB VRAM for base models) so the file is identical everywhere. Or upload with a quiet or absent music bed and add a platform trending sound in-app, which only personal (not business) TikTok accounts can do with chart songs. No source measured a reach difference between the two, so test it. Structurally, change the cue on each story beat, drop the music out entirely for punchlines, and duck under the voice.

### Cited Findings
- **ACE-Step 1.5** (Jan 2026, MIT; output may be used commercially; the project says it trained on royalty-free material, which is a self-claim): the base models run on GPUs with under 4 GB VRAM. **XL (4B DiT, released 2026-04-02)** needs about 12 GB with offload + quantisation, or ≥20 GB without. A full song takes under 10 s on an RTX 3090 — [ACE-Step 1.5 paper](https://arxiv.org/html/2602.00744v1); [GitHub](https://github.com/ACE-Step/ACE-Step-1.5); [HF base card](https://huggingface.co/ACE-Step/acestep-v15-base/blob/main/README.md); [AMD blog](https://www.amd.com/en/blogs/2026/commercial-grade-ai-music-generation-on-amd-ryzen-ai-and-radeon-ace-step-1-5.html)
- TikTok has two libraries: a General Sound Library for personal accounts and the **Commercial Music Library** (CML, reported as 600k to 1M tracks, figures conflict) for business accounts. Business accounts cannot add chart/trending songs in-app. CML sounds are cleared only on TikTok, while a self-licensed track baked into the video is cleared wherever you post — [TikTok CML help](https://ads.tiktok.com/help/article?aid=10005905); [Soundstripe TikTok licensing](https://www.soundstripe.com/blogs/tiktok-music-licensing-rules); [Soundstripe CML 2026](https://www.soundstripe.com/blogs/tiktok-music-library-explained)
- No data was found comparing reach for in-app trending sounds and baked-in audio. The only claim is opinion that missing trending audio "could reduce visibility" — [Social Media Today](https://www.socialmediatoday.com/news/tiktok-changes-rules-on-music-usage-by-businesses/577734/)
- Ducking is typically sidechain compression keyed from the dialogue. Pros combine it with EQ carving, or dynamic EQ and spectral ducking, so the music yields only the speech mid-range instead of dropping wholesale — [Finchley podcast post-production: duckers](https://www.finchley.co.uk/finchley-learning/audio-engineering-in-a-professional-podcast-post-production-tools-duckers); [Finchley: music & mixing](https://www.finchley.co.uk/finchley-learning/audio-engineering-in-a-professional-podcast-post-production-concepts-and-practices-music-and-mixing)

### Inferences
- **Hybrid strategy** [inference]: export two masters from the pipeline: (1) *full mix* with ACE-Step music, for YouTube Shorts and IG; (2) *VO+SFX stem only*, at the same loudness, for TikTok, where a trending sound is added in-app at low volume (about 10-20% in the TikTok volume slider). This keeps both options open and allows an A/B on reach.
- **Genre cues for meme / animated Shorts** [practitioner default, not sourced]: phonk / drift phonk (cowbell, 808, 130-160 BPM) for "sigma", flex or villain edits; jersey club (bed-squeak kicks, triplet rhythm, about 140 BPM) for hype or fast montage; lo-fi or plucky ukulele / pizzicato for wholesome storytime; orchestral "Mysterious" or "Investigation" cues for what-if and explainers; 8-bit chiptune for game-themed pieces. ACE-Step takes genre and tag prompts, so keep a prompt preset per series (e.g. "drift phonk, cowbell melody, heavy 808, 150 bpm, instrumental").
- **Cue structure** [practitioner default]: hook (0-3 s) needs an immediate beat with no intro fade. Switch the cue or energy level at each act turn (every 8-15 s). For the punchline, the music hard-stops (or a tape-stop / record-scratch effect) about 100-300 ms before the line, plays silence or room tone under the punchline, then re-enters on the reaction or next beat. Final 1-2 s: a button or stinger, not a fade, because loops read better without a fade-out.
- Generate music *to length* (ACE-Step accepts duration) and cut on bar lines. At 150 BPM a bar is 1.6 s, which gives a natural grid for edits.

### Gaps
- No platform data on reach for trending sounds vs. original audio (TikTok Creative Center or YouTube's own docs would be needed).
- No verified YouTube Shorts rule on using in-app YouTube audio versus baked-in audio, or on Content ID behaviour for AI-generated music. ACE-Step output could match existing songs by chance; this is a theoretical risk with no data found.

---

## 6. Mix rules with numbers (voice vs music, compression, phone EQ, de-essing, stereo, loudness)

### Takeaway
Deliver at about -14 LUFS integrated with a true peak of about -1 dBTP. YouTube (including Shorts) turns louder content down but never up, so mastering quieter loses level. High-pass the voice at 80-100 Hz, de-ess in the 4-7 kHz band, sidechain-duck the music under the VO, and keep the mix mono-compatible for phone speakers. The voice-to-music dB offset, compressor settings and presence boost below are practitioner defaults, not sourced standards.

### Cited Findings
- YouTube normalises to about -14 LUFS integrated; Shorts reportedly follows the same target. Louder content is turned down, quieter content is **not** boosted. The exact algorithm is unpublished — [Production Advice YouTube loudness](https://productionadvice.co.uk/youtube-loudness/); [DEV: LUFS -14 for Reels/TikTok/Shorts](https://dev.to/arthurvalle1_a2586dd2b4bc/mastering-for-reels-tiktok-and-youtube-shorts-the-lufs-14-standard-2ck5); [aimastering on YT algorithm](https://aimastering.com/blog/en/?p=426)
- Sweetwater suggests -13 to -15 LUFS integrated for YouTube — [Sweetwater](https://www.sweetwater.com/insync/how-to-master-audio-for-youtube/)
- Integrated LUFS is what platforms use for normalisation. Short-term LUFS is for finding spikes — [DEV LUFS guide](https://dev.to/arthurvalle1_a2586dd2b4bc/mastering-for-reels-tiktok-and-youtube-shorts-the-lufs-14-standard-2ck5)
- ffmpeg `loudnorm` implements EBU R128 normalisation (two-pass recommended) — [DEV ffmpeg loudnorm guide](https://dev.to/javidjamae/ffmpeg-loudnorm-filter-ebu-r128-loudness-normalization-guide-15d4)
- Voice HPF at 80-100 Hz (or up to 150 Hz, steep slope). Sibilance sits in 4-7 kHz, and a spectral or fast-sidechain de-esser keeps the "sheen" — [B&H podcast mixing](https://www.bhphotovideo.com/explora/node/121956); [RØDE processing guide](https://rode.com/en/blog/all/audio-processing-and-fx-for-podcasting); [Finchley mixing process](https://www.finchley.co.uk/finchley-learning/visual-podcast/audio-engineering-in-a-professional-podcast-post-production-concepts-and-practices-the-process-of-mixing)
- Ducking depth is mix-dependent and adjustable. No source gave a canonical dB value — [Mubert auto-ducking docs](https://mubert.com/tools/cast/docs/auto-ducking)

### Inferences (implementable defaults; tune by ear) [practitioner defaults, not sourced unless linked above]
- **Level targets (short-term LUFS while voice is present)**: VO about -16 to -14 LUFS-S. Music bed under VO 12-18 dB below the voice (feels about -28 to -30 LUFS-S). Music with no VO (hook, transitions) rises to about 6 dB below the voice level. SFX hits peak 0-3 dB above the voice momentarily; UI pops sit 10-15 dB under the voice.
- **Voice chain** (ffmpeg):
  `highpass=f=90, equalizer=f=250:t=q:w=1:g=-2 (mud), equalizer=f=3500:t=q:w=1.2:g=+2.5 (presence for phone speakers), deesser=i=0.4:m=0.5:f=0.55, acompressor=threshold=-20dB:ratio=3:attack=5:release=80:makeup=3, alimiter=limit=-3dB`.
  TTS output is already fairly compressed, so keep the ratio at 2-3:1 to avoid pumping.
- **Phone-speaker EQ**: phone speakers reproduce little below about 150-200 Hz. Give 808s and booms upper harmonics (saturation, or a 100-200 Hz layer) so they still read, and keep the VO presence at 2-5 kHz clear by cutting the music 2-4 dB at 2-4 kHz (EQ carving, matching the Finchley approach).
- **Ducking in ffmpeg**: `[music][vo]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=300:makeup=1` with an extra fixed gain reduction on music. Release 250-400 ms stops the music bouncing between words. Alternatively, automate the music volume from the VO timeline (the pipeline knows every line's timing), which is cleaner and deterministic: `volume='if(between(t,a,b),0.25,1)':eval=frame` with 80-150 ms ramps.
- **Stereo**: keep the VO dead-centre mono. Music can be stereo, but check the mono fold-down (`pan=mono|c0=0.5*c0+0.5*c1`) for phase cancellation. Pan SFX gently (≤30%) for direction cues only. Most phone playback is effectively mono or near-mono.
- **Master**: two-pass `loudnorm=I=-14:TP=-1:LRA=7`, 48 kHz, AAC 256-320 kbps (or Opus for previews). Keep integrated loudness between -14 and -13 LUFS. Going louder than -14 gets turned down anyway and only costs dynamics; going quieter gets no boost on YouTube.
- **QA checklist per render**: (1) loudness readout (`ebur128` filter), (2) true peak ≤ -1 dBTP, (3) listen once on a phone speaker and once in mono, (4) check that the punchline gap is real silence (music at -inf, not -20 dB).

### Gaps
- No primary YouTube, TikTok or Instagram documentation was retrieved confirming Shorts/Reels/TikTok loudness targets; the -14 LUFS figure comes from consistent secondary sources. TikTok's normalisation behaviour is undocumented.
- No sourced standard for voice-to-music dB offset or presence-boost frequency. The values above are starting points.
- Creator talks or videos on sound design for top animated Shorts channels were not found in this pass. No YouTube talk transcripts were retrieved.
