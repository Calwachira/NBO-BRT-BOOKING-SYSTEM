#!/usr/bin/env bash
# One-step launcher for macOS / Linux: sets up (first time only), starts the server, opens the browser.
set -e
cd "$(dirname "$0")/.."
PY=$(command -v python3 || command -v python) || { echo "Python 3.10+ is required: https://www.python.org/downloads/"; exit 1; }
[ -x .venv/bin/python ] || { echo "Creating the virtual environment..."; $PY -m venv .venv; }
echo "Checking packages (the first time takes a few minutes)..."
.venv/bin/python -m pip install -q -r backend/requirements.txt
[ -f .env ] || cp .env.example .env
URL="http://127.0.0.1:${PORT:-8000}"
echo; echo "Nairobi BRT is starting at $URL (Ctrl+C to stop)"
( for i in $(seq 1 90); do curl -fs "$URL/api/routes" >/dev/null 2>&1 && { (open "$URL" || xdg-open "$URL") >/dev/null 2>&1 || true; break; }; sleep 1; done ) &
cd backend && exec ../.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port "${PORT:-8000}" --reload
