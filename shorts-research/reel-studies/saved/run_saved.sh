# CPU-only breakdown of the saved reels (style sheets, cuts, motion, audio, transcripts). Safe while the GPU renders.
cd "<home>/OneDrive/Desktop/Content Creation/research/saved"
PY=../../.venv/Scripts/python.exe
AN="../../repos/edenfunf_reelmimic/.claude/skills/video-clone/scripts/analyze.py"
mkdir -p styles
for f in dl/*.mp4; do id=$(basename "$f" .mp4); [ -f styles/$id/report.json ] && continue
  PYTHONIOENCODING=utf-8 $PY "$AN" "$f" --out styles/$id > styles/$id.log 2>&1; echo "style $id"; done
PYTHONIOENCODING=utf-8 $PY transcribe.py dl/*.mp4
PYTHONIOENCODING=utf-8 $PY ../hooks/audio_breakdown.py dl/*.mp4 --json audio_saved.json > /dev/null 2>&1
echo ALL DONE
