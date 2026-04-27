@echo off
cd /d %~dp0\..\ai-service
if not exist .venv (
  py -m venv .venv
)
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if not exist .env (
  if exist .env.example copy .env.example .env
)
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
