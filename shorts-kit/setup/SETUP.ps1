# One-time setup of the Shorts studio on a new Windows PC (NVIDIA GPU, 16 GB+ VRAM recommended, ~40 GB free disk).
#   powershell -NoProfile -ExecutionPolicy Bypass -File <package>\setup\SETUP.ps1 [-InstallMissing] [-KitDir C:\AI\shorts-kit] [-AudioDir C:\AI\audio]
# Re-running skips finished steps. Keep both folders OUT of OneDrive (it locks files during renders).
param([switch]$InstallMissing, [string]$KitDir = 'C:\AI\shorts-kit', [string]$AudioDir = 'C:\AI\audio')
$ErrorActionPreference = 'Stop'
$pkg = Split-Path $PSScriptRoot -Parent
function Step($m) { Write-Host ('{0}  {1}' -f (Get-Date -Format HH:mm), $m) -ForegroundColor Cyan }

Step '1/7 prerequisites: Python 3.13 (python.org), Blender 5.3, ffmpeg'
$need = @()
try { & py -3.13 -c "print('python ok')" } catch { $need += @('Python.Python.3.13') }
$blender = Get-ChildItem 'C:\Program Files\Blender Foundation' -Recurse -Filter blender.exe -ErrorAction SilentlyContinue | Sort-Object FullName -Descending | Select-Object -First 1
if (-not $blender) { $need += @('BlenderFoundation.Blender') }
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { $need += @('Gyan.FFmpeg') }
if ($need) {
  if ($InstallMissing) { foreach ($n in $need) { winget install --id $n -e --accept-package-agreements } ; Write-Host 'Installed. Open a NEW terminal and run SETUP again.'; exit }
  Write-Host "Missing: $($need -join ', ').  Run again with -InstallMissing, or install them yourself, then re-run." -ForegroundColor Yellow; exit 1
}
# NOTE: Windows Smart App Control blocks Pythons downloaded by uv. Every environment here is built from the python.org 3.13.

Step "2/7 kit -> $KitDir"
if (-not (Test-Path "$KitDir\RUN_SHORT.ps1")) { robocopy (Join-Path $pkg 'kit') $KitDir /E /NFL /NDL /NJH /NJS | Out-Null }

Step '3/7 kit tools environment (Pillow, OpenCV, numpy, scipy, librosa, faster-whisper, kokoro)'
if (-not (Test-Path "$KitDir\.venv\Scripts\python.exe")) { & py -3.13 -m venv "$KitDir\.venv" }
& "$KitDir\.venv\Scripts\python.exe" -m pip install --quiet --upgrade pip
& "$KitDir\.venv\Scripts\python.exe" -m pip install --quiet pillow opencv-python numpy scipy soundfile librosa faster-whisper kokoro-onnx

Step "4/7 audio environment in $AudioDir (PyTorch CUDA 12.8, ACE-Step 1.5, Qwen3-TTS)  ~4 GB"
New-Item -ItemType Directory -Force $AudioDir | Out-Null
& py -3.13 -m pip install --user --quiet --upgrade uv
$uv = (& py -3.13 -c "import sysconfig,os;print(os.path.join(sysconfig.get_path('scripts','nt_user'),'uv.exe'))").Trim()
if (-not (Test-Path "$AudioDir\ACE-Step-1.5\pyproject.toml")) { git clone --depth 1 https://github.com/ace-step/ACE-Step-1.5.git "$AudioDir\ACE-Step-1.5" }
if (-not (Test-Path "$AudioDir\env313\Scripts\python.exe")) { & py -3.13 -m venv "$AudioDir\env313" }
$ap = "$AudioDir\env313\Scripts\python.exe"
& $uv pip install --python $ap -r "$AudioDir\ACE-Step-1.5\requirements.txt" --index-strategy unsafe-best-match
& $uv pip install --python $ap -e "$AudioDir\ACE-Step-1.5" --no-deps --python-version 3.12
& $uv pip install --python $ap qwen-tts pyloudnorm --index-strategy unsafe-best-match --extra-index-url https://download.pytorch.org/whl/cu128
& $ap -c "import torch;print('torch',torch.__version__,'cuda',torch.cuda.is_available())"

Step '5/7 model weights: Qwen3-TTS 1.7B + ACE-Step 1.5  ~15 GB'
$env:HF_HOME = "$AudioDir\hf"
& $ap -c "from huggingface_hub import snapshot_download as d; [print(r, d(r)) for r in ['Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice','Qwen/Qwen3-TTS-Tokenizer-12Hz']]"
Push-Location "$AudioDir\ACE-Step-1.5"; & $ap -c "from acestep.model_downloader import download_main_model as m; print(m())"; Pop-Location

Step '6/7 Kokoro fallback voice (small)'
$kd = "$AudioDir\kokoro"
New-Item -ItemType Directory -Force $kd | Out-Null
foreach ($f in 'kokoro-v1.0.onnx', 'voices-v1.0.bin') {
  if (-not (Test-Path "$kd\$f")) { Invoke-WebRequest "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f" -OutFile "$kd\$f" }
}

Step '7/7 config.json for this PC'
@{ kit_python = "$KitDir\.venv\Scripts\python.exe"; audio_python = $ap; audio_root = $AudioDir; blender = $blender.FullName;
   kokoro_dir = $kd; copy_to = ''; resume_job = '' } | ConvertTo-Json | Set-Content "$KitDir\config.json" -Encoding utf8
& "$KitDir\.venv\Scripts\python.exe" "$KitDir\kit\faces.py"
Step "SETUP DONE. Test: powershell -NoProfile -ExecutionPolicy Bypass -File $KitDir\RUN_SHORT.ps1 -Short K01_doom_right -NoPause -NoResume"
