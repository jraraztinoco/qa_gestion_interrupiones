# TC-036 — Una interrupción no admite dos cuadrillas

- **Trazabilidad:** HU-006/CA4
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Asignar CU-01. 2. Asignar CU-02 a la misma
- **Datos:** CU-01, CU-02
- **Resultado esperado:** HTTP 409 INTERRUPCION_CON_CUADRILLA
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); HTTP 409
- **Llamadas registradas:** 3 (ver `request_response.json`; tokens y claves enmascarados)
