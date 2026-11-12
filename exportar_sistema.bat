@echo off
chcp 65001 > nul
title Exportar Sistema RRHH para otra PC

echo ======================================================================
echo       HERRAMIENTA DE EXPORTACIÓN PORTABLE - SISTEMA RRHH
echo ======================================================================
echo.
echo Empaquetando sistema, base de datos y archivos en un archivo ZIP limpio...
echo.

cd /d "%~dp0"

IF EXIST ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" app\export_tool.py
) ELSE (
    python app\export_tool.py
)

echo.
pause

