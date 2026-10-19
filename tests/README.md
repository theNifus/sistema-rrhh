# Pruebas locales

Instalar `requirements-dev.txt` en un entorno virtual de Python. Ejecutar desde la raíz:

```powershell
python -m pytest -q
```

Las pruebas de API usan una base SQLite temporal y agentes ficticios. Comprueban alta sin legajo, DNI válido y único, campos de oficina, alerta de vencimiento, permisos RRHH y conservación del historial al cambiar el legajo. Las pruebas de migración usan copias temporales del esquema anterior.

## Recorrido de navegador

`ui_smoke.cjs` requiere Node.js, el paquete `playwright` disponible para `require` y Chrome instalado (o `RRHH_TEST_BROWSER` con el ejecutable de otro Chromium). Ejecutarlo solo contra una copia de prueba de la aplicación, con los usuarios predeterminados. No apunta a la instalación de oficina.

En esa copia, iniciar:

```powershell
python -m uvicorn main:app --host 127.0.0.1 --port 8765
```

En otra terminal:

```powershell
node tests/ui_smoke.cjs
```

Puede configurarse otra URL local mediante `RRHH_TEST_URL`. El recorrido inicia sesión como RRHH, crea un agente ficticio, busca por DNI, abre la ficha, carga extra y evento y modifica el legajo. Al finalizar intenta eliminar ese agente con el administrador de prueba. No usar credenciales ni datos reales.

## Actualización de una instalación existente

El arranque y `python -m app.migrate_db` ejecutan la migración de identidad. Se conserva una copia `data/rrhh.antes-identidad-<fecha>.db` antes de cambios, se admite legajo vacío y se conservan los ids internos de eventos, extras y demás relaciones.

Si se detectan DNI inválidos o duplicados al quitar puntos/espacios, la migración se detiene sin fusionar agentes. Revisar esos registros antes de reintentar. Las carpetas de documentos continúan usando ids técnicos internos.

No se importan automáticamente los 95 agentes del Excel. Sigue pendiente cotejar nombres completos y datos faltantes, además de la tabla de licencia anual y su cálculo.
