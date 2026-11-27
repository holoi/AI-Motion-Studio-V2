@echo off
call "%~dp0env-v2.bat"
cd /d "%V2_ROOT%"

echo Dung voice service do V2 tao...
python "%V2_ROOT%\tools\m5_voice_service.py" stop

set "PID="
if exist "%V2_ROOT%\run\studio.pid" set /p PID=<"%V2_ROOT%\run\studio.pid"
if defined PID (
  taskkill /PID %PID% /T /F >nul 2>&1
  del "%V2_ROOT%\run\studio.pid" >nul 2>&1
  echo Stopped Studio PID %PID%.
) else (
  echo No studio.pid found. Nothing to stop.
)
exit /b 0
