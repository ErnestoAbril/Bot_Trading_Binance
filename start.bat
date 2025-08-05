@echo off
echo 🚀 Iniciando Advanced Trading Bot...

REM Verificar si estamos en el directorio correcto
if not exist "requirements.txt" (
    echo ❌ Error: No se encontró requirements.txt. Ejecuta desde el directorio raíz del proyecto.
    pause
    exit /b 1
)

REM Crear entorno virtual si no existe
if not exist "venv" (
    echo 📦 Creando entorno virtual...
    python -m venv venv
)

REM Activar entorno virtual
echo 🔧 Activando entorno virtual...
call venv\Scripts\activate.bat

REM Instalar dependencias de Python
echo 📥 Instalando dependencias de Python...
pip install -r requirements.txt

REM Crear directorios necesarios
if not exist "data" mkdir data
if not exist "logs" mkdir logs

REM Verificar archivo .env
if not exist ".env" (
    echo ⚠️  Archivo .env no encontrado. Por favor configura tus credenciales API.
    echo Creando archivo .env desde template...
    copy .env.example .env 2>nul || echo Configura manualmente el archivo .env
)

REM Inicializar backend en una nueva ventana
echo 🖥️  Iniciando backend...
start "Trading Bot Backend" cmd /k "cd backend && python main.py"

REM Dar tiempo al backend para iniciarse
timeout /t 5 /nobreak > nul

REM Verificar si Node.js está instalado
where node >nul 2>nul
if errorlevel 1 (
    echo ❌ Node.js no está instalado. Por favor instala Node.js desde https://nodejs.org/
    pause
    exit /b 1
)

REM Instalar dependencias de React si no están instaladas
if not exist "frontend\node_modules" (
    echo 📦 Instalando dependencias de React...
    cd frontend
    npm install
    cd ..
)

REM Iniciar frontend en una nueva ventana
echo 🌐 Iniciando frontend...
start "Trading Bot Frontend" cmd /k "cd frontend && npm start"

echo ✅ Trading Bot iniciado correctamente!
echo 🔗 Frontend: http://localhost:3000
echo 🔗 Backend API: http://localhost:8000
echo 📖 Documentación API: http://localhost:8000/docs
echo.
echo ⚠️  Asegúrate de configurar tus credenciales API en el archivo .env
echo 📝 Presiona cualquier tecla para cerrar este script (los servicios seguirán ejecutándose)
pause > nul
