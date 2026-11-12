# Respaldos automáticos Implementation Plan

**Goal:** respaldo consistente y automático cada hora sin botón superior.
**Architecture:** servicio de snapshot/ZIP y worker servidor; API de estado administrativa y vista Configuración.
**Tech Stack:** FastAPI, threading, sqlite3, zipfile, JavaScript.
**Spec:** docs/superpowers/specs/2026-11-12-respaldos-automaticos.md

## Global Constraints
No borrar copias manuales anteriores. Retención automática 10 copias por destino, solo tras nueva copia válida. No usar navegador como reloj ni registrar secretos.

## Review Focus
Reinicios, fallo de Drive, snapshot con WAL, archivos incompletos y detención de worker.

### Servicio y programación
- [x] Pruebas con reloj controlado y archivos temporales.
- [x] Servicio y worker, persistencia de horario y estado, API administrativa.

### Interfaz e integración
- [x] Quitar botón superior y mostrar frecuencia, última/próxima copia y fallos en Configuración.
- [x] Iniciar/detener worker con servidor; reiniciar solo tras pruebas y verificar copia inicial local.
- [x] Ejecutar suite y documentar evidencia y límites.
