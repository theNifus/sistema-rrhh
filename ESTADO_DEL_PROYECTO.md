# 📋 Estado del Proyecto: Sistema de Gestión de RRHH Multi-Base

> **Última actualización:** 14 de Octubre de 2026 - 11:00 hs  
> **Repositorio GitHub:** [theNifus/sistema-rrhh](https://github.com/theNifus/sistema-rrhh) *(Privado)*  
> **Rama activa:** `main`  
> **Regla operativa:** Este documento se actualiza obligatoriamente en cada cambio para garantizar la continuidad y portabilidad entre diferentes computadoras y oficinas.

---

## 📌 1. Visión General y Objetivo

Sistema administrativo y operativo de Recursos Humanos diseñado para servicios de emergencias médicas, salud y traslados prehospitalarios con operación en **2 bases operativas** y múltiples sectores (*Choferes, Médicos, Enfermeros, Radioperadores, RRHH y Administración*).

* **Almacenamiento:** 100% local en base de datos SQLite con respaldo programable y automático a Google Drive.
* **Inteligencia Artificial:** Asistente Google Gemini integrado para consultas y redacción de documentos formales.
* **Acceso:** Inicialmente monousuario/oficina local; preparado para conexión en red local (`0.0.0.0:8000`) o túnel seguro para oficinas remotas.

---

## 🚦 2. Estado de Fases de Desarrollo

```mermaid
flowchart LR
    Fase1["✅ FASE 1<br>Arquitectura Base & UI"] --> Fase2["🔄 FASE 2<br>Campos Extra & Carga Excel"]
    Fase2 --> Fase3["⏳ FASE 3<br>Migración PC Principal"]
    Fase3 --> Fase4["⏳ FASE 4<br>Multi-Oficina en Red"]
```

* **✅ FASE 1: Arquitectura, Modelado y Prototipo Funcional (COMPLETADA)**
  * Estructura FastAPI + SQLite + SPA Frontend (HTML5, Tailwind CSS, Vanilla JS).
  * Soporte de Sectores y Bases Operativas.
  * Legajo digital 360°, licencias, horas extras y eventos/EPP.
  * Scripts de portabilidad y repositorio GitHub privado inicializado.

* **🔄 FASE 2: Adaptación de Datos y Carga Masiva (EN CURSO)**
  * [ ] Definición de campos adicionales requeridos por la institución.
  * [ ] Módulo de **Importación Masiva desde Excel** para cargar la nómina existente.
  * [ ] Ajuste fino de reportes exportables a Excel.

* **⏳ FASE 3: Migración a la PC Principal de la Oficina (PENDIENTE)**
  * [ ] Descarga o clonado del repositorio en la PC central de RRHH.
  * [ ] Ejecución de `instalar_en_otra_pc.bat`.
  * [ ] Configuración de la carpeta de Google Drive correspondiente a la cuenta de esa PC.
  * [ ] Carga de la API Key de Gemini en los ajustes de esa PC.

* **⏳ FASE 4: Acceso Remoto de Sectores y Oficinas (FUTURO)**
  * [ ] Habilitación de acceso desde puestos de choferes, médicos y despacho vía IP de red local (`http://<IP-PC-PRINCIPAL>:8000`).
  * [ ] Conexión segura entre las dos bases operativas.

---

## 🛠️ 3. Módulos Implementados y Estado Técnico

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

Todos los usuarios de prueba ya están precargados en la base de datos:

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

1. Recibir las columnas del archivo Excel actual para programar el importador automático.
2. Identificar si hacen falta campos adicionales en la ficha del empleado (ej. grupo sanguíneo, talles de ropa, seguro/ART, etc.).
3. Generar el nuevo commit y sincronizar con GitHub.
