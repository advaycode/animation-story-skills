import json,re,sys
d=json.load(open(sys.argv[1],encoding='utf-8'))
txt=' '.join(x.get('text','') for x in d)
allu={};cnt={}
for m in re.finditer(r'(cc_[a-z0-9]+)=(.*?)(?=cc_[a-z0-9]+=|$)',txt,re.S):
    us=re.findall(r'https://www.tiktok.com/@[A-Za-z0-9._]+/video/[0-9]+',m.group(2)); cnt[m.group(1)]=len(us)
    for u in us: allu.setdefault(u,m.group(1)[3:])
print(cnt,len(allu))
open('trend2026/tiktok_urls.tsv','w').write('\n'.join(f'{t}\t{u}' for u,t in allu.items()))
