import json, yt_dlp, concurrent.futures as cf
urls=open('urls.txt').read().split()
def get(u):
    try:
        i=yt_dlp.YoutubeDL(dict(quiet=True,skip_download=True,no_warnings=True)).extract_info(u,download=False)
        return dict(url=u,user=i.get('uploader'),dur=i.get('duration'),views=i.get('view_count'),likes=i.get('like_count'),date=i.get('upload_date'),
                    title=(i.get('title') or i.get('description') or '')[:150],track=i.get('track'))
    except Exception as e: return dict(url=u,error=str(e)[:80])
with open('meta.jsonl','w',encoding='utf-8') as f, cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(get,urls): f.write(json.dumps(r,ensure_ascii=False)+'\n')
