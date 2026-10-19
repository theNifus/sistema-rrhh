# 📋 Estado del Proyecto: RRHH SIES VI — prioridad local

> **Última actualización:** 19 de octubre de 2026  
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
