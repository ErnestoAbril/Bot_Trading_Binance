# BOT TRADING - INICIADOR UNICO
Write-Host "Iniciando Bot Trading v1.0.6..." -ForegroundColor Green

# Verificar archivos
if (!(Test-Path "backend\main.py")) {
    Write-Host "Error: Archivos no encontrados" -ForegroundColor Red
    pause
    exit
}

# Función para verificar puerto
function Test-Port {
    param([int]$Port)
    try {
        $tcpClient = New-Object System.Net.Sockets.TcpClient
        $tcpClient.Connect("localhost", $Port)
        $tcpClient.Close()
        return $true
    } catch {
        return $false
    }
}

Write-Host "Iniciando Backend..." -ForegroundColor Yellow

# Iniciar backend si no está corriendo
if (!(Test-Port 8000)) {
    Start-Process -FilePath "powershell" -ArgumentList "-Command", "cd '$PWD'; python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000" -WindowStyle Minimized
    Start-Sleep 3
}

Write-Host "Iniciando Frontend..." -ForegroundColor Yellow

# Iniciar frontend si no está corriendo
if (!(Test-Port 3000)) {
    Start-Process -FilePath "powershell" -ArgumentList "-Command", "cd '$PWD\frontend'; npm start" -WindowStyle Normal
    Start-Sleep 5
}

# Abrir navegador
Start-Process "http://localhost:3000"

Write-Host "Bot iniciado correctamente!" -ForegroundColor Green
Write-Host "Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "Backend:  http://localhost:8000" -ForegroundColor Cyan

pause
