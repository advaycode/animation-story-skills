# Restarts the render at a clip boundary so a newly added Short (here V10) joins the queue, losing no finished work.
# Waits for the running Short's next clip to finish, stops the supervisor, its run_job and ComfyUI (so nothing
# half-queued is left), then starts the supervisor again in this window. It reads the film list fresh, skips
# everything already made, and goes on in release order (V09, V10, V02 ... V07).
# The -Sup path keeps "supervisor.py" in this script's own command line, so keep_awake.ps1 and gpu_health.ps1
# never see a gap while it restarts.
# Run:  powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\doomsday-gpu-job-v2\restart_at_clip.ps1 -Ep V09 -Sup C:\AI\doomsday-gpu-job-v2\job\supervisor.py
param([string]$Ep = 'V09', [string]$Sup = 'C:\AI\doomsday-gpu-job-v2\job\supervisor.py')
$py = '<CONTENT_DIR>\.venv\Scripts\python.exe'
$log = "C:\AI\doomsday-gpu-job-v2\work\$Ep\job.log"
$pat = "^\S+\s+$Ep" + '_S\d+ take \d+\s+\d+ frames in'
function Get-Done { @(Select-String -Path $log -Pattern $pat).Count }
$n0 = Get-Done
Write-Host ('{0}  Waiting for the current {1} clip to finish ({2} done so far), then restarting the render.' -f (Get-Date -Format HH:mm:ss), $Ep, $n0)
while ((Get-Done) -le $n0) { Start-Sleep -Seconds 2 }
Write-Host ('{0}  Clip finished. Stopping the supervisor, run_job and ComfyUI.' -f (Get-Date -Format HH:mm:ss))
$me = $PID
Get-CimInstance Win32_Process | Where-Object { $_.ProcessId -ne $me -and $_.CommandLine -match 'job\\supervisor\.py --parallel-stitch|job\\run_job\.py|ComfyUI\\main\.py' } |
  ForEach-Object { try { Stop-Process -Id $_.ProcessId -Force -ErrorAction Stop } catch {} }
Start-Sleep -Seconds 3
Write-Host ('{0}  Starting the render again.' -f (Get-Date -Format HH:mm:ss))
& $py -X utf8 $Sup --parallel-stitch
Write-Host ('{0}  Render finished.' -f (Get-Date -Format HH:mm:ss))
