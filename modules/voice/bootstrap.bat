@echo off
call "%~dp0..\..\env-v2.bat"
set "VOICE_ROOT=%~dp0"
if "%VOICE_ROOT:~-1%"=="\" set "VOICE_ROOT=%VOICE_ROOT:~0,-1%"
echo === AI-Motion-Studio V2 - Voice runtime bootstrap ===
echo voice root: %VOICE_ROOT%

if not exist "%VOICE_ROOT%\models\piper\minhquang.onnx" goto :missing_model
if not exist "%VOICE_ROOT%\models\piper\ngochuyen.onnx" goto :missing_model

if not exist "%VOICE_ROOT%\.venv\Scripts\python.exe" (
  echo Creating V2-local voice virtual environment...
  python -m venv "%VOICE_ROOT%\.venv" || exit /b 1
)
"%VOICE_ROOT%\.venv\Scripts\python.exe" -m pip install --disable-pip-version-check --no-input -r "%VOICE_ROOT%\requirements.txt" || exit /b 1
"%VOICE_ROOT%\.venv\Scripts\python.exe" -c "import fastapi,uvicorn,pydub,onnxruntime,numpy,piper,aiohttp,aiofiles; print('voice dependencies: OK')" || exit /b 1
python "%VOICE_ROOT%\..\..\tools\m5_voice_service.py" health
exit /b 0

:missing_model
echo Missing copied voice model in %VOICE_ROOT%\models\piper
exit /b 1
