#!/usr/bin/env python3
"""
Servidor de desarrollo para el Trading Bot
"""
import sys
import os

# Añadir el directorio backend al Python path
sys.path.insert(0, os.path.dirname(__file__))

# Importar y ejecutar el servidor
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
