import json, statistics as st, collections, datetime
R=[json.loads(l) for l in open('tiktok_meta.jsonl',encoding='utf-8')]
ok=[r for r in R if r.get('views')]
print('rows',len(R),'with views',len(ok))
recent=[r for r in ok if (r.get('date') or '0')>='20260901']
print('since Sep 1:',len(recent))
by=collections.defaultdict(list)
for r in ok: by[r['tag']].append(r)
print('\nTAG  n  median_views  p90  share>1M  median_dur')
for t,v in sorted(by.items(), key=lambda kv:-st.median([x['views'] for x in kv[1]])):
    vs=sorted(x['views'] for x in v); d=[x['dur'] for x in v if x.get('dur')]
    print(f"{t:16}{len(v):4}{int(st.median(vs)):>12,}{vs[int(len(vs)*.9)]:>13,}{sum(x>1e6 for x in vs)/len(vs):8.0%}{st.median(d) if d else 0:8.0f}")
# accounts
acc=collections.defaultdict(list)
for r in ok: acc[r['user']].append(r)
print('\nTOP 60 VIDEOS since 2026-09-01 by views')
for r in sorted(recent,key=lambda r:-r['views'])[:60]:
    print(f"{r['views']:>11,} {r.get('likes') or 0:>9,} {r.get('dur') or 0:>4}s {r['date']} {r['tag']:9} @{r['user']} (f={r.get('followers')}) | {r['title'][:110]}")
print('\nACCOUNTS with >=2 videos in sample, by total views')
for u,v in sorted(acc.items(), key=lambda kv:-sum(x['views'] for x in kv[1]))[:40]:
    if len(v)>=2: print(f"@{u:28} n={len(v)} total={sum(x['views'] for x in v):>12,} best={max(x['views'] for x in v):>11,} f={v[0].get('followers')}")
# duration buckets
print('\nDURATION bucket median views (recent)')
b=collections.defaultdict(list)
for r in recent:
    d=r.get('dur') or 0; k='<30' if d<30 else '30-59' if d<60 else '60-90' if d<=90 else '91-180' if d<=180 else '>180'
    b[k].append(r['views'])
for k in ['<30','30-59','60-90','91-180','>180']:
    if b[k]: print(k, len(b[k]), int(st.median(b[k])))
# title keyword signals
print('\nKEYWORD median views (recent)')
for kw in ['part','what if','would you','pov','you ','day ','life','history','roblox','minecraft','fruit','stick','million','$','choose','comment','episode','horror','ancient','medieval','rome','crush','school','mom','dad','prison','money']:
    v=[r['views'] for r in recent if kw in r['title'].lower()]
    if len(v)>=5: print(f"{kw!r:12} n={len(v):3} median={int(st.median(v)):>10,} max={max(v):>12,}")
