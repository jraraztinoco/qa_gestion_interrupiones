# TC-033 — Asignar cuadrilla disponible

- **Trazabilidad:** HU-006/CA1
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. POST cuadrilla CU-01. 2. GET cuadrillas
- **Datos:** CU-01
- **Resultado esperado:** HTTP 200 y CU-01 Asignada
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); HTTP 200, CU-01 Asignada
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
