#!/bin/bash

# Script para inicializar y ejecutar el Trading Bot

echo "🚀 Iniciando Advanced Trading Bot..."

# Verificar si estamos en el directorio correcto
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: No se encontró requirements.txt. Ejecuta desde el directorio raíz del proyecto."
    exit 1
fi

# Crear entorno virtual si no existe
if [ ! -d "venv" ]; then
    echo "📦 Creando entorno virtual..."
    python -m venv venv
fi

# Activar entorno virtual
echo "🔧 Activando entorno virtual..."
source venv/bin/activate || venv\Scripts\activate

# Instalar dependencias de Python
echo "📥 Instalando dependencias de Python..."
pip install -r requirements.txt

# Crear directorios necesarios
mkdir -p data logs

# Verificar archivo .env
if [ ! -f ".env" ]; then
    echo "⚠️  Archivo .env no encontrado. Copiando desde .env.example..."
    cp .env.example .env 2>/dev/null || echo "❌ No se encontró .env.example"
fi

# Inicializar backend
echo "🖥️  Iniciando backend..."
cd backend
python main.py &
BACKEND_PID=$!
cd ..

# Dar tiempo al backend para iniciarse
sleep 5

# Instalar dependencias de React si no están instaladas
if [ ! -d "frontend/node_modules" ]; then
    echo "📦 Instalando dependencias de React..."
    cd frontend
    npm install
    cd ..
fi

# Iniciar frontend
echo "🌐 Iniciando frontend..."
cd frontend
npm start &
FRONTEND_PID=$!
cd ..

echo "✅ Trading Bot iniciado correctamente!"
echo "🔗 Frontend: http://localhost:3000"
echo "🔗 Backend API: http://localhost:8000"
echo "📖 Documentación API: http://localhost:8000/docs"

# Función para limpiar procesos al salir
cleanup() {
    echo "🛑 Deteniendo Trading Bot..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit 0
}

# Capturar señales para limpieza
trap cleanup SIGINT SIGTERM

# Mantener el script ejecutándose
wait
