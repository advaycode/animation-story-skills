# CPU-only breakdown of the saved reels. Safe while the GPU renders; runs at low priority and skips finished work.
# 1) voice / pace / music-level numbers for the 16 animation story reels  -> audio_anim.json
# 2) style breakdown (cuts, motion, tempo) for any reel not done yet       -> styles\<id>\
# 3) full transcripts                                                      -> tx\<id>.txt
# 4) voice / music numbers for every saved reel                            -> audio_saved.json
$ErrorActionPreference = 'Continue'
Set-Location $PSScriptRoot
(Get-Process -Id $PID).PriorityClass = 'BelowNormal'
$py = '..\..\.venv\Scripts\python.exe'
$an = '..\..\repos\edenfunf_reelmimic\.claude\skills\video-clone\scripts\analyze.py'
$env:PYTHONIOENCODING = 'utf-8'
$anim = 'Df6Vfl9NmWh Defk4zeM9oy DgBLkDcBxa8 DfC368_hX0y Df5bAWFKNVX DecvxHktyGJ DfWaJJlIbPT DgSXQXnob2a DgOXt5VBx2f DeiLquUOdXr DgJHLCIhGZO Dfp60zZh4wG DfeqqqaMx2v DfLWWyQxNCj Deroat6RGt5 Df7BPogxJQT'.Split(' ') | ForEach-Object { "dl\$_.mp4" }
if (-not (Test-Path audio_anim.json)) {
  Write-Host "$(Get-Date -Format HH:mm)  1/4 voice and music levels, 16 animation reels (about 20 min)"
  & $py ..\hooks\audio_breakdown.py @anim --json audio_anim.json | ForEach-Object { if ($_ -match '"file": "([^"]+)"') { Write-Host "   done $($Matches[1])" } }
}
Write-Host "$(Get-Date -Format HH:mm)  2/4 style breakdowns"
Get-ChildItem dl\*.mp4 | ForEach-Object {
  $id = $_.BaseName
  if (-not (Test-Path "styles\$id\report.json")) { & $py $an $_.FullName --out "styles\$id" *> "styles\$id.log"; Write-Host "   style $id" }
}
Write-Host "$(Get-Date -Format HH:mm)  3/4 transcripts"
& $py transcribe.py (Get-ChildItem dl\*.mp4 | ForEach-Object { "dl\$($_.Name)" })
if (-not (Test-Path audio_saved.json)) {
  Write-Host "$(Get-Date -Format HH:mm)  4/4 sound numbers for every saved reel"
  & $py ..\hooks\audio_breakdown.py (Get-ChildItem dl\*.mp4 | ForEach-Object { "dl\$($_.Name)" }) --json audio_saved.json | Out-Null
}
Write-Host "$(Get-Date -Format HH:mm)  ALL DONE"
