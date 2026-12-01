# Renders a whole series queue on this PC, one Short after another, with one overall progress line per episode.
#   powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\shorts-kit\RUN_BATCH.ps1 [-Pattern 'D*'] [-KeepV2Stopped]
# Stops the Doomsday v2 job first (it is replaced by this queue). Every step of every episode skips finished work,
# so after a power cut just run the same command again.
param([string]$Pattern = 'D*', [int]$Samples = 48)
$ErrorActionPreference = 'Continue'
$kit = $PSScriptRoot
$t0 = Get-Date
# keep the PC awake (not the screen) for as long as this window runs
Add-Type -Namespace Win32 -Name Power -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
[void][Win32.Power]::SetThreadExecutionState([uint32]'0x80000001')
function Say($m, $c = 'Cyan') { Write-Host ('{0}  {1}' -f (Get-Date -Format HH:mm), $m) -ForegroundColor $c }

$flag = "$kit\work\batch_active.txt"   # while this exists, logging on to Windows resumes the batch (RESUME_ON_BOOT.ps1)
New-Item -ItemType Directory -Force "$kit\work" | Out-Null
$Pattern | Out-File $flag -Encoding ascii
Say 'stopping the old Doomsday v2 render (replaced by this series)'
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'supervisor\.py|run_job\.py|ComfyUI\\main\.py|main\.py.*--port 8188' } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Seconds 5

$eps = Get-ChildItem "$kit\shorts" -Directory -Filter $Pattern | Sort-Object Name
$i = 0
$results = @()
foreach ($e in $eps) {
  $i++
  Say ("===== EPISODE {0}/{1}: {2} =====" -f $i, $eps.Count, $e.Name) 'Yellow'
  if (Test-Path "$kit\out\$($e.Name).mp4") { Say "already rendered, skipping"; $results += "$($e.Name)  done earlier"; continue }
  & powershell -NoProfile -ExecutionPolicy Bypass -File "$kit\RUN_SHORT.ps1" -Short $e.Name -NoPause -NoResume -Samples $Samples
  if (Test-Path "$kit\out\$($e.Name).mp4") {
    $dur = [double](ffprobe -v error -show_entries format=duration -of csv=p=0 "$kit\out\$($e.Name).mp4")
    $results += ("{0}  OK  {1:N1} s" -f $e.Name, $dur)
    Say ("episode done: {0:N1} s" -f $dur) 'Green'
  } else {
    $results += "$($e.Name)  FAILED (re-run this script to retry; finished steps are kept)"
    Say "episode FAILED, moving on to the next one" 'Red'
  }
}
Remove-Item $flag -ErrorAction SilentlyContinue
Say ("BATCH DONE in {0:N0} min" -f ((Get-Date) - $t0).TotalMinutes) 'Green'
$results | ForEach-Object { Write-Host "   $_" }
Invoke-Item "$kit\out"
