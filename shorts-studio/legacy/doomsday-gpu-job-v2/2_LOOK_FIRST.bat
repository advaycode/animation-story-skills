@echo off
setlocal
cd /d "%~dp0"
if not exist job\local.bat echo Run 1_SETUP_ONCE.bat first.
if not exist job\local.bat pause
if not exist job\local.bat exit /b 1
call job\local.bat
rem The voice, then every start frame (a little GPU), then the whole film with the start frames held still.
rem Default episode A01. Another:  2_LOOK_FIRST.bat --ep A02
rem Look at out\A01\storyboard_sheet.jpg and out\A01\A01_doom-calling.mp4 before the long render.
"%PY%" job\run_job.py look --profile %DD_MODEL% %*
echo.
pause
