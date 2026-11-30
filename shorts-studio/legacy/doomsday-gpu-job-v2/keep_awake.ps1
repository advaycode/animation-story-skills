# Keeps this PC from sleeping while the Doomsday render runs, then lets go by itself.
# It asks Windows for "system required" (the screen may still turn off; the computer will not sleep).
# Run:  powershell -NoProfile -ExecutionPolicy Bypass -File .\keep_awake.ps1      Stop: Ctrl-C or close the window.
Add-Type -Namespace Win32 -Name Power -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);
'@
$ES_CONTINUOUS = [uint32]'0x80000000'
$ES_SYSTEM_REQUIRED = [uint32]'0x00000001'
[void][Win32.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED)
Write-Host ('{0}  Keeping the PC awake while the render runs. Close this window to stop.' -f (Get-Date -Format HH:mm))
$seen = $false
try {
  while ($true) {
    $running = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'supervisor\.py|queue_after\.ps1' }
    if ($running) { $seen = $true }
    elseif ($seen) { Write-Host ('{0}  The render has finished; the PC may sleep again.' -f (Get-Date -Format HH:mm)); break }
    [void][Win32.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED)
    Start-Sleep -Seconds 60
  }
} finally {
  [void][Win32.Power]::SetThreadExecutionState($ES_CONTINUOUS)
}
