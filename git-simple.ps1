# Git Simple - Bot Trading Binance
# Version super facil que funciona

Write-Host "Git Simple - Bot Trading Binance" -ForegroundColor Green
Write-Host "=================================" -ForegroundColor Green

# Verificar Git
Write-Host "`nVerificando Git..." -ForegroundColor Yellow
try {
    git --version
    Write-Host "Git esta instalado correctamente" -ForegroundColor Green
} catch {
    Write-Host "Git no esta instalado. Ve a: https://git-scm.com/download/win" -ForegroundColor Red
    exit
}

# Configurar Git
Write-Host "`nVerificando configuracion..." -ForegroundColor Yellow
$userName = git config --global user.name
if (!$userName) {
    $name = Read-Host "Tu nombre completo"
    $email = Read-Host "Tu email"
    
    git config --global user.name $name
    git config --global user.email $email
    
    Write-Host "Git configurado correctamente" -ForegroundColor Green
} else {
    Write-Host "Git ya esta configurado" -ForegroundColor Green
}

# Preguntar si crear version
Write-Host "`nQuieres crear una nueva version del bot? (y/n)" -ForegroundColor Yellow
$respuesta = Read-Host

if ($respuesta -eq "y") {
    Write-Host "`nCreando nueva version..." -ForegroundColor Blue
    
    # Inicializar si no existe
    if (!(Test-Path ".git")) {
        git init
        Write-Host "Git inicializado" -ForegroundColor Green
    }
    
    # Agregar archivos
    git add .
    Write-Host "Archivos agregados" -ForegroundColor Green
    
    # Commit
    $mensaje = Read-Host "Mensaje para esta version (o presiona Enter para mensaje automatico)"
    if (!$mensaje) {
        $mensaje = "Nueva version del bot trading"
    }
    
    git commit -m $mensaje
    Write-Host "Version creada con exito" -ForegroundColor Green
    
    # Tag
    $version = Read-Host "Numero de version (ej: 1.0.1 o presiona Enter para auto)"
    if (!$version) {
        $version = "1.0.1"
    }
    
    git tag "v$version"
    Write-Host "Tag v$version creado" -ForegroundColor Green
    
    Write-Host "`nLISTO! Nueva version v$version creada" -ForegroundColor Green
    Write-Host "Para ver tus versiones usa: git log --oneline" -ForegroundColor Cyan
    
} else {
    Write-Host "Operacion cancelada" -ForegroundColor Yellow
}

Write-Host "`nComandos utiles:" -ForegroundColor Cyan
Write-Host "git log --oneline    # Ver versiones"
Write-Host "git status           # Ver estado"
Write-Host "git tag              # Ver tags"

Write-Host "`nScript terminado!" -ForegroundColor Green
