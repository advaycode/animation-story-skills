# Local open-weights TTS for energetic Shorts narration (RTX 5060 Ti 16 GB, Windows) — late 2026

Context: replace Kokoro-82M (flat, slow) for Marvel-recap Shorts. Target delivery: 3.2-3.7 words/s, mid pitch ~145-210 Hz, 13-15 dB loudness swing. Research date 2026-11-29. Many sources are 2026 aggregator blogs; primary repo/model-card claims are marked as such. Approx. 19 tool calls; several models in the brief were not individually verified (see Gaps).

## Which models lead the open leaderboards, and how do they compare (naturalness, control, cloning, VRAM, license)?

### Takeaway
The open-weights leaderboard changed a lot in 2026. The top entries (Fish Audio Drama 3, Breeze TTS 2) are either too big for 16 GB or non-commercial. The realistic 16 GB picks with expressive control are **Qwen3-TTS 1.7B** (Apache-2.0, natural-language "instruct" control of emotion/pace), **IndexTTS-2/2.5** (8-emotion vector + `duration_factor` speed; bilibili licence, check commercial terms), **Chatterbox original** (MIT, `exaggeration` slider; retired Aug 2026, watermarked), **Ming-3.0-tts-0.5B** (MIT, top open "controlled voice" score, ~3 GB, consumer GPUs untested) and **Higgs Audio v3 4B** (~8 GB, best inline emotion/prosody tags, non-commercial except a reported creator grant). Kokoro still ranks in the open top 10 for raw naturalness, but it has no emotion control and no cloning.

### Cited Findings
**Leaderboards**
- Artificial Analysis (AA) now runs the main crowd-voted "Speech Arena". Open-weights snapshot (undated, 2026), Elo: Fish Audio Drama 3 1280 (Oct 2026); Drama 3 Preview 1241; Breeze TTS 2 1231 (Aug 2026); Ming-3.0-tts 1179 (Oct 2026); Phonon 31M (English) 1108; Fish Audio S2 Pro 1105; Step Audio EditX 1101; Voxtral TTS 1094; Magpie-Multilingual 357M 1064; Kokoro 82M v1.0 1061; Maya1 1050; OpenAudio S1 Mini 1044; Higgs Audio V3 1034; Chatterbox 1023; Zonos-v0.1 1000; VibeVoice 1.5B 955; OpenVoice v2 955; XTTS v2 917; StyleTTS 2 887; MetaVoice 845 — [AA open-weights leaderboard](https://artificialanalysis.ai/text-to-speech/leaderboard/open-weights). (The fetch could not confirm that the open-weights filter was applied.)
- Earlier 2026 snapshots differ: S2 Pro was #1 open at 1121/1117. One Aug 2026 blog had Breeze TTS 2 leading at 1,215, under a "BreezeBlue Research and Non-Commercial" weights licence — [AA selected-voice](https://artificialanalysis.ai/text-to-speech/leaderboard/selected-voice/open-weights); [Pinggy blog](https://pinggy.io/blog/best_open_source_self_hosted_text_to_speech_models/)
- A Nov 2026 licence-checked roundup says Ming-3.0-tts had the best AA score (1188, Oct 2026) among open models "a company can ship freely". Voxtral TTS is CC BY-NC 4.0 (non-commercial). F5-TTS and XTTS-v2 are non-commercial — [Cekura, 20 Nov 2026](https://www.cekura.ai/blogs/open-source-tts)
- Alibaba's Fun-Realtime-TTS topped AA in June 2026. Its open-weights status is unconfirmed — [AA article](https://artificialanalysis.ai/articles/fun-realtime-tts-new-text-to-speech-model-topping-artificial-analysis-leaderboard)

**Per-model facts**
- **Chatterbox (Resemble AI).** "As of August 2026, Chatterbox is retired research and is no longer maintained." Code remains public under MIT. Variants: original 500M English (CFG + exaggeration), Multilingual V3 500M (23+ langs), Turbo 350M English (one-step distilled decoder, native `[laugh]` `[cough]` `[chuckle]` tags), Nano 110M (CPU, ~3x realtime on 8 cores). Defaults `exaggeration=0.5, cfg_weight=0.5`. For dramatic speech, try `cfg_weight≈0.3, exaggeration≈0.7+`. Higher exaggeration speeds up speech, and lowering cfg slows it down. Every output carries the PerTh imperceptible watermark (survives MP3). Install: `pip install chatterbox-tts`, Python 3.11 — [GitHub resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox)
- Chatterbox Turbo's exaggeration parameter is unclear: a third-party host lists one, but Resemble's Turbo example does not use it — [HF chatterbox-turbo](https://huggingface.co/ResembleAI/chatterbox-turbo); [Resemble Turbo page](https://www.resemble.ai/learn/models/chatterbox-turbo)
- In ComfyUI TTS Audio Suite, ChatterBox is ~4.3 GB with an "expressiveness slider" — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- **IndexTTS-2 / 2.5 (bilibili).** Emotion is disentangled from timbre. Emotion inputs: an 8-float vector [happy, angry, sad, afraid, disgusted, melancholic, surprised, calm], an emotion reference clip with `emo_alpha` 0-1, or `use_emo_text` (recommended `emo_alpha ≤0.6`). Precise token-level duration control is in the paper but "not yet enabled" in the IndexTTS-2 release. **IndexTTS-2.5 (2026-08-10)** adds `duration_factor` 0.5x-2.0x, faster inference and vLLM support. RTF on an RTX 4090: IndexTTS2 0.326 (fp16), IndexTTS2.5 0.207 (bf16). Licence: "bilibili Model Use License Agreement", and commercial use goes through indexspeech@bilibili.com. Windows: `uv sync`, drop `--all-extras` if DeepSpeed fails, needs CUDA 12.8+ — [GitHub index-tts](https://github.com/index-tts/index-tts); [paper arXiv 2506.21619](https://arxiv.org/abs/2506.21619v2)
- IndexTTS 2 / 2.5 is ~4.7 / ~5.49 GB in TTS Audio Suite — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- **Qwen3-TTS (Alibaba, released 2026-01-22).** Models: 1.7B-VoiceDesign (voice from a text description), 1.7B-CustomVoice (9 preset timbres plus `instruct` style control), 0.6B-CustomVoice, and 1.7B/0.6B-Base (clone from ~3 s plus transcript). The `instruct` field shapes timbre, emotion and prosody, with "adaptive control of tone and speaking rate". Pitch is not a documented parameter. Apache-2.0. Claimed latency as low as 97 ms. `pip install -U qwen-tts`. flash-attn optional. No VRAM or timestamp info in the README — [GitHub QwenLM/Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS)
- Qwen3-TTS is ~3-6 GB in TTS Audio Suite, with optional torch.compile on PyTorch 2.10+ — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite). A Cekura hard-text benchmark ranked Qwen3-TTS last of 29 on codes/addresses (49%) and 69% on numbers — [Cekura](https://www.cekura.ai/blogs/open-source-tts)
- **Ming-3.0-tts (Ant Group / inclusionAI, Sep-Oct 2026).** Reported MIT. 0.5B dense (Qwen2.5-0.5B plus DiT head, 2.96 GB checkpoint) and "tiny" MoE (7.9B total, 1.3B active, ~18 GB). Zero-shot cloning from 3-5 s. Voice design by text. 14 inline paralinguistic tags ([Laughter], [Sigh], [Breathing], [Uhm]...). No speaking-rate control documented. 44.1 kHz. Official tests on H800/H20, with consumer-GPU feasibility unverified and no quantizations. Voice design, emotion and dialect modes cannot be combined in one call — [kie.ai explainer](https://kie.ai/blog/what-is-ming-3-0) (secondary source). Code: github.com/inclusionAI/Ming-3.0-tts
- **Higgs Audio v3 (Boson AI, 4B, ~Jun 2026).** Inline `<|category:value|>` tags (emotion, style, prosody, sfx) can sit mid-utterance. One writeup counts 21 emotion, 3 style, 4 prosody and 4 sfx tags. Licence: "Boson Higgs TTS 3 Research and Non-Commercial License". A later "Creator Use Grant" reportedly allows monetized creator content with attribution (third-party mirror, so verify) — [HF bosonai/higgs-audio-v3-tts-4b](https://huggingface.co/bosonai/higgs-audio-v3-tts-4b); [LMSYS blog](https://www.lmsys.org/blog/2026-06-04-higgs-audio-v3-tts). Community 4-bit AWQ — [HF Reza2kn](https://huggingface.co/Reza2kn/Higgs-Audio-v3-TTS-4bit-AWQ). Higgs v3 is ~8 GB and Higgs v2 ~9 GB in TTS Audio Suite — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite). Cekura calls Higgs V3 "research-only" — [Cekura](https://www.cekura.ai/blogs/open-source-tts)
- **Fish Audio.** **Drama 3** (Oct 2026) is a 35B MoE, open weights under Fish Audio Community License v1.0: free commercial use under US$500k annual revenue, no hosting as a service, no non-consensual cloning. There is no official VRAM minimum, guides advise ~48 GB, and the HF licence tag is inconsistent — [MarkTechPost](https://www.marktechpost.com/2026/10/14/fish-audio-drama-3-open-weight-tts-model/); [oflight guide](https://www.oflight.co.jp/en/columns/fish-audio-drama-3-requirements-license-guide-2026). **S2 Pro** (4B) is under the Fish Audio Research Licence, and Cekura lists "at least 24 GB" VRAM — [Cekura](https://www.cekura.ai/blogs/open-source-tts). That conflicts with TTS Audio Suite's ~10.3 GB / ~8.0 GB download sizes for two S2 Pro sizes (download size is not VRAM) — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- **VibeVoice (Microsoft).** Microsoft removed the VibeVoice-TTS code "for responsible-AI reasons". TTS-1.5B is "Disabled" in the official repo, and Realtime-0.5B remains. Community backups exist (vibevoice-community). The weights licence is disputed (MIT per mirrors vs CC-BY-NC per an Aug 2026 article) — [microsoft/VibeVoice](https://github.com/microsoft/VibeVoice); [vibevoice-community](https://github.com/vibevoice-community/VibeVoice); [HF mirror README](https://huggingface.co/AEmotionStudio/vibevoice-models/blob/main/README.md). VibeVoice is 1.5B ~5.4 GB / 7B ~18 GB — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- **Orpheus TTS.** 3B Llama-3.2 base, Apache-2.0, emotion tags, base model not trained for zero-shot cloning — [Cekura](https://www.cekura.ai/blogs/open-source-tts)
- **Dia2.** 1B/2B, Apache-2.0 but the card says research/educational use, English only, cloning via audio prefix. Dia 1.6B needs ~4.4 GB bf16 — [Cekura](https://www.cekura.ai/blogs/open-source-tts)
- **CosyVoice 3.** 0.5B, Apache-2.0 (the card carries an academic-use disclaimer), zero-shot cross-lingual — [Cekura](https://www.cekura.ai/blogs/open-source-tts). ~5.4 GB, paralinguistic tags plus instruct mode — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- **Kokoro-82M.** Apache-2.0 code and weights. Preset voices only, no cloning — [Cekura](https://www.cekura.ai/blogs/open-source-tts)
- **F5-TTS.** Non-commercial weights — [Cekura](https://www.cekura.ai/blogs/open-source-tts). ~1.2 GB per language, speech editing and speed control — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- **Step Audio EditX.** ~7 GB, 14 emotions and 32 speaking styles, applied as an *editing pass* on existing audio — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- **DramaBox (Resemble).** IC-LoRA on the LTX-2.3 audio branch. Stage-direction prompting for emotion, laughs, breaths and pauses. LTX-2 Community License, watermarked — [Resemble DramaBox](https://resemble.ai/learn/models/dramabox). ~16.4 GB, fast mode ~24 GB VRAM, English — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- **OmniVoice (k2-fsa, Mar 2026).** 600+ languages, zero-shot, reportedly Apache-2.0, ~3.7 GB, can target subtitle durations — [arXiv 2604.00688](https://arxiv.org/html/2604.00688v2); [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- **Other 2026 engines in TTS Audio Suite:** Echo-TTS (diffusion, best at ~30 s), Dots TTS, ZONOS3-Mini (six-axis emotion vectors, ~10.3 GB), MOSS-TTS (1.7B-8B, voice generator) — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)

### Inferences
- Shortlist for this use case (commercial YouTube channel, energetic, 16 GB):
  1. **Qwen3-TTS-1.7B** (CustomVoice or VoiceDesign). Apache-2.0 is the cleanest licence. Instructions like "excited, fast-paced YouTube narrator, punchy emphasis" target pace and energy directly. Fits easily.
  2. **IndexTTS-2.5.** Best explicit knobs: `duration_factor` maps directly to the 3.2-3.7 wps target, and the emotion vector (e.g. happy+surprised) adds energy. Licence needs confirmation for monetized use.
  3. **Chatterbox original** with exaggeration 0.7-0.9 and cfg 0.3. MIT and proven, but unmaintained and watermarked. A watermark is not a legal problem, and it is arguably good disclosure practice.
  4. **Ming-3.0-tts-0.5B.** Highest-rated freely licensed open model and small, but unproven on Windows/consumer GPUs. Worth a test.
  5. **Higgs Audio v3.** Most expressive tag control and fits 16 GB (~8 GB, AWQ available). Use only if the Creator Use Grant is confirmed for monetized Shorts with attribution.
- Out for 16 GB: Fish Drama 3 (~48 GB), DramaBox fast mode (~24 GB), VibeVoice 7B (~18 GB weights), likely S2 Pro (conflicting figures).
- Avoid for commercial use: F5-TTS, XTTS-v2, Voxtral, Breeze TTS 2, Fish S2 Pro (Research licence).
- The fastest route to A/B test 5+ engines on one machine is ComfyUI TTS Audio Suite, which already bundles all the shortlisted engines.
- Kokoro tricks (from general knowledge, not verified this session): raise `speed` to ~1.15-1.25 and blend voice style vectors. Neither fixes the flat prosody, so a post-processing emphasis pass (below) would still be needed.

### Gaps
- Spark-TTS, MaskGCT, Sesame CSM, Kyutai TTS, original Zonos v0.1 controls, and StyleTTS2 were not individually researched (only AA Elo for Zonos 1000 and StyleTTS2 887). Kokoro's open-weights rank holds (1061), so StyleTTS2 is clearly outdated.
- No verified VRAM or RTF figures on an RTX 5060 Ti (Blackwell sm_120) for any model. Blackwell needs PyTorch builds with CUDA 12.8+, and IndexTTS explicitly mentions 12.8. Measure locally.
- Exact current licence text for IndexTTS 2.5 (commercial?), the Higgs v3 Creator Use Grant, and Ming-3.0 (MIT claim from secondary sources) should be read on the model cards before publishing monetized content.
- No independent listening tests specific to "hype YouTube narrator" style. Arena Elo measures general preference.

## Which give per-word timing, or work well with forced alignment?

### Takeaway
None of the shortlisted TTS models documents native word-level timestamps. Generate first, then force-align against the known script. WhisperX (wav2vec2 phoneme alignment) is the practical default. MFA is more accurate in studies, and TTS Audio Suite bundles a Qwen forced aligner and Granite ASR word timestamps.

### Cited Findings
- WhisperX adds VAD plus external phoneme-model forced alignment because raw Whisper timestamps are unreliable — [WhisperX paper arXiv 2303.00747](https://arxiv.org/abs/2303.00747v1)
- In a 2024 comparison, Montreal Forced Aligner (HMM) outperformed WhisperX and MMS on word-level alignment (TIMIT, Buckeye) — [arXiv 2406.19363](https://arxiv.org/pdf/2406.19363)
- TTS Audio Suite: Granite ASR 4.1 plus provides word-level timestamps, and when diarization plus word timestamps are requested it uses the Qwen forced aligner. Its SRT node has `smart_natural` timing. OmniVoice and DramaBox can target subtitle durations at generation time, but IndexTTS-2.5's duration factor is not used for SRT targeting — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- The Qwen3-TTS README does not mention timestamps — [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS)

### Inferences
- Because the script text is known exactly, use alignment-only mode (whisperX `align()` with the script, or MFA) rather than transcription. That avoids ASR misspelling Marvel names in captions.
- Kokoro's pipeline exposes per-token timing in some builds. Unverified here, and moot if Kokoro is replaced.

### Gaps
- stable-ts and ctc-forced-aligner were not benchmarked in any source found.

## Prosody post-processing (pace, pitch, emphasis) and SSML-like control

### Takeaway
Do pace and emphasis in the model where possible: Qwen3 instruct, IndexTTS `duration_factor` and emotion vectors, Chatterbox exaggeration, Higgs prosody tags. Then apply a light global time-stretch to hit 3.2-3.7 wps, plus per-word gain boosts (using alignment timestamps) to reach the 13-15 dB swing. No shortlisted open model supports real SSML.

### Cited Findings
- Higgs Audio v3 inline prosody/emotion tags can be placed mid-utterance, which is the closest thing to SSML emphasis — [HF Higgs v3](https://huggingface.co/bosonai/higgs-audio-v3-tts-4b)
- Chatterbox's higher exaggeration speeds speech, and cfg_weight trades against it — [chatterbox](https://github.com/resemble-ai/chatterbox)
- IndexTTS-2.5 `duration_factor` 0.5-2.0x — [index-tts](https://github.com/index-tts/index-tts)
- TTS Audio Suite uses FFmpeg for stretching and falls back to a built-in method without it — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- Standard libraries (repo links; current versions not checked this session): Rubber Band (high-quality time-stretch and pitch-shift) — [breakfastquay/rubberband](https://github.com/breakfastquay/rubberband); its Python wrapper — [pyrubberband](https://github.com/bmcfee/pyrubberband); `librosa.effects.time_stretch` / `pitch_shift` (phase vocoder, lower quality) — [librosa](https://github.com/librosa/librosa); Praat via Python for pitch analysis and PSOLA manipulation — [Parselmouth](https://github.com/YannickJadoul/Parselmouth)

### Inferences
- Keep time-stretch within ~±15% (rubberband `--formant`/R3 engine) to avoid artefacts. Larger pace changes should come from the model.
- Emphasis recipe: take word timestamps, pick keyword spans, apply +4-6 dB gain and an optional +1-2 semitone pitch nudge (Parselmouth PSOLA), then loudness-normalise overall to about -14 LUFS. Treat these numbers as engineering judgement, not sourced.

### Gaps
- No source compared these libraries on TTS output specifically.

## Ethics and licensing of voice cloning; commercially free voices

### Takeaway
Clone only voices you own or have written consent for. Never clone MCU actors. Licences increasingly forbid non-consensual cloning outright. The safest commercial voices are Qwen3-TTS preset or VoiceDesign voices, Kokoro presets (Apache), or your own recorded voice cloned with an MIT/Apache model.

### Cited Findings
- The Fish Audio Community License forbids cloning a real person's voice without consent — [MarkTechPost](https://www.marktechpost.com/2026/10/14/fish-audio-drama-3-open-weight-tts-model/)
- Microsoft pulled VibeVoice-TTS code citing responsible AI — [microsoft/VibeVoice](https://github.com/microsoft/VibeVoice)
- Chatterbox and DramaBox outputs are watermarked for provenance — [chatterbox](https://github.com/resemble-ai/chatterbox); [DramaBox](https://resemble.ai/learn/models/dramabox)
- Higgs v3 requires attribution to Boson AI for creator content — [HF Higgs v3](https://huggingface.co/bosonai/higgs-audio-v3-tts-4b)
- Pocket TTS bundled voices have their own terms, separate from the model licence — [Cekura](https://www.cekura.ai/blogs/open-source-tts)

### Inferences
- Check the voice licence and the model licence separately. Platform AI-disclosure labels (YouTube/TikTok "altered or synthetic") should be applied to realistic synthetic voices. Platform rules were not researched this session.

### Gaps
- YouTube/TikTok 2026 synthetic-media disclosure policy was not checked.

## ComfyUI nodes

### Takeaway
**TTS Audio Suite** (diodiogod) is the all-in-one ComfyUI pack. It covers Chatterbox (incl. Multilingual V1-V3), F5, VibeVoice, Higgs v2/v3, IndexTTS 2/2.5, CosyVoice3, Qwen3-TTS, Step Audio EditX, Echo-TTS, Fish S2 Pro, Dots, DramaBox, OmniVoice, ZONOS3-Mini, MOSS-TTS and RVC, plus SRT timing nodes. Current version v5.11.5 (installable via ComfyUI Manager). Python 3.12+ is required. This fits the existing ComfyUI/Wan setup on the 5060 Ti.

### Cited Findings
- Engine list, sizes, SRT nodes, Windows notes (portable install via `python_embeded\python.exe install.py`), Python ≥3.12 — [TTS-Audio-Suite](https://github.com/diodiogod/TTS-Audio-Suite)
- Standalone alternatives: [ComfyUI-Qwen-TTS](https://github.com/flybirdxx/ComfyUI-Qwen-TTS), [ComfyUI-QwenTTS](https://github.com/1038lab/ComfyUI-QwenTTS), [ComfyUI-Chatterbox](https://github.com/wildminder/ComfyUI-Chatterbox), [ComfyUI_Fill-ChatterBox](https://github.com/filliptm/ComfyUI_Fill-ChatterBox)

### Inferences
- ComfyUI and Wan 2.2 share the 16 GB card, so run TTS before video renders or unload models between runs. TTS models of 3-8 GB plus Wan will not coexist in VRAM.

### Gaps
- No user reports found on TTS Audio Suite stability on RTX 50-series / Blackwell.
