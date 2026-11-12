# 📋 Estado del Proyecto: RRHH SIES VI — prioridad local

### Pendiente confirmado — catálogo configurable de tipos de licencias

- Para el próximo cambio, reducir el ancho del cuadro Bases operativas en Configuración y colocar a su lado un cuadro «Tipos de licencias». En pantallas pequeñas, apilarlos para conservar legibilidad.
- Permitir administrar los tipos de licencias disponibles en la aplicación desde ese catálogo. Las opciones de la pestaña Licencias deben tomar los tipos configurados, sin listas fijas independientes.
- Preservar las licencias históricas cuando se modifique el catálogo; resolver el tratamiento de tipos en uso al implementar, evitando pérdida de registros existentes.
- Solicitud anotada para una próxima implementación; no se modifica todavía la interfaz ni la base de datos.

### 12/11/2026 — ícono de Configuración

- El acceso Configuración de la barra lateral utiliza un engranaje en lugar del logo de Drive. Verificado en plantilla.

### 12/11/2026 — nombre de empresa y limpieza de Configuración

- Retirado el bloque «100% Portable / Exportar ZIP Completo» de Configuración.
- Apariencia global permite al administrador guardar un nombre de empresa (1–100 caracteres), visible en el título lateral y pestaña del navegador. Predeterminado RRHH Operativo. Persiste independientemente de paleta y logo; texto presentado con textContent.
- Verificación: prueba de persistencia, validación y permisos del nombre; sintaxis JavaScript y suite completa.

### 12/11/2026 — eliminación de temas exclusiva del administrador

- Solo el administrador dispone de «Eliminar tema» en el listado y detalle, con confirmación. El servidor rechaza a cualquier otro perfil, incluido el autor.
- Se retira el tema con todas sus respuestas de consultas y contadores para todas las cuentas. Borrado lógico con identificadores preservados; una vista abierta se cierra al detectar que el tema ya no está disponible.
- Verificación: 72 pruebas aprobadas y recorrido Chrome en una copia desechable, incluyendo cancelación, confirmación y bloqueo de usuarios comunes. No se eliminaron temas de la instalación de trabajo.

### 12/11/2026 — foro general de Observaciones

- Nuevo acceso Observaciones entre Horas Extras y Reportes. Foro general para todas las cuentas activas autenticadas, independiente de permisos del personal: temas con título/mensaje y respuestas dentro de cada tema.
- Autor histórico (nombre/usuario) y fecha/hora registrados desde sesión/servidor; texto plano seguro y fechas presentadas según navegador. Los nombres históricos se conservan si se elimina una cuenta.
- Temas ordenados por última actividad, por lo que responder un tema antiguo lo devuelve arriba. Respuestas cronológicas dentro del tema, manteniendo fecha original. Listado paginado de 20 temas.
- Contador de temas sin leer por cuenta en el menú y marcas Nuevo tema/Nueva respuesta. Confirmación de lectura por cursor monotónico: leer con una cuenta no marca para otra ni consume una respuesta que llegue después de consultar el tema. Las respuestas propias no ocultan respuestas ajenas aún no leídas.
- Consulta de novedades cada 30 segundos mientras la página está visible y al recuperar foco. Actualizar no borra borradores; se limpian contenido/estado al salir o cambiar sesión, y las respuestas antiguas no repueblan la vista. Sin WebSocket ni notificaciones externas.
- Tres tablas nuevas (forum_topics, forum_replies, forum_reads) mediante create_all, sin modificar tablas de personal. Foro incluido en los respaldos de SQLite existentes. No se introdujeron adjuntos, edición ni eliminación de mensajes en esta primera entrega.
- Verificación: 71 pruebas pytest aprobadas, 191 avisos de deprecación; sintaxis JS. Pruebas de autenticación/revocación, acceso general aun con mapa vacío, autor real/histórico, paginación/orden, lectura entre cuentas y carrera de nuevas respuestas. Chrome en copia desechable con RRHH, administrador y consulta: publicar/responder, mover tema antiguo arriba, contador individual, borrador conservado, texto HTML tratado como texto y limpieza al salir. Diseño revisado a 1366x900. Revisión independiente sin bloqueos.
- Nuevo recorrido tests/forum_ui_smoke.cjs para copia desechable. No se publicaron mensajes de QA en la instalación de trabajo, ni cambios en GitHub. Diseño y plan en docs/superpowers/.

### 12/11/2026 — texto del botón de alta en Horas Extras

- Botón «Registrar extra o evento» renombrado a «Nuevo Registro», sin modificar su comportamiento. Verificado el texto en la plantilla.

### 12/11/2026 — Horas Extras y Eventos unificados

- Menú y título Horas Extras. Retirados acceso/sección independientes de eventos y subtítulo heredado del cómputo al 50/100%. Listado combinado por período, con tipo, agente/DNI, sector/base, horas (solo extras), detalle y archivos históricos protegidos.
- Filtro TODO / EXTRAS / EVENTOS, con TODO al entrar. El total identificado como Horas extras del período suma únicamente extras. Secuencia de carga evita resultados viejos al alternar filtros rápidamente.
- Un formulario: Tipo de registro Horas extras/Evento, agente y fecha; horas/observaciones para extras, nombre/descripción para eventos. Desde ficha conserva agente fijo al alternar tipo y no usa el selector oculto para guardar. Ambos accesos de ficha usan este formulario; sus historiales se conservan separados y se refrescan tras cargas/borrados.
- Exportar extras y Exportar eventos generan Excel separados del período elegido, independientemente del filtro visible y limitados a sectores autorizados. Añadido filtro mensual opcional a GET eventos y exportación de eventos con validación de mes/calendario y celdas de texto para evitar fórmulas inyectadas.
- Tablas/ids e historial existentes intactos, sin migración de datos ni cambios en reglas de licencias. La eliminación sigue siendo administrativa. Corregidos ids user-sector-permissions repetidos en formularios ajenos; queda solo en el formulario de usuarios.
- Verificación: 67 pruebas pytest aprobadas (154 avisos de deprecación), incluidos 12 casos nuevos de períodos/Excel/permisos. Sintaxis JavaScript verificada. Chrome en copia desechable: extra y evento desde formulario común, filtros, TODO por defecto al volver, cambio de tipo con agente fijo y selector oculto manipulado, dos exportaciones. Captura revisada a 1366x900. Revisión independiente sin bloqueos.
- Scripts actualizados: tests/ui_smoke.cjs y nuevo tests/activities_ui_smoke.cjs (solo copia desechable). No se cargaron registros de QA en la instalación de trabajo ni se publicó en GitHub.

### 12/11/2026 — alineación de Usuarios por Sector

- Cuadro de usuarios extendido hasta el borde inferior de Sincronización/respaldos. El historial queda en la siguiente fila del grid, fuera del bloque izquierdo que determina esa altura.
- En escritorio la lista utiliza la altura disponible con desplazamiento interno; en pantallas angostas conserva el apilado y límite de lista previos. Sin cambios funcionales ni de datos.
- Verificación real en Chrome a 1920, 1366 y 1024 px: bordes inferiores iguales (diferencia menor a 1 px); historial por debajo. También comprobada visibilidad a 800 px. No se repitió la suite por ser solo presentación.

### 12/11/2026 — respaldo automático por hora

- Pedido del usuario: quitar el botón Backup superior y dejar de depender de copias manuales. Worker del servidor genera una copia automática inicial si no existe y cada 3600 segundos; consulta vencimiento cada minuto, respeta una copia reciente tras reiniciar y genera una al volver si ya venció. No requiere navegador abierto. No funciona con PC/servidor apagados.
- SQLite mediante backup API en modo de lectura, incluye WAL confirmado y comprueba quick_check. ZIP con rrhh.db, manifiesto y archivos de documentos/logo; excluye storage/temp. Publicación atómica y validación ZIP, con soporte ZIP64 para archivos grandes. No se afirma snapshot transaccional global de todos los adjuntos mientras se modifican simultáneamente.
- Copia a carpeta Drive configurada por archivo temporal y renombrado final. Si no está disponible, conserva respaldo local y reintenta todas las copias automáticas locales retenidas pendientes; recupera la cola tras reinicio. Copiar a carpeta no confirma que Google Drive para PC haya terminado la subida a nube.
- Retención inicial 10 copias automáticas válidas por destino, identificadas por prefijo, fecha y manifiesto. Se limpia solo después de generar/publicar una nueva válida; manuales anteriores y archivos ajenos no se eliminan. Errores de limpieza no impiden copiar el nuevo respaldo a Drive. Caché de validación por ruta/tamaño/mtime evita releer ZIP sin cambios constantemente.
- Ejecuciones concurrentes serializadas en el proceso local. Apagado cooperativo durante snapshot/compresión/copia; espera la terminación del worker y permite reiniciar sin dejar tareas detenidas ni publicar ZIP incompleto.
- Configuración muestra automático por hora, última/próxima copia y fallos/reintento Drive. Botón superior retirado; se conserva copia adicional manual opcional en Configuración. Estado/historial/descargas siguen restringidos al administrador.
- Verificación: 55 pruebas pytest aprobadas, 135 avisos de deprecación. Se probaron WAL, horario/reinicio, interrupción/reanudación, retención, fallo de archivo, 3 horas sin Drive y recuperación del conjunto retenido, concurrencia, archivos ajenos/symlinks y ZIP64 simulado. Chrome contra instalación desechable confirmó estado y ausencia del botón superior. Primera copia de QA válida sin navegador. En instalación de trabajo se reinició servidor y se comprobó primera copia automática local válida y HTTP 200.
- Cambios locales, no publicados. No se eliminaron respaldos manuales existentes. Programación ligada al proceso único local; sin instalación como servicio del sistema operativo ni sincronización offline nueva. Diseño y plan en docs/superpowers/.

### 12/11/2026 — modificar bases sin borrar ni reasignar personal

- Por nuevo pedido del usuario se agrega Modificar junto a Eliminar. El nombre de la base continúa abriendo consulta de solo lectura; Modificar abre los mismos campos habilitados y permite guardar nombre, ubicación y observaciones.
- Restaurado PUT administrativo con validación de nombre único. Conserva id y estado previo del catálogo y actualiza referencias de agentes/cuentas en la misma transacción, también referencias heredadas con espacios o mayúsculas diferentes. No cambia ids de personal ni su historial.
- Al guardar se actualizan filtros/opciones del nombre anterior y se recarga la lista administrativa de usuarios para evitar ediciones con asignaciones antiguas en caché. La creación limpia el identificador de edición para no sobrescribir otra base.
- Verificación: 42 pruebas pytest aprobadas (133 avisos de deprecación), sintaxis JS y recorrido Chrome con datos ficticios. Se verificaron edición con personal asignado, dirección/observaciones, nombre nuevo en el agente y filtro, consulta de solo lectura, alta y borrado sin asignaciones. Revisión independiente sin bloqueos; se atendió observación de refrescar usuarios tras renombrar.
- Cambio local; no se modificaron bases reales durante QA ni se publicó en GitHub.

### 12/11/2026 — aviso preciso al borrar bases con cuentas asignadas

- Ante el reporte del usuario, inspección local de solo lectura confirmó 5 agentes en Base Operativa 1, pero la cuenta de acceso enfermeros seguía en Base Operativa 2. No se cambiaron asignaciones ni se borraron bases.
- Se reemplaza el aviso genérico por cantidades separadas de agentes y cuentas, nombres de las cuentas bloqueantes e instrucciones para reasignarlas desde Configuración → Usuarios → Editar. El chequeo incluye personal inactivo y diferencias históricas de espacios/mayúsculas.
- Prueba de regresión: identificar cuenta bloqueante y permitir eliminar tras reasignarla. Se conserva la protección de referencias y permisos administrativos.

### 12/11/2026 — apariencia estilizada y fichas de bases (copia local)

- Apariencia global rediseñada en tarjeta: cinco botones con muestras de cada paleta, selección visible y guardado inmediato; sección de logo con vista previa y acciones de subida/restablecimiento.
- Bases operativas: eliminado campo de nombre en línea, renombrado y activación/desactivación. Queda Agregar base, que abre un modal con Nombre base, Ubicación y Observaciones. Nombre obligatorio (100 caracteres), ubicación opcional (300), observaciones opcionales (3000).
- El nombre de cada base abre su ficha con campos de solo lectura, sin acción de guardar. Catálogo existente conserva ids/asignaciones y recibe campos vacíos donde faltaban; no se inventan direcciones ni observaciones.
- Añadidos GET de ficha y DELETE administrativo; retirado PUT de renombrado. El borrado de bases sin asignaciones es definitivo y no reaparece al consultar. Bases con personal o usuarios asignados se rechazan con 409 para conservar referencias e historial, incluso si nombres heredados difieren en espacios o mayúsculas.
- Verificación: 41 pruebas pytest aprobadas (128 avisos de deprecación); nuevos casos primero fallaron por falta de metadatos/borrado y por referencias heredadas y luego pasaron. Chrome con copia desechable comprobó paletas, alta con dirección/observaciones, ficha de solo lectura, borrado de base sin asignaciones, usuarios/alcance y conservación de formularios. Captura revisada visualmente a 1366x900.
- Actualizados scripts de navegador al nuevo flujo. Datos de prueba y cambios de estilos de QA solo en copia desechable. No se borraron bases de la instalación del usuario ni se publicaron cambios.

### 12/11/2026 — configuración y permisos individuales por sector (copia local)

**Implementado por pedido y aprobación del usuario:**
- La sección lateral pasa a Configuración; conserva Gemini, Drive y respaldos, con acceso administrativo para configuración global y copias completas.
- Cinco estilos globales: azul, verde, violeta, gris y claro. Logo inicial aportado por el usuario; permite cargar PNG/JPEG/WebP (hasta 2 MB, imagen y dimensiones verificadas) o restablecerlo. Logo almacenado fuera de documentos personales, incluido en respaldos.
- Catálogo de bases: alta, renombrado y activación/desactivación. El renombrado conserva ids e historial y actualiza las referencias textuales de empleados y usuarios. Las bases desactivadas no admiten asignaciones nuevas; se conservan en registros anteriores.
- Alta y edición de usuarios con lista de sectores y desplegable OCULTO / LECTURA / EDITAR. EDITAR permite consultar/crear/modificar; borrados reservados a administradores. Administrador accede a todo; se protege al último administrador activo. Los perfiles anteriores conservan su política hasta guardar permisos explícitos. Un mapa vacío no concede acceso.
- Política central por solicitud: filtra agentes, consultas por ID, estadísticas, ausencias, extras, eventos, documentos, Excel y contexto Gemini. Cambiar sector requiere permiso de edición tanto en origen como en destino. Se autenticaron las vistas de archivos; la interfaz abre adjuntos/fotos mediante solicitudes con sesión, sin tokens en URLs.
- Los cambios de permisos se consultan en la base con cada solicitud. La interfaz actualiza perfil al navegar, recuperar foco y cada 15 segundos mientras está visible; limpia datos y chat cuando cambia el alcance. Una respuesta antigua no vuelve a insertar datos tras cambio de sesión/permisos. No se afirma actualización instantánea por push: la vista inactiva puede tardar hasta el siguiente control.
- Corregidas interpolaciones de texto editable que podían interpretarse como HTML. Revisión independiente detectó texto de habilitación sin escapar y estado visual/chat antiguo al revocar; ambos se reprodujeron/revisaron y corrigieron.

**Validación:**
- 36 pruebas pytest aprobadas, 118 avisos de deprecación de bibliotecas ya utilizadas; sintaxis de los tres archivos JS y Python comprobada.
- Chrome real sin ventana contra una instalación desechable con datos ficticios: alta de usuario desde formulario con Choferes EDITAR / Enfermeros LECTURA / otros OCULTO, datos de médicos excluidos, revocación desde otra solicitud sin navegar, texto HTML guardado tratado como texto. La reproducción previa del caso HTML falló y la ejecución con corrección pasó.
- Comprobadas cinco paletas visualmente distintas, subida y restauración del logo, bases dinámicas y renombrado/desactivación, conservación del formulario abierto cuando no cambian permisos y modal dentro de ventana.
- Reiniciada instalación local en localhost:8001; migración con copia previa conservó 8 usuarios y 5 agentes. No se importó nómina real ni se eliminaron agentes de prueba.
- Scripts de navegador en tests/configuration_ui_smoke.cjs y tests/configuration_appearance_smoke.cjs, solo para copia desechable.

**Límites:** cambios locales sin publicar en GitHub ni desplegar en oficina. No se implementó sincronización/offline ni se cambiaron reglas de anual/STRESS. Los permisos son por sector y no por base; base asignada permanece dato organizativo. Las cuentas de prueba heredadas mantienen el acceso de su rol hasta que el administrador lo ajuste. Diseño y plan en docs/superpowers/.

### 12/11/2026 — barra lateral ajustada a la ventana (copia local)

- Corregido crecimiento vertical de la barra lateral al cambiar de sección: body limitado a 100dvh con respaldo 100vh; contenedores flex permiten reducir su altura y el contenido central conserva desplazamiento propio.
- Cabecera y bloque inferior de usuario/Gemini permanecen dentro de la barra; menú con desplazamiento independiente si falta altura y espaciado compacto bajo 700px de altura.
- Verificación real en Chrome headless, sesión de administrador de prueba: 7 secciones en 1366x768, 1920x1080, 1024x600 y 800x480 (28 comprobaciones). Barra y bloque inferior visibles dentro de la ventana sin crecimiento del documento; configuraciones largas desplazan únicamente el contenido central. No se modificaron registros ni permisos.
- Cambio CSS local sin publicar en GitHub. No se repitió pytest por ser un ajuste exclusivo de presentación.

### 12/11/2026 — registro de licencia por cantidad de días (copia local)

- A pedido del usuario, formulario titulado «Registro de licencia», «Fecha de inicio» y «Cantidad de días» en lugar de Fecha Hasta para todos los tipos. Diagnóstico / Motivo pasa a Observaciones.
- El envío calcula fecha final inclusiva con fechas UTC: inicio + cantidad - 1. Rechaza cantidades no enteras, cero, negativas y fechas fuera de rango. Conserva API, historial, adjuntos y agente fijo desde ficha; no cambia cupos ni reglas de anual/STRESS.
- Adaptado selector del recorrido ui_smoke.cjs. Verificados 7 casos del guardado JavaScript (incluidos cambio de año y bisiesto), sintaxis JS, entrega HTTP 200 del HTML actualizado y 23 pruebas pytest aprobadas, con 56 avisos de deprecación. La prueba aislada no avanzó y se interrumpió; la ejecución fuera del aislamiento pasó. No se ejecutó recorrido visual: navegador disponible informó falta de servidor gráfico.
- Cambios locales sin publicar en GitHub; servidor continúa en puerto 8001.

### 19/10/2026 — corrección local de modelo Gemini

- El chat devolvía 404 porque backend y guardado de clave en frontend fijaban gemini-1.5-flash. Actualizados ambos a gemini-3.5-flash-lite, disponible en la lista obtenida con la clave configurada.
- Actualizada únicamente la selección del modelo antiguo en la base local; clave conservada y no registrada en documentos ni salidas.
- Verificación real de generateContent con saludo sin datos de agentes: respuesta «Hola, prueba correcta.». Sintaxis Python y JavaScript comprobada. Reiniciado servidor en puerto 8001.
- Cambio local sin publicar en GitHub. No se ejecutó la suite completa ni se validaron consultas de RRHH o generación de documentos.

### 19/10/2026 — preparación de esta copia local para revisión visual

- Descargados los archivos de texto de main (2c532d9be0a1d4508fe262da0b39924f4defe25b) mediante la conexión GitHub; esta carpeta estaba vacía. No es un clon con historial Git.
- Creado entorno .venv e instaladas dependencias de requirements.txt. No se modificó código de aplicación.
- La base binaria del repositorio no pudo descargarse mediante el complemento. El inicializador creó una base local con los datos ficticios del prototipo, sin importar nómina real.
- Servidor iniciado en http://127.0.0.1:8001 porque el puerto 8000 estaba ocupado. Verificados arranque completo y respuesta HTTP 200 de la página principal.
- Registro exclusivo de esta copia local; no publicado en GitHub. No se repitió la suite funcional.

> **Última actualización:** 12 de noviembre de 2026  
> **Repositorio GitHub:** [theNifus/sistema-rrhh](https://github.com/theNifus/sistema-rrhh) *(Privado)*  
> **Rama principal:** `main` — PR #1 integrado el 19/10/2026
> **Regla operativa:** Este documento se actualiza obligatoriamente en cada cambio para garantizar la continuidad y portabilidad entre diferentes computadoras y oficinas.

---

## 📌 1. Visión General y Objetivo

Adaptación del prototipo iniciado con Antigravity a la gestión real de personal de la oficina del usuario en SIES VI. **Prioridad vigente: funcionamiento local y reglas reales de la oficina, con dos perfiles iniciales: administrador y administrativo de RRHH.** La adaptación y conexión entre bases operativas y otras oficinas quedan **en pausa**.

La referencia de alcance y reglas es [CONTEXTO_DEL_PROYECTO.md](CONTEXTO_DEL_PROYECTO.md). Ambos asistentes deben leerla antes de trabajar. Cada modificación debe registrarse en este estado; si cambia una regla de negocio, también debe actualizarse el contexto.

* **Almacenamiento:** 100% local en base de datos SQLite con respaldo programable y automático a Google Drive.
* **Inteligencia Artificial:** Asistente Google Gemini integrado para consultas y redacción de documentos formales.
* **Acceso:** Uso local prioritario con administrador y administrativo de RRHH. El prototipo documenta capacidad de red; su validación y ampliación entre bases quedan en pausa.

---

## 🚦 2. Estado de Fases de Desarrollo

- **Prototipo base:** declarado completo en la documentación del 14/10/2026. Aún no ejecutado ni auditado por Codex.
- **Prioridad activa: estabilización local y adaptación a la oficina.**
  - [ ] Revisar arranque local, persistencia y funcionamiento de los módulos.
  - [x] Verificar alta/consulta y carga de eventos y extras del perfil RRHH; demás permisos pendientes de revisión.
  - [x] Adaptar campos de personal e identidad por DNI al contexto confirmado.
  - [ ] Adaptar cálculo y controles de licencias a las reglas de la oficina.
  - [ ] Validar tabla de anual por antigüedad y régimen antes de automatizarla.
- **Preparación de datos:** 95 agentes normalizados en entregables locales de Codex. No importados en la app ni subidos al repositorio. Importador Excel y reportes siguen pendientes; su ejecución se ordenará después de revisar el funcionamiento local.
- **Migración a PC definitiva:** pendiente, después de validar la aplicación local.
- **Adaptación multi-base, acceso remoto y otras oficinas:** en pausa por indicación del usuario.


---

## 🛠️ 3. Módulos Implementados y Estado Técnico

**Inventario heredado del 14/10/2026:** las marcas de operativo de la tabla son declaraciones previas. No constituyen pruebas realizadas por Codex ni acreditan adaptación a las reglas de esta oficina.

| Módulo | Estado | Descripción técnica |
| :--- | :---: | :--- |
| **Legajos del Personal** | ✅ Operativo | Datos personales, de contacto, laborales y de emergencia. Soporte de campos de **Base Operativa**, **Sector** y **Matrícula/Carnet Habilitante con vencimiento**. |
| **Semáforo de Vencimientos** | ✅ Operativo | Alerta visual en el Dashboard de carnets de chofer (Cat. D3) y matrículas profesionales a vencer en 30 días o vencidas. |
| **Licencias y Ausentismo** | ✅ Operativo | Vacaciones, licencias médicas con certificado adjunto, días por examen. Detección automática en el panel de *"Quién falta hoy"*. |
| **Horas Extras y Guardias** | ✅ Operativo | Cómputo discriminado de horas al 50% y 100% por empleado y mes para liquidación. |
| **Eventos, Sanciones y EPP** | ✅ Operativo | Registro de actas de entrega de ropa reflectiva/calzado, llamados de atención disciplinarios, felicitaciones y denuncias ART. |
| **Asistente IA Google Gemini** | ✅ Operativo | Endpoint `/api/ai/chat` y `/api/ai/generate-document`. Chat flotante interactivo y generador de certificados de trabajo, notas de sanción y actas de EPP con 1 clic. |
| **Respaldos & Google Drive** | ✅ Operativo | Empaquetado ZIP de base de datos y documentos con copia automática a la carpeta de Google Drive configurada en disco. |
| **Portabilidad Multi-PC** | ✅ Operativo | Scripts `exportar_sistema.bat` e `instalar_en_otra_pc.bat` para empaquetar y reinstalar en cualquier PC sin perder datos. |

---

## 👥 4. Usuarios y Credenciales del Sistema

La documentación inicial declara estos usuarios de prueba precargados. Su existencia y permisos efectivos están pendientes de verificar. El alcance inicial acordado es administrador y administrativo de RRHH; los demás perfiles no amplían ese alcance.

| Usuario | Contraseña | Rol / Sector Asignado | Base |
| :--- | :--- | :--- | :--- |
| **`admin`** | `admin123` | Administrador General (Control Total) | Todas |
| **`rrhh`** | `rrhh123` | Recursos Humanos (Gestión de legajos y novedades) | Todas |
| **`choferes`** | `chofer123` | Sector Móviles y Choferes | Base Operativa 1 |
| **`medicos`** | `medico123` | Cuerpo Médico | Todas |
| **`enfermeros`** | `enfermero123` | Sector Enfermería | Base Operativa 2 |
| **`radio`** | `radio123` | Despacho y Radioperadores | Todas |
| **`adminis`** | `adminis123` | Administración General | Todas |
| **`consulta`** | `consulta123` | Solo Consulta (Lectura de reportes) | Todas |

---

## 💻 5. Instrucciones Rápidas al Clonar en Otra PC

Cuando abras este repositorio en otra computadora:

1. **Clonar o descargar:**
   ```bash
   git clone https://github.com/theNifus/sistema-rrhh.git
   ```
2. **Ejecutar el instalador automático:**
   Haz doble clic sobre:
   ```text
   instalar_en_otra_pc.bat
   ```
   *(Creará el entorno `.venv`, instalará las librerías necesarias, migrará la base de datos si hiciera falta y abrirá el navegador en `http://localhost:8000`)*.
3. **Configurar ajustes locales:**
   - En la sección **"Drive, IA & Exportar"**, ajusta la ruta de la carpeta de Google Drive correspondiente a esa computadora.
   - Pega tu clave gratuita de Google Gemini para activar el asistente inteligente.

---

## 📝 6. Próximas Tareas Inmediatas

1. Revisar código y funcionamiento local antes de modificar reglas o importar datos.
2. Revisar el modelo de personal, los permisos de los dos perfiles y el cálculo actual de licencias.
3. Resolver los pendientes del contexto, especialmente tabla de anual por antigüedad y conversión a semanas.
4. Registrar cada cambio, su validación y pendientes en este archivo.

## 7. Registro de continuidad

### 19/10/2026 — Codex — actualización documental

- Creado CONTEXTO_DEL_PROYECTO.md con alcance, perfiles, necesidades, condiciones laborales y reglas confirmadas por el usuario.
- Priorizado el funcionamiento local. Adaptación y conexión entre bases en pausa.
- Documentadas anual 2026 para disfrute en 2027, apertura sin saldos anteriores, cómputo por semanas y requisito de agotar anual antes de STRESS.
- Documentados planta permanente, becados, IRAB (enfermedad sí, anual y STRESS no) y Art. 48 (pago por guardia, sin licencias).
- Registrada preparación local de 95 agentes y faltantes de antigüedad/régimen. Los datos personales no se subieron.
- Diferenciado el inventario heredado de las funciones verificadas. No se cambió ni ejecutó código de la aplicación.
- Validación de este cambio: lectura del estado previo y README, cotejo con aclaraciones del usuario y comprobación de los documentos guardados en GitHub.
- Próximo paso: inspección del código y validación local.

### 19/10/2026 — Codex — normalización y campos del legajo

- Aclarado que adaptar la nómina a la app local forma parte del alcance activo; la pausa corresponde a las bases operativas.
- Registrado requerimiento de vencimiento de licencia de conducir para choferes.
- Inspeccionados estáticamente app/models/employee.py, app/schemas/employee.py, app/routers/employees.py, app/migrate_db.py, app/static/js/app.js y app/templates/index.html.
- Encontrados campos existentes de número, categoría y vencimiento de habilitación, formulario y avisos a 30 días. Pendiente comprobar persistencia y visualización local.
- Detectada incompatibilidad de importación directa: nombre completo frente a apellido/nombre separados, tres legajos faltantes y campos específicos de la oficina todavía ausentes.
- No se modificó código ni se importaron agentes. Pendiente confirmar el diseño acotado de adaptación y ejecutar sus pruebas.
- Validación documental: cotejo con el pedido y lectura posterior de los archivos guardados en GitHub.

### 19/10/2026 — Codex — identificación por DNI y vinculación de novedades

- Registrado pedido de alta de agentes y consulta/búsqueda con apertura de ficha.
- Confirmado por el usuario que DNI será la identificación funcional definitiva; legajo puede variar y la identificación provisoria debe retirarse de la interfaz.
- Inspección estática: el listado destaca legajo; eventos y extras ya referencian employees.id mediante employee_id. Pendiente validar estos flujos en local.
- Registrada propuesta de DNI obligatorio/único, legajo opcional/modificable y selección por nombre y DNI, conservando clave técnica interna para el historial.
- No se modificaron esquema, interfaz ni datos. Se actualizaron únicamente estado y contexto, cotejados mediante lectura posterior en GitHub.


### 19/10/2026 — Codex — implementación aprobada de gestión de agentes por DNI

**Situación:** implementado y probado en copia local de desarrollo; preparado en rama codex/gestion-agentes-dni para revisión e integración. No desplegado en la PC de oficina.

**Cambios:**
- DNI obligatorio, único y normalizado (7 u 8 dígitos). Se rechazan altas y modificaciones con DNI inválido o duplicado.
- Legajo opcional y modificable. El listado presenta DNI como identidad; se retiró el placeholder LEG-000 de la ficha. Las claves técnicas internas se mantienen para conservar el historial.
- Nuevo agente, Consultar / buscar agente y apertura de ficha. Corregidos búsqueda con legajo vacío y edición desde ficha, que antes perdía el agente seleccionado.
- Campos de situación de revista, régimen legal, antigüedad reconocida desde el recibo, dependencia, email personal, domicilio y observaciones. Maestranza y Técnicos disponibles como sectores. No se deducen datos ausentes.
- Vencimiento de conducir de choferes: reutilizados campos existentes, con etiquetas específicas y persistencia comprobada. Aviso de vencimiento a 30 días verificado por API.
- Selectores de novedades con búsqueda por nombre o DNI, selección preservada al abrir desde ficha y recarga de agentes para evitar caché incompleta. RRHH puede crear eventos y extras; consulta permanece sin permisos de escritura.
- DNI añadido a respuestas/listados de novedades y a exportaciones de nómina, extras y licencias.
- Migración SQLite al iniciar o ejecutar app.migrate_db: copia previa, legajo nullable, campos nuevos, DNI canónico, conservación de ids/índices/triggers, control de FK y rollback ante error. DNI inválidos o duplicados requieren revisión previa y no se fusionan.
- Se excluyen nuevas bases locales, respaldos de migración y adjuntos del versionado. La base binaria que ya existe en main no se altera en este cambio.

**Verificación:**
- 13 pruebas de API, migración y exportación pasaron con SQLite temporal y datos ficticios.
- Recorrido real en Chrome con RRHH: alta sin legajo, búsqueda DNI con puntos, ficha, datos de contacto, vencimiento, extra/evento y edición del legajo conservando historial.
- Sintaxis JavaScript y git diff --check sin errores.
- Revisión de código independiente sin hallazgos nuevos que requieran corrección. La ejecución independiente de pytest del revisor no terminó; la evidencia de pruebas es la ejecución del implementador.
- Hay avisos de deprecación de bibliotecas (Pydantic, datetime.utcnow y adaptador TestClient); no se amplió el cambio a su migración general.

**Pendientes / límites:** importar los 95 agentes tras cotejar nombres y faltantes; completar antigüedad y régimen; definir/implementar tabla de anual, fraccionamiento y STRESS. No se tocaron reglas de vacaciones ni el trabajo entre bases. Permisos de licencias/adjuntos y demás funciones requieren revisión específica. La interfaz aún usa recursos CSS externos del prototipo; no se afirma funcionamiento totalmente sin Internet.

**Próximo paso:** revisar e integrar el cambio y luego preparar la carga de nómina con validación previa. Instrucciones de prueba en tests/README.md y dependencias en requirements-dev.txt.

### 19/10/2026 — publicación para revisión

Por elección del usuario se publicó la rama codex/gestion-agentes-dni y se abrió el [Pull Request #1](https://github.com/theNifus/sistema-rrhh/pull/1) contra main. No se integró ni desplegó. Los 24 archivos iniciales se cotejaron por SHA con la copia local y la base binaria del repositorio se conservó intacta. Antes de publicar se repitió la suite: 13 pruebas aprobadas, con avisos de deprecación ya registrados.

### 19/10/2026 — solicitud de estado activo/inactivo y limpieza futura

- El usuario confirma que los agentes actuales son ficticios. Se registra su limpieza futura antes de la importación real; no se borraron registros.
- Solicita desplegable ACTIVO (verde) / INACTIVO (rojo) para continuidad laboral del agente, incluido temporal, conservando el historial.
- Inspección: el prototipo ofrece Activo, Licencia e Inactivo/Baja. Debe separarse ausencia por licencia del estado laboral. Adaptación funcional aún pendiente.
- Observaciones ya está en el formulario de alta/edición del PR #1, persiste en notes y se muestra en la ficha; se prevé verificarlo con el cambio de estados.
- Registrado diseño acotado en CONTEXTO_DEL_PROYECTO.md; pendiente de confirmación antes de implementar. Estos cambios son documentales y no eliminan agentes ni modifican estados.

### 19/10/2026 — estado ACTIVO / INACTIVO confirmado e implementado

El usuario confirmó que INACTIVO conserva sus datos, pero no habilita a trabajar. Se amplía el PR #1 con esta regla.

- Desplegable de dos opciones ACTIVO verde / INACTIVO rojo, en alta/edición y ficha. El listado y los filtros usan los mismos estados.
- Inactivos fuera de los selectores para nuevas cargas. Botones de nuevas novedades deshabilitados en su ficha y control también en servidor: se rechazan nuevas extras/guardias, eventos y licencias de un agente inactivo.
- Cambiar estado conserva DNI, legajo, observaciones, documentos e historial. Se mantiene consulta de inactivos y reactivación por usuarios autorizados.
- Separadas las licencias vigentes del estado laboral. Ya no se cambia automáticamente el agente a Licencia al cargar una ausencia. Estadísticas y ausencias actuales calculadas sobre agentes activos. Corregida la misma selección en el contexto local de Gemini, sin efectuar llamadas externas.
- Migración con respaldo previo de estados anteriores: Licencia a Activo, Baja a Inactivo. No se eliminan registros.
- Observaciones opcionales verificadas en alta, ficha, edición y desactivación.
- Verificación: 20 pruebas de API, historial, permisos, migración, ausencia y exportaciones; recorrido real en Chrome que comprueba colores, persistencia de observaciones, cambio a INACTIVO, exclusión del selector y rechazo de carga directa por API. Sintaxis JS y diff sin errores.
- Revisión detectó una omisión del filtro de inactivos en contexto de ausencias de IA; se reprodujo con una prueba de base temporal y se corrigió.
- Pendiente sin ejecutar: limpieza de agentes ficticios y sus registros de ejemplo antes de la importación real. La base binaria de GitHub y los adjuntos no forman parte de esta publicación. Se conservan los demás pendientes de licencias y carga de nómina.

### 19/10/2026 — integración autorizada a main

A pedido del usuario se integró el [PR #1](https://github.com/theNifus/sistema-rrhh/pull/1) en main mediante el commit db862c870f52a090774e1d7196ac701d4a33790d. Antes de integrar se repitieron las 20 pruebas (aprobadas) y se cotejaron por SHA los 27 archivos del cambio con la copia local probada. Se prepara la visualización local para el usuario; no se instala todavía en la oficina ni se elimina la base ficticia.

**Estado vigente:** funcionalidades del PR #1 disponibles en main. Próximos pendientes: revisar la interfaz con el usuario, limpiar datos de ejemplo cuando corresponda, importar nómina validada y completar reglas de anual/STRESS. Los apartados anteriores que indican integración pendiente son registros históricos previos a este paso.

### 19/10/2026 — formulario de licencias según contexto

- Desde ficha de agente: nombre y DNI fijos, sin buscador ni selector de agente. El guardado utiliza el ID capturado al abrir la ficha/formulario.
- Desde pantalla general: se mantienen buscador y selector de agentes activos.
- Nuevas opciones y filtro general reducidos a Licencia Anual, Licencia Médica y Licencia STRESS. Compatibilidad de valores internos e historial conservada; etiquetas anteriores de anual/médica se presentan con el nuevo nombre.
- Corregido permiso de RRHH para registrar/editar/eliminar licencias, que el formulario ofrecía pero el servidor rechazaba. No se modifican cálculos, saldos ni reglas legales en este cambio.
- Validación: 21 pruebas API/migración/exportaciones aprobadas y recorrido real en Chrome ampliado. Se comprobó que el ID de la ficha se usa incluso al alterar el select oculto, que se recupera la selección al abrir el formulario general, los tres tipos visibles y registro efectivo con RRHH. Sintaxis JS y diff sin errores; revisión de código sin hallazgos accionables.
- Ajuste disponible en la copia local y guardado en main para continuidad del trabajo integrado. Nómina real y limpieza de datos ficticios continúan pendientes.


### Ajuste de extras y eventos — 19/10/2026
- Desde la ficha, extras y eventos fijan el agente (nombre y DNI), sin buscador ni selector. La vista general conserva la selección necesaria para nuevas cargas.
- Extras: un campo Horas y Observaciones; sin porcentajes ni estado en el formulario, resumen y listado. Los datos históricos se conservan. Compatibilidad interna: las horas nuevas se almacenan en hours_50 y hours_100=0, sin aplicar recargos; total_hours suma ambos campos históricos. No se modificó el esquema. El Excel exporta Horas totales y Observaciones, sin atribuir porcentajes ni estados.
- Eventos: nombre libre bajo Evento, fecha y descripción; sin selector de tipo ni comprobante. Nuevos registros usan la categoría interna Evento; historial y adjuntos previos se conservan.
- Verificación de navegador: guardado asociado al agente aun alterando el selector oculto; total de horas y nombre de evento persistidos.


### Corrección de actualización de formularios — 19/10/2026
Se agregan versiones por contenido a los archivos estáticos y se evita cachear el HTML: una recarga obtiene el JS correspondiente a los formularios actuales, sin mezclar versiones que muestran selectores antiguos. Extras valida horas numéricas positivas antes de guardar y bloquea letras de notación científica y signos en el campo. Se mantiene agente fijo desde la ficha tanto en extras como eventos.


### Barra superior sin selector de bases — 19/10/2026
Se elimina el desplegable global de bases de la barra superior y su filtro en el panel y la carga de personal. Se consultan los datos permitidos por el perfil sin una selección global de base. No se alteran los datos ni los permisos del servidor.

