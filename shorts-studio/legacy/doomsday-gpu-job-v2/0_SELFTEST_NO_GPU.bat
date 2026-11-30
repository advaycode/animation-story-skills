@echo off
setlocal
cd /d "%~dp0"
rem Checks the job itself without a graphics card: every film, every graph, then A01 end to end against a stand-in for ComfyUI.
set "PY=python"
if exist job\local.bat call job\local.bat
"%PY%" job\run_job.py selftest
echo.
pause
