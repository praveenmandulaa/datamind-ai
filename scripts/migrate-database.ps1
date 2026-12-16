$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot

Set-Location "$Root\backend"

$Python = ".\.venv\Scripts\python.exe"

Write-Host "Applying database migrations..." -ForegroundColor Cyan

& $Python -m alembic upgrade head

if ($LASTEXITCODE -ne 0) {
    throw "Database migration failed."
}

Write-Host "Seeding default roles..." -ForegroundColor Cyan

& $Python -m app.core.seed

if ($LASTEXITCODE -ne 0) {
    throw "Database seeding failed."
}

Write-Host "Database setup completed." -ForegroundColor Green
