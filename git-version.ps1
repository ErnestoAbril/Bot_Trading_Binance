# 🏷️ Sistema de Versionado Avanzado con Git
# Bot Trading Binance - Professional Version Management

param(
    [string]$Version,
    [string]$Type = "patch",
    [string]$Message = "",
    [switch]$CreateBranch,
    [switch]$PushToRemote,
    [switch]$Help
)

if ($Help) {
    Write-Host @"
🏷️ Sistema de Versionado con Git - Bot Trading Binance

SINTAXIS:
    .\git-version.ps1 [-Version <version>] [-Type <type>] [-Message <message>] [-CreateBranch] [-PushToRemote] [-Help]

PARÁMETROS:
    -Version        Número de versión específico (ej: 1.2.0)
    -Type           Tipo de incremento: major, minor, patch, hotfix, beta, alpha
    -Message        Mensaje personalizado para el commit y tag
    -CreateBranch   Crear branch para la nueva versión
    -PushToRemote   Hacer push automático al repositorio remoto
    -Help           Mostrar esta ayuda

TIPOS DE VERSIÓN:
    major     1.0.0 -> 2.0.0 (cambios importantes)
    minor     1.0.0 -> 1.1.0 (nuevas características)
    patch     1.0.0 -> 1.0.1 (correcciones)
    hotfix    1.0.0 -> 1.0.1-hotfix (corrección urgente)
    beta      1.1.0 -> 1.1.0-beta (versión de prueba)
    alpha     1.2.0 -> 1.2.0-alpha (versión temprana)

EJEMPLOS:
    .\git-version.ps1 -Type "minor"                           # Auto-incrementa minor
    .\git-version.ps1 -Version "1.2.0" -Type "stable"        # Versión específica
    .\git-version.ps1 -Type "hotfix" -Message "Fix API bug"  # Hotfix con mensaje
    .\git-version.ps1 -Version "2.0.0" -CreateBranch         # Nueva versión con branch

WORKFLOW RECOMENDADO:
    1. Desarrollo en 'develop' branch
    2. Features en 'feature/nombre' branches  
    3. Releases en 'release/v1.x.x' branches
    4. Hotfixes en 'hotfix/v1.x.x' branches
    5. Tags para todas las versiones estables
"@
    exit
}

# Verificar que estamos en un repositorio Git
if (!(Test-Path ".git")) {
    Write-Host "❌ No estás en un repositorio Git. Ejecuta primero .\init-git.ps1" -ForegroundColor Red
    exit 1
}

# Función para obtener la versión actual
function Get-CurrentVersion {
    $latestTag = git describe --tags --abbrev=0 2>$null
    if ($latestTag) {
        return $latestTag -replace '^v', ''
    }
    return "0.0.0"
}

# Función para incrementar versión
function Get-NextVersion {
    param($currentVersion, $type)
    
    $parts = $currentVersion -split '\.'
    $major = [int]$parts[0]
    $minor = [int]$parts[1]  
    $patch = [int]$parts[2]
    
    switch ($type.ToLower()) {
        "major" { return "$($major + 1).0.0" }
        "minor" { return "$major.$($minor + 1).0" }
        "patch" { return "$major.$minor.$($patch + 1)" }
        "hotfix" { return "$major.$minor.$($patch + 1)" }
        "beta" { return "$currentVersion-beta" }
        "alpha" { return "$currentVersion-alpha" }
        default { return $currentVersion }
    }
}

# Obtener versión actual
$currentVersion = Get-CurrentVersion
Write-Host "🔍 Versión actual: v$currentVersion" -ForegroundColor Cyan

# Determinar nueva versión
if ($Version) {
    $newVersion = $Version
} else {
    $newVersion = Get-NextVersion -currentVersion $currentVersion -type $Type
}

Write-Host "🚀 Nueva versión: v$newVersion" -ForegroundColor Green

# Verificar estado del repositorio
$status = git status --porcelain
if ($status -and $Type -ne "hotfix") {
    Write-Host "⚠️  Hay cambios sin commitear:" -ForegroundColor Yellow
    git status --short
    $confirm = Read-Host "¿Continuar? Los cambios se incluirán en la nueva versión (y/N)"
    if ($confirm -ne 'y' -and $confirm -ne 'Y') {
        Write-Host "❌ Operación cancelada" -ForegroundColor Red
        exit
    }
}

# Crear branch si se solicita
if ($CreateBranch) {
    $branchName = switch ($Type.ToLower()) {
        "hotfix" { "hotfix/v$newVersion" }
        "beta" { "feature/v$newVersion-beta" }
        "alpha" { "feature/v$newVersion-alpha" }
        default { "release/v$newVersion" }
    }
    
    Write-Host "🌿 Creando branch: $branchName" -ForegroundColor Blue
    git checkout -b $branchName
}

# Actualizar archivo de versión
$versionFileContent = @"
# 🏷️ Bot Trading Binance - Versión $newVersion

## 📅 Información de la Versión

- **Versión**: $newVersion
- **Fecha de Release**: $(Get-Date -Format "d 'de' MMMM, yyyy")
- **Tipo**: $($Type.ToUpper())
- **Estado**: 🚧 En Desarrollo

## 🎯 Cambios en esta Versión

### ✨ Nuevas Características
- [ ] Característica 1
- [ ] Característica 2

### 🐛 Correcciones
- [ ] Bug fix 1
- [ ] Bug fix 2

### 🔧 Mejoras
- [ ] Mejora 1  
- [ ] Mejora 2

### ⚠️ Breaking Changes
- [ ] Cambio importante 1

## 🛠️ Notas de Desarrollo

### Para Desarrolladores
- Revisar compatibilidad con versión anterior
- Ejecutar tests completos antes del release
- Actualizar documentación

### Para Usuarios
- Revisar guía de migración si hay breaking changes
- Backup recomendado antes de actualizar

---

**Estado**: 🚧 En Desarrollo
**Próximo Milestone**: $(Get-Date (Get-Date).AddDays(14) -Format "d 'de' MMMM, yyyy")
"@

$versionFileContent | Out-File -FilePath "VERSION_$newVersion.md" -Encoding UTF8

# Preparar mensaje de commit
if (!$Message) {
    $Message = switch ($Type.ToLower()) {
        "major" { "🚀 Major release v$newVersion - Breaking changes and new architecture" }
        "minor" { "✨ Feature release v$newVersion - New functionality added" }
        "patch" { "🐛 Patch release v$newVersion - Bug fixes and improvements" }
        "hotfix" { "🚨 Hotfix v$newVersion - Critical bug fixes" }
        "beta" { "🧪 Beta release v$newVersion - Testing and feedback" }
        "alpha" { "🔬 Alpha release v$newVersion - Early development version" }
        default { "📦 Release v$newVersion" }
    }
}

# Commit de la nueva versión
Write-Host "💾 Creando commit para v$newVersion..." -ForegroundColor Blue

if ($status) {
    git add .
}

git commit -m "$Message

📋 Version: $newVersion
📅 Date: $(Get-Date -Format "yyyy-MM-dd")
🏷️ Type: $Type

$(if ($Type -eq "hotfix") { "🚨 HOTFIX: Critical fixes included" })
$(if ($Type -eq "major") { "⚠️ BREAKING: Review migration guide" })
$(if ($Type -eq "beta" -or $Type -eq "alpha") { "🧪 TESTING: Not for production use" })

📊 Changes:
- Updated version documentation
- Incremented version number
$(if ($status) { "- Included pending changes" })

🎯 Next steps:
$(if ($CreateBranch) { "- Continue development in current branch" } else { "- Merge to main branch when ready" })
- Test thoroughly before production
- Update CHANGELOG.md"

# Crear tag
Write-Host "🏷️  Creando tag v$newVersion..." -ForegroundColor Blue
$tagMessage = @"
🏷️ Release v$newVersion

$(if ($Message) { $Message } else { "Version $newVersion release" })

📅 Release Date: $(Get-Date -Format "yyyy-MM-dd HH:mm:ss")
🏷️ Version Type: $Type
$(if ($Type -eq "hotfix") { "🚨 Priority: HIGH - Critical fixes" })
$(if ($Type -eq "beta" -or $Type -eq "alpha") { "⚠️ Status: Pre-release - Testing only" })

🎯 Ready for: $(if ($Type -eq "beta" -or $Type -eq "alpha") { "Testing and feedback" } else { "Production deployment" })
"@

git tag -a "v$newVersion" -m "$tagMessage"

# Push al remoto si se solicita
if ($PushToRemote) {
    Write-Host "🌐 Haciendo push al repositorio remoto..." -ForegroundColor Blue
    
    $currentBranch = git branch --show-current
    git push origin $currentBranch
    git push origin --tags
    
    Write-Host "✅ Push completado" -ForegroundColor Green
}

# Resumen
Write-Host "`n🎉 ¡Versión v$newVersion creada exitosamente!" -ForegroundColor Green
Write-Host "📊 Resumen:" -ForegroundColor Cyan
Write-Host "   🏷️ Versión: v$newVersion" -ForegroundColor White
Write-Host "   📁 Branch: $(git branch --show-current)" -ForegroundColor White
Write-Host "   💾 Commit: $(git rev-parse --short HEAD)" -ForegroundColor White
Write-Host "   📄 Archivo: VERSION_$newVersion.md" -ForegroundColor White

Write-Host "`n🎯 Comandos útiles:" -ForegroundColor Yellow
Write-Host "   git log --oneline -10        # Ver commits recientes" -ForegroundColor White
Write-Host "   git tag -l                   # Ver todos los tags" -ForegroundColor White
Write-Host "   git show v$newVersion        # Ver detalles del tag" -ForegroundColor White
if (!$PushToRemote) {
    Write-Host "   git push origin $(git branch --show-current)  # Push branch" -ForegroundColor White
    Write-Host "   git push origin --tags       # Push tags" -ForegroundColor White
}

Write-Host "`n🚀 ¡Listo para continuar el desarrollo!" -ForegroundColor Green
