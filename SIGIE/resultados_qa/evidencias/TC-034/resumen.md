# TC-034 — Cuadrilla ocupada no se puede asignar

- **Trazabilidad:** HU-006/CA2
- **Prioridad RBT:** P1
- **Estado:** PASSED
- **Duración:** 0.01 s
- **Pasos:** 1. Asignar CU-01 a AL-01. 2. Asignar CU-01 a AL-02
- **Datos:** CU-01
- **Resultado esperado:** Segunda asignación HTTP 409 CUADRILLA_NO_DISPONIBLE
- **Resultado obtenido:** setup: interrupción creada en AL-01 (HTTP 201); setup: interrupción creada en AL-02 (HTTP 201); HTTP 409
- **Llamadas registradas:** 4 (ver `request_response.json`; tokens y claves enmascarados)
