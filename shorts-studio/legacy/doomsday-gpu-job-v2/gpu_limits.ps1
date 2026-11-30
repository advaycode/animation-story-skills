# Calmer, cooler rendering: caps the GPU's power and peak clock so it draws less and spikes less.
# Run as administrator (gpu_limits.ps1 asks Windows for that itself). Undo: gpu_limits.ps1 -Undo
param([switch]$Undo, [switch]$Quiet)
$log = Join-Path $PSScriptRoot 'gpu_limits.log'
function Say($m) { $line = (Get-Date -Format 'HH:mm:ss ') + $m; Add-Content -Path $log -Value $line; if (-not $Quiet) { Write-Host $line } }
$smi = (Get-Command nvidia-smi -ErrorAction SilentlyContinue).Source
if (-not $smi) { $smi = 'C:\Windows\System32\nvidia-smi.exe' }
if ($Undo) {
  & $smi -pl 180 | Out-Null; & $smi -rgc | Out-Null
  schtasks /Delete /TN "Doomsday GPU limits" /F 2>$null | Out-Null
  Say 'GPU back to stock (180 W, clocks unlocked); the at-logon task is removed.'
  exit
}
& $smi -pm 1 2>$null | Out-Null                      # keep settings while the card is idle (if supported)
$a = & $smi -pl 150 2>&1
Say ('power limit 150 W: ' + ($a -join ' '))
$b = & $smi -lgc 210,2400 2>&1
Say ('graphics clock locked to 210-2400 MHz: ' + ($b -join ' '))
# re-apply at every logon, because a power cut resets the card to stock
$me = $MyInvocation.MyCommand.Path
schtasks /Create /TN "Doomsday GPU limits" /SC ONLOGON /RL HIGHEST /F /TR "powershell -NoProfile -ExecutionPolicy Bypass -File `"$me`" -Quiet" | Out-Null
Say ('at-logon task: ' + $(if ($LASTEXITCODE -eq 0) { 'created' } else { 'FAILED ' + $LASTEXITCODE }))
& $smi --query-gpu=power.limit,clocks.max.graphics,temperature.gpu,power.draw --format=csv | ForEach-Object { Say $_ }
if (-not $Quiet) { Start-Sleep -Seconds 6 }
