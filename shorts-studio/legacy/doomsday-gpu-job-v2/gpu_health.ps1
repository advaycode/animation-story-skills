# GPU health log for long renders. Reads the card once a minute, prints one line, and appends it to gpu_health.csv.
# It also drops the render's CPU priority to "below normal" so the PC stays responsive (the GPU work is not slowed).
# Stops by itself when the render (supervisor.py) has finished, and prints the peaks.
# Run:  powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\doomsday-gpu-job-v2\gpu_health.ps1
$csv = Join-Path $PSScriptRoot 'gpu_health.csv'
if (-not (Test-Path $csv)) { 'time,core_c,fan_pct,power_w,clock_mhz,util_pct,vram_mib,thermal_throttle' | Out-File $csv -Encoding utf8 }
$q = 'temperature.gpu,fan.speed,power.draw,clocks.sm,utilization.gpu,memory.used,clocks_throttle_reasons.hw_thermal_slowdown,clocks_throttle_reasons.sw_thermal_slowdown'
$peakT = 0; $peakF = 0; $peakP = 0; $hotMin = 0; $throttleMin = 0; $n = 0; $seen = $false
Write-Host 'GPU health: one line a minute. Green under 70 C, yellow 70-77 C, red 78 C+ (the render pauses itself at 75 C).'
Write-Host 'time   core  fan   power   clock     load  VRAM'
while ($true) {
  $running = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'supervisor\.py' }
  if ($running) { $seen = $true } elseif ($seen) { break }
  # keep the render polite to the rest of the PC (CPU side only)
  Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'ComfyUI|supervisor\.py|run_job\.py|stitch\.py' -or $_.Name -eq 'ffmpeg.exe' } | ForEach-Object {
    try { $p = Get-Process -Id $_.ProcessId -ErrorAction Stop; if ($p.PriorityClass -ne 'BelowNormal' -and $p.PriorityClass -ne 'Idle') { $p.PriorityClass = 'BelowNormal' } } catch {}
  }
  $r = (& nvidia-smi --query-gpu=$q --format=csv,noheader,nounits 2>$null | Select-Object -First 1)
  if ($r) {
    $v = $r -split ',\s*'
    $t = [int]$v[0]; $f = if ($v[1] -match '^\d+') { [int]$v[1] } else { 0 }; $pw = [double]$v[2]
    $thr = ($v[6] -match 'Active' -and $v[6] -notmatch 'Not') -or ($v[7] -match 'Active' -and $v[7] -notmatch 'Not')
    $n++; if ($t -gt $peakT) { $peakT = $t }; if ($f -gt $peakF) { $peakF = $f }; if ($pw -gt $peakP) { $peakP = $pw }
    if ($t -ge 78) { $hotMin++ }; if ($thr) { $throttleMin++ }
    $now = Get-Date -Format HH:mm
    ('{0},{1},{2},{3},{4},{5},{6},{7}' -f (Get-Date -Format s), $t, $f, $pw, $v[3], $v[4], $v[5], $thr) | Out-File $csv -Append -Encoding utf8
    $col = if ($t -ge 78 -or $thr) { 'Red' } elseif ($t -ge 70) { 'Yellow' } else { 'Green' }
    $line = '{0}  {1,3}C  {2,3}%  {3,5:N0} W  {4,4} MHz  {5,3}%  {6,5} MiB' -f $now, $t, $f, $pw, $v[3], $v[4], $v[5]
    if ($thr) { $line += '  THERMAL THROTTLE' }
    if ($f -ge 90) { $line += '  fans near full speed' }
    Write-Host $line -ForegroundColor $col
  }
  Start-Sleep -Seconds 60
}
Write-Host ''
Write-Host ('{0}  Render finished. {1} minutes logged. Peaks: {2} C core, {3}% fan, {4:N0} W. Minutes at 78 C+: {5}. Minutes throttling: {6}.' -f (Get-Date -Format HH:mm), $n, $peakT, $peakF, $peakP, $hotMin, $throttleMin)
Write-Host ('Full log: {0}' -f $csv)
