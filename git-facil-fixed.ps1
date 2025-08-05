# VERSIONADO FACIL - Bot Trading Binance
# Sistema de versiones simple sin Git

Write-Host "VERSIONADO SUPER FACIL - Bot Trading v1.0.6" -ForegroundColor Green
Write-Host "=" * 50 -ForegroundColor Green

Write-Host "`nSistema de versionado simple (sin necesidad de Git)" -ForegroundColor Yellow

# Verificar si Git está disponible
$gitAvailable = $false
try {
    $gitPaths = @(
        "C:\Program Files\Git\bin\git.exe",
        "C:\Program Files (x86)\Git\bin\git.exe",
        "$env:LOCALAPPDATA\Programs\Git\bin\git.exe",
        "C:\Archivos de programa\Git\bin\git.exe",
        "C:\Archivos de programa\Git\cmd\git.exe",
        "C:\Archivos de programa\Git\mingw64\bin\git.exe"
    )
    
    foreach ($path in $gitPaths) {
        if (Test-Path $path) {
            $env:PATH += ";$(Split-Path $path)"
            break
        }
    }
    
    $null = & git --version 2>$null
    $gitAvailable = $true
    Write-Host "Git detectado - usaremos Git" -ForegroundColor Green
} catch {
    Write-Host "Git no detectado - usaremos versionado simple" -ForegroundColor Yellow
}

Write-Host "`nCreando version v1.0.6..." -ForegroundColor Yellow

if ($gitAvailable) {
    # Usar Git si está disponible
    try {
        $userName = & git config --global user.name 2>$null
        if ([string]::IsNullOrEmpty($userName)) {
            $name = Read-Host "Cual es tu nombre completo?"
            $email = Read-Host "Cual es tu email?"
            
            & git config --global user.name "$name"
            & git config --global user.email "$email"
            
            Write-Host "Git configurado: $name" -ForegroundColor Green
        }
        
        if (!(Test-Path ".git")) {
            & git init
            Write-Host "Git inicializado" -ForegroundColor Green
        }
        
        & git add .
        & git commit -m "Bot Trading v1.0.6 - Grafico en tiempo real mejorado"
        & git tag v1.0.6
        Write-Host "Version v1.0.6 creada con Git" -ForegroundColor Green
        
    } catch {
        Write-Host "Error con Git, usando versionado simple" -ForegroundColor Yellow
        $gitAvailable = $false
    }
}

if (!$gitAvailable) {
    # Sistema de versionado simple
    $versionFile = "versions.txt"
    $currentDate = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    
    if (!(Test-Path $versionFile)) {
        @"
=== HISTORIAL DE VERSIONES - Bot Trading Binance ===

v1.0.1 - 2025-08-01 - Configuracion inicial
v1.0.2 - 2025-08-02 - Credenciales configuradas  
v1.0.3 - 2025-08-03 - WebSocket mejorado
v1.0.4 - 2025-08-04 - Trading automatico
v1.0.5 - 2025-08-04 - GitHub deployment
"@ | Out-File -FilePath $versionFile -Encoding UTF8
    }
    
    "v1.0.6 - $currentDate - Grafico en tiempo real mejorado" | Add-Content -Path $versionFile -Encoding UTF8
    
    Write-Host "Version v1.0.6 registrada en $versionFile" -ForegroundColor Green
    Write-Host "Para ver todas las versiones: Get-Content versions.txt" -ForegroundColor Cyan
}

Write-Host "`nSISTEMA DE VERSIONADO:" -ForegroundColor Cyan
if ($gitAvailable) {
    Write-Host "Con Git:" -ForegroundColor White
    Write-Host "  git log --oneline    # Ver versiones" -ForegroundColor White
    Write-Host "  git tag              # Ver tags" -ForegroundColor White
} else {
    Write-Host "Versionado simple:" -ForegroundColor White
    Write-Host "  Get-Content versions.txt    # Ver todas las versiones" -ForegroundColor White
}

Write-Host "`nPROXIMA VERSION (v1.0.7):" -ForegroundColor Yellow
Write-Host "Cuando hagas cambios, ejecuta este script otra vez" -ForegroundColor White

Write-Host "`nVersion v1.0.6 completada!" -ForegroundColor Green
