# Git FACIL - Bot Trading Binance
# Solo los 5 comandos que necesitas saber

Write-Host "Git SUPER FACIL - Solo 5 Comandos" -ForegroundColor Green
Write-Host "=" * 50 -ForegroundColor Green

Write-Host "`nPASO 1: Tienes Git instalado?" -ForegroundColor Yellow
try {
    $version = git --version
    Write-Host "Git esta instalado: $version" -ForegroundColor Green
} catch {
    Write-Host "Necesitas instalar Git primero:" -ForegroundColor Red
    Write-Host "   Ve a: https://git-scm.com/download/win" -ForegroundColor White
    Write-Host "   Descarga e instala" -ForegroundColor White
    Write-Host "   Reinicia PowerShell" -ForegroundColor White
    exit
}

Write-Host "`nPASO 2: Configurar tu nombre (solo una vez)" -ForegroundColor Yellow
$userName = git config --global user.name
if (!$userName) {
    $name = Read-Host "Cual es tu nombre completo?"
    $email = Read-Host "Cual es tu email?"
    
    git config --global user.name "$name"
    git config --global user.email "$email"
    
    Write-Host "Configurado: $name <$email>" -ForegroundColor Green
} else {
    Write-Host "Ya configurado: $userName" -ForegroundColor Green
}

Write-Host "`nPASO 3: Los 5 comandos magicos" -ForegroundColor Yellow
Write-Host "
COMANDOS BASICOS (solo estos 5):

1. git init                    # Empezar a usar Git (solo una vez)
2. git add .                   # Oye Git, guarda TODOS los archivos
3. git commit -m mensaje       # Crea una version con este mensaje
4. git tag v1.0.0              # Marca esta version como v1.0.0
5. git log --oneline           # Muestrame todas las versiones

EXTRA (si quieres GitHub):
6. git remote add origin https://github.com/tu-usuario/tu-repo.git
7. git push -u origin main     # Subir a GitHub
" -ForegroundColor Cyan

Write-Host "`nQuieres que configure Git automaticamente? (y/n)" -ForegroundColor Yellow
$auto = Read-Host

if ($auto -eq "y" -or $auto -eq "Y") {
    Write-Host "`nConfigurando Git automaticamente..." -ForegroundColor Blue
    
    # Paso 1: Inicializar
    if (!(Test-Path ".git")) {
        git init
        Write-Host "Git inicializado" -ForegroundColor Green
    }
    
    # Paso 2: Agregar archivos
    git add .
    Write-Host "Archivos agregados" -ForegroundColor Green
    
    # Paso 3: Primer commit
    $commitMessage = Read-Host "Mensaje para esta version (o presiona Enter para usar mensaje por defecto)"
    if (!$commitMessage) {
        $commitMessage = "Nueva version - Bot Trading con analisis en tiempo real"
    }
    
    git commit -m "$commitMessage"
    Write-Host "Version creada" -ForegroundColor Green
    
    # Paso 4: Tag
    $tagVersion = Read-Host "Numero de version (ej: 1.0.2, o presiona Enter para v1.0.2)"
    if (!$tagVersion) {
        $tagVersion = "1.0.2"
    }
    
    git tag "v$tagVersion"
    Write-Host "Tag v$tagVersion creado" -ForegroundColor Green
    
    Write-Host "`nLISTO! Tu bot ya tiene versionado Git" -ForegroundColor Green
    Write-Host "Puedes ver tus versiones con: git log --oneline" -ForegroundColor Cyan
    
    # Mostrar el log
    Write-Host "`nTus versiones actuales:" -ForegroundColor Yellow
    git log --oneline --decorate
}

Write-Host "`nCHEAT SHEET - Comandos para el futuro:" -ForegroundColor Yellow
Write-Host "
CREAR NUEVA VERSION (cada vez que hagas cambios):
   git add .
   git commit -m 'Version 1.1.0 - Agregue nueva funcion'
   git tag v1.1.0

VER TODAS TUS VERSIONES:
   git log --oneline

VOLVER A UNA VERSION ANTERIOR:
   git checkout v1.0.0

VOLVER A LA ULTIMA VERSION:
   git checkout main
" -ForegroundColor White

Write-Host "Eso es TODO lo que necesitas saber de Git!" -ForegroundColor Green
