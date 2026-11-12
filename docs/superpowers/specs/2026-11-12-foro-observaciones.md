# Foro general de observaciones

El usuario confirmó observaciones generales, estilo foro. Acceso lateral entre Horas Extras y Reportes.

- Todas las cuentas activas autenticadas pueden leer, crear temas y responder, con independencia de permisos sobre personal. Ninguna lectura/escritura anónima.
- Tema con título y mensaje; autor y fecha/hora son del servidor y usuario autenticado, no ingresados por cliente. Conservar nombre/usuario del autor histórico si la cuenta luego se elimina.
- Conversaciones ordenadas por última actividad; respuesta nueva a tema antiguo lo devuelve arriba. Fechas originales preservadas, respuestas cronológicas dentro del tema.
- Indicadores por usuario de temas/mensajes sin leer, incluidas réplicas nuevas. Abrir un tema marca solo los mensajes efectivamente recibidos, sin consumir respuestas que lleguen entre consulta y confirmación. Leer en una cuenta no marca para otras.
- Actualización visible cada 30 segundos, sin WebSocket. No enviar datos del personal ni de temas al asistente IA automáticamente.
- UI: Nueva observación abre formulario título/mensaje; listado de temas paginado; detalle con respuestas y cuadro para responder. Texto plano seguro, fechas convertidas a hora local del navegador. Mantener ancho/altura lateral actuales.
- Estados de foro deben limpiarse al cambiar sesión/permisos y las respuestas antiguas no pueden repoblar DOM tras logout. General no significa público fuera de la app.
- Primer alcance crear/leer/responder; sin adjuntos ni nuevas reglas de personal. Tablas nuevas mediante create_all, sin borrar datos existentes. Datos incluidos en backup SQLite existente.
- Tests de autenticación, autor real, orden/replies, unread por cuenta, confirmación de lectura sin carreras y autor conservado al borrar cuenta. Navegador con cuentas distintas y texto HTML como texto.

Ampliación confirmada: eliminación de temas completos exclusiva del administrador, con confirmación y autorización en servidor. Borrado lógico para preservar identificadores; excluye tema y respuestas de vistas y contadores.
