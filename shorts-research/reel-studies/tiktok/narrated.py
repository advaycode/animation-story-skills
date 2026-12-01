import json, statistics as st
m = {json.loads(l)['id']: json.loads(l) for l in open('tiktok/meta.jsonl', encoding='utf-8')}
rows = json.load(open('tiktok/audio_tiktok.json', encoding='utf-8'))
nar = [r for r in rows if r.get('speech_share', 0) >= 0.75 and r.get('words_per_s', 0) >= 2.3 and (r.get('pitch_median_hz') or 0) >= 100]
for r in nar:
    i = r['file'].replace(chr(92), '/').split('/')[-1].split('.')[0]; x = m.get(i, {})
    print(x.get('uploader'), x.get('likes'), r['words_per_s'], r['lufs_i'], '|', r['transcript_start'][:80])
print(len(nar), 'talking explainers')
for k in ['lufs_i','words_per_s','words_in_first_3s','speech_share','pauses_per_min','pause_median_s','pause_longest_s','voice_over_bed_db','pitch_median_hz','pitch_range_semitones','voice_level_spread_db']:
    v = [r[k] for r in nar if r.get(k) is not None]
    print('  %-22s median %6.2f  range %6.2f .. %6.2f' % (k, st.median(v), min(v), max(v)))
