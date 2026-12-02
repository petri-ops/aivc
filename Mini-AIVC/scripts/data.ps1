$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

& ".\.venv\Scripts\python.exe" scripts/download_data.py --dataset synthetic --verify
& ".\.venv\Scripts\python.exe" scripts/download_data.py --dataset datlinger2021 --prepare
Write-Host "[ok] synthetic + mini real data ready"
