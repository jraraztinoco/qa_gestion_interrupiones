# TC-116 — UI: dentro de la sesión se consulta el estado de un suministro con y sin corte

- **Trazabilidad:** HU-002/CA1 (UI, D-29)
- **Prioridad RBT:** P2
- **Estado:** PASSED
- **Duración:** 0.88 s
- **Pasos:** 1. Ingresar despachador1. 2. Consultar 40010001 (sin corte). 3. Registrar un corte en AL-02 y consultar 40020001
- **Datos:** 40010001 / 40020001
- **Resultado esperado:** 40010001 muestra CON_SERVICIO; 40020001 muestra SIN_SERVICIO
- **Resultado obtenido:** 40010001 con servicio; 40020001 sin servicio
- **Llamadas registradas:** 0 (ver `request_response.json`; tokens y claves enmascarados)
