# Contexto del proyecto: RR. HH. SIES VI

Solo el administrador puede eliminar temas completos del foro, con confirmación. Incluye sus respuestas y los retira para todas las cuentas mediante borrado lógico; los autores comunes no pueden borrar sus propios temas.

## Observaciones generales estilo foro — 12/11/2026

El usuario confirmó un foro general, visible y participable por todas las cuentas activas con sesión, separado de las observaciones individuales del legajo. Su menú se ubica entre Horas Extras y Reportes. Cada tema tiene título, mensaje, autor y fecha/hora automáticos; las réplicas permanecen en ese tema, en orden cronológico. Una réplica devuelve el tema a la parte superior por última actividad, conservando fechas originales.

Cada cuenta tiene sus indicadores de temas/respuestas sin leer; abrirlos no cambia el estado de otras cuentas. Actualización cada 30 segundos mientras está visible, sin borrar borradores. Se preservan autores históricos al eliminar cuentas. El alcance general del foro es intencional y no amplía permisos sobre personal, licencias, archivos ni otros módulos.

## Horas Extras y Eventos — decisión del 12/11/2026

Se unifican en el acceso Horas Extras, con un listado mensual y filtro TODO (predeterminado al entrar), EXTRAS o EVENTOS. Se elimina el subtítulo de porcentajes y no se muestran porcentajes en las cargas.

El formulario común permite elegir Horas extras o Evento. Las extras requieren cantidad de horas; los eventos conservan nombre y descripción, sin inventarles horas. Ambos requieren fecha y agente, fijo si se abre desde su ficha. Se conservan tablas e historiales anteriores. Exportar extras y Exportar eventos generan archivos separados del período seleccionado y sectores autorizados, sin depender del filtro de visualización.

## Respaldos automáticos — decisión del 12/11/2026

El usuario solicita un respaldo automático cada hora y eliminar el botón Backup superior para no depender de que alguien lo haga manualmente. Se ejecuta en el servidor mientras esté funcionando, incluso sin navegador. Si la PC está apagada no genera copias; al volver comprueba vencimiento. Se conservan los 10 respaldos automáticos válidos más recientes por destino, sin borrar los manuales anteriores. Una copia adicional manual queda como opción en Configuración.

La base local se respalda mediante SQLite backup API y se empaqueta junto a documentos y logo. Los ZIP completos se copian a la carpeta Drive configurada; Drive para PC debe encargarse de subirlos. Ante indisponibilidad se conserva la copia local y se reintentan las automáticas retenidas pendientes. El estado es visible en Configuración, con última/próxima copia y errores. No equivale a sincronizar la base de trabajo ni a generar copias con el servidor apagado.

## Modificación de bases — último ajuste del 12/11/2026

El usuario vuelve a habilitar la modificación de bases para corregir datos sin eliminarlas ni reasignar personal manualmente. Cada fila tiene Modificar y Eliminar. El enlace del nombre conserva su ficha de consulta no editable; Modificar habilita nombre, ubicación y observaciones. Al cambiar nombre se actualizan las referencias de personal y cuentas, conservando identidad e historial. Este ajuste prevalece sobre la decisión anterior de solo crear/eliminar y no habilita cambios de activación.

## Ajuste vigente de apariencia y bases — 12/11/2026

Reemplaza el editor de bases anterior: solo alta y eliminación, sin renombrado ni activación/desactivación en la aplicación. Agregar base abre una ventana con Nombre base, Ubicación (dirección) y Observaciones. Los nombres enlazan a esa misma ficha en modo de solo lectura. Las bases existentes conservan sus referencias e información; las nuevas incluyen los tres campos. Para no romper historial, una base con personal o usuarios asignados requiere reasignarlos antes de eliminarse. No se borraron bases como parte del cambio.

Los cinco estilos se eligen mediante botones con paletas visibles, no mediante desplegable. El cambio se guarda al seleccionar y se indica el estilo activo. La apariencia global incorpora una tarjeta de logo con vista previa.

## Configuración y acceso por sector — decisión vigente del 12/11/2026

Por aprobación del usuario se amplía la configuración local a apariencia y usuarios por sector. Esta decisión actualiza el alcance inicial de dos perfiles; no habilita despliegue entre oficinas ni acceso remoto.

- Sección Configuración conserva funciones actuales y añade cinco estilos globales (azul, verde, violeta, gris, claro), logo propio y edición de bases con nombres elegidos por la empresa.
- Solo el administrador administra usuarios, apariencia, bases, claves y respaldos completos. Cambios de apariencia son globales.
- Cada usuario tiene un desplegable por sector: OCULTO sin acceso, LECTURA para consultar y EDITAR para consultar, crear y modificar. Puede combinar niveles en distintos sectores; borrado solo administrador. El administrador mantiene acceso total.
- El alcance se aplica en servidor a información de agentes y novedades, adjuntos, totales, exportaciones y Gemini. Los permisos se vuelven a consultar por solicitud y no cambian el acceso de otras cuentas.
- Se mantienen cuentas existentes con política por rol hasta asignarles mapa explícito. Un mapa vacío impide acceder a datos. La base asignada no agrega restricciones: el alcance acordado es por sector.
- Las bases admiten creación, renombrado y desactivación, sin borrar personal ni historial. Una base inactiva se conserva donde ya está asignada, pero no se ofrece para asignaciones nuevas.
- La interfaz limpia vistas, archivos temporales y chat al detectar cambios de permisos, al navegar, recuperar foco o mediante control visible cada 15 segundos; el servidor aplica el control en la siguiente solicitud.
- Los cambios están implementados localmente; no se publicaron todavía ni reemplazan los pendientes de importación y reglas de licencias.

## Navegación lateral — 12/11/2026

La barra lateral debe conservar la altura de la ventana al cambiar de sección y ajustarse a la resolución. El contenido central se desplaza de forma independiente. En ventanas bajas, se compacta el menú y se permite desplazamiento interno cuando sea necesario para conservar accesibles las opciones y el bloque inferior de usuario.

## Registro de licencia — ajuste confirmado el 12/11/2026

El formulario se titula «Registro de licencia». Para cualquier tipo de licencia se ingresa fecha de inicio y cantidad de días enteros positivos, en lugar de fecha final. El inicio cuenta como primer día; el sistema calcula internamente la fecha de finalización inclusiva. El campo Diagnóstico / Motivo se presenta como Observaciones. Este ajuste no define cupos, elegibilidad ni cambia las reglas pendientes de anual/STRESS.

Última actualización: 12 de noviembre de 2026.

## Propósito y prioridad actual

Adaptar el prototipo iniciado con Antigravity a la gestión real de personal de la oficina del usuario en SIES VI, dentro del Ministerio de Salud de la Provincia de Buenos Aires.

La prioridad es que la aplicación funcione correctamente de manera local para la oficina. La adaptación y conexión entre bases operativas, el acceso remoto y la ampliación a otras oficinas quedan en pausa por decisión del usuario. El soporte multi-base del prototipo no justifica ampliar ahora el alcance.

El prototipo fue creado con contexto general de una aplicación de RR. HH. Sus módulos y reglas deben contrastarse con la necesidad de esta oficina antes de darse por adecuados.

Este documento reúne lo confirmado por el usuario en el chat de Codex. No presupone conocimiento de otros chats ni una descripción completa del SIES. Las reglas operativas aquí registradas no equivalen a una verificación jurídica.

## Continuidad entre Antigravity y Codex

Antes de trabajar, leer este archivo y ESTADO_DEL_PROYECTO.md, y revisar el código relacionado.
- CONTEXTO_DEL_PROYECTO.md conserva propósito, alcance y reglas de la oficina.
- ESTADO_DEL_PROYECTO.md conserva implementación, cambios, validaciones, pendientes y próximo paso.
- Toda modificación del proyecto debe quedar registrada en ESTADO_DEL_PROYECTO.md, incluyendo cambios documentales, de código, datos o configuración.
- Cuando cambien requisitos o decisiones de la oficina, actualizar también este contexto.
- Distinguir lo solicitado, lo implementado y lo efectivamente probado. No dar por operativo un módulo solo por su descripción.
- Registrar qué se cambió, por qué, cómo se verificó y qué queda pendiente. No depender de la memoria de un asistente.

## Uso inicial y usuarios

Dos perfiles para uso inicial:
1. Administrativo de RR. HH.: gestión cotidiana de personal, licencias, horas extras y eventos.
2. Usuario responsable como administrador: administración general del sistema.

El prototipo documenta otros usuarios de prueba y sectores. Eso no implica autorización para desplegar accesos adicionales ahora. La matriz exacta de permisos todavía debe revisarse en el código y acordarse donde haga falta.

## Necesidades de la oficina

- Mantener la base de personal y sus datos personales y laborales.
- Registrar licencias y consultar disponibilidad e historial.
- Gestionar horas extras y eventos. El significado y flujo detallado de eventos queda por precisar.
- Calcular licencia anual por antigüedad cuando corresponda y descontar los períodos tomados parcialmente.
- Mantener separados régimen legal, condición laboral, función/sector y dependencia.
- Usar la antigüedad reconocida en el recibo de sueldo, que el usuario identifica con el tiempo trabajado para el Ministerio de Salud. No sustituirla por la fecha de ingreso a esta oficina ni por la fecha de nacimiento.

## Personal y licencias según lo confirmado por el usuario

Hay personal bajo las leyes provinciales 10.430 y 10.471. No inferir el régimen solo por profesión o condición laboral.

| Condición | Licencia anual | STRESS | Enfermedad |
| --- | --- | --- | --- |
| Planta permanente | Según antigüedad y reglas aplicables por validar | Cupo administrativo de 12 días, equivalente a 2 semanas completas de ausencia | Requisitos y límites por definir |
| Becado habitual | 2 semanas, sin cálculo por antigüedad | Cupo administrativo de 6 días, equivalente a 1 semana completa | Requisitos y límites por definir |
| Beca/IRAB | No corresponde | No corresponde | Sí corresponde; requisitos y límites por definir |
| Art. 48 | No corresponde | No corresponde | No tiene licencias, según aclaración del usuario |

Beca/IRAB es personal temporal contratado para contingencias, habitualmente por 4 a 5 meses. Es una categoría distinta de los becados habituales.

Art. 48 es personal al que se paga por guardia efectivamente realizada: si no trabaja, no cobra. La comparación del usuario con cuentapropistas describe la modalidad de pago; no establece una clasificación jurídica adicional.

## Forma de contar licencia anual y STRESS

La aclaración final del usuario reemplaza interpretaciones anteriores del chat:
- Se otorgan por semanas completas, comenzando un lunes y terminando un domingo.
- Una semana representa 7 días corridos de ausencia y dos semanas representan 14 días corridos.
- Domingos y feriados están dentro del período y no prolongan la licencia.
- Para STRESS, el cupo administrativo de 6 días equivale a una semana y el de 12 días a dos semanas.
- La anual puede consumirse parcialmente; la forma de convertir cada tramo por antigüedad a semanas debe confirmarse antes de automatizarla.
- No aplicar automáticamente la conversión de STRESS a todos los tramos de anual sin confirmar la tabla usada por la oficina.
- STRESS solo se habilita después de consumir toda la licencia anual correspondiente.

## Apertura del sistema y períodos

- Los saldos pendientes de años anteriores a 2026 se abrirán en cero.
- La licencia anual correspondiente a 2026 se disfrutará en 2027.
- No confundir año de devengamiento con año de disfrute.
- Los cupos anuales de planta permanente no son cero: quedan por calcular con antigüedad y reglas confirmadas.
- Falta precisar qué período corresponde a STRESS y cómo se trata el cambio de año.

## Base inicial de personal

El usuario aportó LISTADO AGENTES SIES VI.xlsx. En el espacio local de este chat se prepararon CSV/JSON normalizados y un informe de revisión, sin modificar el Excel original ni importar datos en la aplicación.

Resultado de la extracción:
- 95 agentes: 58 de planta permanente, 23 becados, 9 Beca/IRAB, 4 Art. 48 y 1 sin situación informada.
- No incluye antigüedad reconocida del recibo ni régimen legal individual.
- Hay caracteres dañados y datos faltantes que requieren cotejo.
- Se conservaron referencias a filas de origen y no se fusionaron personas automáticamente.
- Los archivos normalizados son entregables locales de Codex; su presencia en este repositorio no está confirmada.

No registrar datos personales de agentes, certificados, claves ni credenciales reales en estos documentos. No subir la nómina al repositorio como parte de una actualización documental.

## Pendientes que requieren definición o validación

1. Tabla de licencia anual y conversión a semanas para cada régimen y antigüedad.
2. Fecha de corte, formato de captura y actualización de antigüedad reconocida.
3. Reglas de fraccionamiento, requisitos y límites de enfermedad, y tratamiento de STRESS por período.
4. Identificación del régimen y antigüedad de cada agente, y revisión de faltantes del Excel.
5. Permisos efectivos de los dos perfiles iniciales y funcionamiento local de inicio de sesión, persistencia y módulos.
6. Revisión del código para conocer qué controles y cálculos existen realmente.

## Base técnica documentada

FastAPI, SQLite local y frontend HTML/Tailwind/JavaScript. La documentación previa declara módulos de legajos, licencias, guardias/horas extras, eventos/EPP, vencimientos, Gemini y respaldos. Codex leyó esa documentación, pero todavía no ejecutó ni auditó esos módulos.

Gemini, Drive y las funciones adicionales del prototipo no deben desplazar el objetivo de estabilizar la gestión local y sus reglas.

## Normalización para la aplicación y vencimiento de conducir

El usuario aclara que la normalización de la nómina sigue dentro del alcance activo: debe adecuarse a los campos y necesidades de la aplicación local. La pausa sobre bases se refiere a la adaptación y conexión entre bases operativas.

Se requiere registrar el vencimiento de la licencia de conducir de choferes. La inspección estática de Codex detectó campos existentes professional_license_number, professional_license_category y professional_license_expiry en modelo, esquema API y formulario, y avisos de vencimientos a 30 días. Se usan genéricamente para matrícula o carnet. No se probó su funcionamiento local.

La tabla employees exige legajo, apellido y nombre separados, puesto y departamento. La nómina normalizada conserva nombre completo y tres legajos ausentes; no está lista para importarse directamente al modelo actual. No inventar legajos ni separar nombres ambiguos automáticamente. Faltan campos específicos de condición laboral, régimen y antigüedad reconocida. Las fechas de conducir no están en el Excel: deben completarse manualmente, conservando el valor ausente mientras tanto.

Diseño aprobado e implementado en la rama codex/gestion-agentes-dni: campos comunes del legajo y vencimiento existente con etiquetas claras para choferes. El importador de nómina sigue pendiente; deberá mostrar lo que puede cargarse y lo que queda por revisar, sin descartar agentes silenciosamente.

## Identificación y flujo de personal

El usuario requiere dos accesos claros: alta de nuevos agentes y consulta/búsqueda con apertura de su ficha. Al cargar un evento o una extra debe seleccionarse al agente y conservarse la vinculación en su historial.

El DNI será la identificación funcional definitiva de cada agente, visible en fichas, listados y selección para novedades. Deben eliminarse las identificaciones provisorias de la interfaz y no generarse legajos ficticios. El legajo es un dato modificable y no debe usarse como identidad estable.

La inspección estática detectó que el prototipo destaca legajo sobre DNI en el listado y vincula eventos y extras mediante employees.id. Conservar esa clave técnica interna permite mantener las relaciones sin exponerla como identificación del agente. La nómina local usa id_importacion para rastrear la fila fuente; es trazabilidad de preparación, no identificación para la interfaz.

Diseño funcional confirmado por el usuario e implementado en la rama codex/gestion-agentes-dni: DNI obligatorio y único normalizado sin puntos ni espacios, legajo secundario y opcional, nombre y DNI visibles al seleccionar agentes para eventos y extras. La base existente se migra conservando claves internas y una copia previa. PR #1 integrado en main por indicación del usuario; instalación en oficina pendiente.


## Implementación local del 19/10/2026

- Alta mediante Nuevo agente y acceso Consultar / buscar agente; búsqueda por DNI (con o sin puntos), apellido/nombre y legajo opcional.
- Ficha y edición conservan DNI, legajo, situación de revista, régimen legal, fecha de antigüedad reconocida, dependencia, email personal, domicilio y observaciones.
- Los choferes ven número, categoría y vencimiento de licencia de conducir usando los campos de habilitación existentes. Los avisos existentes a 30 días se conservaron.
- Eventos y extras permiten al perfil RRHH seleccionar agentes por nombre y DNI. Se mantienen asociados por la clave técnica interna al cambiar el legajo.
- Reportes de nómina, extras y licencias incluyen DNI. No se generan identificadores provisorios en el alta.
- La migración conserva registros y relaciones; ante DNI inválidos o duplicados canónicos, se detiene para revisión sin fusionar datos.
- Verificado con SQLite temporal y datos ficticios: 13 pruebas API/migración/exportaciones y un recorrido completo en Chrome. No equivale a validación integral de todos los módulos del prototipo.
- La nómina real no se importó ni se subió. Persisten los pendientes de importación, permisos de otros módulos y cálculo de licencias.

## Datos ficticios y estado laboral (pedido posterior al PR #1)

El usuario confirmó que los agentes actualmente presentes en la aplicación son ficticios. Su limpieza queda pendiente para antes de incorporar la nómina real; no ejecutar un borrado en esta etapa ni volver a generar agentes de ejemplo después de limpiarlos. La preparación de esa limpieza deberá contemplar los registros de prueba asociados y evitar afectar datos reales futuros.

Requiere un desplegable en la ficha de personal con dos opciones: ACTIVO en verde e INACTIVO en rojo. Representa si la persona continúa trabajando, incluido el personal temporal. Se debe conservar su historial al cambiar de estado. Las licencias son ausencias y no deben confundirse con inactividad laboral.

Observaciones es texto libre opcional: ya está disponible en el formulario del PR #1 y se guarda en notes. Revisar su visibilidad en la ficha y comprobar persistencia al editar.

Diseño confirmado por el usuario e implementado en el PR #1: dos estados laborales ACTIVO e INACTIVO en formulario/ficha/listado, consulta de inactivos e historial conservada y exclusión de inactivos de la selección para nuevas novedades. La API rechaza nuevas extras, guardias, eventos y licencias para inactivos. Cambiar estado no elimina sus datos ni sus observaciones. Las correcciones de registros históricos existentes conservan el comportamiento administrativo anterior; no habilitan altas nuevas.

## Estado laboral implementado

- Desplegable ACTIVO verde / INACTIVO rojo tanto en alta/edición como directamente en la ficha, según permisos existentes de edición.
- Inactivo queda para consulta e historial y no habilita nuevas cargas operativas. Puede volver a activarse por un usuario autorizado.
- Observaciones es un campo opcional de texto libre y se conserva al inactivar/reactivar.
- La ausencia por licencia se calcula a partir de licencias vigentes, separada de continuidad laboral. Los antiguos estados Licencia y Baja se migran a Activo e Inactivo respectivamente, con copia previa y sin borrar historial.
- Las ausencias actuales y el contexto de ausencias para el asistente excluyen personal inactivo. El historial sigue consultable.
- La limpieza de agentes ficticios sigue pendiente. Este cambio no borra datos ni incorpora la nómina real.

## Integración vigente

El 19/10/2026 el usuario solicitó integrar los cambios para verlos. El PR #1 quedó integrado en main. Los requisitos y funcionalidades implementadas en los apartados anteriores ya forman parte de la rama principal; las referencias a la rama codex/gestion-agentes-dni identifican su desarrollo histórico. La revisión visual se realiza localmente con agentes ficticios. La limpieza y la carga de nómina real siguen pendientes.

## Licencias desde ficha del agente

Por solicitud del usuario del 19/10/2026, al abrir una licencia desde la ficha se muestra el nombre y DNI como texto fijo, sin buscador ni selector para cambiar agente. El identificador se captura al abrir y se conserva para el guardado, sin depender del selector oculto. Desde la pantalla general de licencias se mantiene buscador y selección de agente activo.

Los tipos visibles para nuevas cargas y filtro general se reducen a Licencia Anual, Licencia Médica y Licencia STRESS. Se conservan los valores internos anteriores de anual y médica para no alterar los registros históricos ni sus filtros. No se añaden reglas de cálculo o elegibilidad en este ajuste de formulario.

Se corrigió el permiso de RRHH para registrar y gestionar licencias, coherente con las tareas de oficina definidas. Continúa el rechazo de cargas nuevas para inactivos.


### Ajuste de extras y eventos — 19/10/2026
- Desde la ficha, extras y eventos fijan el agente (nombre y DNI), sin buscador ni selector. La vista general conserva la selección necesaria para nuevas cargas.
- Extras: un campo Horas y Observaciones; sin porcentajes ni estado en el formulario, resumen y listado. Los datos históricos se conservan. Compatibilidad interna: las horas nuevas se almacenan en hours_50 y hours_100=0, sin aplicar recargos; total_hours suma ambos campos históricos. No se modificó el esquema. El Excel exporta Horas totales y Observaciones, sin atribuir porcentajes ni estados.
- Eventos: nombre libre bajo Evento, fecha y descripción; sin selector de tipo ni comprobante. Nuevos registros usan la categoría interna Evento; historial y adjuntos previos se conservan.
- Verificación de navegador: guardado asociado al agente aun alterando el selector oculto; total de horas y nombre de evento persistidos.


### Corrección de actualización de formularios — 19/10/2026
Se agregan versiones por contenido a los archivos estáticos y se evita cachear el HTML: una recarga obtiene el JS correspondiente a los formularios actuales, sin mezclar versiones que muestran selectores antiguos. Extras valida horas numéricas positivas antes de guardar y bloquea letras de notación científica y signos en el campo. Se mantiene agente fijo desde la ficha tanto en extras como eventos.


### Barra superior sin selector de bases — 19/10/2026
Se elimina el desplegable global de bases de la barra superior y su filtro en el panel y la carga de personal. Se consultan los datos permitidos por el perfil sin una selección global de base. No se alteran los datos ni los permisos del servidor.


El nombre del título de la aplicación es configurable por el administrador en Apariencia global y común a todas las cuentas. Se retira de Configuración el bloque de portabilidad/exportación ZIP solicitado por el usuario.

## Próximo cambio solicitado — tipos de licencias configurables

En Configuración, achicar el cuadro Bases operativas y agregar al lado «Tipos de licencias», para administrar qué tipos existen y reflejarlos en las opciones de la pestaña Licencias. Solicitud pendiente de implementación; conservar los registros históricos al modificar el catálogo.
