import json, sys, yt_dlp, concurrent.futures as cf, datetime
rows=[l.split('\t') for l in open('tiktok_urls.tsv').read().splitlines()]
def get(r):
    tag,u=r
    try:
        i=yt_dlp.YoutubeDL(dict(quiet=True,skip_download=True,no_warnings=True)).extract_info(u,download=False)
        return dict(tag=tag,url=u,user=i.get('uploader'),dur=i.get('duration'),views=i.get('view_count'),likes=i.get('like_count'),
            comments=i.get('comment_count'),date=i.get('upload_date'),followers=i.get('channel_follower_count'),title=(i.get('title') or i.get('description') or '')[:160])
    except Exception as e: return dict(tag=tag,url=u,error=str(e)[:80])
with open('tiktok_meta.jsonl','w',encoding='utf-8') as f, cf.ThreadPoolExecutor(8) as ex:
    for n,res in enumerate(ex.map(get,rows)):
        f.write(json.dumps(res,ensure_ascii=False)+'\n'); f.flush()
        if n%100==0: print(n,flush=True)
print('done')
