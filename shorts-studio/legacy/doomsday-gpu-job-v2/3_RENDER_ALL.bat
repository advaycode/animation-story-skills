@echo off
setlocal
cd /d "%~dp0"
if not exist job\local.bat echo Run 1_SETUP_ONCE.bat first.
if not exist job\local.bat pause
if not exist job\local.bat exit /b 1
call job\local.bat
rem Everything for one episode: preflight, voice, start frames, clips, the stitch, and RESULT_doomsday_A01.zip.
rem Default A01.  Another:  3_RENDER_ALL.bat --ep A02     Every Style A episode:  3_RENDER_ALL.bat --ep all
rem Add  --takes 2  for a second take of every clip. Safe to close and run again: finished pictures are kept and skipped.
"%PY%" job\run_job.py all --profile %DD_MODEL% %*
echo.
pause
