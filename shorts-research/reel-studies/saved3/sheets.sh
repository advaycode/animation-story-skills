mkdir -p sheets hook
for f in dl/*.mp4; do id=$(basename $f .mp4); [ -f sheets/$id.jpg ] && continue
 d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f); fps=$(python -c "print(24/$d)")
 ffmpeg -v error -y -i $f -vf "fps=$fps,scale=240:-2,drawtext=fontfile='C\:/Windows/Fonts/arial.ttf':text='%{pts\:hms}':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=6x4" -frames:v 1 -update 1 sheets/$id.jpg
 ffmpeg -v error -y -t 3 -i $f -vf "fps=2,scale=240:-2,tile=6x1" -frames:v 1 -update 1 hook/$id.jpg
 echo "$id $d"; done
