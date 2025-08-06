# 🚀 Inicialización de Repositorio Git - Bot Trading Binance
# Ejecutar en el directorio del proyecto

param(
    [switch]$Force,
    [switch]$Help
)

if ($Help) {
    Write-Host @"
🚀 Script de Inicialización Git - Bot Trading Binance

SINTAXIS:
    .\init-git.ps1 [-Force] [-Help]

PARÁMETROS:
    -Force    Forzar reinicialización si ya existe repositorio
    -Help     Mostrar esta ayuda

DESCRIPCIÓN:
    Inicializa un repositorio Git profesional con:
    - Estructura de branches adecuada
    - .gitignore optimizado
    - Commit inicial con toda la funcionalidad
    - Tags de versionado
    - Configuración de workflows
"@
    exit
}

$ProjectPath = $PSScriptRoot
Write-Host "🚀 Inicializando repositorio Git para Bot Trading Binance..." -ForegroundColor Green
Write-Host "📁 Directorio: $ProjectPath" -ForegroundColor Cyan

# Verificar si ya existe un repositorio
if (Test-Path "$ProjectPath\.git" -and !$Force) {
    $confirm = Read-Host "⚠️  Ya existe un repositorio Git. ¿Reinicializar? (y/N)"
    if ($confirm -ne 'y' -and $confirm -ne 'Y') {
        Write-Host "❌ Operación cancelada" -ForegroundColor Red
        exit
    }
    Remove-Item -Path "$ProjectPath\.git" -Recurse -Force
}

# Cambiar al directorio del proyecto
Set-Location $ProjectPath

# Inicializar repositorio
Write-Host "📦 Inicializando repositorio..." -ForegroundColor Blue
git init

# Crear .gitignore optimizado
Write-Host "🚫 Creando .gitignore..." -ForegroundColor Blue
$GitIgnoreContent = @'
# 🚫 Bot Trading Binance - .gitignore

# === ENTORNOS VIRTUALES ===
venv/
env/
ENV/
.venv/
.env/

# === DEPENDENCIAS ===
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# === ARCHIVOS DE CONFIGURACIÓN SENSIBLES ===
.env
.env.local
.env.development.local
.env.test.local
.env.production.local
config/secrets.json
*.key
*.pem

# === LOGS ===
logs/
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*
lerna-debug.log*

# === CACHE Y TEMPORALES ===
.cache/
.tmp/
.temp/
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/

# === DATOS SENSIBLES ===
data/trades/
data/backups/
data/live/
*.db
*.sqlite
*.sqlite3

# === IDEs Y EDITORES ===
.vscode/settings.json
.idea/
*.swp
*.swo
*~

# === SISTEMA OPERATIVO ===
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# === BUILDS Y DISTRIBUCIÓN ===
dist/
build/
*.egg-info/

# === TESTING ===
.coverage
.pytest_cache/
.tox/
coverage.xml
*.cover
.hypothesis/

# === JUPYTER NOTEBOOKS ===
.ipynb_checkpoints

# === ARCHIVOS DE RESPALDO ===
*.bak
*.backup
*.old

# === MANTENER ESTRUCTURA DE CARPETAS ===
!data/.gitkeep
!logs/.gitkeep
!config/.gitkeep
'@

$GitIgnoreContent | Out-File -FilePath ".gitignore" -Encoding UTF8

# Crear archivos .gitkeep para mantener estructura
Write-Host "📁 Creando estructura de directorios..." -ForegroundColor Blue
$KeepDirs = @('data', 'logs', 'config')
foreach ($dir in $KeepDirs) {
    if (!(Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
    }
    New-Item -ItemType File -Path "$dir\.gitkeep" -Force | Out-Null
}

# Agregar todos los archivos
Write-Host "📋 Agregando archivos al staging..." -ForegroundColor Blue
git add .

# Commit inicial
Write-Host "💾 Creando commit inicial..." -ForegroundColor Blue
git commit -m "🚀 Initial commit: Bot Trading Binance v1.0.0

✅ Features implemented:
- FastAPI backend with Binance API integration
- React frontend with Material-UI
- Configuration persistence system
- EMA Cross trading strategy
- Paper trading mode (default)
- Real trading mode (optional)
- WebSocket real-time communication
- Complete documentation

🛠️ Stack:
- Backend: FastAPI, CCXT, Pandas, NumPy
- Frontend: React 18.2.0, Material-UI 5.15.0
- Database: JSON-based configuration
- Trading: Binance mainnet integration

🔒 Security:
- Environment variables for API keys
- Paper trading default mode
- Input validation and error handling

📊 Status: Production Ready"

# Crear tag para v1.0.0
Write-Host "🏷️  Creando tag v1.0.0..." -ForegroundColor Blue
git tag -a "v1.0.0" -m "🚀 Release v1.0.0: First stable version

This is the first stable and complete version of the Advanced Trading Bot.

✅ All core functionalities implemented and tested:
- Complete configuration persistence
- Fully functional web interface
- Real Binance mainnet integration
- Robust trading engine
- Professional documentation

🎯 Production ready with comprehensive testing and validation."

# Crear branch de desarrollo
Write-Host "🌿 Creando branch de desarrollo..." -ForegroundColor Blue
git checkout -b develop
git checkout main

Write-Host "✅ Repositorio Git inicializado exitosamente!" -ForegroundColor Green
Write-Host "📊 Información del repositorio:" -ForegroundColor Cyan
Write-Host "   🌿 Branch principal: main" -ForegroundColor White
Write-Host "   🏷️  Tag actual: v1.0.0" -ForegroundColor White
Write-Host "   📄 Archivos rastreados: $(git ls-files | Measure-Object | Select-Object -ExpandProperty Count)" -ForegroundColor White

Write-Host "`n🎯 Próximos pasos recomendados:" -ForegroundColor Yellow
Write-Host "   1. Configurar repositorio remoto (GitHub/GitLab)" -ForegroundColor White
Write-Host "   2. git remote add origin <url-del-repositorio>" -ForegroundColor White
Write-Host "   3. git push -u origin main" -ForegroundColor White
Write-Host "   4. git push --tags" -ForegroundColor White

Write-Host "`n🚀 ¡Repositorio Git listo para desarrollo profesional!" -ForegroundColor Green
