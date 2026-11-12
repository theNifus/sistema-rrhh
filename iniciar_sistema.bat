@echo off
chcp 65001 > nul
title Sistema de Gestion y Consulta de RRHH

echo ======================================================================
echo          SISTEMA INTEGRAL DE GESTIÓN Y CONSULTA DE RRHH
echo ======================================================================
echo.
echo Iniciando servidor local y abriendo el navegador...
echo.

cd /d "%~dp0"

IF EXIST ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" main.py
) ELSE (
    python main.py
)

pause

