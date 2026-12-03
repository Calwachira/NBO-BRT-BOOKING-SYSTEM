#!/usr/bin/env bash
cd "$(dirname "$0")/.."
.venv/bin/pip install -q -r backend/requirements/dev.txt
cd backend && ../.venv/bin/python -m pytest -q
