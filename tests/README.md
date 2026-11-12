# Pruebas locales

## Foro general de Observaciones

test_forum.py verifica autenticación/estado activo, participación de cuentas con mapa de sectores vacío, autor desde sesión, autores históricos, orden/paginación y lectura individual con cursores que no consumen respuestas posteriores a la consulta. forum_ui_smoke.cjs usa Node/Chrome de prueba contra copia desechable en 127.0.0.1:8766 con depuración Chrome en 9223; publica datos ficticios con RRHH/administrador/consulta y prueba réplicas, contador, texto seguro, borrador y logout. No ejecutarlo en la instalación de trabajo.

## Horas Extras y Eventos unificados

test_events_export.py verifica filtro mensual, calendario, exportación exclusiva de eventos, permisos y celdas seguras. activities_ui_smoke.cjs usa Node/WebSocket y Chrome en 127.0.0.1:9223 contra copia desechable en 127.0.0.1:8766: crea un agente ficticio, registra ambos tipos desde formulario común, prueba TODO/EXTRAS/EVENTOS, agente fijo al cambiar tipo y exportaciones. No ejecutarlo contra instalación de oficina. El recorrido Playwright ui_smoke.cjs se adaptó al mismo formulario.

## Respaldos automáticos

test_automatic_backups.py usa SQLite, carpetas temporales y reloj controlado: no espera una hora ni modifica respaldos reales. Verifica snapshot WAL, integridad/publicación, retención de solo automáticos, fallos y reintentos de Drive tras varias horas y reinicio, cancelación/reinicio del worker, concurrencia, validación en caché y ZIP64 con límite simulado. El servidor de una copia desechable debe generar su primer ZIP automático sin navegador; /api/backup/config muestra automatic y solo permite acceso administrativo.

## Configuración y permisos por sector (12/11/2026)

Último ajuste: Modificar vuelve a estar disponible, separado de la ficha de solo lectura. Las pruebas de edición verifican que se conservan ids, historial y asignaciones de empleados/cuentas al cambiar nombre, y que no se admiten nombres duplicados ni edición por usuarios comunes. El recorrido de navegador comprueba también la dirección actualizada y el filtro con el nombre nuevo.

Actualización de bases: alta con nombre/ubicación/observaciones, ficha de consulta y eliminación administrativa sin asignaciones. Se retiró el renombrado de la API y se conservan los registros/historial existentes. Las pruebas cubren que una base usada no se borre (también nombres heredados con espacios/mayúsculas), y que una base eliminada no se regenere. Los scripts de navegador usan botones de paleta, modal de alta, ficha de solo lectura y borrado en lugar del flujo anterior de renombrado/desactivación.

La suite incluye test_configuration.py y test_sector_permissions.py: configuración solo administrador, imágenes válidas, conservación de relaciones al renombrar bases, bases inactivas, mapas de permisos, acceso por ID/archivos, Excel/contexto IA filtrados, revocación con el mismo token y migración con respaldo.

configuration_ui_smoke.cjs y configuration_appearance_smoke.cjs usan Node con WebSocket nativo (Node 22 o posterior) y un Chrome de prueba con depuración en 127.0.0.1:9223. Se ejecutan, en ese orden, contra una **copia desechable recién inicializada**, servida en 127.0.0.1:8766. Crean registros ficticios y cambian configuración de esa copia. Nunca apuntarlos a la instalación de trabajo. El segundo script reutiliza los datos del primero; para repetir ambos, preparar otra copia vacía.

Los scripts comprueban la configuración desde el navegador, cinco paletas distintas, logo, bases, alta de usuario por sector, texto HTML guardado seguro, datos ocultos, revocación sin navegar y conservación de formularios cuando los permisos no cambian. No realizan consultas externas a Gemini ni usan datos reales.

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

## Estado laboral

La suite también verifica que INACTIVO conserve observaciones e historial y rechace nuevas extras/eventos/licencias. Las licencias vigentes no cambian la condición ACTIVO del agente. La migración adapta Licencia y Baja a los dos estados laborales sin borrar datos.

El recorrido de navegador comprueba los colores verde/rojo, cambio de estado desde la ficha y que los inactivos no estén en el selector de nuevas extras. La limpieza de datos ficticios no se ejecuta como parte de este cambio.

## Licencias por contexto

El recorrido de navegador también verifica que desde la ficha no se pueda cambiar de agente y que el ID capturado se use al guardar aunque se altere el selector oculto. Comprueba las tres opciones de tipo de licencia y que el buscador y el selector reaparezcan al abrir desde la pantalla general. La API verifica carga efectiva de licencias por RRHH.

