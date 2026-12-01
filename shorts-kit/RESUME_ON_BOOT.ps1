# Runs at Windows logon (Startup folder). If a batch or a render queue was cut off by a power loss, reopen it.
$kit = $PSScriptRoot
$procs = Get-CimInstance Win32_Process -Filter "Name='powershell.exe'"
$flag = "$kit\work\batch_active.txt"
if ((Test-Path $flag) -and -not ($procs | Where-Object { $_.CommandLine -match 'RUN_BATCH\.ps1' })) {
  $pat = (Get-Content $flag -Raw).Trim()
  Start-Sleep -Seconds 30   # let the desktop and GPU driver settle
  Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -NoExit -File `"$kit\RUN_BATCH.ps1`" -Pattern '$pat'" -WindowStyle Normal
  Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -NoExit -File `"$kit\PROGRESS.ps1`" -Pattern '$pat'" -WindowStyle Normal
}
$qflags = @(Get-ChildItem "$kit\work\queue_active*.txt" -ErrorAction SilentlyContinue | Sort-Object LastWriteTime)
if ($qflags -and -not ($procs | Where-Object { $_.CommandLine -match 'QUEUE_AFTER_BATCH\.ps1' })) {
  $list = (($qflags | ForEach-Object { (Get-Content $_.FullName -Raw).Trim() }) -join ',')   # all unfinished queues, in order
  $qflags | Remove-Item -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 30
  Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -NoExit -File `"$kit\QUEUE_AFTER_BATCH.ps1`" -Shorts $list" -WindowStyle Normal
  Start-Process powershell -ArgumentList "-NoProfile -ExecutionPolicy Bypass -NoExit -File `"$kit\PROGRESS.ps1`" -Shorts $list" -WindowStyle Normal
}
