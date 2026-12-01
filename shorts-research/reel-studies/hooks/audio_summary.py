import json, sys, statistics as st
for f in sys.argv[1:]:
    rows = [r for r in json.load(open(f, encoding="utf-8")) if "error" not in r]
    talk = [r for r in rows if "words_per_s" in r and r["speech_share"] >= 0.4]
    print("\n==", f, "|", len(rows), "videos,", len(talk), "narrated (speech >= 40% of the time)")
    print("%-14s %5s %5s %5s %5s %5s %5s %6s %5s %5s %5s" % ("file", "LUFS", "wps", "1st3s", "speech", "p/min", "pmed", "v/bed", "pitch", "range", "spread"))
    for r in sorted(talk, key=lambda r: r["words_per_s"]):
        print("%-14s %5s %5s %5s %5s %5s %5s %6s %5s %5s %5s" % (r["file"].replace("\\", "/").split("/")[-2 if r["file"].endswith("dl.mp4") else -1][:14], r["lufs_i"], r["words_per_s"], r["words_in_first_3s"], r["speech_share"], r["pauses_per_min"], r["pause_median_s"], r["voice_over_bed_db"], r["pitch_median_hz"], r["pitch_range_semitones"], r["voice_level_spread_db"]))
    for k in ["lufs_i", "words_per_s", "words_in_first_3s", "first_word_at_s", "speech_share", "pauses_per_min", "pause_median_s", "pause_longest_s", "voice_over_bed_db", "pitch_median_hz", "pitch_range_semitones", "voice_level_spread_db"]:
        v = [r[k] for r in talk if r.get(k) is not None]
        if v: print("  %-22s median %6.2f   range %6.2f .. %6.2f" % (k, st.median(v), min(v), max(v)))
