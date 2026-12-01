cd "<home>/OneDrive/Desktop/Content Creation/research/tiktok"
PY=../../.venv/Scripts/python.exe
$PY -m yt_dlp -q --no-warnings -f "worst[ext=mp4]/worst" -o "dl/%(id)s.%(ext)s" -a top.txt
ls dl | wc -l
PYTHONIOENCODING=utf-8 $PY ../hooks/audio_breakdown.py dl/*.mp4 --json audio_tiktok.json 2>&1 | grep -c '^{'
