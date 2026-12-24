# Sistema Integral de Gestión y Consulta de RRHH - Multi-Base & Sectores de Salud/Emergencias

Sistema desarrollado en **Python 3.12 (FastAPI)** con base de datos **SQLite local**, legajos digitales 360°, control de habilitaciones/carnets, integración de **Asistente IA Google Gemini** y sincronización con **Google Drive**.

## Continuar en otra PC — versión del 12/11/2026

Descargar o actualizar la rama `main`. Leer `ESTADO_DEL_PROYECTO.md` y `CONTEXTO_DEL_PROYECTO.md` antes de continuar el desarrollo. Esta versión incluye configuración visual y de bases, permisos por sector, respaldo automático cada hora, horas extras/eventos y foro general con moderación del administrador. Pendiente: catálogo configurable de tipos de licencias junto a Bases operativas.

En Windows, ejecutar `instalar_en_otra_pc.bat` con Python instalado. En Linux: crear un entorno virtual, instalar `requirements.txt` y ejecutar `python -m uvicorn main:app --host 127.0.0.1 --port 8001`.

GitHub distribuye el código: los datos de trabajo, archivos adjuntos, logo personalizado y claves configuradas en esta PC no se transfieren con esta actualización. Para conservarlos, trasladar una copia de seguridad completa por separado. No reemplazar una base existente sin guardar antes una copia.

---

## 🚑 Sectores y Bases Operativas Soportados

El sistema contempla la estructura operativa de servicios prehospitalarios, emergencias y traslados:

- **Choferes / Móviles:** Control de licencias de conducir profesionales (ej. Cat. D3 de Emergencias), vencimientos de apto psicofísico, guardias y horas extras.
- **Médicos:** Matrículas nacionales y provinciales con fecha de vigencia, guardias médicas y licencias.
- **Enfermeros:** Matrícula profesional, asignación de turnos/guardias y entregas de EPP.
- **Radioperadores / Despacho:** Operadores de central y coordinación de emergencias.
- **Recursos Humanos:** Gestión integral de legajos, certificados, sanciones y liquidaciones.
- **Administración:** Control administrativo y facturación.
- **Bases Operativas:** Soporte multi-base (*Base Operativa 1*, *Base Operativa 2*, etc.) con filtros cruzados.

---

## 🤖 Asistente Inteligente Google Gemini Integrado

El sistema incorpora un asistente de IA nativo con acceso en tiempo real a los datos de la institución:
- **Consultas en lenguaje natural:**
  - *"¿Quiénes están de guardia o de licencia hoy en la Base 1?"*
  - *"¿Qué choferes o médicos tienen su carnet o matrícula próxima a vencer?"*
  - *"¿Cuántas horas extras acumuló el sector de choferes en este mes?"*
- **Generador de Documentos Formales con 1 clic:**
  - **Certificado de Trabajo:** redactado automáticamente con datos de contratación y firma institucional.
  - **Llamados de Atención / Sanciones Disciplinarias:** con fundamentación y apercibimiento formal.
  - **Acta de Entrega de Ropa y EPP:** constancia formal de entrega de uniformes reflectivos y calzado de seguridad.

> [!TIP]
> Para activarlo, sólo necesitas colocar tu API Key gratuita de [Google AI Studio](https://aistudio.google.com/) en la sección **"Configuración"**.

---

## 📦 Cómo Exportar y Llevar el Sistema a la PC Principal

El sistema está diseñado para ser **100% portable y autónomo**, ideal para preparar la base de datos en una máquina y luego transferirla a la PC definitiva de la oficina:

### Paso 1: En tu computadora actual
1. Ejecuta el archivo:
   ```text
   exportar_sistema.bat
   ```
2. Se generará automáticamente un archivo comprimido:
   `SISTEMA_RRHH_PORTABLE_YYYYMMDD.zip`
   *(Incluye la base de datos completa con lo cargado hasta el momento, documentos, fotos y el código limpio).*
3. Copia ese archivo `.zip` a un pendrive o súbelo a Google Drive.

### Paso 2: En la PC Principal de la Oficina
1. Descomprime el archivo `.zip` en la carpeta que desees (por ejemplo en `C:\SistemaRRHH`).
2. Haz doble clic en:
   ```text
   instalar_en_otra_pc.bat
   ```
3. El script configurará automáticamente las librerías necesarias, iniciará el servidor y abrirá el navegador.

---

## 🌐 Conexión desde Otras Oficinas o Computadoras

El servidor inicia escuchando en `0.0.0.0`, lo que permite que otras computadoras dentro de la misma oficina o red local puedan acceder de inmediato:

1. Al iniciar el sistema en la PC principal, la consola te mostrará su dirección IP (por ejemplo: `http://192.168.1.50:8000`).
2. En las otras computadoras de la oficina (o en los puestos de choferes, médicos o despacho), simplemente abren el navegador web y escriben esa dirección:
   ```text
   http://<IP-DE-LA-PC-PRINCIPAL>:8000
   ```
3. Cada usuario inicia sesión con las credenciales de su sector.

---

## 👥 Usuarios y Roles Preconfigurados

> [!WARNING]
> Esta aplicación se encuentra en desarrollo. Los usuarios y contraseñas de esta sección son credenciales predeterminadas de prueba, destinadas exclusivamente a verificar el funcionamiento de los roles y permisos en un entorno de desarrollo. No son credenciales finales ni deben utilizarse en producción; deben reemplazarse por credenciales seguras antes de implementar el sistema en un entorno real.

| Usuario | Contraseña | Rol / Sector | Alcance |
| :--- | :--- | :--- | :--- |
| **`admin`** | `admin123` | **Administrador General** | Acceso y configuración total |
| **`rrhh`** | `rrhh123` | **Recursos Humanos** | Legajos, altas, licencias y novedades |
| **`choferes`** | `chofer123` | **Choferes / Móviles** | Carga de guardias, licencias y consultas de móviles |
| **`medicos`** | `medico123` | **Cuerpo Médico** | Registro de guardias médicas y consultas del sector |
| **`enfermeros`** | `enfermero123` | **Enfermería** | Registro de licencias, guardias y EPP |
| **`radio`** | `radio123` | **Radioperadores / Despacho** | Turnos y consultas de personal operativo |
| **`adminis`** | `adminis123` | **Administración** | Consultas administrativas y reportes |
| **`consulta`** | `consulta123` | **Solo Consulta** | Vista de datos sin edición |

---

## ☁️ Configuración de Google Drive

En la PC principal de la oficina, cada administrador o sector puede configurar su propia carpeta de Google Drive en **"Drive, IA & Exportar"** (por ejemplo: `G:\Mi unidad\Backups RRHH`). Cada vez que se genera un respaldo, se guarda localmente y se copia de inmediato a la cuenta de Google Drive configurada en esa máquina.

