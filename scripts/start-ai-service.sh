#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/../ai-service"
python -m venv .venv || true
.venv/bin/python -m pip install -r requirements.txt
if [ ! -f .env ] && [ -f .env.example ]; then
  cp .env.example .env
fi
.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
