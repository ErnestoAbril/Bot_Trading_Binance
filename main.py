#!/usr/bin/env python3
"""
Advanced Multi-Platform Trading Bot - EMA Cross Strategy
Main entry point for the trading bot application
"""

import sys
import os
import argparse
import asyncio
import subprocess
from pathlib import Path

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description='Advanced Trading Bot - EMA Cross Strategy')
    parser.add_argument('--backend-only', action='store_true', help='Run backend only')
    parser.add_argument('--frontend-only', action='store_true', help='Run frontend only')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    parser.add_argument('--port', type=int, default=8000, help='Backend port')
    return parser.parse_args()

def check_requirements():
    """Check if all requirements are met"""
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 o superior es requerido")
        return False
    
    # Check if we're in the right directory
    if not Path("requirements.txt").exists():
        print("❌ No se encontró requirements.txt. Ejecuta desde el directorio raíz del proyecto.")
        return False
    
    # Check if .env exists
    if not Path(".env").exists():
        print("⚠️  Archivo .env no encontrado. Asegúrate de configurar tus credenciales API.")
        return False
    
    return True

def run_backend(port=8000, debug=False):
    """Run the backend server"""
    print("�️  Iniciando backend...")
    
    os.chdir("backend")
    cmd = [
        sys.executable, "main.py"
    ]
    
    if debug:
        os.environ['DEBUG'] = 'True'
    
    try:
        return subprocess.run(cmd)
    except KeyboardInterrupt:
        print("🛑 Backend detenido por el usuario")
        return None

def run_frontend():
    """Run the frontend development server"""
    print("🌐 Iniciando frontend...")
    
    os.chdir("frontend")
    
    # Check if node_modules exists
    if not Path("node_modules").exists():
        print("📦 Instalando dependencias de React...")
        subprocess.run(["npm", "install"], check=True)
    
    try:
        return subprocess.run(["npm", "start"])
    except KeyboardInterrupt:
        print("🛑 Frontend detenido por el usuario")
        return None

async def run_both(port=8000, debug=False):
    """Run both backend and frontend"""
    print("� Iniciando Trading Bot completo...")
    
    # Start backend in background
    backend_process = subprocess.Popen([
        sys.executable, "backend/main.py"
    ])
    
    # Wait a bit for backend to start
    await asyncio.sleep(3)
    
    # Start frontend
    os.chdir("frontend")
    
    if not Path("node_modules").exists():
        print("📦 Instalando dependencias de React...")
        subprocess.run(["npm", "install"], check=True)
    
    try:
        frontend_process = subprocess.Popen(["npm", "start"])
        
        print("✅ Trading Bot iniciado correctamente!")
        print("🔗 Frontend: http://localhost:3000")
        print(f"🔗 Backend API: http://localhost:{port}")
        print(f"📖 Documentación API: http://localhost:{port}/docs")
        print("\n⚠️  Asegúrate de configurar tus credenciales API en el archivo .env")
        print("� Presiona Ctrl+C para detener el bot")
        
        # Wait for processes
        while True:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("\n🛑 Deteniendo Trading Bot...")
        backend_process.terminate()
        frontend_process.terminate()
        
        # Wait for processes to terminate
        backend_process.wait()
        frontend_process.wait()
        
        print("✅ Trading Bot detenido correctamente")

def main():
    """Main function"""
    args = parse_arguments()
    
    print("🚀 Advanced Trading Bot - EMA Cross Strategy")
    print("=" * 50)
    
    if not check_requirements():
        sys.exit(1)
    
    try:
        if args.backend_only:
            run_backend(args.port, args.debug)
        elif args.frontend_only:
            run_frontend()
        else:
            asyncio.run(run_both(args.port, args.debug))
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
