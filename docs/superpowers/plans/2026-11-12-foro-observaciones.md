# Foro de Observaciones Implementation Plan

**Goal:** foro general con temas, respuestas cronológicas e indicadores de lectura por cuenta.
**Architecture:** nuevas tablas SQLite y router autenticado; frontend independiente con paginación y actualización cada 30 segundos.
**Tech Stack:** FastAPI, SQLAlchemy, SQLite, JS/HTML/CSS.
**Spec:** docs/superpowers/specs/2026-11-12-foro-observaciones.md

## Global Constraints
General para cuentas activas autenticadas, autor del servidor, lectura individual, sin borrar historial ni publicar.

## Review Focus
Lectura entre cuentas, respuestas concurrentes, autor eliminado, sesión cambiada, texto no confiable y temas antiguos.

- [x] Modelos y API con pruebas de foro, autores y cursores de lectura.
- [x] Navegación/listado/detalle/formularios, indicadores y limpieza de estado.
- [x] Suite y navegador con dos cuentas, docs y servidor actualizado.
