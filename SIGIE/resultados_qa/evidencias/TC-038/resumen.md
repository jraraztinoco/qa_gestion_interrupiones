# TC-038 — Asignaciones simultáneas de la misma cuadrilla

- **Trazabilidad:** HU-006/CA6
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Asignar CU-01 a ambas a la vez
- **Datos:** CU-01, AL-01 y AL-02
- **Resultado esperado:** Un HTTP 200 y un HTTP 409
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); setup: interrupción creada en AL-02 (HTTP 201); HTTP [200, 409]
- **Llamadas registradas:** 4 (ver `request_response.json`; tokens y claves enmascarados)
