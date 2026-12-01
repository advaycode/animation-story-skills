import subprocess, sys, re, json
out={}
for f in sys.argv[1:]:
    r=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-vf',"scale=180:-2,select='gt(scene,0.32)',metadata=print",'-an','-f','null','-'],capture_output=True,text=True)
    ts=[float(x) for x in re.findall(r'pts_time:([\d.]+)',r.stderr)]
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    out[f]=dict(dur=round(d,1),cuts=len(ts),sec_per_shot=round(d/(len(ts)+1),2),first_cut=ts[0] if ts else None)
    print(f, out[f], flush=True)
json.dump(out,open('cuts.json','w'),indent=1)
