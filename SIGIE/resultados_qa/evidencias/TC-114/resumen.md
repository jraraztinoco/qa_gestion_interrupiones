# TC-114 — UI: la dirección raíz abre el inicio de sesión y no muestra ninguna opción antes de ingresar

- **Trazabilidad:** HU-011/CA1 (UI, D-29)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.47 s
- **Pasos:** 1. Abrir la dirección raíz (/). 2. Revisar qué secciones se ven
- **Datos:** Ruta /
- **Resultado esperado:** Solo se ve el formulario de inicio de sesión; reportes, lista y gestión permanecen ocultos
- **Resultado obtenido:** secciones visibles: ['sec-login']; la sección de reporte no se ve sin sesión; la tabla no muestra interrupciones
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
