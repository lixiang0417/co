@echo off
cd /d %~dp0\..\ai-service
if not exist .venv (
  py -m venv .venv
)
call .venv\Scripts\activate
pip install -r requirements.txt
if not exist .env copy .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
