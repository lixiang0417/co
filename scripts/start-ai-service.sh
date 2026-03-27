#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/../ai-service"
python -m venv .venv || true
source .venv/bin/activate
pip install -r requirements.txt
[ -f .env ] || cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
