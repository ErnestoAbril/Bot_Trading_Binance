# 🌿 Git Workflow Professional - Bot Trading Binance

## 📋 Estructura de Branches

```
main                    # 🏆 Producción - Solo código estable
├── develop            # 🔄 Desarrollo - Integración continua
├── feature/nueva-ui   # ✨ Features - Nuevas características
├── release/v1.1.0     # 🚀 Release - Preparación de versiones
├── hotfix/v1.0.1      # 🚨 Hotfixes - Correcciones críticas
└── bugfix/fix-api     # 🐛 Bugfixes - Correcciones menores
```

## 🚀 Comandos de Workflow

### Inicializar Proyecto
```bash
# 1. Configurar Git (una sola vez)
.\setup-git.ps1

# 2. Inicializar repositorio
.\init-git.ps1

# 3. Conectar con repositorio remoto
git remote add origin https://github.com/tu-usuario/bot-trading-binance.git
git push -u origin main
git push --tags
```

### Desarrollo de Features
```bash
# 1. Crear feature branch desde develop
git checkout develop
git pull origin develop
git checkout -b feature/nueva-caracteristica

# 2. Desarrollar y commitear
git add .
git commit -m "✨ Add nueva característica"

# 3. Push y crear Pull Request
git push origin feature/nueva-caracteristica

# 4. Después del merge, limpiar
git checkout develop
git pull origin develop
git branch -d feature/nueva-caracteristica
```

### Crear Nueva Versión
```bash
# Versión minor (1.0.0 -> 1.1.0)
.\git-version.ps1 -Type "minor" -CreateBranch

# Versión específica
.\git-version.ps1 -Version "1.2.0" -Type "minor" -CreateBranch

# Hotfix crítico
.\git-version.ps1 -Type "hotfix" -Message "Fix critical API bug"

# Versión beta para testing
.\git-version.ps1 -Type "beta" -CreateBranch
```

### Release Process
```bash
# 1. Crear release branch
git checkout develop
.\git-version.ps1 -Version "1.1.0" -Type "minor" -CreateBranch

# 2. Finalizar testing y documentación
git add .
git commit -m "📚 Update documentation for v1.1.0"

# 3. Merge a main
git checkout main
git merge release/v1.1.0
git push origin main

# 4. Merge de vuelta a develop
git checkout develop
git merge main
git push origin develop

# 5. Limpiar branch de release
git branch -d release/v1.1.0
git push origin --delete release/v1.1.0
```

## 🏷️ Convenciones de Commits

### Tipos de Commit
- `🚀 feat:` Nueva característica
- `🐛 fix:` Corrección de bug
- `📚 docs:` Cambios en documentación
- `💄 style:` Cambios de formato/estilo
- `♻️ refactor:` Refactorización de código
- `⚡ perf:` Mejoras de performance
- `✅ test:` Agregar o modificar tests
- `🔧 chore:` Cambios en build o herramientas
- `🚨 hotfix:` Corrección crítica
- `🎉 release:` Nueva versión

### Ejemplos de Commits
```bash
git commit -m "🚀 feat: Add multi-exchange support for KuCoin"
git commit -m "🐛 fix: Resolve WebSocket connection timeout"
git commit -m "📚 docs: Update API documentation with new endpoints"
git commit -m "⚡ perf: Optimize EMA calculation algorithm"
git commit -m "🚨 hotfix: Fix critical memory leak in trading engine"
```

## 🔄 Flujo de Trabajo Recomendado

### 1. Desarrollo Diario
```bash
# Actualizar develop
git checkout develop
git pull origin develop

# Crear feature branch
git checkout -b feature/mejora-ui

# Trabajar y commitear frecuentemente
git add .
git commit -m "🚀 feat: Improve configuration panel UI"

# Push regular
git push origin feature/mejora-ui
```

### 2. Preparar Release
```bash
# Crear release branch
.\git-version.ps1 -Version "1.1.0" -CreateBranch

# Testing final y ajustes
git add .
git commit -m "🔧 chore: Final adjustments for v1.1.0"

# Merge a main
git checkout main
git merge release/v1.1.0
git push origin main --tags
```

### 3. Hotfix Urgente
```bash
# Crear hotfix desde main
git checkout main
git checkout -b hotfix/v1.0.1

# Hacer fix
git add .
git commit -m "🚨 hotfix: Fix critical API authentication bug"

# Merge a main y develop
git checkout main
git merge hotfix/v1.0.1
git checkout develop  
git merge hotfix/v1.0.1

# Push todo
git push origin main
git push origin develop
git push origin --tags
```

## 📊 Comandos de Monitoreo

```bash
# Ver historial de versiones
git tag -l --sort=-version:refname

# Ver cambios entre versiones
git diff v1.0.0..v1.1.0

# Ver log con gráfico
git log --oneline --graph --decorate --all -10

# Ver status de branches
git branch -a

# Ver información de último tag
git describe --tags

# Ver archivos cambiados en última versión
git diff --name-only v1.0.0..v1.1.0
```

## 🎯 Best Practices

### 1. **Nunca commitear directamente a main**
```bash
# ❌ MAL
git checkout main
git commit -m "quick fix"

# ✅ BIEN  
git checkout -b hotfix/quick-fix
git commit -m "🚨 hotfix: Quick fix for production"
```

### 2. **Usar Pull Requests para todo**
- Feature branches → develop
- Release branches → main
- Hotfix branches → main y develop

### 3. **Mantener develop actualizado**
```bash
# Rutina diaria
git checkout develop
git pull origin develop
git checkout tu-feature-branch
git rebase develop
```

### 4. **Tags para todas las versiones**
```bash
# Siempre crear tags para releases
git tag -a v1.1.0 -m "🚀 Release v1.1.0: New trading features"
git push origin --tags
```

### 5. **Commits atómicos y descriptivos**
```bash
# ❌ MAL
git commit -m "fix stuff"

# ✅ BIEN
git commit -m "🐛 fix: Resolve WebSocket reconnection issue in production"
```

---

## 🏆 Resultado Final

Con este workflow tendrás:
- ✅ **Versionado profesional** con semantic versioning
- ✅ **Branches organizados** para cada tipo de trabajo
- ✅ **Historial limpio** y trazable
- ✅ **Releases automatizados** con documentación
- ✅ **Rollback fácil** a cualquier versión anterior
- ✅ **Colaboración eficiente** con Pull Requests
- ✅ **Hotfixes seguros** sin afectar desarrollo
