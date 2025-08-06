# CREAR VERSION NUEVA - Bot Trading Binance
# Script que funciona sin importar si Git esta en PATH o no

$gitPath = "C:\Program Files\Git\bin\git.exe"

Write-Host "=== CREAR NUEVA VERSION ===" -ForegroundColor Green
Write-Host ""

# Verificar que Git funciona
try {
    $version = &$gitPath --version
    Write-Host "Git disponible: $version" -ForegroundColor Green
} catch {
    Write-Host "Error: No se puede ejecutar Git" -ForegroundColor Red
    exit
}

# Verificar si ya hay un repositorio Git
if (!(Test-Path ".git")) {
    Write-Host "Inicializando repositorio Git..." -ForegroundColor Yellow
    &$gitPath init
    Write-Host "Repositorio inicializado" -ForegroundColor Green
    Write-Host ""
}

# Mostrar estado actual
Write-Host "Estado actual del repositorio:" -ForegroundColor Cyan
&$gitPath status --porcelain

Write-Host ""
Write-Host "=== CREAR NUEVA VERSION ===" -ForegroundColor Yellow

# Pedir información de la versión
$version = Read-Host "Numero de version (ej: v1.0.1, v1.1.0)"
if (!$version.StartsWith("v")) {
    $version = "v$version"
}

$mensaje = Read-Host "Descripcion de los cambios"
if ([string]::IsNullOrEmpty($mensaje)) {
    $mensaje = "Actualizacion $version"
}

Write-Host ""
Write-Host "Creando version: $version" -ForegroundColor Cyan
Write-Host "Mensaje: $mensaje" -ForegroundColor Cyan
Write-Host ""

# Paso 1: Agregar todos los archivos
Write-Host "1. Agregando archivos..." -ForegroundColor Yellow
&$gitPath add .
Write-Host "   Archivos agregados" -ForegroundColor Green

# Paso 2: Crear commit
Write-Host "2. Creando commit..." -ForegroundColor Yellow
&$gitPath commit -m "$version - $mensaje"
Write-Host "   Commit creado" -ForegroundColor Green

# Paso 3: Crear tag
Write-Host "3. Creando tag..." -ForegroundColor Yellow
&$gitPath tag $version
Write-Host "   Tag $version creado" -ForegroundColor Green

Write-Host ""
Write-Host "LISTO! Version $version creada exitosamente" -ForegroundColor Green
Write-Host ""

# Mostrar versiones existentes
Write-Host "=== TODAS TUS VERSIONES ===" -ForegroundColor Cyan
&$gitPath tag -l
Write-Host ""

Write-Host "=== HISTORIAL RECIENTE ===" -ForegroundColor Cyan
&$gitPath log --oneline -5

Write-Host ""
Write-Host "Para crear otra version, ejecuta este script de nuevo!" -ForegroundColor Yellow
