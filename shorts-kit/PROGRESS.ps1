# Live dashboard for RUN_BATCH: every episode, its 8 steps, the current step's progress bar, time left,
# plus a GPU supervisor (temperature / power / fan / throttling, logged each minute to work\gpu_health.csv)
# and a keep-awake guard. Read-only for the renders except lowering their CPU priority so the PC stays usable.
#   powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\shorts-kit\PROGRESS.ps1 [-Pattern 'D*']
param([string]$Pattern = 'D*', [int]$Every = 10, [string]$Shorts = '', [string]$Mirror = '')
# -Shorts 'T01_x,W01_y' follows a render queue instead of a pattern; -Mirror <file> also writes the dashboard there
# (e.g. OneDrive renders\RENDER_PROGRESS.txt) every 30 s so it can be read on another device without Claude.
$script:buf = New-Object System.Collections.Generic.List[string]
function W($t, $c = 'Gray') { Write-Host $t -ForegroundColor $c; $script:buf.Add($t) }
if (-not $Mirror) { try { $cfg0 = Get-Content (Join-Path $PSScriptRoot 'config.json') -Raw | ConvertFrom-Json; if ($cfg0.copy_to) { $Mirror = Join-Path $cfg0.copy_to 'RENDER_PROGRESS.txt' } } catch {} }
$lastMirror = Get-Date '2000-01-01'
$kit = $PSScriptRoot
$csv = Join-Path $kit 'work\gpu_health.csv'
New-Item -ItemType Directory -Force (Split-Path $csv) | Out-Null
if (-not (Test-Path $csv)) { 'time,episode,step,core_c,fan_pct,power_w,util_pct,vram_mib,throttle' | Out-File $csv -Encoding utf8 }
Add-Type -Namespace Win32 -Name Power2 -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
[void][Win32.Power2]::SetThreadExecutionState([uint32]'0x80000001')     # second keep-awake guard (system, not screen)
$STEPS = 'faces', 'voice', 'timing', 'music', 'Blender frames', 'finish', 'mix', 'export'
$peakT = 0; $lastLog = Get-Date '2000-01-01'; $hot = 0
$secPerShotVoice = 70; $secPerFrame = 1.1; $secPostPerFrame = 0.28   # learned as the batch runs

function Bar($f, $w = 28) { $f = [math]::Max(0, [math]::Min(1, $f)); $n = [int][math]::Round($w * $f); ('#' * $n) + ('.' * ($w - $n)) }
function Fmt($s) { if ($s -lt 0) { return '--' }; $t = [timespan]::FromSeconds([math]::Round($s)); if ($t.TotalHours -ge 1) { '{0}h {1:00}m' -f [int][math]::Floor($t.TotalHours), $t.Minutes } else { '{0}m {1:00}s' -f $t.Minutes, $t.Seconds } }

function State($d) {
  # returns step index (0-8 = done), fraction of the current step, seconds left for this episode, label
  $st = Get-Content "$d\story.json" -Raw | ConvertFrom-Json
  $n = $st.shots.Count
  $w = "$d\work"
  $name = Split-Path $d -Leaf
  if (Test-Path "$kit\out\$name.mp4") { return @(8, 1, 0, 'done') }
  $vo = @(Get-ChildItem "$w\vo\*.wav" -ErrorAction SilentlyContinue).Count
  $estFrames = 62 * 24
  if (Test-Path "$w\timing.json") { $T = Get-Content "$w\timing.json" -Raw | ConvertFrom-Json; $estFrames = $T.total_frames }
  $frames = 0
  if (Test-Path "$w\frames") { $frames = @(Get-ChildItem "$w\frames" -Recurse -Filter *.png -ErrorAction SilentlyContinue).Count }
  $left = { param($fromStep) $s = 0
    if ($fromStep -le 1) { $s += [math]::Max(0, $n - $vo) * $secPerShotVoice + 40 }
    if ($fromStep -le 3) { $s += 90 }
    if ($fromStep -le 4) { $s += [math]::Max(0, $estFrames - $frames) * $secPerFrame }
    if ($fromStep -le 5) { $s += $estFrames * $secPostPerFrame }
    $s + 30 }
  if (Test-Path "$w\mix.wav") { return @(7, 0.5, 20, 'export') }
  if (Test-Path "$w\video.mp4") { $age = ((Get-Date) - (Get-Item "$w\video.mp4").LastWriteTime).TotalSeconds
    if ($frames -ge $estFrames -and $age -gt 20) { return @(6, 0.5, 30, 'mix') } }
  if ($frames -ge $estFrames -and $estFrames -gt 0) { return @(5, 0.5, (& $left 5), 'finish') }
  if ($frames -gt 0 -or (Test-Path "$w\music\bed.wav")) { return @(4, ($frames / [math]::Max(1, $estFrames)), (& $left 4), "frames $frames/$estFrames") }
  if (Test-Path "$w\timing.json") { return @(3, 0.3, (& $left 3), 'music') }
  if ($vo -ge $n) { return @(2, 0.5, (& $left 2), 'timing') }
  if ($vo -gt 0 -or (Test-Path "$w\vo")) { return @(1, ($vo / $n), (& $left 1), "line $vo/$n") }
  return @(0, 0, (& $left 0), 'waiting')
}

$t0 = Get-Date
$frameMark = @{}
while ($true) {
  $script:buf.Clear()
  if ($Shorts) { $eps = @($Shorts.Split(',') | ForEach-Object { Get-Item "$kit\shorts\$($_.Trim())" -ErrorAction SilentlyContinue }) }
  else { $eps = Get-ChildItem "$kit\shorts" -Directory -Filter $Pattern | Sort-Object Name }
  # GPU
  $g = (nvidia-smi --query-gpu=temperature.gpu,fan.speed,power.draw,power.limit,utilization.gpu,memory.used,clocks_throttle_reasons.hw_thermal_slowdown,clocks_throttle_reasons.sw_thermal_slowdown --format=csv,noheader,nounits) -split ',\s*'
  $temp = [int]$g[0]; $fan = $g[1]; $pw = [double]$g[2]; $pl = [double]$g[3]; $util = $g[4]; $vram = $g[5]
  $thr = ($g[6].Trim() -eq 'Active') -or ($g[7].Trim() -eq 'Active')
  if ($temp -gt $peakT) { $peakT = $temp }
  $hot = if ($temp -ge 80) { $hot + 1 } else { 0 }
  # renders run below-normal CPU priority so the desktop stays responsive (GPU speed is unaffected)
  Get-Process blender, python -ErrorAction SilentlyContinue | Where-Object { $_.PriorityClass -eq 'Normal' } | ForEach-Object { try { $_.PriorityClass = 'BelowNormal' } catch {} }
  $batch = [bool](Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" | Where-Object { $_.CommandLine -match 'RUN_BATCH\.ps1|QUEUE_AFTER_BATCH\.ps1' })

  $rows = @(); $total = 0; $cur = $null; $doneCount = 0
  foreach ($e in $eps) {
    $s = State $e.FullName
    if ($s[0] -eq 8) { $doneCount++ } elseif (-not $cur -and $s[0] -gt 0) { $cur = $e.Name }
    $rows += , @($e.Name, $s)
  }
  if (-not $cur) { $cur = ($rows | Where-Object { $_[1][0] -lt 8 } | Select-Object -First 1)[0] }
  foreach ($r in $rows) { if ($r[1][0] -lt 8) { $total += $r[1][2] } }
  # learn the real frame speed from the episode being rendered
  if ($cur) { $fd = "$kit\shorts\$cur\work\frames"
    if (Test-Path $fd) { $c = @(Get-ChildItem $fd -Recurse -Filter *.png).Count; $now = Get-Date
      if ($frameMark[$cur] -and $c -gt $frameMark[$cur][0] + 20) { $rate = ($now - $frameMark[$cur][1]).TotalSeconds / ($c - $frameMark[$cur][0]); if ($rate -gt 0.2 -and $rate -lt 20) { $secPerFrame = 0.7 * $secPerFrame + 0.3 * $rate }; $frameMark[$cur] = @($c, $now) }
      elseif (-not $frameMark[$cur]) { $frameMark[$cur] = @($c, $now) } } }

  Clear-Host
  W ('  RENDER PROGRESS  -  {1}          {0}' -f (Get-Date -Format 'ddd HH:mm:ss'), $(if ($Shorts) { 'render queue' } else { "batch $Pattern" })) Cyan
  W ('  {0}/{1} episodes done   overall [{2}]   about {3} left   ETA {4}' -f $doneCount, $eps.Count, (Bar ($doneCount / [math]::Max(1, $eps.Count)) 20), (Fmt $total), (Get-Date).AddSeconds($total).ToString('HH:mm')) White
  W ''
  foreach ($r in $rows) {
    $name, $s = $r
    if ($s[0] -eq 8) { $line = '  {0,-24} [{1}]  DONE' -f $name, ('#' * 28); W $line Green; continue }
    if ($name -ne $cur) { W ('  {0,-24} [{1}]  queued        ~{2}' -f $name, ('.' * 28), (Fmt $s[2])) DarkGray; continue }
    W ('  {0,-24} [{1}]  step {2}/8 {3}   ~{4} left' -f $name, (Bar (($s[0] + $s[1]) / 8)), ($s[0] + 1), $STEPS[$s[0]], (Fmt $s[2])) Yellow
    for ($k = 0; $k -lt 8; $k++) {
      $mark = if ($k -lt $s[0]) { '[x]' } elseif ($k -eq $s[0]) { '[>]' } else { '[ ]' }
      $extra = if ($k -eq $s[0]) { '  [' + (Bar $s[1] 20) + ']  ' + $s[3] } else { '' }
      W ('        {0} {1}. {2}{3}' -f $mark, ($k + 1), $STEPS[$k], $extra) $(if ($k -lt $s[0]) { 'DarkGreen' } elseif ($k -eq $s[0]) { 'White' } else { 'DarkGray' })
    }
  }
  W ''
  $tc = if ($temp -ge 80) { 'Red' } elseif ($temp -ge 72) { 'Yellow' } else { 'Green' }
  W ('  GPU  {0} C (peak {1})   power {2:N0}/{3:N0} W   load {4}%   fan {5}%   VRAM {6} MiB   throttling: {7}' -f $temp, $peakT, $pw, $pl, $util, $fan, $vram, $(if ($thr) { 'YES' } else { 'no' })) $tc
  if ($pl -gt 155) { W '  ! power cap is off (stock limit). Re-apply: gpu_limits.ps1 as administrator.' Red }
  if ($hot -ge 3) { W '  ! GPU at 80 C+ for 30 s: the render pauses itself at 78 C between shots; check airflow.' Red }
  W ('  Sleep blocked: yes (batch {0}, this window)   frame speed ~{1:N2} s/frame   log: work\gpu_health.csv' -f $(if ($batch) { 'running' } else { 'NOT running' }), $secPerFrame) DarkCyan
  if (-not $batch -and $doneCount -lt $eps.Count) { W '  ! the render queue is not running. Restart: QUEUE_AFTER_BATCH.ps1 (it resumes where it stopped).' Red }
  $fin = @($rows | Where-Object { $_[1][0] -eq 8 } | ForEach-Object { $_[0] })
  W ''
  W ('  Finished videos: {0}' -f $(if ($fin) { ($fin -join ', ') } else { 'none yet' })) Green
  if ($doneCount -eq $eps.Count) { W '  ALL DONE - every video is in this folder (OneDrive renders) and in C:\AI\shorts-kit\out' Green }
  if ($Mirror -and (((Get-Date) - $lastMirror).TotalSeconds -ge 30 -or $doneCount -eq $eps.Count)) {
    try { (@('(this PC rewrites this file every 30 s; OneDrive syncs it. Finished videos are in this folder.)', '') + $script:buf) | Set-Content $Mirror -Encoding utf8 } catch {}
    $lastMirror = Get-Date
  }
  if ($doneCount -eq $eps.Count) { break }
  if (((Get-Date) - $lastLog).TotalSeconds -ge 60) {
    $stepName = ($rows | Where-Object { $_[0] -eq $cur } | ForEach-Object { $STEPS[$_[1][0]] })
    ('{0},{1},{2},{3},{4},{5},{6},{7},{8}' -f (Get-Date -Format s), $cur, $stepName, $temp, $fan, $pw, $util, $vram, $thr) | Add-Content $csv
    $lastLog = Get-Date
  }
  Start-Sleep -Seconds $Every
}
