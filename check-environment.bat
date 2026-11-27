@echo off
call "%~dp0env-v2.bat"
cd /d "%V2_ROOT%"
echo === AI-MOTION-STUDIO V2 environment ===
echo root: %V2_ROOT%
echo temp: %TMPDIR%

where python >nul 2>&1 && python --version || echo python: MISSING
where sh >nul 2>&1 && (sh --version | findstr /b "GNU bash") || echo sh: MISSING
where git >nul 2>&1 && git --version || echo git: MISSING
where node >nul 2>&1 && node --version || echo node: MISSING
where npm.cmd >nul 2>&1 && call npm.cmd --version || echo npm: MISSING
where ffmpeg >nul 2>&1 && (ffmpeg -version | findstr /b "ffmpeg version") || echo ffmpeg: MISSING
where curl >nul 2>&1 && (curl --version | findstr /b "curl") || echo curl: MISSING

if defined CHROME if exist "%CHROME%" (echo chrome: %CHROME%) else echo chrome: MISSING
python -c "import sys,PIL; print('venv python:', sys.executable); print('Pillow:', PIL.__version__)" 2>nul || echo Pillow: MISSING
echo === Voice module, models and offline render preflight ===
python "%V2_ROOT%\tools\m5_preflight.py" --full
exit /b %ERRORLEVEL%
