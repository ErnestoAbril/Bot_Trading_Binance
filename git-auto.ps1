# 🎯 Git AUTOMÁTICO - Hazlo TODO sin pensar
# Bot Trading Binance - Versión Super Fácil

param(
    [string]$Message = "",
    [string]$Version = "",
    [switch]$Help
)

if ($Help) {
    Write-Host "🎯 Git Automático - Bot Trading Binance

USAR SÚPER FÁCIL:
    .\git-auto.ps1                                    # Versión automática
    .\git-auto.ps1 -Message 'Agregué nueva función'   # Con mensaje personalizado  
    .\git-auto.ps1 -Version '1.2.0'                   # Con versión específica

¡ESO ES TODO! 😊"
    exit
}

Write-Host "🎯 GIT AUTOMÁTICO - Bot Trading Binance" -ForegroundColor Green
Write-Host "=" * 50 -ForegroundColor Green

# Verificar Git
Write-Host "`n🔍 Verificando Git..." -ForegroundColor Blue
try {
    git --version | Out-Null
    Write-Host "✅ Git está instalado" -ForegroundColor Green
} catch {
    Write-Host "❌ Git no está instalado" -ForegroundColor Red
    Write-Host "👉 Ve a: https://git-scm.com/download/win" -ForegroundColor Yellow
    exit
}

# Configurar Git si no está configurado
Write-Host "`n👤 Verificando configuración..." -ForegroundColor Blue
$userName = git config --global user.name
$userEmail = git config --global user.email

if (!$userName -or !$userEmail) {
    Write-Host "⚠️ Git no está configurado" -ForegroundColor Yellow
    $name = Read-Host "👤 Tu nombre completo"
    $email = Read-Host "📧 Tu email"
    
    git config --global user.name "$name"
    git config --global user.email "$email"
    
    Write-Host "✅ Git configurado" -ForegroundColor Green
} else {
    Write-Host "✅ Git ya configurado para: $userName" -ForegroundColor Green
}

# Inicializar si no existe
Write-Host "`n📁 Verificando repositorio..." -ForegroundColor Blue
if (!(Test-Path ".git")) {
    Write-Host "📦 Inicializando Git por primera vez..." -ForegroundColor Yellow
    git init
    Write-Host "✅ Git inicializado" -ForegroundColor Green
} else {
    Write-Host "✅ Repositorio Git ya existe" -ForegroundColor Green
}

# Obtener versión actual
$currentVersion = "1.0.0"
try {
    $lastTag = git describe --tags --abbrev=0 2>$null
    if ($lastTag) {
        $currentVersion = $lastTag -replace '^v', ''
    }
} catch {
    # No hay tags aún
}

# Determinar nueva versión
if (!$Version) {
    $parts = $currentVersion -split '\.'
    $major = [int]$parts[0]
    $minor = [int]$parts[1]
    $patch = [int]$parts[2]
    
    # Auto-incrementar patch
    $newVersion = "$major.$minor.$($patch + 1)"
} else {
    $newVersion = $Version
}

# Mensaje automático si no se proporciona
if (!$Message) {
    $Message = "🔄 Actualización v$newVersion - Cambios automáticos"
}

Write-Host "`n📊 Información de la versión:" -ForegroundColor Cyan
Write-Host "   📋 Versión actual: v$currentVersion" -ForegroundColor White
Write-Host "   🚀 Nueva versión: v$newVersion" -ForegroundColor White
Write-Host "   💬 Mensaje: $Message" -ForegroundColor White

Write-Host "`n🤔 ¿Crear esta nueva versión? (y/n)" -ForegroundColor Yellow
$confirm = Read-Host
if ($confirm -ne 'y' -and $confirm -ne 'Y') {
    Write-Host "❌ Cancelado" -ForegroundColor Red
    exit
}

# HACER TODO AUTOMÁTICAMENTE
Write-Host "`n🚀 Creando nueva versión..." -ForegroundColor Blue

# Paso 1: Agregar todos los archivos
Write-Host "1️⃣ Agregando archivos..." -ForegroundColor Yellow
git add .
Write-Host "✅ Archivos agregados" -ForegroundColor Green

# Paso 2: Commit
Write-Host "2️⃣ Creando versión..." -ForegroundColor Yellow
git commit -m "$Message"
Write-Host "✅ Versión creada" -ForegroundColor Green

# Paso 3: Tag
Write-Host "3️⃣ Etiquetando versión..." -ForegroundColor Yellow
git tag "v$newVersion"
Write-Host "✅ Etiqueta v$newVersion creada" -ForegroundColor Green

# Crear archivo de versión simple
$versionContent = "# Versión v$newVersion - Bot Trading Binance

Fecha: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
Mensaje: $Message

Esta versión incluye:
- Backend FastAPI funcional
- Frontend React con Material-UI
- Configuración persistente
- Trading engine EMA Cross
- Paper trading seguro

Para usar: python backend/main.py y npm start en /frontend"

$versionContent | Out-File -FilePath "VERSION_v$newVersion.txt" -Encoding UTF8
Write-Host "✅ Archivo VERSION_v$newVersion.txt creado" -ForegroundColor Green

# Mostrar resumen
Write-Host "`n🎉 ¡NUEVA VERSIÓN CREADA EXITOSAMENTE!" -ForegroundColor Green
Write-Host "=" * 50 -ForegroundColor Green

Write-Host "`n📊 Resumen:" -ForegroundColor Cyan
Write-Host "   🏷️ Versión: v$newVersion" -ForegroundColor White
Write-Host "   💾 Commit ID: $(git rev-parse --short HEAD)" -ForegroundColor White

Write-Host "`n📋 Ver tus versiones:" -ForegroundColor Yellow
git log --oneline -5

Write-Host "`n🎯 Comandos útiles:" -ForegroundColor Cyan
Write-Host "   git log --oneline                    # Ver todas las versiones" -ForegroundColor White
Write-Host "   git checkout v$currentVersion        # Volver a versión anterior" -ForegroundColor White
Write-Host "   git checkout main                    # Volver a última versión" -ForegroundColor White

Write-Host "`n🚀 Para próxima versión:" -ForegroundColor Green
Write-Host "   .\git-auto.ps1 -Message 'Tu mensaje aquí'" -ForegroundColor White

Write-Host "`n🎉 ¡Tu Bot Trading v$newVersion está listo! 😊" -ForegroundColor Green
