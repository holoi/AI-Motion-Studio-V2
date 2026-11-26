@echo off
call "%~dp0env-v2.bat"
cd /d "%V2_ROOT%"
set "PORT=%~1"
if "%PORT%"=="" set "PORT=8300"
if not exist "%V2_ROOT%\run" mkdir "%V2_ROOT%\run"

powershell -NoProfile -Command "$c=(Get-NetTCPConnection -LocalPort %PORT% -State Listen -ErrorAction SilentlyContinue | Measure-Object).Count; if($c -gt 0){ Write-Output 'PORT_IN_USE'; exit 1 } else { exit 0 }" >nul
if errorlevel 1 (
  echo Port %PORT% is already in use. Stop it with stop-studio.bat or choose another port.
  exit /b 1
)

for /f %%p in ('powershell -NoProfile -ExecutionPolicy Bypass -File "%V2_ROOT%\bin\start-studio.ps1" -Port %PORT% -Root "%V2_ROOT%"') do set "STUDIO_PID=%%p"
if not defined STUDIO_PID (
  echo Could not start the Studio server.
  exit /b 1
)

powershell -NoProfile -Command "for($i=0;$i -lt 40;$i++){ try { $r=Invoke-WebRequest -UseBasicParsing -Uri 'http://127.0.0.1:%PORT%/v2/' -TimeoutSec 1; if($r.StatusCode -eq 200){ exit 0 } } catch { Start-Sleep -Milliseconds 250 } }; exit 1"
if errorlevel 1 (
  echo Studio did not become ready. See %V2_ROOT%\run\studio.log
  exit /b 1
)

echo Studio PID %STUDIO_PID%
echo Home:    http://127.0.0.1:%PORT%/v2/
echo Studio:  http://127.0.0.1:%PORT%/studio/
echo Gallery: http://127.0.0.1:%PORT%/tools/gallery.html
powershell -NoProfile -Command "Start-Process 'http://127.0.0.1:%PORT%/v2/'" >nul 2>&1
exit /b 0
