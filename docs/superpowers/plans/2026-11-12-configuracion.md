# Configuración Implementation Plan

**Goal:** Configuración adaptable y permisos efectivos por sector para cada usuario.
**Architecture:** Política central por usuario, configuración persistida en SQLite y frontend que consume el perfil vigente; validaciones en servidor.
**Tech Stack:** FastAPI, SQLAlchemy, SQLite, HTML/JS/CSS.
**Spec:** docs/superpowers/specs/2026-11-12-configuracion-design.md

## Global Constraints
No borrar datos ni exponer secretos. Conservar cambios locales anteriores. Oculto/lectura/editar por sector; administrador único autorizado para borrar y configuración global. No publicar.

## Review Focus
Acceso directo por ID/archivo; totales y Gemini filtrados; revocación con token existente; último admin; bases inactivas e historial.

### 1. Política de permisos y API de usuarios
- [x] Crear pruebas de autorización con base temporal.
- [x] Añadir mapa sector_permissions, migración idempotente con respaldo y política central.
- [x] Aplicar política a todas las rutas de datos, archivos, informes y contexto IA.
- [x] Verificar consultas y escrituras cruzadas, revocación y último administrador.

### 2. Configuración persistente
- [x] Probar validación admin, estilos, imágenes y bases.
- [x] API /api/configuration: apariencia, logo, bases y sectores; preservar historial y nombres al renombrar.
- [x] Incorporar router y logo inicial.

### 3. Interfaz
- [x] Renombrar sección y añadir estilos, logo, editor de bases y permisos por sector en usuarios.
- [x] Aplicar apariencia guardada y ocultar/deshabilitar acciones según usuario y sector.
- [x] Cargar adjuntos autenticados y no permitir datos restringidos por IA/exportación.

### 4. Integración
- [x] Ejecutar pytest y verificaciones de sintaxis.
- [x] Probar en navegador dos cuentas, apariencia y bases, sin alterar datos reales.
- [x] Registrar cambios en contexto y estado, límites y resultados.
