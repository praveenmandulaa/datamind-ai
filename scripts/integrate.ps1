param([string]$Target = 'E:\Projects\datamind-ai')
$ErrorActionPreference = 'Stop'
$Source = Split-Path -Parent $PSScriptRoot
if (!(Test-Path "$Target\backend\app\main.py")) { throw 'Existing project not found' }
$Backup = "$Target-backup-$(Get-Date -Format yyyyMMdd-HHmmss)"
robocopy $Target $Backup /E /XJ /XD .venv node_modules .git /NFL /NDL /NJH /NJS /NP
if ($LASTEXITCODE -ge 8) { throw 'Backup failed' }
$Files = Get-Content "$Source\integration-files.txt"
foreach ($File in $Files) {
  $Dest = Join-Path $Target $File
  New-Item -ItemType Directory -Force (Split-Path -Parent $Dest) | Out-Null
  Copy-Item (Join-Path $Source $File) $Dest -Force
}
Set-Location "$Target\backend"
& .\.venv\Scripts\python.exe -m pip install -r requirements-advanced.txt
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
& .\.venv\Scripts\python.exe -m pytest tests/test_intelligence_engine.py -q
if ($LASTEXITCODE -ne 0) { throw 'Engine tests failed' }
Set-Location "$Target\frontend"
npm run build
if ($LASTEXITCODE -ne 0) { throw 'Frontend build failed' }
Write-Host "Integration checks passed. Backup: $Backup"
