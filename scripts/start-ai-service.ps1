$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$serviceDir = Join-Path $root 'ai-service'
Set-Location $serviceDir

if (-not (Test-Path -LiteralPath '.venv')) {
  py -m venv .venv
}

$python = Join-Path $serviceDir '.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt

if (-not (Test-Path -LiteralPath '.env') -and (Test-Path -LiteralPath '.env.example')) {
  Copy-Item -LiteralPath '.env.example' -Destination '.env'
}

& $python -m uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
