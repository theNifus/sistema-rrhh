# Horas Extras y Eventos unificados

Pedido aprobado: sección Horas Extras reúne horas extras y eventos, sin subtítulo de porcentajes; filtro TODO/EXTRAS/EVENTOS predeterminado TODO; exportaciones separadas.

- Un único acceso lateral Horas Extras y listado mensual combinado, ordenado por fecha. TODO se selecciona al entrar. EXTRAS y EVENTOS filtran el tipo en ese período.
- Un formulario con selector Horas extras/Evento, fecha, agente, observaciones; horas positivas para extra, nombre/descripción para evento. Desde ficha mantiene agente fijo aunque se cambie el tipo.
- Conservar tablas/historial y endpoints existentes; eventos siguen sin cantidad de horas. Retirar ventana/sección separada de eventos, conservar accesos desde ficha mediante el formulario común.
- Dos botones Exportar extras y Exportar eventos, para período elegido y sectores autorizados, independientemente del filtro de pantalla. No mezclar tipos en un Excel.
- Respetar permisos por sector y estado activo del agente, archivo adjunto histórico y borrado solo admin. No alterar cálculos ni datos previos.
- Corregir ids duplicados user-sector-permissions hallados en formularios ajenos: debe existir únicamente en formulario de usuarios.
- Pruebas API de eventos/Excel mensual y por permisos, navegador para ambos tipos/filtros/formulario desde ficha. No publicar ni borrar datos reales.
