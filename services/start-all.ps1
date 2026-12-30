# start-all.ps1
# ─────────────────────────────────────────────────────────────────────────────
# Starts all 5 microservices in separate PowerShell windows.
# Run from the `services/` directory:
#   cd services
#   .\start-all.ps1
#
# Prerequisites (install once in each service's venv):
#   pip install -r auth-service/requirements.txt
#   pip install -r chat-service/requirements.txt
#   pip install -r payment-service/requirements.txt
#   pip install -r research-service/requirements.txt
#   pip install -r gateway/requirements.txt
# ─────────────────────────────────────────────────────────────────────────────

$ROOT = Split-Path -Parent $MyInvocation.MyCommand.Path

function Start-Service {
    param(
        [string]$Name,
        [string]$Dir,
        [int]$Port
    )
    $wd = Join-Path $ROOT $Dir
    Write-Host "Starting $Name on port $Port ..." -ForegroundColor Cyan
    Start-Process powershell -ArgumentList `
        "-NoExit", `
        "-Command", `
        "cd '$wd'; `$env:DJANGO_SETTINGS_MODULE='core.settings'; python manage.py runserver 0.0.0.0:$Port" `
        -WindowStyle Normal
}

Start-Service -Name "Auth Service"     -Dir "auth-service"     -Port 8001
Start-Service -Name "Chat Service"     -Dir "chat-service"     -Port 8002
Start-Service -Name "Payment Service"  -Dir "payment-service"  -Port 8003
Start-Service -Name "Research Service" -Dir "research-service" -Port 8004
Start-Service -Name "API Gateway"      -Dir "gateway"          -Port 8000

Write-Host ""
Write-Host "All 5 services started." -ForegroundColor Green
Write-Host "  Gateway  (frontend entry point): http://localhost:8000" -ForegroundColor Yellow
Write-Host "  Auth:                            http://localhost:8001" -ForegroundColor DarkGray
Write-Host "  Chat:                            http://localhost:8002" -ForegroundColor DarkGray
Write-Host "  Payment:                         http://localhost:8003" -ForegroundColor DarkGray
Write-Host "  Research:                        http://localhost:8004" -ForegroundColor DarkGray
