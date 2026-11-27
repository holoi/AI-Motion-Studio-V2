@echo off
call "%~dp0env-v2.bat"
cd /d "%V2_ROOT%"
set "PORT=%~1"
if "%PORT%"=="" set "PORT=8300"
if not exist "%V2_ROOT%\run" mkdir "%V2_ROOT%\run"

echo [1/5] Kiem tra moi truong V2 va voice...
python "%V2_ROOT%\tools\m5_preflight.py" > "%V2_ROOT%\run\preflight.json"
if errorlevel 1 (
  echo Preflight that bai. Xem %V2_ROOT%\run\preflight.json
  exit /b 1
)

powershell -NoProfile -Command "$c=(Get-NetTCPConnection -LocalPort %PORT% -State Listen -ErrorAction SilentlyContinue | Measure-Object).Count; if($c -gt 0){ Write-Output 'PORT_IN_USE'; exit 1 } else { exit 0 }" >nul
if errorlevel 1 (
  echo Port %PORT% is already in use. Stop it with stop-studio.bat or choose another port.
  exit /b 1
)

echo [2/5] Khoi dong voice service noi bo...
python "%V2_ROOT%\tools\m5_voice_service.py" start
if errorlevel 1 (
  echo Voice service did not become ready. Xem %V2_ROOT%\run\voice.log
  exit /b 1
)

echo [3/5] Khoi dong V2 Studio...
for /f %%p in ('powershell -NoProfile -ExecutionPolicy Bypass -File "%V2_ROOT%\bin\start-studio.ps1" -Port %PORT% -Root "%V2_ROOT%"') do set "STUDIO_PID=%%p"
if not defined STUDIO_PID (
  python "%V2_ROOT%\tools\m5_voice_service.py" stop >nul 2>&1
  echo Could not start the Studio server.
  exit /b 1
)

echo [4/5] Kiem tra health cua giao dien V2...
powershell -NoProfile -Command "for($i=0;$i -lt 40;$i++){ try { $r=Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:%PORT%/v2/' -TimeoutSec 1; if($r.StatusCode -eq 200){ exit 0 } } catch { Start-Sleep -Milliseconds 250 } }; exit 1"
if errorlevel 1 (
  taskkill /PID %STUDIO_PID% /T /F >nul 2>&1
  python "%V2_ROOT%\tools\m5_voice_service.py" stop >nul 2>&1
  echo Studio did not become ready. See %V2_ROOT%\run\studio.log
  exit /b 1
)

echo [5/5] San sang.
echo Studio PID %STUDIO_PID%
echo Home:    http://127.0.0.1:%PORT%/v2/
echo Studio:  http://127.0.0.1:%PORT%/studio/
echo Gallery: http://127.0.0.1:%PORT%/tools/gallery.html
powershell -NoProfile -Command "Start-Process 'http://127.0.0.1:%PORT%/v2/'" >nul 2>&1
exit /b 0
