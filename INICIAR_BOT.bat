@echo off
title Bot Trading - Iniciador Unico
echo.
echo ==========================================
echo    BOT TRADING - INICIADOR SIMPLE
echo ==========================================
echo.

REM Verificar archivos
if not exist "backend\main.py" (
    echo ERROR: Archivos del bot no encontrados
    echo Ejecuta desde el directorio correcto
    pause
    exit /b 1
)

echo Iniciando con PowerShell...
powershell.exe -ExecutionPolicy Bypass -File "INICIAR_BOT.ps1"

pause
