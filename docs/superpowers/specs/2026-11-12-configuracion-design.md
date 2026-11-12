# Configuración e información por usuario

## Enmienda final — botón Modificar

Por nuevo pedido del usuario, cada base permite Modificar sus tres campos mediante PUT administrativo, además de Eliminar. Al cambiar nombre se actualizan sus asignaciones en agentes y cuentas dentro de una transacción sin alterar identidad/historial. El enlace del nombre abre solo lectura. Crear no debe reutilizar el id de una edición previa. Actualizar opciones de filtros y lista de usuarios tras guardar. Esta enmienda prevalece sobre la retirada de PUT documentada a continuación.

## Enmienda posterior aprobada — fichas de bases y paletas

El usuario reemplazó el editor de renombrado/activación por alta y eliminación. Alta en modal con nombre, ubicación y observaciones; consulta al pulsar nombre en ficha de solo lectura. Eliminar solo sin asignaciones, comprobando también normalización de datos heredados. No se ofrece PUT de edición. Campos nuevos vacíos para registros previos. Apariencia global estilizada con cinco botones de paleta y selección de guardado inmediato, más vista previa de logo. Esta enmienda prevalece sobre los puntos anteriores de renombrado/desactivación.

Diseño aprobado mediante «procedamos» tras la definición de permisos por sector.

## Alcance
- Renombrar Drive, IA & Exportar a Configuración, conservando sus funciones.
- Administrador configura un estilo global (azul, verde, violeta, gris, claro), logo de empresa y bases operativas con nombres propios. Imagen aportada como logo inicial; no modificarla artísticamente.
- Bases: crear, renombrar y desactivar conservando relaciones e historial. No eliminar datos asociados. Nuevos agentes eligen bases activas; registros existentes mantienen su base desactivada.
- Usuarios: administrador o usuario con mapa sector -> oculto/lectura/editar. EDITAR incluye consultar, crear y modificar; eliminación solo administrador. El administrador conserva acceso total.
- Cada solicitud obtiene permisos del usuario actual de la base. Ninguna selección del cliente amplía sus permisos. Filtrar personal, totales, licencias, extras, eventos, documentos, exportaciones y contexto Gemini; bloquear acceso directo fuera de alcance.
- Configuración global, API keys, exportación completa y respaldos completos exclusivamente administrador. Usuarios comunes acceden únicamente a su perfil y datos permitidos.
- Usuarios anteriores mantienen acceso equivalente por rol hasta asignarles un mapa explícito. Un mapa vacío no concede datos. El mapa no concede escritura fuera de sus sectores; cambiar sector requiere edición del origen y destino.
- Adjuntos autenticados sin claves ni tokens en URLs. No exponer archivos sin sesión. No introducir sincronización de datos ni reglas nuevas de licencias.

## Enfoque
Se conserva FastAPI/SQLite/frontend actual y se añade política central por sector. Se descartan permisos solo visuales por ser eludibles. Los datos de configuración persisten localmente y la migración conserva usuarios y datos con copia previa. Cambios locales, sin publicar ni desplegar en oficina.

## Verificación
Pruebas con dos identidades y sectores diferentes, solicitud directa, revocación en sesión abierta, cambio de sector, archivos y exportación. Navegador para estilos/logo/bases y controles de solo lectura. Repetir suite existente y documentar límites.
