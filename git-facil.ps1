# 🚀 Git FÁCIL - Bot Trading Binance
# Solo los 5 comandos que necesitas saber

Write-Host "🚀 GIT SÚPER FÁCIL - Solo 5 Comandos" -ForegroundColor Green
Write-Host "=" * 50 -ForegroundColor Green

Write-Host "`n📝 PASO 1: ¿Tienes Git instalado?" -ForegroundColor Yellow
try {
    $version = git --version
    Write-Host "✅ Git está instalado: $version" -ForegroundColor Green
} catch {
    Write-Host "❌ Necesitas instalar Git primero:" -ForegroundColor Red
    Write-Host "   👉 Ve a: https://git-scm.com/download/win" -ForegroundColor White
    Write-Host "   👉 Descarga e instala" -ForegroundColor White
    Write-Host "   👉 Reinicia PowerShell" -ForegroundColor White
    exit
}

Write-Host "`n📝 PASO 2: Configurar tu nombre (solo una vez)" -ForegroundColor Yellow
$userName = git config --global user.name
if (!$userName) {
    $name = Read-Host "👤 ¿Cuál es tu nombre completo?"
    $email = Read-Host "📧 ¿Cuál es tu email?"
    
    git config --global user.name "$name"
    git config --global user.email "$email"
    
    Write-Host "✅ Configurado: $name <$email>" -ForegroundColor Green
} else {
    Write-Host "✅ Ya configurado: $userName" -ForegroundColor Green
}

Write-Host "`n📝 PASO 3: Los 5 comandos mágicos" -ForegroundColor Yellow
Write-Host @"

🎯 COMANDOS BÁSICOS (solo estos 5):

1️⃣  git init                    # Empezar a usar Git (solo una vez)
2️⃣  git add .                   # "Oye Git, guarda TODOS los archivos"
3️⃣  git commit -m "mensaje"     # "Crea una versión con este mensaje"
4️⃣  git tag v1.0.0              # "Marca esta versión como v1.0.0"
5️⃣  git log --oneline           # "Muéstrame todas las versiones"

💡 EXTRA (si quieres GitHub):
6️⃣  git remote add origin https://github.com/tu-usuario/tu-repo.git
7️⃣  git push -u origin main     # Subir a GitHub

"@ -ForegroundColor Cyan

Write-Host "`n🤔 ¿Quieres que configure Git automáticamente? (y/n)" -ForegroundColor Yellow
$auto = Read-Host

if ($auto -eq 'y' -or $auto -eq 'Y') {
    Write-Host "`n🚀 Configurando Git automáticamente..." -ForegroundColor Blue
    
    # Paso 1: Inicializar
    if (!(Test-Path ".git")) {
        git init
        Write-Host "✅ Git inicializado" -ForegroundColor Green
    }
    
    # Paso 2: Agregar archivos
    git add .
    Write-Host "✅ Archivos agregados" -ForegroundColor Green
    
    # Paso 3: Primer commit
    git commit -m "🚀 Primera versión - Bot Trading v1.0.0 completo"
    Write-Host "✅ Primera versión creada" -ForegroundColor Green
    
    # Paso 4: Tag
    git tag v1.0.0
    Write-Host "✅ Tag v1.0.0 creado" -ForegroundColor Green
    
    Write-Host "`n🎉 ¡LISTO! Tu bot ya tiene versionado Git" -ForegroundColor Green
    Write-Host "📊 Puedes ver tus versiones con: git log --oneline" -ForegroundColor Cyan
}

Write-Host "`n📚 CHEAT SHEET - Copia y pega estos comandos:" -ForegroundColor Yellow
Write-Host @"

📋 CREAR NUEVA VERSIÓN (cada vez que hagas cambios):
   git add .
   git commit -m "🔄 Versión 1.1.0 - Agregué nueva función"
   git tag v1.1.0

📋 VER TODAS TUS VERSIONES:
   git log --oneline

📋 VOLVER A UNA VERSIÓN ANTERIOR:
   git checkout v1.0.0

📋 VOLVER A LA ÚLTIMA VERSIÓN:
   git checkout main

"@ -ForegroundColor White

Write-Host "🎯 ¡Eso es TODO lo que necesitas saber de Git! 😊" -ForegroundColor Green
