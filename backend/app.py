#!/usr/bin/env python3
"""
App principal - Punto de entrada del Trading Bot Backend
Mantiene compatibilidad con 'python app.py'
"""
import sys
import os

# Añadir el directorio backend al Python path
sys.path.insert(0, os.path.dirname(__file__))

# Importar y ejecutar el servidor principal
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
