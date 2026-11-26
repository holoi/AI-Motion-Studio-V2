@echo off
rem Shared environment for the AI-Motion-Studio V2 Windows launchers.
rem Keeps temp files, Python encoding, Chrome discovery and Git tools local.
set "V2_ROOT=%~dp0"
if "%V2_ROOT:~-1%"=="\" set "V2_ROOT=%V2_ROOT:~0,-1%"

set "TMPDIR=%V2_ROOT%\tmp"
set "TEMP=%V2_ROOT%\tmp"
set "TMP=%V2_ROOT%\tmp"
if not exist "%TMPDIR%" mkdir "%TMPDIR%" >nul 2>&1

set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"

if not defined CHROME set "CHROME=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if not exist "%CHROME%" if exist "%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe" set "CHROME=%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"

set "PATH=%V2_ROOT%\bin;%V2_ROOT%\.venv\Scripts;%ProgramFiles%\Git\bin;%ProgramFiles%\Git\usr\bin;%PATH%"
exit /b 0
