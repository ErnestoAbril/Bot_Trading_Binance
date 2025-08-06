# 🔧 Script de Configuración Inicial de Git
# Ejecutar después de instalar Git

# Configuración básica de Git
Write-Host "🚀 Configurando Git para Bot Trading Binance..." -ForegroundColor Green

# Solicitar información del usuario
$userName = Read-Host "👤 Ingresa tu nombre completo"
$userEmail = Read-Host "📧 Ingresa tu email"

# Configurar Git globalmente
git config --global user.name "$userName"
git config --global user.email "$userEmail"
git config --global init.defaultBranch main
git config --global core.autocrlf true
git config --global pull.rebase false

Write-Host "✅ Git configurado correctamente" -ForegroundColor Green

# Mostrar configuración
Write-Host "📋 Configuración actual:" -ForegroundColor Cyan
git config --list --global

Write-Host "🎯 Listo para inicializar repositorio Git" -ForegroundColor Yellow
