@echo off
rem One-time setup for Windows
cd /d "%~dp0.."
python --version >nul 2>&1 || (echo Python 3.10+ is required: https://www.python.org/downloads/ & exit /b 1)
python -m venv .venv || exit /b 1
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\pip install -r backend\requirements.txt || exit /b 1
if not exist .env copy .env.example .env
echo Setup complete. Start the app with: scripts\run.bat
