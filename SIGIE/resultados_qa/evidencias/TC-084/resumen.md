# TC-084 — UI: el despachador inicia sesión y ve solo sus secciones

- **Trazabilidad:** HU-011/CA1 (UI)
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 1.13 s
- **Pasos:** 1. Abrir /panel. 2. Ingresar despachador1 y su clave. 3. Revisar secciones visibles
- **Datos:** despachador1 / (clave de prueba)
- **Resultado esperado:** Muestra el rol despachador, la gestión de interrupciones y las notificaciones; no muestra supervisión
- **Resultado obtenido:** rol mostrado: despachador; ve crear, gestionar, notificaciones y lista; no ve supervisión ni el formulario de login
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
