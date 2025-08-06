# Version Manual - Bot Trading Binance
# Crear versiones sin Git (mientras instalas Git)

Write-Host "Version Manual - Bot Trading Binance" -ForegroundColor Green
Write-Host "====================================" -ForegroundColor Green

Write-Host "`nEste script crea versiones manuales mientras instalas Git" -ForegroundColor Yellow

# Obtener fecha y hora
$fecha = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"
$fechaLegible = Get-Date -Format "d 'de' MMMM, yyyy 'a las' HH:mm"

# Crear nombre de version
$version = Read-Host "`nQue version es esta? (ej: 1.0.1)"
if (!$version) {
    $version = "1.0.1"
}

$mensaje = Read-Host "Mensaje para esta version (o presiona Enter)"
if (!$mensaje) {
    $mensaje = "Actualizacion del bot trading"
}

# Crear carpeta de versiones
$versionesDir = "versiones"
if (!(Test-Path $versionesDir)) {
    New-Item -ItemType Directory -Path $versionesDir
    Write-Host "Carpeta 'versiones' creada" -ForegroundColor Green
}

# Crear carpeta para esta version
$versionDir = "$versionesDir\v$version-$fecha"
New-Item -ItemType Directory -Path $versionDir

Write-Host "`nCreando version v$version..." -ForegroundColor Blue

# Copiar archivos importantes
$archivos = @("backend", "frontend", "README.md", "*.py", "*.json", "*.md", "*.txt")

foreach ($archivo in $archivos) {
    if (Test-Path $archivo) {
        Copy-Item -Path $archivo -Destination $versionDir -Recurse -Force
        Write-Host "Copiado: $archivo" -ForegroundColor Green
    }
}

# Crear archivo de informacion de version
$infoVersion = @"
# Version v$version - Bot Trading Binance

## Informacion
- **Version**: v$version
- **Fecha**: $fechaLegible
- **Mensaje**: $mensaje

## Contenido
- Backend FastAPI completo
- Frontend React funcional  
- Configuracion persistente
- Trading engine EMA Cross
- Paper trading seguro

## Para usar esta version
1. Ir a la carpeta: versiones\v$version-$fecha
2. Ejecutar backend: python backend/main.py
3. Ejecutar frontend: npm start en /frontend
4. Abrir: http://localhost:3000

## Notas
Esta version fue creada manualmente.
Para versiones automaticas, instala Git y usa los scripts de Git.

---
**Version v$version lista para usar!**
"@

$infoVersion | Out-File -FilePath "$versionDir\VERSION_INFO.md" -Encoding UTF8

# Crear archivo de resumen en raiz
$resumen = @"
# Versiones del Bot Trading

## Version Actual: v$version
**Fecha**: $fechaLegible
**Ubicacion**: versiones\v$version-$fecha\
**Mensaje**: $mensaje

## Historial
- v$version ($fechaLegible): $mensaje

## Uso
Para usar cualquier version, ve a su carpeta en 'versiones\' y sigue las instrucciones.

"@

$resumen | Out-File -FilePath "VERSIONES.md" -Encoding UTF8

Write-Host "`nVERSION CREADA EXITOSAMENTE!" -ForegroundColor Green
Write-Host "=============================" -ForegroundColor Green
Write-Host "Version: v$version" -ForegroundColor White
Write-Host "Ubicacion: $versionDir" -ForegroundColor White
Write-Host "Archivos: $(Get-ChildItem $versionDir | Measure-Object | Select-Object -ExpandProperty Count) elementos copiados" -ForegroundColor White

Write-Host "`nPara usar esta version:" -ForegroundColor Cyan
Write-Host "1. Ve a: $versionDir" -ForegroundColor White
Write-Host "2. Ejecuta el bot desde alli" -ForegroundColor White

Write-Host "`nPara instalar Git (recomendado):" -ForegroundColor Yellow
Write-Host "1. Ve a: https://git-scm.com/download/win" -ForegroundColor White
Write-Host "2. Descarga e instala Git" -ForegroundColor White
Write-Host "3. Reinicia PowerShell" -ForegroundColor White
Write-Host "4. Usa: .\git-simple.ps1" -ForegroundColor White

Write-Host "`nVersion v$version lista!" -ForegroundColor Green
