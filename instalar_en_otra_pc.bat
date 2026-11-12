@echo off
chcp 65001 > nul
title Instalador y Lanzador - Sistema RRHH

echo ======================================================================
echo           SISTEMA INTEGRAL DE RRHH - INSTALACIÓN EN ESTA PC
echo ======================================================================
echo.

cd /d "%~dp0"

echo [1/3] Verificando instalación de Python...
where python >nul 2>nul
IF %ERRORLEVEL% NEQ 0 (
    echo.
    echo ❌ ERROR: No se encontró Python instalado en esta computadora.
    echo Por favor, instala Python 3.10 o superior desde https://www.python.org/
    echo Asegúrate de marcar la casilla "Add python.exe to PATH" durante la instalación.
    echo.
    pause
    exit /b
)

echo [2/3] Configurando entorno virtual e instalando librerías necesarias...
IF NOT EXIST ".venv\Scripts\python.exe" (
    echo Creando entorno virtual .venv...
    python -m venv .venv
)

echo Actualizando dependencias de RRHH...
".venv\Scripts\python.exe" -m pip install -q -r requirements.txt

echo.
echo [3/3] Iniciando el servidor local y abriendo el navegador...
echo.

".venv\Scripts\python.exe" main.py

pause

