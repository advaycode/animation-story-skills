@echo off
setlocal
cd /d "%~dp0"
rem Finds ComfyUI and the WAN 2.2 models (the habits job's, if this machine ran it) and sets up the Kokoro voice.
rem Asks before any download. On an 8 GB card add  -Model 5b
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0setup.ps1" %*
echo.
pause
