# Renders one kit Short fully locally, then hands the GPU back to the Doomsday v2 job.
#   powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\shorts-kit\RUN_SHORT.ps1 [-Short K01_doom_right] [-NoPause] [-NoResume]
# Steps skip what is already done, so re-running after a power cut picks up where it stopped.
param([string]$Short = 'K01_doom_right', [switch]$NoPause, [switch]$NoResume, [int]$Samples = 48)
$ErrorActionPreference = 'Stop'
$kit = $PSScriptRoot
$sd = Join-Path $kit "shorts\$Short"
$cfg = Get-Content (Join-Path $kit 'config.json') -Raw | ConvertFrom-Json      # this PC's paths (setup\SETUP.ps1 writes it)
$venv = $cfg.kit_python
$aud = $cfg.audio_python
$bl = $cfg.blender
$env:HF_HOME = Join-Path $cfg.audio_root 'hf'
$env:AUDIO_ROOT = $cfg.audio_root
$env:KOKORO_DIR = $cfg.kokoro_dir
$env:BLENDER = $cfg.blender
$env:PYTHONIOENCODING = 'utf-8'
$t0 = Get-Date
function Step($m) { Write-Host ('{0}  {1}' -f (Get-Date -Format HH:mm), $m) -ForegroundColor Cyan }
function Bar($done, $total, $label) {
  $w = 30; $f = [int]([math]::Floor($w * $done / [math]::Max(1, $total)))
  Write-Host -NoNewline ("`r  [{0}{1}] {2,4}/{3}  {4}      " -f ('#' * $f), ('.' * ($w - $f)), $done, $total, $label)
}
function GpuTemp { try { [int](nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader) } catch { 0 } }

# 0. pause the v2 render (it resumes from its last finished clip)
if (-not $NoPause) {
  Step '0/8 pausing the Doomsday v2 render so this Short gets the GPU first'
  $procs = Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'supervisor\.py|run_job\.py|ComfyUI\\main\.py|ComfyUI/main\.py|main\.py.*--port 8188' }
  foreach ($p in $procs) { Write-Host "   stopping $($p.ProcessId)  $($p.CommandLine.Substring(0, [math]::Min(90, $p.CommandLine.Length)))"; Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue }
  Start-Sleep -Seconds 5
  Write-Host ("   GPU memory in use now: {0}" -f (nvidia-smi --query-gpu=memory.used --format=csv,noheader))
}

Set-Location $kit
Step '1/8 faces and bubbles (code)'
& $venv kit\faces.py | Out-Null

Step '2/8 narration, Qwen3-TTS (GPU)'
& $aud kit\tts.py $sd
if ($LASTEXITCODE) { throw 'voice failed' }

Step '3/8 timing: the voice sets every cut (word times by faster-whisper)'
& $venv kit\timing.py $sd
if ($LASTEXITCODE) { throw 'timing failed' }
$T = Get-Content "$sd\work\timing.json" -Raw | ConvertFrom-Json

Step ('4/8 one music bed, ACE-Step 1.5 (GPU), {0:N0} s' -f ($T.total_sec + 2))
& $aud kit\music.py $sd ([math]::Ceiling($T.total_sec + 2))
if ($LASTEXITCODE) { throw 'music failed' }

Step ('5/8 Blender renders {0} frames over {1} shots (GPU, Eevee, {2} samples)' -f $T.total_frames, $T.shots.Count, $Samples)
$story = Get-Content "$sd\story.json" -Raw | ConvertFrom-Json
$done = 0
foreach ($s in $T.shots) {
  $shot = ($story.shots | Where-Object { $_.id -eq $s.id })
  $scene = $shot.scene
  $specArgs = @()
  if ($shot.stage) {
    $scene = 'stage'
    New-Item -ItemType Directory -Force "$sd\work\stages" | Out-Null
    $spec = "$sd\work\stages\$($s.id).json"
    $shot.stage | ConvertTo-Json -Depth 8 | Set-Content $spec -Encoding utf8
    $specArgs = @('--spec', $spec)
  }
  $dir = "$sd\work\frames\$($s.id)"
  New-Item -ItemType Directory -Force $dir | Out-Null
  $have = @(Get-ChildItem "$dir\*.png" -ErrorAction SilentlyContinue).Count
  if ($have -ge $s.frames) { $done += $s.frames; Bar $done $T.total_frames "$($s.id) done"; continue }
  while ((GpuTemp) -ge 78) { Write-Host -NoNewline "`r  GPU at $(GpuTemp) C, cooling...            "; Start-Sleep 20 }
  $base = $done
  & $bl -b --factory-startup -P kit\render_shot.py -- --scene $scene --frames $s.frames --out $dir --samples $Samples --start ($have + 1) @specArgs 2>&1 |
    ForEach-Object { if ($_ -match "Saved: '.*\\(\d{4})\.png'") { Bar ($base + [int]$Matches[1]) $T.total_frames ("{0} {1}  ({2} C)" -f $s.id, $scene, (GpuTemp)) } elseif ($_ -match 'Error|Traceback') { Write-Host "`n   $_" -ForegroundColor Yellow } }
  $have = @(Get-ChildItem "$dir\*.png").Count
  if ($have -lt $s.frames) { throw "Blender stopped early on $($s.id) ($have/$($s.frames))" }
  $done += $s.frames
}
Write-Host ''

Step '6/8 finish: bloom, grade, verdict meter, captions, tags, cards (code)'
& $venv kit\post.py $sd
if ($LASTEXITCODE) { throw 'post failed' }

Step '7/8 mix: voice up front, one ducked bed, effects on the cuts, -14 LUFS'
& $venv kit\mix.py $sd
if ($LASTEXITCODE) { throw 'mix failed' }

Step '8/8 export'
New-Item -ItemType Directory -Force "$kit\out" | Out-Null
$final = "$kit\out\$Short.mp4"
ffmpeg -y -loglevel error -i "$sd\work\video.mp4" -i "$sd\work\mix.wav" -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart $final
if ($cfg.copy_to) { Copy-Item $final (Join-Path $cfg.copy_to "$Short.mp4") -Force -ErrorAction SilentlyContinue }
Step ("DONE in {0:N0} min  ->  {1}" -f ((Get-Date) - $t0).TotalMinutes, $final)
# ready-to-post caption file next to the video
$st = Get-Content "$sd\story.json" -Raw | ConvertFrom-Json
$cap = @()
$cap += $(if ($st.part) { "$($st.title) | Part $($st.part)/$($st.parts)" } else { $st.title })
$cap += ''
$cap += ($st.shots[0].line + ' ' + $st.shots[1].line)
$cap += ''
$cap += $(if ($st.part -and $st.part -lt $st.parts) { "Part $($st.part + 1) is next. Follow so you don't miss it." } else { 'Comment your answer below.' })
$cap += ''
$cap += '#avengersdoomsday #doctordoom #marvel #mcu #marvelstudios #avengers #multiverse #shorts #reels'
$cap | Set-Content "$kit\out\$Short.txt" -Encoding utf8
if (-not $NoResume) { Invoke-Item $final }

if (-not $NoResume -and $cfg.resume_job) {
  Step 'resuming the Doomsday v2 render (V06, V07) - it skips every finished clip'
  Set-Location $cfg.resume_job
  & $venv -X utf8 job\supervisor.py --parallel-stitch
}
