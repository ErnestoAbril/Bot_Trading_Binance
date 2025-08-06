# ============================================
# INICIAR BOT TRADING - ARCHIVO ÚNICO
# ============================================

Write-Host "🚀 INICIANDO BOT TRADING v1.0.6" -ForegroundColor Green
Write-Host "=" * 40 -ForegroundColor Green

$ErrorActionPreference = "Continue"

# Verificar directorio
if (!(Test-Path "backend\main.py") -or !(Test-Path "frontend\package.json")) {
    Write-Host "❌ Error: Archivos del bot no encontrados" -ForegroundColor Red
    Write-Host "Ejecuta desde: c:\Users\abril\OneDrive\Desktop\Bot_Binance_6" -ForegroundColor Yellow
    pause
    exit
}

# Función para verificar si un puerto está ocupado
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

Write-Host "`n🔧 PASO 1: Preparando entorno..." -ForegroundColor Yellow

# Activar entorno virtual si existe
if (Test-Path "venv\Scripts\activate.ps1") {
    Write-Host "✅ Activando entorno virtual..." -ForegroundColor Green
    & "venv\Scripts\activate.ps1"
} else {
    Write-Host "⚠️  Entorno virtual no encontrado, usando Python global" -ForegroundColor Yellow
}

Write-Host "`n🚀 PASO 2: Iniciando Backend..." -ForegroundColor Yellow

# Verificar si backend ya está corriendo
if (Test-Port 8000) {
    Write-Host "✅ Backend ya está corriendo en puerto 8000" -ForegroundColor Green
} else {
    Write-Host "🔄 Iniciando backend en puerto 8000..." -ForegroundColor Cyan
    Start-Process -FilePath "powershell" -ArgumentList "-Command", "cd '$PWD\backend'; python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000" -WindowStyle Minimized
    Start-Sleep 3
    
    if (Test-Port 8000) {
        Write-Host "✅ Backend iniciado correctamente" -ForegroundColor Green
    } else {
        Write-Host "❌ Error iniciando backend" -ForegroundColor Red
    }
}

Write-Host "`n🎨 PASO 3: Iniciando Frontend..." -ForegroundColor Yellow

# Verificar si frontend ya está corriendo
if (Test-Port 3000) {
    Write-Host "✅ Frontend ya está corriendo en puerto 3000" -ForegroundColor Green
} else {
    Write-Host "🔄 Iniciando frontend en puerto 3000..." -ForegroundColor Cyan
    Start-Process -FilePath "powershell" -ArgumentList "-Command", "cd '$PWD\frontend'; npm start" -WindowStyle Normal
    Start-Sleep 5
    
    if (Test-Port 3000) {
        Write-Host "✅ Frontend iniciado correctamente" -ForegroundColor Green
    } else {
        Write-Host "❌ Error iniciando frontend" -ForegroundColor Red
    }
}

Write-Host "`n🌐 PASO 4: Abriendo navegador..." -ForegroundColor Yellow
Start-Sleep 2
Start-Process "http://localhost:3000"

Write-Host "`n✅ BOT TRADING INICIADO" -ForegroundColor Green
Write-Host "=" * 40 -ForegroundColor Green
Write-Host "🌐 Frontend: http://localhost:3000" -ForegroundColor Cyan
Write-Host "🔧 Backend:  http://localhost:8000" -ForegroundColor Cyan
Write-Host "📊 API Docs: http://localhost:8000/docs" -ForegroundColor Cyan

Write-Host "`n📋 COMANDOS ÚTILES:" -ForegroundColor Yellow
Write-Host "• Para ver logs: Get-Process *python*" -ForegroundColor White
Write-Host "• Para parar: Stop-Process -Name python -Force" -ForegroundColor White
Write-Host "• Para reinicar: Ejecuta este script otra vez" -ForegroundColor White

Write-Host "`n🔄 El gráfico debería actualizarse cada 5 segundos" -ForegroundColor Green
Write-Host "📈 Revisa la consola del navegador (F12) para ver los logs" -ForegroundColor Cyan

Write-Host "Presiona ENTER para cerrar..."
Read-Host
