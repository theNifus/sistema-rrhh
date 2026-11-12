# Horas Extras unificadas Implementation Plan

**Goal:** lista y registro comunes para extras y eventos con exportación independiente.
**Architecture:** UI combinada sobre endpoints existentes y nuevo Excel de eventos filtrado.
**Tech Stack:** FastAPI, SQLite, openpyxl, JavaScript/HTML.
**Spec:** docs/superpowers/specs/2026-11-12-extras-eventos.md

## Global Constraints
Conservar historial y permisos por sector, agente fijo desde ficha, sin porcentajes ni horas para eventos. Filtro TODO por defecto. No publicar.

## Review Focus
Permisos en exportación, período para ambos tipos, cambio de tipo con agente fijo, ids únicos y filtros vacíos.

- [x] API: filtro mensual de eventos y Excel independiente con tests de alcance.
- [x] UI: sección/lista/formulario comunes, filtros y exportaciones.
- [x] Verificar suite y navegador con datos ficticios, documentar e iniciar servidor actualizado.
