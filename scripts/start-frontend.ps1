$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot

Set-Location "$Root\frontend"

if (-not (Test-Path "node_modules\.bin\vite.cmd")) {
    Write-Host "Dependencies missing. Run npm ci first." -ForegroundColor Red
    exit 1
}

Write-Host "Starting DataMind AI Frontend..." -ForegroundColor Green

npm run dev
