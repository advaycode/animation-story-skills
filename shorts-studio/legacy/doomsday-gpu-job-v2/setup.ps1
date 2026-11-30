# One-time setup on the GPU machine for the Doomsday Shorts job. Run through 1_SETUP_ONCE.bat.
# (Adapted from the habits job's setup: same model files, same profiles, so a machine that ran that job downloads nothing.)
#   -Model 14b|5b    which WAN 2.2 profile to fetch models for. Default 14b: the 16 GB card's profile, about 50 GB.
#                    5b is the fallback for an 8 GB card, about 18 GB (and is part of 14b's download already).
#   -ComfyDir <path> use this ComfyUI instead of looking for one
#   -Yes             do not ask before downloading
#   -DryRun          say what would happen, download nothing
#   -NoVoice         skip Kokoro (the narration will be a Windows placeholder voice, and no film can be COMPLETE)
# It finds (or downloads) the ComfyUI portable build, downloads the WAN 2.2 model files that are missing,
# and writes job\local.json and job\local.bat so the other .bat files know where everything is.
param(
  [ValidateSet('5b', '14b')][string]$Model = '14b',
  [string]$ComfyDir = '',
  [switch]$Yes,
  [switch]$DryRun,
  [switch]$NoVoice
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$cfg = Get-Content -Raw -Encoding UTF8 (Join-Path $here 'job\models.json') | ConvertFrom-Json

function Ask($q) {
  if ($Yes -or $DryRun) { return $true }
  $a = Read-Host "$q [y/N]"
  return ($a -match '^(y|yes)$')
}

function Get-File($url, $dst) {
  # Resumable download: a stopped run continues where it was.
  if ($DryRun) { Write-Host "   would download $url"; return }
  $dir = Split-Path -Parent $dst
  if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Force $dir | Out-Null }
  $part = "$dst.part"
  $curl = Get-Command curl.exe -ErrorAction SilentlyContinue
  if ($curl) {
    & curl.exe -L --fail --retry 5 --retry-delay 5 -C - -o $part $url
    if ($LASTEXITCODE -ne 0) { throw "download failed ($LASTEXITCODE): $url" }
  } else {
    Invoke-WebRequest -Uri $url -OutFile $part -UseBasicParsing
  }
  Move-Item -Force $part $dst
}

Write-Host ''
Write-Host '== 1. Graphics card'
$smi = Get-Command nvidia-smi -ErrorAction SilentlyContinue
if ($smi) {
  & nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
} else {
  Write-Host '   nvidia-smi was not found. This job needs an Nvidia card with a current driver.'
  if (-not $DryRun) { exit 1 }
}

Write-Host ''
Write-Host '== 2. ComfyUI'
$found = ''
$up = Split-Path -Parent $here
$prev = ''                                    # the first version of this job may have installed ComfyUI inside its own folder
foreach ($j in @("$up\habits-gpu-job-v4\job\local.json", "$up\habits-gpu-job-v3\job\local.json", "$up\habits-gpu-job\job\local.json", "$env:USERPROFILE\Downloads\habits-gpu-job-v4\job\local.json", "$up\doomsday-gpu-job-v0\job\local.json", "$up\doomsday-gpu-job-v1\job\local.json", "$up\doomsday-gpu-job-v2\job\local.json")) {
  if (Test-Path -LiteralPath $j) { try { $prev = (Get-Content -Raw -LiteralPath $j | ConvertFrom-Json).comfy_dir } catch { } }
}
$roots = @($ComfyDir, $env:COMFYUI_DIR, $prev, 'C:\AI\ComfyUI_windows_portable', 'D:\AI\ComfyUI_windows_portable', "$here\ComfyUI_windows_portable", "$up\ComfyUI_windows_portable", "$up\habits-gpu-job\ComfyUI_windows_portable", "$up\habits-gpu-job-v3\ComfyUI_windows_portable",
           'C:\ComfyUI_windows_portable', 'D:\ComfyUI_windows_portable', 'E:\ComfyUI_windows_portable',
           "$env:USERPROFILE\ComfyUI_windows_portable", "$env:USERPROFILE\Desktop\ComfyUI_windows_portable",
           "$env:USERPROFILE\Downloads\ComfyUI_windows_portable", "$env:USERPROFILE\Documents\ComfyUI_windows_portable")
foreach ($r in $roots) {
  # plain strings, not Join-Path: Join-Path throws on a drive letter this machine does not have
  if ($r -and ((Test-Path -LiteralPath "$r\ComfyUI\main.py") -or (Test-Path -LiteralPath "$r\main.py"))) { $found = $r; break }
}
if ($found) {
  Write-Host "   found: $found"
} else {
  Write-Host '   No ComfyUI found. The portable build for Nvidia cards is about 2 GB to download:'
  Write-Host "   $($cfg.comfy_portable.url)"
  Write-Host "   $($cfg.comfy_portable.note)"
  if (-not (Ask '   Download and unpack it next to this job?')) { Write-Host '   Stopped. Install ComfyUI yourself, then run this again with -ComfyDir <path>.'; exit 1 }
  $arc = Join-Path $here 'ComfyUI_windows_portable_nvidia.7z'
  Get-File $cfg.comfy_portable.url $arc
  $seven = @("$env:ProgramFiles\7-Zip\7z.exe", "${env:ProgramFiles(x86)}\7-Zip\7z.exe", "$here\tools\7zr.exe") | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
  if (-not $seven) {
    Write-Host '   7-Zip is needed to unpack it; fetching the small standalone 7zr.exe from 7-zip.org'
    $seven = "$here\tools\7zr.exe"
    Get-File 'https://www.7-zip.org/a/7zr.exe' $seven
  }
  if (-not $DryRun) {
    & $seven x $arc "-o$here" -y | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'could not unpack the ComfyUI archive' }
    Remove-Item $arc
  }
  $found = Join-Path $here 'ComfyUI_windows_portable'
}
$portable = (Test-Path -LiteralPath "$found\python_embeded\python.exe") -or ($DryRun -and -not (Test-Path -LiteralPath "$found\main.py"))
if ($portable) { $py = "$found\python_embeded\python.exe"; $models = "$found\ComfyUI\models" }
else { $py = (Get-Command python -ErrorAction SilentlyContinue).Source; $models = "$found\models" }
if (-not $py -and -not $DryRun) { throw 'no Python found for this ComfyUI' }

Write-Host ''
Write-Host "== 3. WAN 2.2 models for profile $Model"
Write-Host "   $($cfg.profiles.$Model.about)"
$todo = @(); $gb = 0.0
foreach ($key in $cfg.profiles.$Model.needs) {
  $f = $cfg.files.$key
  $dst = "$models\$($f.folder)\$($f.name)"
  if ((Test-Path -LiteralPath $dst) -and ((Get-Item -LiteralPath $dst).Length -gt 0.9 * $f.gb * 1GB)) { Write-Host "   have  $($f.name)"; continue }
  $url = $f.url; if (-not $url) { $url = "$($cfg.base)/$($f.folder)/$($f.name)" }
  $todo += [pscustomobject]@{ url = $url; dst = $dst; name = $f.name; gb = $f.gb }
  $gb += $f.gb
}
if ($todo.Count) {
  $drive = Get-PSDrive -Name ([System.IO.Path]::GetPathRoot($found).Substring(0, 1))
  $free = [math]::Round($drive.Free / 1GB)
  Write-Host ("   {0} file(s) to download, {1:N1} GB. Free on {2}: {3} GB." -f $todo.Count, $gb, $drive.Name, $free)
  if ($free -lt ($gb + 15) -and -not $DryRun) { throw ("not enough room: {0:N0} GB needed for the models plus 15 GB for frames" -f $gb) }
  if (-not (Ask '   Download them now?')) { Write-Host '   Stopped.'; exit 1 }
  foreach ($t in $todo) { Write-Host "   $($t.name)  ($($t.gb) GB)"; Get-File $t.url $t.dst }
} else {
  Write-Host '   all there'
}

Write-Host ''
Write-Host '== 4. What the stitch and the voice need'
if (-not $DryRun) {
  & $py -c "import PIL, numpy"
  if ($LASTEXITCODE -ne 0) { & $py -m pip install --disable-pip-version-check pillow numpy }
  if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    Write-Host '   ffmpeg is not on PATH; installing the imageio-ffmpeg package, which carries one'
    & $py -m pip install --disable-pip-version-check imageio-ffmpeg
  }
  $local = [ordered]@{ comfy_dir = $found; python = $py; url = 'http://127.0.0.1:8188'; model = $Model }
  if (-not $NoVoice) {
    Write-Host '   Kokoro (the narration, on the processor): the kokoro-onnx package and two model files, about 340 MB'
    & $py -c "import kokoro_onnx" 2>$null
    if ($LASTEXITCODE -ne 0) { & $py -m pip install --disable-pip-version-check kokoro-onnx soundfile }
    $vd = Join-Path $here 'voice'
    $need = @(@{n='kokoro-v1.0.onnx'; u='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx'},
              @{n='voices-v1.0.bin';  u='https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin'}) | Where-Object { -not (Test-Path -LiteralPath (Join-Path $vd $_.n)) }
    if ($need.Count) {
      if (Ask '   Download the Kokoro model files now?') { foreach ($f in $need) { Write-Host "   $($f.n)"; Get-File $f.u (Join-Path $vd $f.n) } }
      else { Write-Host '   Skipped: the narration will be the Windows placeholder voice until they are in voice\.' }
    } else { Write-Host '   Kokoro model files: all there' }
  }
  $local | ConvertTo-Json | Out-File -Encoding utf8 (Join-Path $here 'job\local.json')
  "set `"PY=$py`"`r`nset `"DD_MODEL=$Model`"" | Out-File -Encoding ascii (Join-Path $here 'job\local.bat')
  Write-Host "   wrote job\local.json and job\local.bat"
}
Write-Host ''
Write-Host 'Setup finished. Next: 2_LOOK_FIRST.bat'
