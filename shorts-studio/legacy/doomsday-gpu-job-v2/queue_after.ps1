# Waits for the running supervisor (V01-V07) to finish, then renders the extra Shorts V08 and V09 the same way.
# Run:  powershell -NoProfile -ExecutionPolicy Bypass -File C:\AI\doomsday-gpu-job-v2\queue_after.ps1
param([string]$Eps = 'V08,V09')
$py = '<CONTENT_DIR>\.venv\Scripts\python.exe'
$sup = 'C:\AI\doomsday-gpu-job-v2\job\supervisor.py'
function Test-Running { [bool](Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match 'supervisor\.py' }) }
Write-Host ('{0}  Waiting for the current render (V01-V07) to finish, then {1}.' -f (Get-Date -Format HH:mm), $Eps)
while (Test-Running) { Start-Sleep -Seconds 30 }
Write-Host ('{0}  Current render finished. Starting {1}.' -f (Get-Date -Format HH:mm), $Eps)
& $py -X utf8 $sup --eps $Eps --parallel-stitch
Write-Host ('{0}  Queue done.' -f (Get-Date -Format HH:mm))
