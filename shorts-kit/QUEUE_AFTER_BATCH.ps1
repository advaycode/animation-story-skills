# Waits for the running series batch (RUN_BATCH.ps1) and any smoke test to finish, then renders the listed Shorts one by
# one, unattended. Progress goes to RENDER_STATUS.txt in the synced folder (OneDrive): readable from any device, no Claude.
#   powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\shorts-kit\QUEUE_AFTER_BATCH.ps1 -Shorts T01_lies_shrink,W01_no_gravity
# Re-running is safe: finished Shorts (out\<name>.mp4) are skipped, and every step inside a Short resumes where it stopped.
param([string[]]$Shorts = @('W01_no_gravity'))
$kit = $PSScriptRoot
if ($Shorts.Count -eq 1 -and $Shorts[0] -match ',') { $Shorts = $Shorts[0].Split(',') }
$cfg = Get-Content (Join-Path $kit 'config.json') -Raw | ConvertFrom-Json
Add-Type -Namespace Win32 -Name Power2 -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
[void][Win32.Power2]::SetThreadExecutionState([uint32]'0x80000001')
$flag = "$kit\work\queue_active_$($Shorts[0]).txt"   # one note per queue; RESUME_ON_BOOT.ps1 reopens every unfinished queue
New-Item -ItemType Directory -Force "$kit\work" | Out-Null
($Shorts -join ',') | Out-File $flag -Encoding ascii

function QStatus($m) {
  if (-not $cfg.copy_to) { return }
  try {
    New-Item -ItemType Directory -Force $cfg.copy_to | Out-Null
    $f = Join-Path $cfg.copy_to 'RENDER_STATUS.txt'
    $hist = @(); if (Test-Path $f) { $hist = @(Get-Content $f -Encoding utf8 | Select-Object -Skip 4 | Select-Object -Last 200) }
    $hist += ('{0}  {1,-22} {2}' -f (Get-Date -Format 'ddd HH:mm'), 'QUEUE', $m)
    $hdr = @(('RENDER STATUS - updated {0} (this PC writes it; OneDrive syncs it)' -f (Get-Date -Format 'ddd dd MMM HH:mm')),
             ('NOW: QUEUE  {0}' -f $m), 'Finished videos appear in this folder.', '')
    ($hdr + $hist) | Set-Content $f -Encoding utf8
  } catch {}
}

function Busy {
  (Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -match 'RUN_BATCH\.ps1' }) -or
  (Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | Where-Object { $_.CommandLine -match 'smoke' }) -or
  (Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -match 'QUEUE_AFTER_BATCH\.ps1' -and $_.ProcessId -ne $PID })   # an earlier queue still rendering
}
$said = $false
while (Busy) {
  if (-not $said) { QStatus ('waiting for the GPU to be free; then {0} Shorts: {1}' -f $Shorts.Count, ($Shorts -join ', ')); $said = $true }
  Write-Host -NoNewline ("`r{0}  waiting for the GPU to be free...   " -f (Get-Date -Format HH:mm)); Start-Sleep 60
}
Write-Host ''
$i = 0; $ok = @(); $bad = @()
foreach ($s in $Shorts) {
  $i++
  if (Test-Path "$kit\out\$s.mp4") { $ok += $s; continue }
  QStatus ('starting {0}/{1}: {2}' -f $i, $Shorts.Count, $s)
  Write-Host ("{0}  ===== {1}/{2} {3} =====" -f (Get-Date -Format HH:mm), $i, $Shorts.Count, $s) -ForegroundColor Yellow
  & powershell -NoProfile -ExecutionPolicy Bypass -File "$kit\RUN_SHORT.ps1" -Short $s -NoPause -NoResume
  if (Test-Path "$kit\out\$s.mp4") { $ok += $s; QStatus ('FINISHED {0}/{1}: {2}  (the video is in this folder)' -f $i, $Shorts.Count, $s) }
  else { $bad += $s; QStatus ('FAILED {0}/{1}: {2} - it will be retried when the queue is re-run; finished steps are kept' -f $i, $Shorts.Count, $s) }
}
Remove-Item $flag -ErrorAction SilentlyContinue
QStatus ('ALL DONE. {0} finished, {1} failed{2}' -f $ok.Count, $bad.Count, $(if ($bad) { ': ' + ($bad -join ', ') } else { '' }))
Write-Host ("{0}  QUEUE DONE  ok={1} failed={2}" -f (Get-Date -Format HH:mm), $ok.Count, $bad.Count) -ForegroundColor Green
