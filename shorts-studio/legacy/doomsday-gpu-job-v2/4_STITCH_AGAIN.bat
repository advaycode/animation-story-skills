@echo off
setlocal
cd /d "%~dp0"
if not exist job\local.bat echo Run 1_SETUP_ONCE.bat first.
if not exist job\local.bat pause
if not exist job\local.bat exit /b 1
call job\local.bat
rem Stitch again from whatever exists (after changing work\A01\picks.json, or adding a start frame to job\stills_override), then pack.
rem The cut times are job\films\A01.json. Do not edit it to fix a picture: make another take instead.
"%PY%" job\run_job.py stitch %*
"%PY%" job\run_job.py pack %*
echo.
pause
