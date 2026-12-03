#!/usr/bin/env bash
# One-time setup for macOS / Linux. Run from anywhere.
set -e
cd "$(dirname "$0")/.."
PY=$(command -v python3 || command -v python) || { echo "Python 3.10+ is required: https://www.python.org/downloads/"; exit 1; }
$PY -c 'import sys; sys.exit(sys.version_info < (3,10))' || { echo "Python 3.10 or newer is required."; exit 1; }
$PY -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/pip install -r backend/requirements.txt
[ -f .env ] || cp .env.example .env
echo "Setup complete. Start the app with: scripts/run.sh"
