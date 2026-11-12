# Respaldo automático cada hora

Pedido: eliminar botón Backup superior y no depender de copias manuales.

- Proceso del servidor, una copia cada 3600 segundos mientras funcione. Sin navegador abierto. Primera copia automática al arrancar si no hay ninguna; si existe una reciente, respetar su vencimiento. Tras apagado, hacer una al volver si venció; no simular copias durante apagado.
- SQLite mediante API de backup, no copiar el archivo abierto. ZIP con snapshot rrhh.db, manifiesto y adjuntos/logo (storage/documents y branding; no temporales). Archivo temporal y publicación atómica después de validar ZIP; nunca reemplazar un respaldo válido por uno incompleto.
- Copiar ZIP terminado a carpeta Drive configurada. Copia local independiente del resultado de Drive. No afirmar que subir a esa carpeta garantiza sincronización en la nube. Si la carpeta falla, mostrarlo y reintentar envío sin perder copia local.
- Retención inicial adoptada: solo últimos 10 respaldos automáticos válidos, prefijo distinguible, limpieza después de crear nueva copia válida y en cada destino solo después de copia exitosa. No borrar respaldos manuales anteriores ni archivos ajenos.
- Bloquear ejecuciones concurrentes del generador; preservar programación frente a reinicio. Detener worker al cerrar servidor.
- UI: quitar botón superior; Configuración muestra automático activo, frecuencia, última/próxima, destino y fallos. Copia manual adicional opcional puede permanecer en Configuración. Acceso administrativo para estado/destino/descargas.
- Pruebas con SQLite y archivos temporales: vencimiento sin esperar una hora, reinicios, consistencia snapshot, fallo/copia Drive, retención sin eliminar manuales, no borrar último bueno ante error.
- No modificar datos de agentes ni reglas de licencias; no publicar en GitHub.
