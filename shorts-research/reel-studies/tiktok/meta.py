import json, sys, yt_dlp
urls = open("urls.txt").read().split()
out = open("meta.jsonl", "w", encoding="utf-8")
ydl = yt_dlp.YoutubeDL(dict(quiet=True, skip_download=True, no_warnings=True))
for u in urls:
    try:
        i = ydl.extract_info(u, download=False)
        out.write(json.dumps(dict(url=u, id=i.get("id"), uploader=i.get("uploader"), dur=i.get("duration"), views=i.get("view_count"),
              likes=i.get("like_count"), title=(i.get("title") or "")[:120], track=i.get("track"), artist=i.get("artist")), ensure_ascii=False) + "\n")
    except Exception as e:
        out.write(json.dumps(dict(url=u, error=str(e)[:100])) + "\n")
    out.flush()
