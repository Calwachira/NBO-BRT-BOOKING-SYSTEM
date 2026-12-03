@echo off
cd /d "%~dp0.."
.venv\Scripts\pip install -q -r backend\requirements\dev.txt
cd backend && ..\.venv\Scripts\python -m pytest -q
