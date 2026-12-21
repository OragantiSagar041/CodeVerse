param([ValidateRange(1,65535)][int]$Port = 8000)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $python)) {
    python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Python 3.12 is required.' }
    & $python -m pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) { throw 'Could not install the Python dependencies.' }
}
if (-not (Test-Path -LiteralPath 'dist\index.html')) {
    npm.cmd ci
    if ($LASTEXITCODE -ne 0) { throw 'Could not install the frontend dependencies.' }
    npm.cmd run build
    if ($LASTEXITCODE -ne 0) { throw 'The frontend build failed.' }
}
Write-Host "CodeVerse is starting at http://127.0.0.1:$Port"
& $python -m uvicorn backend.api:api --host 127.0.0.1 --port $Port
exit $LASTEXITCODE

