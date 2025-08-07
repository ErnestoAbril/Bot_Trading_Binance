# 🔄 Script de Backup y Versionado Automático
# Bot Trading Binance - Sistema de Versiones

param(
    [string]$Version = "1.0.0",
    [string]$Type = "stable",
    [switch]$IncludeNodeModules = $false,
    [switch]$Help
)

if ($Help) {
    Write-Host @"
🚀 Script de Backup y Versionado - Bot Trading Binance

SINTAXIS:
    .\backup-version.ps1 [-Version <version>] [-Type <type>] [-IncludeNodeModules] [-Help]

PARÁMETROS:
    -Version        Número de versión (default: 1.0.0)
    -Type           Tipo de release (stable, beta, alpha, hotfix)
    -IncludeNodeModules Incluir carpeta node_modules en backup
    -Help           Mostrar esta ayuda

EJEMPLOS:
    .\backup-version.ps1                               # v1.0.0-stable
    .\backup-version.ps1 -Version "1.1.0" -Type "beta" # v1.1.0-beta
    .\backup-version.ps1 -Version "1.0.1" -Type "hotfix" # v1.0.1-hotfix

DIRECTORIOS EXCLUIDOS POR DEFECTO:
    - node_modules (excepto con -IncludeNodeModules)
    - venv
    - __pycache__
    - .git
    - *.log files
    - temp folders
"@
    exit
}


# Configuración
$SourcePath = Split-Path -Parent $MyInvocation.MyCommand.Definition

# Preguntar versión y tipo si no se pasan por parámetro
if (-not $PSBoundParameters.ContainsKey('Version')) {
    $Version = Read-Host "¿Qué número de versión deseas guardar? (ej: 1.0.0)"
    if ([string]::IsNullOrWhiteSpace($Version)) { $Version = "1.0.0" }
}
if (-not $PSBoundParameters.ContainsKey('Type')) {
    $Type = Read-Host "¿Qué tipo de versión? (stable, beta, alpha, hotfix)"
    if ([string]::IsNullOrWhiteSpace($Type)) { $Type = "stable" }
}

$BackupBasePath = "$SourcePath\versiones"
$Date = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
$VersionName = "v$Version-$Type-$Date"
$BackupPath = "$BackupBasePath\$VersionName"

Write-Host "Iniciando Backup de Versión..." -ForegroundColor Green
Write-Host "Fecha: $Date" -ForegroundColor Cyan
Write-Host "Versión: $VersionName" -ForegroundColor Yellow
Write-Host "Origen: $SourcePath" -ForegroundColor White
Write-Host "Destino: $BackupPath" -ForegroundColor White

# Crear directorio de backup si no existe
if (!(Test-Path $BackupBasePath)) {
    New-Item -ItemType Directory -Path $BackupBasePath -Force | Out-Null
    Write-Host "Directorio de versiones creado: $BackupBasePath" -ForegroundColor Green
}

# Verificar si la versión ya existe
if (Test-Path $BackupPath) {
    $confirm = Read-Host "La versión $VersionName ya existe. ¿Sobrescribir? (y/N)"
    if ($confirm -ne "y" -and $confirm -ne "Y") {
        Write-Host "Operación cancelada" -ForegroundColor Red
        exit
    }
    Remove-Item -Path $BackupPath -Recurse -Force
}

# Definir carpetas a excluir
$ExcludeDirs = @("venv", "__pycache__", ".git")
if (!$IncludeNodeModules) {
    $ExcludeDirs += "node_modules"
}


Write-Host "Creando backup..." -ForegroundColor Blue
$LogFile = "$BackupBasePath\backup_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"
Write-Host "Progreso y detalles en: $LogFile" -ForegroundColor Yellow

# Usar robocopy para copia eficiente
$RobocopyArgs = @(
    "$SourcePath",
    "$BackupPath",
    "/E",  # Copiar subdirectorios incluidos vacíos
    "/R:1",  # 1 reintento en caso de error
    "/W:1",  # 1 segundo de espera entre reintentos
    "/NFL", # No mostrar lista de archivos
    "/NDL", # No mostrar lista de directorios
    "/NJH", # No mostrar header
    "/NJS",  # No mostrar summary
    "/LOG:$LogFile" # Guardar log de progreso
)

# Agregar exclusiones
foreach ($dir in $ExcludeDirs) {
    $RobocopyArgs += "/XD"
    $RobocopyArgs += $dir
}

# Excluir archivos temporales y logs
$RobocopyArgs += "/XF"
$RobocopyArgs += "*.log"
$RobocopyArgs += "*.tmp"
$RobocopyArgs += "Thumbs.db"
$RobocopyArgs += ".DS_Store"

Write-Host "Iniciando copia de archivos..." -ForegroundColor Cyan
$result = & robocopy $RobocopyArgs
Write-Host "Copia finalizada. Puedes revisar el progreso y posibles errores en: $LogFile" -ForegroundColor Yellow

# Crear archivo de información de versión
$VersionInfo = @"
# Bot Trading Binance - Versión $VersionName

## Información de la Versión
- Versión: $Version
- Tipo: $Type
- Fecha de Backup: $Date
- Estado: Backup Completo

## Contenido del Backup
- Código fuente completo
- Configuraciones
- Documentación
- Scripts de instalación
$(if (!$IncludeNodeModules) { "- node_modules (excluido)" } else { "- node_modules (incluido)" })
- Entornos virtuales (excluidos)
- Archivos temporales (excluidos)

## Para Restaurar esta Versión
1. Copiar contenido a directorio de trabajo
2. Instalar dependencias:
   # bash
   # Backend
   cd backend
   python -m venv venv
   venv\Scripts\activate
   pip install -r ../requirements.txt
   
   # Frontend
   cd ../frontend
   npm install
   #
3. Configurar .env con credenciales
4. Ejecutar aplicación

## Información Técnica
- Plataforma: Windows
- Python: >=3.8
- Node.js: >=16.0
- Framework Backend: FastAPI
- Framework Frontend: React

**Versión $VersionName Lista!**
"@

$VersionInfo | Out-File -FilePath "$BackupPath\VERSION_INFO.md" -Encoding UTF8

# Crear script de restauración
$RestoreScript = @"
# Script de Restauración - Bot Trading Binance v$VersionName
# Ejecutar desde el directorio donde quieres restaurar la aplicación

Write-Host "Restaurando Bot Trading Binance v$VersionName..." -ForegroundColor Green

# Copiar archivos
$Source = $PSScriptRoot
$Destination = Read-Host "Ingresa la ruta donde restaurar (Enter para directorio actual)"
if ([string]::IsNullOrEmpty($Destination)) {
    $Destination = Get-Location
}

Write-Host "Copiando archivos..." -ForegroundColor Blue
robocopy "$Source" "$Destination" /E /XF "VERSION_INFO.md" "RESTORE.ps1" /NFL /NDL

Write-Host "Configurando entorno..." -ForegroundColor Blue

# Backend
Write-Host "Configurando Python..." -ForegroundColor Yellow
Set-Location "$Destination\backend"
python -m venv venv
& ".\venv\Scripts\activate.ps1"
pip install -r ../requirements.txt

# Frontend
Write-Host "Configurando React..." -ForegroundColor Yellow
Set-Location "$Destination\frontend"
npm install

Write-Host "Restauración completa!" -ForegroundColor Green
Write-Host "No olvides configurar tu archivo .env con las credenciales de Binance" -ForegroundColor Yellow
Write-Host "Para ejecutar: backend\python main.py y frontend\npm start" -ForegroundColor Cyan
"@

$RestoreScript | Out-File -FilePath "$BackupPath\RESTORE.ps1" -Encoding UTF8

# Obtener información del backup
$BackupSize = (Get-ChildItem -Path $BackupPath -Recurse | Measure-Object -Property Length -Sum).Sum
$BackupSizeMB = [math]::Round($BackupSize / 1MB, 2)
$FileCount = (Get-ChildItem -Path $BackupPath -Recurse -File | Measure-Object).Count

Write-Host "Backup completado exitosamente!" -ForegroundColor Green
Write-Host "Estadísticas del Backup:" -ForegroundColor Cyan
Write-Host "   Ubicación: $BackupPath" -ForegroundColor White
Write-Host "   Tamaño: $BackupSizeMB MB" -ForegroundColor White
Write-Host "   Archivos: $FileCount" -ForegroundColor White
Write-Host "   Versión: $VersionName" -ForegroundColor White

Write-Host "\nArchivos adicionales creados:" -ForegroundColor Yellow
Write-Host "   VERSION_INFO.md - Información de la versión" -ForegroundColor White
Write-Host "   RESTORE.ps1 - Script de restauración automática" -ForegroundColor White

Write-Host "\n¡Versión $VersionName guardada exitosamente!" -ForegroundColor Green
