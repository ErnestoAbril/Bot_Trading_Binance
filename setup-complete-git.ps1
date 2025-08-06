# 🚀 Configuración Completa de Git - Bot Trading Binance
# Script maestro para configurar todo el sistema de versionado

param(
    [string]$RemoteUrl = "",
    [switch]$SkipRemote,
    [switch]$Help
)

if ($Help) {
    Write-Host @"
🚀 Configuración Completa de Git - Bot Trading Binance

SINTAXIS:
    .\setup-complete-git.ps1 [-RemoteUrl <url>] [-SkipRemote] [-Help]

PARÁMETROS:
    -RemoteUrl      URL del repositorio remoto (GitHub/GitLab)
    -SkipRemote     Omitir configuración de repositorio remoto
    -Help           Mostrar esta ayuda

DESCRIPCIÓN:
    Configura completamente el sistema de versionado Git:
    1. Configuración inicial de Git
    2. Inicialización del repositorio
    3. Configuración de repositorio remoto (opcional)
    4. Creación de branches de trabajo
    5. Push inicial con toda la funcionalidad

EJEMPLOS:
    .\setup-complete-git.ps1
    .\setup-complete-git.ps1 -RemoteUrl "https://github.com/usuario/bot-trading.git"
    .\setup-complete-git.ps1 -SkipRemote

REQUISITOS PREVIOS:
    - Git instalado en el sistema
    - Credenciales de Git configuradas
    - Repositorio remoto creado (opcional)
"@
    exit
}

Write-Host "🚀 CONFIGURACIÓN COMPLETA DE GIT - BOT TRADING BINANCE" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Green

# Verificar que Git está instalado
Write-Host "`n1️⃣ Verificando instalación de Git..." -ForegroundColor Blue
try {
    $gitVersion = git --version
    Write-Host "✅ Git encontrado: $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Git no está instalado. Por favor instala Git desde https://git-scm.com/" -ForegroundColor Red
    exit 1
}

# Verificar configuración de Git
Write-Host "`n2️⃣ Verificando configuración de Git..." -ForegroundColor Blue
$userName = git config --global user.name
$userEmail = git config --global user.email

if (!$userName -or !$userEmail) {
    Write-Host "⚠️ Git no está configurado completamente" -ForegroundColor Yellow
    
    if (!$userName) {
        $userName = Read-Host "👤 Ingresa tu nombre completo"
        git config --global user.name "$userName"
    }
    
    if (!$userEmail) {
        $userEmail = Read-Host "📧 Ingresa tu email"
        git config --global user.email "$userEmail"
    }
    
    # Configuraciones adicionales
    git config --global init.defaultBranch main
    git config --global core.autocrlf true
    git config --global pull.rebase false
    
    Write-Host "✅ Git configurado: $userName <$userEmail>" -ForegroundColor Green
} else {
    Write-Host "✅ Git ya configurado: $userName <$userEmail>" -ForegroundColor Green
}

# Inicializar repositorio si no existe
Write-Host "`n3️⃣ Inicializando repositorio..." -ForegroundColor Blue
if (!(Test-Path ".git")) {
    # Ejecutar script de inicialización
    & ".\init-git.ps1"
} else {
    Write-Host "✅ Repositorio Git ya existe" -ForegroundColor Green
}

# Configurar repositorio remoto
if (!$SkipRemote) {
    Write-Host "`n4️⃣ Configurando repositorio remoto..." -ForegroundColor Blue
    
    $currentRemote = git remote get-url origin 2>$null
    
    if ($currentRemote) {
        Write-Host "✅ Remoto ya configurado: $currentRemote" -ForegroundColor Green
    } else {
        if (!$RemoteUrl) {
            Write-Host "📝 Para conectar con un repositorio remoto (GitHub/GitLab):" -ForegroundColor Yellow
            Write-Host "   1. Crea un repositorio en GitHub/GitLab" -ForegroundColor White
            Write-Host "   2. Copia la URL del repositorio" -ForegroundColor White
            $RemoteUrl = Read-Host "🔗 Ingresa la URL del repositorio remoto (Enter para omitir)"
        }
        
        if ($RemoteUrl) {
            try {
                git remote add origin $RemoteUrl
                Write-Host "✅ Remoto configurado: $RemoteUrl" -ForegroundColor Green
                
                # Push inicial
                Write-Host "🌐 Haciendo push inicial..." -ForegroundColor Blue
                git push -u origin main
                git push origin --tags
                
                Write-Host "✅ Push inicial completado" -ForegroundColor Green
            } catch {
                Write-Host "⚠️ Error configurando remoto. Verificar URL y permisos" -ForegroundColor Yellow
            }
        } else {
            Write-Host "⏭️ Configuración remota omitida" -ForegroundColor Yellow
        }
    }
}

# Crear branches de trabajo
Write-Host "`n5️⃣ Configurando branches de trabajo..." -ForegroundColor Blue

$branches = @("develop", "feature/template", "hotfix/template")

foreach ($branch in $branches) {
    $exists = git branch -a | Select-String $branch
    if (!$exists) {
        if ($branch -eq "develop") {
            git checkout -b develop
            git checkout main
            Write-Host "✅ Branch 'develop' creado" -ForegroundColor Green
        }
    } else {
        Write-Host "✅ Branch '$branch' ya existe" -ForegroundColor Green
    }
}

# Crear estructura de documentación
Write-Host "`n6️⃣ Creando documentación de versionado..." -ForegroundColor Blue

# Crear CHANGELOG.md
$changelogContent = @"
# 📋 CHANGELOG - Bot Trading Binance

Todos los cambios importantes en este proyecto serán documentados aquí.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/lang/es/).

## [Unreleased]

### Added
- Preparando nuevas características

### Changed
- Mejoras en desarrollo

### Fixed
- Correcciones en progreso

## [1.0.0] - $(Get-Date -Format "yyyy-MM-dd")

### Added ✨
- **Backend FastAPI** completamente funcional
- **Frontend React** con Material-UI
- **Integración Binance API** con datos reales del mainnet
- **Sistema de configuración** con persistencia JSON
- **Trading Engine** con estrategia EMA Cross
- **Paper Trading** modo seguro por defecto
- **Real Trading** modo opcional con confirmaciones
- **WebSocket** comunicación en tiempo real
- **Panel de configuración** completo y funcional
- **Gráficos de trading** con indicadores técnicos
- **Gestión de riesgo** con stop loss y take profit
- **Documentación completa** con README detallado

### Technical Stack 🛠️
- **Backend**: FastAPI, CCXT, Pandas, NumPy, WebSockets
- **Frontend**: React 18.2.0, Material-UI 5.15.0, Recharts
- **Trading**: Binance mainnet, EMA Cross strategy
- **Configuration**: JSON-based persistence system

### Security 🔒
- Environment variables for API keys
- Paper trading default mode
- Input validation and error handling
- Rate limiting and robust error management

---

## Tipos de Cambios

- `Added` ✨ para nuevas características
- `Changed` 🔄 para cambios en funcionalidad existente
- `Deprecated` ⚠️ para características que serán removidas
- `Removed` ❌ para características removidas
- `Fixed` 🐛 para correcciones de bugs
- `Security` 🔒 para vulnerabilidades corregidas
"@

$changelogContent | Out-File -FilePath "CHANGELOG.md" -Encoding UTF8

# Crear CONTRIBUTING.md
$contributingContent = @"
# 🤝 Guía de Contribución - Bot Trading Binance

¡Gracias por tu interés en contribuir al Bot Trading Binance! Esta guía te ayudará a contribuir de manera efectiva.

## 🚀 Configuración Inicial

### 1. Fork y Clone
```bash
# Fork el repositorio en GitHub
# Luego clona tu fork
git clone https://github.com/TU-USUARIO/bot-trading-binance.git
cd bot-trading-binance
```

### 2. Configurar Remotes
```bash
# Agregar upstream
git remote add upstream https://github.com/USUARIO-ORIGINAL/bot-trading-binance.git

# Verificar remotes
git remote -v
```

## 🌿 Workflow de Contribución

### 1. Crear Feature Branch
```bash
# Actualizar desde upstream
git checkout develop
git pull upstream develop

# Crear nueva branch
git checkout -b feature/descripcion-corta
```

### 2. Desarrollar
- Escribe código limpio y bien documentado
- Sigue las convenciones de estilo existentes
- Agrega tests para nueva funcionalidad
- Actualiza documentación si es necesario

### 3. Commit y Push
```bash
# Commits descriptivos con convención
git commit -m "✨ feat: Add support for KuCoin exchange"

# Push a tu fork
git push origin feature/descripcion-corta
```

### 4. Pull Request
- Crea PR desde tu branch hacia \`develop\`
- Descripción clara de los cambios
- Referencias a issues relacionados
- Screenshots si hay cambios UI

## 📋 Convenciones

### Commits
Usa la convención de commits con emojis:
- `🚀 feat:` Nueva característica
- `🐛 fix:` Corrección de bug
- `📚 docs:` Cambios en documentación
- `💄 style:` Cambios de formato
- `♻️ refactor:` Refactorización
- `✅ test:` Tests
- `🔧 chore:` Mantenimiento

### Código
- **Python**: Sigue PEP 8
- **JavaScript**: Usa ESLint y Prettier
- **Nombres**: Descriptivos y en inglés
- **Comentarios**: Explicar el "por qué", no el "qué"

### Branches
- `feature/descripcion` - Nuevas características
- `bugfix/descripcion` - Correcciones de bugs
- `hotfix/descripcion` - Correcciones críticas
- `docs/descripcion` - Solo documentación

## 🧪 Testing

### Backend
```bash
cd backend
python -m pytest tests/
```

### Frontend
```bash
cd frontend
npm test
npm run test:coverage
```

### E2E Testing
```bash
# Asegurar que backend y frontend estén corriendo
npm run test:e2e
```

## 📚 Documentación

- Actualiza README.md si cambias funcionalidad principal
- Comenta funciones y clases importantes
- Agrega docstrings a funciones Python
- Actualiza API docs si cambias endpoints

## 🐛 Reportar Bugs

### Antes de Reportar
1. Busca en issues existentes
2. Asegurate que es reproducible
3. Prueba en la última versión

### Template de Bug Report
```
**Descripción del Bug**
Descripción clara y concisa.

**Pasos para Reproducir**
1. Ve a '...'
2. Haz click en '...'
3. Observa error

**Comportamiento Esperado**
Lo que esperabas que pasara.

**Screenshots**
Si aplica, agrega screenshots.

**Entorno:**
- OS: [ej. Windows 10]
- Python: [ej. 3.9.0]
- Node.js: [ej. 16.14.0]
- Versión: [ej. v1.0.0]
```

## ✨ Solicitar Features

### Template de Feature Request
```
**¿Esta feature está relacionada con un problema?**
Descripción clara del problema.

**Describe la solución que te gustaría**
Descripción clara y concisa.

**Describe alternativas consideradas**
Otras soluciones que consideraste.

**Contexto adicional**
Screenshots, mockups, etc.
```

## 🎯 Áreas de Contribución

### 🔴 Prioridad Alta
- Correcciones de bugs críticos
- Mejoras de seguridad
- Optimizaciones de performance

### 🟡 Prioridad Media
- Nuevas estrategias de trading
- Soporte para más exchanges
- Mejoras en UI/UX

### 🟢 Prioridad Baja
- Documentación
- Tests adicionales
- Refactoring de código

## 🏆 Reconocimientos

Los contribuidores serán reconocidos en:
- README.md
- CONTRIBUTORS.md
- Release notes

## 📞 Contacto

- **Issues**: Para bugs y features
- **Discussions**: Para preguntas generales
- **Email**: Para temas sensibles

---

¡Gracias por contribuir al Bot Trading Binance! 🚀
"@

$contributingContent | Out-File -FilePath "CONTRIBUTING.md" -Encoding UTF8

Write-Host "✅ Documentación creada (CHANGELOG.md, CONTRIBUTING.md)" -ForegroundColor Green

# Resumen final
Write-Host "`n🎉 ¡CONFIGURACIÓN COMPLETA EXITOSA!" -ForegroundColor Green
Write-Host "=" * 60 -ForegroundColor Green

Write-Host "`n📊 Resumen del sistema configurado:" -ForegroundColor Cyan
Write-Host "   🏷️ Versión inicial: v1.0.0" -ForegroundColor White
Write-Host "   🌿 Branch principal: main" -ForegroundColor White
Write-Host "   🔄 Branch desarrollo: develop" -ForegroundColor White
Write-Host "   📁 Repositorio local: Inicializado" -ForegroundColor White

if (!$SkipRemote -and $RemoteUrl) {
    Write-Host "   🌐 Repositorio remoto: Configurado" -ForegroundColor White
}

Write-Host "`n🛠️ Scripts disponibles:" -ForegroundColor Yellow
Write-Host "   .\git-version.ps1       # Crear nuevas versiones" -ForegroundColor White
Write-Host "   .\init-git.ps1          # Reinicializar si necesario" -ForegroundColor White
Write-Host "   .\setup-git.ps1         # Reconfigurar Git" -ForegroundColor White

Write-Host "`n📚 Documentación creada:" -ForegroundColor Yellow
Write-Host "   📄 CHANGELOG.md         # Historial de cambios" -ForegroundColor White
Write-Host "   🤝 CONTRIBUTING.md      # Guía de contribución" -ForegroundColor White
Write-Host "   🌿 GIT_WORKFLOW.md      # Workflow completo" -ForegroundColor White

Write-Host "`n🎯 Próximos pasos recomendados:" -ForegroundColor Cyan
Write-Host "   1. Desarrollar en branch 'develop'" -ForegroundColor White
Write-Host "   2. Usar .\git-version.ps1 para nuevas versiones" -ForegroundColor White
Write-Host "   3. Crear Pull Requests para cambios importantes" -ForegroundColor White
Write-Host "   4. Mantener CHANGELOG.md actualizado" -ForegroundColor White

Write-Host "`n🚀 ¡Sistema de versionado Git listo para desarrollo profesional!" -ForegroundColor Green
