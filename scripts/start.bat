@echo off
rem One-step launcher for Windows: sets up (first time only), starts the server, opens the browser.
setlocal
cd /d "%~dp0.."
where python >nul 2>&1 || (echo Python 3.10 or newer is required: https://www.python.org/downloads/  ^(tick "Add Python to PATH"^) & pause & exit /b 1)
python --version
if not exist ".venv\Scripts\python.exe" (
  echo Creating the virtual environment...
  python -m venv .venv || (echo Could not create .venv. Close programs using it, delete the .venv folder, then run this again. & pause & exit /b 1)
)
echo Checking packages ^(the first time takes a few minutes^)...
".venv\Scripts\python.exe" -m pip install -q -r backend\requirements.txt || (echo Package install failed. Copy the error above and ask for help. & pause & exit /b 1)
if not exist ".env" copy ".env.example" ".env" >nul
echo.
echo ================================================================
echo   Nairobi BRT is starting at  http://127.0.0.1:8000
echo   Your browser opens by itself. Keep this window open.
echo   Press Ctrl+C to stop.
echo ================================================================
start "" /b powershell -NoProfile -WindowStyle Hidden -Command "for($i=0;$i -lt 90;$i++){try{Invoke-WebRequest 'http://127.0.0.1:8000/api/routes' -UseBasicParsing -TimeoutSec 1 | Out-Null; Start-Process 'http://127.0.0.1:8000'; break}catch{Start-Sleep 1}}"
cd backend
"..\.venv\Scripts\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
pause
