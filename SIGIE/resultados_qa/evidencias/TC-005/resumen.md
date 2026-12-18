# TC-005 — Token vencido es rechazado

- **Trazabilidad:** HU-011/CA4
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.0 s
- **Pasos:** 1. Login. 2. Forzar vencimiento (gancho de prueba). 3. GET /api/interrupciones
- **Datos:** despachador1
- **Resultado esperado:** HTTP 401
- **Resultado obtenido:** HTTP 401
- **Llamadas registradas:** 1 (ver `request_response.json`; tokens y claves enmascarados)
